import logging
from typing import Any, Dict, List

from app.agents.state import PlanState
from app.harness.harness import AgentHarness, emit
from app.llm import LLMClient

logger = logging.getLogger("app.agents.supervisor")

INTENT_PROMPT = """你是旅游规划系统的主管（Supervisor）。根据用户需求，输出 JSON：
{"intent": "full_plan|weather_only|attraction_only", "tasks": ["..."], "destination": "城市", "days": 3, "budget": 3000}

意图规则：
- full_plan：需要完整行程（含景点、美食、酒店）
- weather_only：只关心天气
- attraction_only：只关心景点
只能输出一个 JSON 对象。"""


class SupervisorAgent:
    """Supervisor 节点：理解用户意图，判断调用哪个专家。"""

    def __init__(self, llm: LLMClient, harness: AgentHarness) -> None:
        self.llm = llm
        self.harness = harness

    def _rule_intent(self, state: PlanState) -> Dict[str, Any]:
        text = f"{state.get('destination','')} {state.get('preferences',[])}"
        if "天气" in str(state.get("preferences")) or state.get("days", 0) <= 0:
            intent = "weather_only"
        elif "景点" in str(state.get("preferences")) and state.get("budget", 0) <= 0:
            intent = "attraction_only"
        else:
            intent = "full_plan"
        tasks = ["搜索景点", "搜索餐厅", "查询天气", "生成行程"]
        return {"intent": intent, "tasks": tasks}

    async def run(self, state: PlanState) -> Dict[str, Any]:
        queue = state.get("event_queue")
        await emit(queue, "正在解析需求与任务拆分...", progress=8)
        destination = state.get("destination", "")
        days = state.get("days", 3)
        budget = state.get("budget", 3000)

        # 尝试 LLM 意图识别，失败走规则
        intent_data = self._rule_intent(state)
        if self.llm.is_available():
            messages = [
                {"role": "system", "content": INTENT_PROMPT},
                {
                    "role": "user",
                    "content": f"目的地:{destination}, 天数:{days}, 预算:{budget}, 偏好:{state.get('preferences', [])}",
                },
            ]
            resp = await self.llm.achat(messages, max_tokens=120)
            self.harness.record_tokens("supervisor", resp.get("usage", {}))
            import json

            try:
                raw = json.loads((resp.get("content") or "").strip().strip("`").lstrip("json"))
                if "intent" in raw:
                    intent_data = {
                        "intent": raw.get("intent", "full_plan"),
                        "tasks": raw.get("tasks", ["搜索景点", "查询天气", "生成行程"]),
                    }
                    logger.info("Supervisor LLM 意图=%s", intent_data["intent"])
            except Exception as exc:  # noqa: BLE001
                logger.warning("Supervisor 意图解析失败，使用规则: %s", exc)

        await emit(
            queue,
            f"已识别意图：{intent_data['intent']} · 规划 {destination} {days} 天 · 预算 ¥{budget:.0f}",
            progress=15,
        )
        return {
            "intent": intent_data["intent"],
            "tasks": intent_data.get("tasks", []),
            "errors": [],
        }