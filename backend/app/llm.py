import asyncio
import json
import logging
import time
from typing import Any, Dict, List, Optional

from app.config import get_settings

logger = logging.getLogger("app.llm")


class LLMClient:
    """DeepSeek OpenAI 兼容客户端，支持通过环境变量切换模型 / 地址。"""

    def __init__(self) -> None:
        settings = get_settings()
        self.api_key = settings.llm_api_key
        self.base_url = settings.llm_base_url.rstrip("/")
        self.model = settings.llm_model
        self.temperature = settings.llm_temperature
        self.max_tokens = settings.llm_max_tokens
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    def is_available(self) -> bool:
        return bool(self.api_key)

    def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> Dict[str, Any]:
        """调用对话补全接口。失败时返回空 content，由上层兜底。"""
        if not self.is_available():
            logger.warning("LLM API Key 未配置，返回空结果")
            return {"content": "", "usage": {}, "error": "api_key 未配置", "raw": None}

        import httpx

        payload: Dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature if temperature is not None else self.temperature,
            "max_tokens": max_tokens or self.max_tokens,
            "stream": False,
        }
        try:
            start = time.monotonic()
            resp = httpx.post(
                f"{self.base_url}/chat/completions",
                headers=self.headers,
                json=payload,
                timeout=90,
            )
            resp.raise_for_status()
            data = resp.json()
            content = (data.get("choices") or [{}])[0].get("message", {}).get("content") or ""
            usage = data.get("usage") or {}
            logger.info(
                "LLM 调用完成 model=%s tokens=%s 耗时=%.2fs",
                self.model,
                usage.get("total_tokens", "?"),
                time.monotonic() - start,
            )
            return {"content": content, "usage": usage, "error": None, "raw": data}
        except Exception as exc:  # noqa: BLE001 - 全局兜底
            logger.error("LLM 调用异常: %s", exc)
            return {"content": "", "usage": {}, "error": str(exc), "raw": None}

    def complete_json(
        self,
        messages: List[Dict[str, str]],
        max_tokens: Optional[int] = None,
    ) -> Dict[str, Any]:
        """请求模型返回 JSON，返回 dict。解析失败时返回 {"_raw": content}。"""
        result = self.chat(messages, max_tokens=max_tokens)
        return self._parse_json(result, max_tokens)

    # ---------- 异步版本：避免在 async 节点中阻塞事件循环 ----------

    def _payload(self, messages: List[Dict[str, str]], max_tokens: Optional[int]) -> Dict[str, Any]:
        return {
            "model": self.model,
            "messages": messages,
            "temperature": self.temperature,
            "max_tokens": max_tokens or self.max_tokens,
            "stream": False,
        }

    async def achat(
        self,
        messages: List[Dict[str, str]],
        max_tokens: Optional[int] = None,
        timeout: float = 45.0,
    ) -> Dict[str, Any]:
        """异步调用对话补全接口，带一次重试。失败返回空 content，由上层兜底。"""
        if not self.is_available():
            logger.warning("LLM API Key 未配置，返回空结果")
            return {"content": "", "usage": {}, "error": "api_key 未配置", "raw": None}

        import httpx

        payload = self._payload(messages, max_tokens)
        last_error = "未知错误"
        for attempt in (1, 2):
            try:
                start = time.monotonic()
                async with httpx.AsyncClient(timeout=timeout) as client:
                    resp = await client.post(
                        f"{self.base_url}/chat/completions",
                        headers=self.headers,
                        json=payload,
                    )
                resp.raise_for_status()
                data = resp.json()
                content = (data.get("choices") or [{}])[0].get("message", {}).get("content") or ""
                usage = data.get("usage") or {}
                logger.info(
                    "LLM 调用完成 model=%s tokens=%s 耗时=%.2fs",
                    self.model,
                    usage.get("total_tokens", "?"),
                    time.monotonic() - start,
                )
                return {"content": content, "usage": usage, "error": None, "raw": data}
            except Exception as exc:  # noqa: BLE001 - 全局兜底
                last_error = str(exc)
                logger.warning("LLM 调用第 %d 次失败: %s", attempt, exc)
                if attempt == 1:
                    await asyncio.sleep(0.8)
        logger.error("LLM 调用最终失败: %s", last_error)
        return {"content": "", "usage": {}, "error": last_error, "raw": None}

    def _parse_json(self, result: Dict[str, Any], max_tokens: Optional[int]) -> Dict[str, Any]:
        content = (result.get("content") or "").strip()
        if not content:
            return {}
        content = content.strip("`").strip()
        if content.startswith("json"):
            content = content[4:].strip()
        try:
            return json.loads(content)
        except Exception:  # noqa: BLE001
            logger.warning("模型返回非 JSON，按原始文本处理")
            return {"_raw": content}

    async def acomplete_json(
        self,
        messages: List[Dict[str, str]],
        max_tokens: Optional[int] = None,
        timeout: float = 45.0,
    ) -> Dict[str, Any]:
        """异步版 complete_json。"""
        result = await self.achat(messages, max_tokens=max_tokens, timeout=timeout)
        return self._parse_json(result, max_tokens)