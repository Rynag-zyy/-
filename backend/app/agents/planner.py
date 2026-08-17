import json
import logging
import re
from typing import Any, Dict, List

from app.agents.state import PlanState
from app.harness.harness import AgentHarness, emit
from app.llm import LLMClient

logger = logging.getLogger("app.agents.planner")

PLANNER_PROMPT = """你是旅游规划师（Planner）。根据调研数据生成 {days} 天行程，输出严格 JSON：
{{
  "itinerary": [
    {{
      "day": 1,
      "date": "YYYY-MM-DD",
      "description": "第1天行程概述（一句话概括当天安排与亮点）",
      "transportation": "交通方式（如 地铁+步行 / 打车 / 景区直通车）",
      "accommodation": "住宿类型（如 经济型酒店 / 特色民宿）",
      "morning": {{"time":"09:00-12:00","activity":"景点名","location":"地址","cost":0,"tips":"建议"}},
      "afternoon": {{...}},
      "evening": {{...}},
      "attractions": [
        {{"name":"景点名","address":"详细地址","visit_duration":120,"description":"景点描述","category":"类别","ticket_price":60,"reservation_required":false,"reservation_tips":""}}
      ],
      "meals": [
        {{"type":"breakfast","name":"早餐推荐","description":"描述","estimated_cost":30}},
        {{"type":"lunch","name":"午餐推荐","description":"描述","estimated_cost":50}},
        {{"type":"dinner","name":"晚餐推荐","description":"描述","estimated_cost":80}}
      ]
    }}
  ],
  "budget_breakdown": {{"交通":0,"住宿":0,"餐饮":0,"门票":0,"其他":0,"总预算":{budget}}},
  "suggestion": "出行建议"
}}
约束：
- 每天安排不同景点；活动必须来自调研结果；所有花费总和不超过预算 {budget} 元。
- 必须严格遵循调研数据中 "optimized_order" 给出的每日顺序：
  Day d 的 morning/afternoon/evening 的 activity 依次取该天 "route" 数组中的景点名（同名景点）。
  "attractions" 数组与当天的景点一一对应，并给出真实地址、游览时长（分钟）、描述；
  若某景点需要提前预约（如热门场馆），reservation_required 设为 true 并写清预约渠道/提前天数到 reservation_tips。
- "meals" 每天必须包含早餐/午餐/晚餐；可从调研数据 restaurants 中挑选当地特色。
- 每天必须填写 description、transportation、accommodation。
- 所有价格字段必须是纯数字，不带单位与算式。
只能输出 JSON，不要输出其他文字。"""


def parse_llm_json(content: str) -> Dict[str, Any]:
    """三级容错第 2 级：宽松解析。"""
    text = (content or "").strip().strip("`")
    if text.startswith("json"):
        text = text[4:].strip()
    try:
        return json.loads(text)
    except Exception:  # noqa: BLE001
        m = re.search(r"\{[\s\S]*\}", text)
        if m:
            try:
                return json.loads(m.group(0))
            except Exception:  # noqa: BLE001
                return {}
        return {}


def fallback_itinerary(state: PlanState) -> Dict[str, Any]:
    """三级容错第 3 级：固定模板生成（遵循主控优化顺序）。"""
    attractions = state.get("attractions", [])
    restaurants = state.get("restaurants", [])
    routes = state.get("optimized_routes", []) or []
    days = state.get("days", 3)
    budget = state.get("budget", 3000)
    destination = state.get("destination", "目的地")

    def find_by_name(name: str) -> Dict[str, Any]:
        for a in attractions:
            if a.get("name") == name:
                return a
        return {"name": name or f"{destination}特色景点", "location": "", "address": "", "description": "", "price": 0}

    def pool(period: str, day_idx: int) -> Dict[str, Any]:
        day_r = routes[day_idx].get("route", []) if day_idx < len(routes) else []
        slot = {"上午": 0, "下午": 1, "晚上": 2}[period]
        if slot < len(day_r):
            attr = find_by_name(day_r[slot])
        else:
            attr = find_by_name("")
        return {
            "time": {"上午": "09:00-12:00", "下午": "14:00-17:30", "晚上": "18:30-21:00"}[period],
            "activity": attr.get("name", "自由活动"),
            "location": attr.get("address") or attr.get("location") or "",
            "cost": float(attr.get("price", 0) or 0),
            "tips": "建议提前预约，错峰出行",
        }

    def meals_for(day_idx: int) -> List[Dict[str, Any]]:
        names = [r.get("name", "") for r in restaurants]
        meals = []
        for t, fallback_name in (("breakfast", "当地特色早餐"), ("lunch", "当地特色午餐"), ("dinner", "当地特色晚餐")):
            name = names[day_idx % len(names)] if names else fallback_name
            meals.append({"type": t, "name": name, "description": f"{destination}当地特色风味", "estimated_cost": round(budget / days * 0.08)})
        return meals

    itinerary = []
    for i in range(days):
        day_r = routes[i].get("route", []) if i < len(routes) else []
        attractions_detail = []
        for name in day_r:
            attr = find_by_name(name)
            if attr.get("name"):
                attractions_detail.append({
                    "name": attr.get("name", ""),
                    "address": attr.get("address") or attr.get("location") or "",
                    "visit_duration": 120,
                    "description": attr.get("description") or f"{destination}著名景点",
                    "category": attr.get("category", "景点"),
                    "ticket_price": float(attr.get("price", 0) or 0),
                    "reservation_required": False,
                    "reservation_tips": "",
                })
        day = {
            "day": i + 1,
            "date": "",
            "description": f"第{i+1}天：探索{destination}核心景点，体验当地风土人情",
            "transportation": "公共交通 + 步行（或打车）",
            "accommodation": "经济型酒店 / 特色民宿",
            "morning": pool("上午", i),
            "afternoon": pool("下午", i),
            "evening": pool("晚上", i),
            "attractions": attractions_detail,
            "meals": meals_for(i),
        }
        if i < len(routes):
            day["distance_km"] = routes[i].get("distance_km")
            day["dining"] = routes[i].get("dining", [])
            day["hotel"] = routes[i].get("hotel")
        w = state.get("weather", [])
        if w and i < len(w):
            day["weather"] = w[i]
        if state.get("start_date"):
            from datetime import date, timedelta

            d = date.fromisoformat(state["start_date"]) + timedelta(days=i)
            day["date"] = d.isoformat()
        itinerary.append(day)

    ticket = sum((a.get("price", 0) or 0) for a in attractions[: days * 2])
    breakdown = {
        "交通": round(budget * 0.25),
        "住宿": round(budget * 0.3),
        "餐饮": round(budget * 0.25),
        "门票": round(min(ticket, budget * 0.15)),
        "其他": round(budget * 0.05),
        "总预算": budget,
    }
    return {"itinerary": itinerary, "budget_breakdown": breakdown, "suggestion": "合理分配时间，关注天气变化"}


class PlannerAgent:
    """Planner 节点：综合信息生成结构化行程（三级容错）。"""

    def __init__(self, llm: LLMClient, harness: AgentHarness) -> None:
        self.llm = llm
        self.harness = harness

    async def run(self, state: PlanState) -> Dict[str, Any]:
        queue = state.get("event_queue")
        await emit(queue, "生成每日行程计划...", progress=80)

        plan: Dict[str, Any] = {}
        source = "fallback"
        days = state.get("days", 3)
        budget = state.get("budget", 3000)

        if self.llm.is_available():
            research = {
                "attractions": state.get("attractions", []),
                "restaurants": state.get("restaurants", []),
                "weather": state.get("weather", []),
                "destination": state.get("destination", ""),
                "optimized_order": state.get("optimized_routes", []),
            }
            messages = [
                {"role": "system", "content": PLANNER_PROMPT.format(days=days, budget=int(budget))},
                {"role": "user", "content": json.dumps(research, ensure_ascii=False)},
            ]
            # 第 1 级：强 JSON 提示
            result = await self.llm.achat(messages, max_tokens=4096)
            self.harness.record_tokens("planner", result.get("usage", {}))
            plan = parse_llm_json(result.get("content", ""))
            if plan and plan.get("itinerary"):
                source = "llm-json"
            else:
                # 第 2 级：宽容解析
                plan = parse_llm_json(result.get("content", ""))
                if plan and plan.get("itinerary"):
                    source = "llm-raw"
        else:
            plan = {}

        # 第 3 级：固定模板
        if not plan or not plan.get("itinerary"):
            plan = fallback_itinerary(state)
            source = "fallback"

        plan = self._normalize(plan, state, days, budget)
        await emit(queue, f"已生成 {len(plan['itinerary'])} 天行程（来源：{source}）", progress=88)
        logger.info("Planner 完成 source=%s days=%d", source, len(plan["itinerary"]))
        return {"plan": plan, "source": source}

    def _normalize(self, plan: Dict[str, Any], state: PlanState, days: int, budget: float) -> Dict[str, Any]:
        itinerary = plan.get("itinerary", []) or []
        weather = state.get("weather", []) or []
        normalized = []
        for idx, day in enumerate(itinerary[:days]):
            for period in ("morning", "afternoon", "evening"):
                act = day.get(period)
                if isinstance(act, str):
                    day[period] = {"time": "", "activity": act, "cost": 0}
                elif not isinstance(act, dict):
                    day[period] = {"time": "", "activity": "", "cost": 0}
            day["day"] = idx + 1
            day.setdefault("description", f"第{idx+1}天行程")
            day.setdefault("transportation", "公共交通 + 步行")
            day.setdefault("accommodation", "经济型酒店 / 特色民宿")
            if not isinstance(day.get("attractions"), list):
                day["attractions"] = []
            if not isinstance(day.get("meals"), list):
                day["meals"] = []
            if idx < len(weather):
                day["weather"] = weather[idx]
            normalized.append(day)
        plan["itinerary"] = normalized
        bb = plan.get("budget_breakdown") or {}
        if not isinstance(bb, dict):
            bb = {}
        bb["总预算"] = budget
        plan["budget_breakdown"] = bb
        return plan