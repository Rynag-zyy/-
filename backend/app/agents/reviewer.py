import logging
from typing import Any, Dict

from app.agents.state import PlanState
from app.harness.harness import AgentHarness, emit

logger = logging.getLogger("app.agents.reviewer")


class ReviewerAgent:
    """Reviewer 节点：审核行程质量，发现问题退回 Planner 重写。"""

    def __init__(self, harness: AgentHarness) -> None:
        self.harness = harness

    async def run(self, state: PlanState) -> Dict[str, Any]:
        queue = state.get("event_queue")
        await emit(queue, "审核行程合理性...", progress=90)

        plan = state.get("plan") or {}
        itinerary = plan.get("itinerary") or []
        days = state.get("days", 3)
        attractions = state.get("attractions", [])
        problems = []

        if len(itinerary) != days:
            problems.append(f"行程天数 {len(itinerary)} 与需求 {days} 不一致")
        if not attractions and not itinerary:
            problems.append("没有可用的景点数据")
        if not itinerary:
            problems.append("行程为空")

        review = "通过" if not problems else "；".join(problems)
        needs_revision = bool(problems)

        await emit(queue, f"审核结果：{review}", progress=93)
        logger.info("Reviewer 完成 needs_revision=%s", needs_revision)
        return {
            "review": review,
            "revision_count": state.get("revision_count", 0) + 1,
        }


def route_reviewer(state: PlanState) -> str:
    """Reviewer 条件路由：有重大问题且未超过重试次数则回 Planner，否则结束。"""
    needs_revision = state.get("review", "").strip() and state.get("review") != "通过"
    revision_count = state.get("revision_count", 0)
    if needs_revision and revision_count <= 2:
        return "planner"
    return "end"


def route_supervisor(state: PlanState) -> str:
    """Supervisor 条件路由：按意图分派专家。"""
    intent = state.get("intent", "full_plan")
    if intent == "weather_only":
        return "weather"
    if intent == "attraction_only":
        return "searcher"
    return "research"