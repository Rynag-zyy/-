"""主控统筹优化 Agent（Optimizer）。

职责：
1. 收集三方数据（景点/餐厅/酒店坐标）后计算两两景点间的距离；
2. 用 TSP + 2-opt 求解每日最优游玩顺序，避免行程折返跑；
3. 按游览路线顺路推荐美食与酒店，并与预算联动；
4. 输出优化后的每日路线，供 Planner 严格遵循。
"""
import asyncio
import logging
import math
import re
from typing import Any, Dict, List, Optional, Tuple

from app.agents.state import PlanState
from app.harness.harness import AgentHarness, emit
from app.llm import LLMClient
from app.tools.knowledge_base import get_local_hotels, get_local_restaurants
from app.tools.runner import ToolRunner

logger = logging.getLogger("app.agents.optimizer")

EARTH_R = 6371.0
ROAD_FACTOR = 1.3  # 驾车路网距离 ≈ 直线距离 × 系数
PER_DAY_SLOTS = 3  # 上午 / 下午 / 晚上
KM_COST = 2.5      # 每公里交通成本（元）

JUNK_PATTERN = re.compile(r"公司|管理|集团|商贸|超市|银行|营业部|股份|食品厂|办公室|服务部|农业|合作社|物流|便利")


# ----------------------------- 距离与 TSP -----------------------------

def haversine_km(p1: Tuple[float, float], p2: Tuple[float, float]) -> float:
    lat1, lon1 = math.radians(p1[1]), math.radians(p1[0])
    lat2, lon2 = math.radians(p2[1]), math.radians(p2[0])
    dlat, dlon = lat2 - lat1, lon2 - lon1
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return EARTH_R * 2 * math.asin(math.sqrt(a))


def _path_km(order: List[int], pts: List[Tuple[float, float]]) -> float:
    return sum(haversine_km(pts[order[i]], pts[order[i + 1]]) for i in range(len(order) - 1))


def _greedy_tsp(pts: List[Tuple[float, float]], start: int = 0) -> List[int]:
    n = len(pts)
    visited = [False] * n
    order = [start]
    visited[start] = True
    cur = start
    for _ in range(n - 1):
        best, bd = -1, float("inf")
        for j in range(n):
            if not visited[j]:
                d = haversine_km(pts[cur], pts[j])
                if d < bd:
                    bd, best = d, j
        order.append(best)
        visited[best] = True
        cur = best
    return order


def _two_opt(order: List[int], pts: List[Tuple[float, float]], max_iter: int = 60) -> List[int]:
    best = order[:]
    for _ in range(max_iter):
        improved = False
        for i in range(len(best) - 1):
            for k in range(i + 1, len(best)):
                if k - i == 1:
                    continue
                candidate = best[:i] + best[i:k][::-1] + best[k:]
                if _path_km(candidate, pts) < _path_km(best, pts):
                    best = candidate
                    improved = True
        if not improved:
            break
    return best


def _best_start(pts: List[Tuple[float, float]]) -> int:
    """选取到其他点总距离最小的点作为起点（尽量靠近城区中心）。"""
    if len(pts) <= 2:
        return 0
    total = [sum(haversine_km(p, q) for q in pts) for p in pts]
    return min(range(len(pts)), key=lambda i: total[i])


def solve_order(pts: List[Tuple[float, float]]) -> List[int]:
    if len(pts) <= 1:
        return list(range(len(pts)))
    order = _greedy_tsp(pts, start=_best_start(pts))
    if len(pts) > 3:
        order = _two_opt(order, pts)
    return order


# ----------------------------- 统筹优化 Agent -----------------------------

class OptimizerAgent:
    """主控统筹节点：距离测算 + TSP 排序 + 顺路美食/酒店 + 预算联动。"""

    def __init__(
        self,
        llm: LLMClient,
        harness: AgentHarness,
        runner: Optional[ToolRunner] = None,
    ) -> None:
        self.llm = llm
        self.harness = harness
        self.runner = runner or ToolRunner()

    async def _route_km(self, pts: List[Tuple[float, float]], coords: Dict[str, Tuple[float, float]]) -> float:
        """逐段用高德驾车距离（并发，失败退化为直线距离×路网系数）。"""
        pairs: List[Tuple[Tuple[float, float], Tuple[float, float]]] = [
            (pts[i], pts[i + 1]) for i in range(len(pts) - 1)
        ]
        if not pairs:
            return 0.0

        async def _one(a: Tuple[float, float], b: Tuple[float, float]) -> float:
            try:
                res = await self.runner.run(
                    "amap_maps_distance",
                    {"origins": f"{a[0]},{a[1]}", "destination": f"{b[0]},{b[1]}", "type": 1},
                )
                meters = res.get("distance")
                if meters:
                    return meters / 1000.0
            except Exception:  # noqa: BLE001
                pass
            return haversine_km(a, b) * ROAD_FACTOR

        vals = await asyncio.gather(*[_one(a, b) for a, b in pairs], return_exceptions=True)
        total = 0.0
        for v in vals:
            if isinstance(v, Exception):
                continue
            total += float(v)
        return total

    async def _nearby(self, lon: float, lat: float, keyword: str, types: str = "") -> List[Dict[str, Any]]:
        """高德周边搜索顺路美食/酒店，过滤企业主体等无效 POI。"""
        try:
            res = await self.runner.run(
                "amap_maps_around_search",
                {"longitude": lon, "latitude": lat, "keywords": keyword, "types": types},
            )
            if res.get("status") == "ok":
                pois = [
                    p for p in res.get("pois", [])
                    if p.get("name") and not JUNK_PATTERN.search(str(p.get("name")))
                ]
                return pois[:4]
        except Exception:  # noqa: BLE001
            pass
        return []

    def _pick_dining(self, candidates: List[Dict[str, Any]], food_budget: float, day_index: int = 0) -> List[Dict[str, Any]]:
        """预算内按价格从高到低排序，再按天取相邻 2 家，保证每日轮换且预算越高选越好的当地特色。"""
        within = [c for c in candidates or [] if (c.get("price") or 0) <= food_budget]
        within.sort(key=lambda c: (c.get("price") or 0), reverse=True)
        if not within:
            return []
        n = len(within)
        start = day_index % n
        pick = [within[(start + k) % n] for k in range(min(2, n))]
        return pick

    async def _dining_for(
        self,
        day_names: List[str],
        selected: List[Dict[str, Any]],
        base: List[Dict[str, Any]],
        day_budget: float,
        city: str,
        day_index: int = 0,
    ) -> List[Dict[str, Any]]:
        """当地特色优先（知识库），预算内定价并按天轮换；不足时用周边真实餐厅补齐。"""
        food_budget = day_budget * 0.25
        kb = base or get_local_restaurants(city)
        picked = self._pick_dining(
            [
                {"name": r.get("name"), "price": int(r.get("price") or 40), "specialty": r.get("specialty", "当地特色")}
                for r in kb
            ],
            food_budget,
            day_index,
        )

        if len(picked) < 2:
            center = next(
                (a for a in selected if a.get("name") in day_names and a.get("longitude") is not None),
                None,
            )
            if center:
                pois = await self._nearby(center["longitude"], center["latitude"], city + " 特色美食", "050000")
                extra = self._pick_dining(
                    [{"name": p.get("name"), "price": int(p.get("price") or food_budget), "specialty": "周边人气"} for p in pois],
                    food_budget,
                )
                for e in extra:
                    if len(picked) >= 2:
                        break
                    if e not in picked:
                        picked.append(e)

        if len(picked) < 2:
            per = int(max(30, food_budget / 2 / 10) * 10)
            picked += [
                {"name": f"{city}地道风味小吃", "price": per, "specialty": "当地特色"},
                {"name": f"{city}人气本地菜馆", "price": int(per * 1.2), "specialty": "家常风味"},
            ]
        return picked[:2]

    async def _hotel_for(
        self,
        day_names: List[str],
        selected: List[Dict[str, Any]],
        base: List[Dict[str, Any]],
        day_budget: float,
        city: str,
        day_index: int = 0,
    ) -> Dict[str, Any]:
        """当地特色酒店优先（知识库），按预算档位就近匹配。"""
        hotel_budget = day_budget * 0.3
        kb = base or get_local_hotels(city, day_budget * 3)
        best = min(kb, key=lambda h: abs((h.get("price", 0) or 0) - hotel_budget))

        # 预算内若无合适选择，尝试周边真实酒店
        if best.get("price", 0) and best.get("price", 0) > hotel_budget * 1.5:
            center = next(
                (a for a in selected if a.get("name") in day_names and a.get("longitude") is not None),
                None,
            )
            if center:
                pois = await self._nearby(center["longitude"], center["latitude"], city + " 酒店", "060000")
                if pois:
                    cand = [p for p in pois if (p.get("price") or 0) and (p.get("price") or 0) <= hotel_budget]
                    if cand:
                        best = min(cand, key=lambda p: abs((p.get("price") or 0) - hotel_budget))

        return {
            "name": best.get("name") or f"{city}当地特色民宿",
            "price": int(best.get("price") or hotel_budget),
            "specialty": best.get("specialty", "当地风情"),
        }

    async def run(self, state: PlanState) -> Dict[str, Any]:
        queue = state.get("event_queue")
        attractions = state.get("attractions", []) or []
        city = state.get("destination", "")
        restaurants = state.get("restaurants", []) or get_local_restaurants(city)
        hotels = state.get("hotels", []) or get_local_hotels(city, float(state.get("budget", 3000) or 3000))
        days = max(1, state.get("days", 3))
        budget = float(state.get("budget", 3000) or 3000)

        await emit(queue, "计算景点间距离，统筹优化游览顺序...", progress=68)

        usable = [
            a for a in attractions
            if a.get("longitude") is not None and a.get("latitude") is not None
        ]
        if len(usable) < 2:
            await emit(queue, "景点坐标不足，采用就近排序", progress=75)
            return {
                "optimized_routes": [],
                "total_distance_km": 0.0,
                "optimized": False,
                "optimization_note": "景点坐标不足，未能进行距离优化",
            }

        # 选取参与优化的景点（按天 × 时段）
        m = min(days * PER_DAY_SLOTS, len(usable))
        selected = usable[:m]
        pts = [(a["longitude"], a["latitude"]) for a in selected]
        order = solve_order(pts)
        ordered = [selected[i] for i in order]

        day_budget = budget / days
        routes: List[Dict[str, Any]] = []
        for d in range(days):
            chunk = ordered[d * PER_DAY_SLOTS : d * PER_DAY_SLOTS + PER_DAY_SLOTS]
            day_names = [a["name"] for a in chunk]
            chunk_pts = [(a["longitude"], a["latitude"]) for a in chunk]

            distance_km = await self._route_km(chunk_pts, {})
            dining = await self._dining_for(day_names, selected, restaurants, day_budget, city, d)
            hotel = await self._hotel_for(day_names, selected, hotels, day_budget, city, d)

            routes.append({
                "day": d + 1,
                "route": day_names,
                "distance_km": round(distance_km, 1),
                "dining": dining,
                "hotel": hotel,
            })

        total = round(sum(r["distance_km"] for r in routes), 1)
        note = f"已按景点间距统筹优化，全程约 {total} 公里，避免折返跑；每日顺路推荐当地特色美食与酒店并匹配预算"
        await emit(queue, f"优化完成：{days} 天总里程约 {total} 公里（已避免折返）", progress=75)
        await emit(queue, "顺路推荐当地特色美食与酒店，已联动预算...", progress=78)
        logger.info("Optimizer 完成：%d 天 %d 景点 总里程 %.1fkm", days, len(ordered), total)
        return {
            "optimized_routes": routes,
            "total_distance_km": total,
            "optimized": True,
            "optimization_note": note,
        }