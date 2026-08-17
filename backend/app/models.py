from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field, field_validator


def _coerce_float(v: Any, default: float = 0.0) -> float:
    """宽松转 float：容忍 '¥500' / '500元' / 空列表 / None。"""
    if v is None:
        return default
    if isinstance(v, (int, float)):
        return float(v)
    if isinstance(v, list):
        return float(v[0]) if v and isinstance(v[0], (int, float, str)) else default
    if isinstance(v, str):
        s = v.strip().replace("¥", "").replace("元", "")
        try:
            return float(s)
        except ValueError:
            return default
    return default


class Activity(BaseModel):
    time: str = Field(default="", description="时间段，如 09:00-12:00")
    activity: str = Field(default="", description="活动名称")
    location: Optional[str] = Field(default=None, description="地点")
    cost: float = Field(default=0.0, description="花费（元）")
    tips: Optional[str] = Field(default=None, description="游玩建议")

    @field_validator("cost", mode="before")
    @classmethod
    def _coerce_cost(cls, v: Any) -> float:
        return _coerce_float(v)


class AttractionDetail(BaseModel):
    """景点安排：地址 / 游览时长 / 景点描述 / 预约提醒"""
    name: str = ""
    address: str = ""
    visit_duration: int = Field(default=120, description="建议游览时长（分钟）")
    description: str = ""
    category: str = ""
    ticket_price: float = 0.0
    reservation_required: bool = False
    reservation_tips: str = ""

    @field_validator("name", "address", "description", "category", "reservation_tips", mode="before")
    @classmethod
    def _coerce_str(cls, v: Any) -> Any:
        if v is None:
            return ""
        if isinstance(v, list):
            return str(v[0]) if v else ""
        return str(v)

    @field_validator("visit_duration", mode="before")
    @classmethod
    def _coerce_duration(cls, v: Any) -> int:
        if v is None:
            return 120
        if isinstance(v, (int, float)):
            return max(10, int(v))
        s = str(v).replace("分钟", "").replace("min", "").strip()
        try:
            return max(10, int(float(s)))
        except ValueError:
            return 120

    @field_validator("ticket_price", mode="before")
    @classmethod
    def _coerce_ticket(cls, v: Any) -> float:
        return _coerce_float(v)

    @field_validator("reservation_required", mode="before")
    @classmethod
    def _coerce_bool(cls, v: Any) -> bool:
        if v is None:
            return False
        if isinstance(v, bool):
            return v
        if isinstance(v, (int, float)):
            return bool(v)
        if isinstance(v, list):
            v = str(v[0]) if v else "false"
        return str(v).strip().lower() in ("1", "true", "yes", "是", "需要", "要", "y")


class Meal(BaseModel):
    """餐饮安排：早餐 / 午餐 / 晚餐 / 小吃"""
    type: str = Field(default="", description="breakfast/lunch/dinner/snack")
    name: str = ""
    description: str = ""
    estimated_cost: float = 0.0

    @field_validator("type", "name", "description", mode="before")
    @classmethod
    def _coerce_str(cls, v: Any) -> Any:
        if v is None:
            return ""
        if isinstance(v, list):
            return str(v[0]) if v else ""
        return str(v)

    @field_validator("estimated_cost", mode="before")
    @classmethod
    def _coerce_cost(cls, v: Any) -> float:
        return _coerce_float(v)


class DayPlan(BaseModel):
    day: int = Field(description="第几天，从 1 开始")
    date: str = Field(default="", description="日期，YYYY-MM-DD")
    weather: Optional[Dict[str, Any]] = Field(default=None, description="当日天气")
    description: str = Field(default="", description="当日行程描述")
    transportation: str = Field(default="", description="交通方式")
    accommodation: str = Field(default="", description="住宿类型")
    morning: Optional[Activity] = None
    afternoon: Optional[Activity] = None
    evening: Optional[Activity] = None
    attractions: List[AttractionDetail] = Field(default_factory=list, description="景点安排（含地址/时长/描述/预约）")
    meals: List[Meal] = Field(default_factory=list, description="餐饮安排")
    distance_km: Optional[float] = Field(default=None, description="当日游览总里程（公里）")
    dining: List[Dict[str, Any]] = Field(default_factory=list, description="顺路美食推荐")
    hotel: Optional[Dict[str, Any]] = Field(default=None, description="推荐酒店")

    @field_validator("description", "transportation", "accommodation", mode="before")
    @classmethod
    def _coerce_str(cls, v: Any) -> Any:
        if v is None:
            return ""
        if isinstance(v, list):
            return str(v[0]) if v else ""
        return str(v)


class PlanRequest(BaseModel):
    session_id: str = Field(default="default", description="用户会话标识")
    destination: str = Field(description="目的地城市")
    days: int = Field(default=3, ge=1, le=14, description="游玩天数")
    budget: float = Field(default=3000, ge=0, description="总预算（元）")
    preferences: List[str] = Field(default_factory=list, description="兴趣偏好")
    start_date: Optional[str] = Field(default=None, description="出发日期")


class Attraction(BaseModel):
    name: str
    address: Optional[str] = None
    category: Optional[str] = None
    price: float = 0.0
    rating: Optional[str] = None
    longitude: Optional[float] = None
    latitude: Optional[float] = None
    description: Optional[str] = None

    @field_validator("name", "address", "category", "rating", "description", mode="before")
    @classmethod
    def _coerce_str(cls, v: Any) -> Any:
        if v is None:
            return None
        if isinstance(v, list):
            return str(v[0]) if v else None
        return str(v)

    @field_validator("price", mode="before")
    @classmethod
    def _coerce_price(cls, v: Any) -> float:
        return _coerce_float(v)

    @field_validator("longitude", "latitude", mode="before")
    @classmethod
    def _coerce_coord(cls, v: Any) -> Optional[float]:
        if v is None:
            return None
        if isinstance(v, str):
            try:
                return float(v)
            except ValueError:
                return None
        if isinstance(v, (int, float)):
            return float(v)
        return None


class WeatherItem(BaseModel):
    date: Optional[str] = None
    day_weather: Optional[str] = None
    night_weather: Optional[str] = None
    day_temp: Optional[str] = None
    night_temp: Optional[str] = None
    day_wind: Optional[str] = None


class BudgetBreakdown(BaseModel):
    交通: float = 0.0
    住宿: float = 0.0
    餐饮: float = 0.0
    门票: float = 0.0
    其他: float = 0.0
    总预算: float = 0.0


class PlanResult(BaseModel):
    session_id: str
    destination: str
    days: int
    budget: float
    preferences: List[str]
    itinerary: List[DayPlan]
    attractions: List[Attraction]
    weather: List[WeatherItem]
    budget_breakdown: Dict[str, float] = Field(default_factory=dict)
    source: str = Field(description="plan 生成来源：llm-json / llm-raw / fallback")
    suggestion: str = ""
    tool_calls: List[str] = Field(default_factory=list)
    optimized: bool = Field(default=False, description="是否已按距离优化游览顺序")
    total_distance_km: float = Field(default=0.0, description="全程总里程（公里）")
    optimization_note: str = Field(default="", description="统筹优化说明")
    graph: Optional[Dict[str, Any]] = Field(default=None, description="知识图谱数据（ECharts 力导向图）")

    @field_validator("budget_breakdown", mode="before")
    @classmethod
    def _coerce_breakdown(cls, v: Any) -> Any:
        if not isinstance(v, dict):
            return {}
        return {str(k): _coerce_float(val) for k, val in v.items() if isinstance(val, (int, float, str))}

    @field_validator("preferences", "tool_calls", mode="before")
    @classmethod
    def _coerce_str_list(cls, v: Any) -> Any:
        if v is None:
            return []
        if isinstance(v, str):
            return [v]
        if isinstance(v, list):
            return [str(x) for x in v]
        return v


class HealthResponse(BaseModel):
    status: str
    version: str
    services: Dict[str, str]


class StreamEvent(BaseModel):
    step: str = ""
    progress: int = 0
    result: Optional[Dict[str, Any]] = None