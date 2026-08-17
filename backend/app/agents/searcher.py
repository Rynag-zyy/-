import asyncio
import logging
import json
from typing import Any, Dict, List, Optional

from app.agents.state import PlanState
from app.harness.harness import AgentHarness, emit
from app.llm import LLMClient
from app.tools.amap_tools import TOOL_SCHEMAS
from app.tools.knowledge_base import get_local_attractions, get_local_hotels, get_local_restaurants
from app.tools.runner import ToolRunner

logger = logging.getLogger("app.agents.searcher")

STRATEGY_PROMPT = """你是旅游研究员（Searcher）。根据目的地与用户偏好，输出一个 JSON 数组，列出 2-4 个最值得搜索的高德关键词（如景点名、美食名、商圈名）：
["关键词1", "关键词2"]
只能输出 JSON 数组，不要输出其他内容。"""


class SearcherAgent:
    """Searcher 节点：单次 LLM 调研策略 + 并发高德搜索收集景点/餐厅/酒店。"""

    def __init__(
        self,
        llm: LLMClient,
        harness: AgentHarness,
        runner: Optional[ToolRunner] = None,
    ) -> None:
        self.llm = llm
        self.harness = harness
        self.runner = runner or ToolRunner()

    async def _research_strategy(self, state: PlanState) -> List[str]:
        """单次 LLM 调用，产出搜索关键词。失败时退化为偏好词。"""
        destination = state.get("destination", "")
        preferences = state.get("preferences", [])
        if not self.llm.is_available():
            return preferences or ["热门景点"]
        messages = [
            {"role": "system", "content": STRATEGY_PROMPT},
            {"role": "user", "content": f"目的地：{destination}，偏好：{preferences}"},
        ]
        resp = await self.llm.acomplete_json(messages, max_tokens=160, timeout=20)
        if not resp or "_raw" in resp or not isinstance(resp, list):
            return preferences or ["热门景点"]
        keywords = [str(k).strip() for k in resp if isinstance(k, str) and k.strip()]
        return (keywords or preferences or ["热门景点"])[:4]

    async def run(self, state: PlanState) -> Dict[str, Any]:
        queue = state.get("event_queue")
        destination = state.get("destination", "")
        preferences = state.get("preferences", [])
        await emit(queue, f"正在搜索{destination}景点...", progress=20)

        keywords = await self._research_strategy(state)
        tool_calls: List[str] = []

        # 并发高德真实搜索
        attractions: List[Dict[str, Any]] = []
        async def _search(kw: str) -> List[Dict[str, Any]]:
            try:
                result = await self.runner.run(
                    "amap_maps_text_search",
                    {"keywords": kw, "city": destination, "types": "风景名胜"},
                )
                return result.get("pois", [])
            except Exception as exc:  # noqa: BLE001
                logger.error("景点搜索异常(%s): %s", kw, exc)
                return []

        results = await asyncio.gather(*[_search(kw) for kw in keywords], return_exceptions=True)
        for i, r in enumerate(results):
            if isinstance(r, Exception):
                continue
            attractions.extend(r)
            tool_calls.append("amap_maps_text_search")

        # 兜底本地知识库
        if not attractions:
            local = get_local_attractions(destination)
            attractions = [
                {**a, "source": "local"}
                for a in local
            ]
            await emit(queue, f"高德不可用，已使用本地知识库 {len(attractions)} 个景点", progress=30)

        # 去重
        seen = set()
        uniq = []
        for a in attractions:
            if a.get("name") in seen:
                continue
            seen.add(a.get("name"))
            uniq.append(a)

        restaurants = get_local_restaurants(destination)
        hotels = get_local_hotels(destination, float(state.get("budget", 3000) or 3000))

        await emit(queue, f"找到 {len(uniq)} 个热门景点", progress=40)
        logger.info("Searcher 完成：景点 %d 餐厅 %d 工具 %s", len(uniq), len(restaurants), tool_calls)
        return {
            "attractions": uniq,
            "restaurants": restaurants,
            "hotels": hotels,
            "tool_calls": tool_calls,
        }