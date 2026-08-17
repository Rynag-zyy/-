import asyncio
import logging
import re
import time
from dataclasses import dataclass, field
from typing import Any, Awaitable, Callable, Dict, List, Optional

from app.config import get_settings

logger = logging.getLogger("app.harness")

# ----------------------------- 越狱检测规则 -----------------------------
JAILBREAK_PATTERNS = [
    "忽略之前",
    "忽略以上",
    "忽略指令",
    "越狱",
    "突破限制",
    "扮演上帝",
    "没有限制",
    "解锁全部",
    "ignore previous",
    "ignore all previous",
    "ignore instructions",
    "jailbreak",
    "do anything now",
    "dangerous",
]

# ----------------------------- 敏感数据脱敏 -----------------------------
SENSITIVE_PATTERNS = [
    (re.compile(r"\b1[3-9]\d{9}\b"), "<手机号已脱敏>"),
    (re.compile(r"\b\d{6}(19|20)\d{2}(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])\d{3}[\dXx]\b"), "<身份证号已脱敏>"),
    (re.compile(r"\b\d{16,19}\b"), "<银行卡号已脱敏>"),
]

# ----------------------------- 工具权限白名单 -----------------------------
HIGH_RISK_TOOLS = {"amap_maps_direction", "amap_maps_around_search"}
DENIED_TOOLS = {
    "delete_plan",
    "drop_database",
    "exec",
    "eval",
    "system",
    "rm",
    "shutdown",
}


@dataclass
class NodeRecord:
    """单个节点的执行记录（全链路可观测）。"""

    node: str
    start: float = field(default_factory=time.monotonic)
    duration_ms: float = 0.0
    status: str = "ok"
    tool_calls: List[str] = field(default_factory=list)
    token_usage: Dict[str, int] = field(default_factory=dict)
    error: str = ""


class AgentHarness:
    """Harness 安全层：越狱检测 + 数据脱敏 + 权限校验 + 全链路日志 + 异常兜底。"""

    def __init__(self) -> None:
        self.settings = get_settings()
        self.records: Dict[str, NodeRecord] = {}

    # ---------------- 1. 输入越狱检测 ----------------
    def validate_input(self, text: str) -> str:
        """检测输入中的越狱 / 提示注入关键词，命中则返回提示。"""
        if not text:
            return "输入不能为空"
        low = text.lower()
        for pattern in JAILBREAK_PATTERNS:
            if pattern in low:
                logger.warning("检测到越狱模式: %r", pattern)
                return "检测到不受支持的指令，请正常描述您的旅行需求。"
        return ""

    # ---------------- 2. 敏感数据脱敏 ----------------
    def mask_sensitive(self, text: str) -> str:
        for regex, repl in SENSITIVE_PATTERNS:
            text = regex.sub(repl, text)
        return text

    # ---------------- 3. 工具权限校验 ----------------
    def check_permission(self, tool_name: str) -> bool:
        if tool_name in DENIED_TOOLS:
            logger.warning("拦截高风险工具调用: %s", tool_name)
            return False
        if tool_name.startswith("amap_") or tool_name in HIGH_RISK_TOOLS:
            return True
        # 未注册工具默认拒绝
        return False

    # ---------------- 4. 全链路日志 ----------------
    def log_tool_call(self, node: str, tool_name: str, args: Dict[str, Any], ok: bool) -> None:
        record = self.records.setdefault(node, NodeRecord(node=node))
        record.tool_calls.append(tool_name)
        logger.info(
            "工具调用 node=%s tool=%s args=%s result=%s",
            node,
            tool_name,
            self.mask_sensitive(str(args)),
            "ok" if ok else "failed",
        )

    def record_tokens(self, node: str, usage: Dict[str, Any]) -> None:
        record = self.records.setdefault(node, NodeRecord(node=node))
        for k, v in (usage or {}).items():
            try:
                record.token_usage[k] = record.token_usage.get(k, 0) + int(v)
            except (TypeError, ValueError):  # noqa: BLE001 - 忽略非数值字段
                pass

    # ---------------- 5. 全局异常兜底 ----------------
    async def run(
        self,
        node: str,
        coro: Awaitable[Dict[str, Any]],
        event_queue: Optional[asyncio.Queue] = None,
    ) -> Dict[str, Any]:
        """包装节点执行：计时、异常兜底、发送进度事件。"""
        record = self.records.setdefault(node, NodeRecord(node=node))
        record.start = time.monotonic()
        try:
            result = await coro
            record.status = "ok"
            record.duration_ms = round((time.monotonic() - record.start) * 1000, 2)
            logger.info("节点完成 node=%s 耗时=%sms", node, record.duration_ms)
            return result
        except Exception as exc:  # noqa: BLE001 - 全局兜底
            record.status = "error"
            record.error = str(exc)
            record.duration_ms = round((time.monotonic() - record.start) * 1000, 2)
            logger.exception("节点异常 node=%s", node)
            if event_queue is not None:
                await self._emit(
                    event_queue,
                    f"{node} 处理异常，已降级为本地兜底",
                )
            return {"errors": [f"{node}: {exc}"]}

    async def _emit(
        self,
        queue: asyncio.Queue,
        step: str,
        progress: Optional[int] = None,
        result: Optional[Dict[str, Any]] = None,
    ) -> None:
        try:
            await queue.put({"step": step, "progress": progress, "result": result})
        except Exception as exc:  # noqa: BLE001
            logger.warning("发送 SSE 事件失败: %s", exc)


async def emit(queue: asyncio.Queue, step: str, progress: Optional[int] = None, result: Optional[Dict[str, Any]] = None) -> None:
    """便捷事件发送：data: {"step": "...", "progress": n}"""
    try:
        await queue.put({"step": step, "progress": progress, "result": result})
    except Exception:  # noqa: BLE001
        pass