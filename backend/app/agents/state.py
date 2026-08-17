from typing import Any, Dict, List, Optional, TypedDict


class PlanState(TypedDict, total=False):
    """LangGraph 全局状态。"""

    session_id: str
    destination: str
    days: int
    budget: float
    start_date: Optional[str]
    preferences: List[str]

    intent: str
    tasks: List[str]

    attractions: List[Dict[str, Any]]
    restaurants: List[str]
    hotels: List[Dict[str, Any]]

    weather: List[Dict[str, Any]]
    budget_info: Dict[str, Any]

    optimized_routes: List[Dict[str, Any]]
    total_distance_km: float
    optimized: bool
    optimization_note: str

    plan: Optional[Dict[str, Any]]
    review: str
    revision_count: int

    event_queue: Any  # asyncio.Queue
    errors: List[str]
    tool_calls: List[str]
    source: str