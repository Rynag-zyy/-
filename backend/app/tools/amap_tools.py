import inspect
import json
import logging
from typing import Any, Callable, Dict, List, Optional

from app.config import get_settings

logger = logging.getLogger("app.tools.amap")

GAODE_BASE = "https://restapi.amap.com/v3"

_settings = get_settings()

# 城市 → adcode 映射（高德）
CITY_ADCODE = {
    "北京": "110000",
    "上海": "310000",
    "杭州": "330100",
    "成都": "510100",
    "西安": "610100",
    "重庆": "500000",
    "南京": "320100",
    "广州": "440100",
    "深圳": "440300",
    "厦门": "350200",
    "武汉": "420100",
    "苏州": "320500",
}


def _amap_get(path: str, params: Dict[str, Any]) -> Dict[str, Any]:
    import httpx

    params = {**params, "key": _settings.gaode_api_key}
    resp = httpx.get(f"{GAODE_BASE}/{path}", params=params, timeout=12)
    resp.raise_for_status()
    return resp.json()


def _to_str(v: Any, default: str = "") -> str:
    """将任意值安全转为字符串：列表取首元素，None 用默认。"""
    if v is None:
        return default
    if isinstance(v, list):
        return str(v[0]) if v else default
    return str(v)


def _to_float(v: Any, default: float = 0.0) -> float:
    """将任意值安全转为 float：字符串去货币符号，失败用默认。"""
    if v is None:
        return default
    if isinstance(v, (int, float)):
        return float(v)
    if isinstance(v, str):
        s = v.strip().replace("¥", "").replace("元", "")
        try:
            return float(s)
        except ValueError:
            return default
    return default


def _clean_poi(poi: Dict[str, Any]) -> Dict[str, Any]:
    loc = (poi.get("location") or "").split(",")
    try:
        longitude = float(loc[0]) if len(loc) >= 2 else None
        latitude = float(loc[1]) if len(loc) >= 2 else None
    except (ValueError, TypeError):
        longitude = latitude = None
    return {
        "name": _to_str(poi.get("name")),
        "address": _to_str(poi.get("address")) or _to_str(poi.get("pname")) + _to_str(poi.get("cityname")),
        "category": _to_str(poi.get("type")),
        "price": _to_float(poi.get("biz_ext", {}).get("cost")),
        "rating": _to_str(poi.get("biz_ext", {}).get("rating")),
        "longitude": longitude,
        "latitude": latitude,
        "description": _to_str(poi.get("type")),
    }


# ----------------------------- 工具函数（MCP 同名） -----------------------------

def amap_maps_text_search(keywords: str, city: str = "", types: str = "") -> Dict[str, Any]:
    """高德 POI 关键词搜索：搜索景点、餐厅、酒店等兴趣点。

    参数:
        keywords: 搜索关键词，如 西湖、火锅
        city: 城市名称，如 杭州
        types: POI 分类代码，如 风景名胜=110000、餐饮服务=050000、住宿服务=060000
    """
    try:
        params: Dict[str, Any] = {"keywords": keywords, "offset": 10, "extensions": "all", "output": "JSON"}
        if city:
            params["city"] = city
            params["citylimit"] = "true"
        if types:
            params["types"] = types
        data = _amap_get("place/text", params)
        if data.get("status") != "1":
            logger.warning("高德搜索失败: %s", data.get("info"))
            return {"status": "error", "message": data.get("info", "搜索失败"), "pois": []}
        pois = [_clean_poi(p) for p in data.get("pois", [])]
        return {"status": "ok", "pois": pois, "count": len(pois)}
    except Exception as exc:  # noqa: BLE001
        logger.error("amap_maps_text_search 异常: %s", exc)
        return {"status": "error", "message": str(exc), "pois": []}


def amap_maps_weather(city: str) -> Dict[str, Any]:
    """高德天气查询：查询指定城市的实时天气与未来预报。

    参数:
        city: 城市 adcode 或中文名，如 330100 或 杭州
    """
    try:
        adcode = CITY_ADCODE.get(city, city)
        data = _amap_get("weather/weatherInfo", {"city": adcode, "extensions": "all"})
        if data.get("status") != "1":
            logger.warning("高德天气失败: %s", data.get("info"))
            return {"status": "error", "message": data.get("info", "查询失败"), "forecast": []}
        casts = data.get("forecasts", [{}])
        today = casts[0].get("casts", []) if casts else []
        forecast = [
            {
                "date": c.get("date", ""),
                "day_weather": c.get("dayweather", ""),
                "night_weather": c.get("nightweather", ""),
                "day_temp": c.get("daytemp", ""),
                "night_temp": c.get("nighttemp", ""),
                "day_wind": c.get("daywind", ""),
            }
            for c in today
        ]
        return {"status": "ok", "city": city, "forecast": forecast}
    except Exception as exc:  # noqa: BLE001
        logger.error("amap_maps_weather 异常: %s", exc)
        return {"status": "error", "message": str(exc), "forecast": []}


def amap_maps_around_search(longitude: float, latitude: float, keywords: str = "", types: str = "") -> Dict[str, Any]:
    """高德周边搜索：以经纬度为中心搜索周边 POI。

    参数:
        longitude: 经度
        latitude: 纬度
        keywords: 搜索关键词，如 酒店、餐厅
        types: POI 分类代码，如 餐饮服务=050000、住宿服务=060000
    """
    try:
        params: Dict[str, Any] = {"location": f"{longitude},{latitude}", "keywords": keywords or "景点", "offset": 10, "extensions": "all"}
        if types:
            params["types"] = types
        data = _amap_get("place/around", params)
        if data.get("status") != "1":
            return {"status": "error", "message": data.get("info", "搜索失败"), "pois": []}
        pois = [_clean_poi(p) for p in data.get("pois", [])]
        return {"status": "ok", "pois": pois, "count": len(pois)}
    except Exception as exc:  # noqa: BLE001
        logger.error("amap_maps_around_search 异常: %s", exc)
        return {"status": "error", "message": str(exc), "pois": []}


def amap_maps_distance(origins: str, destination: str, type: int = 1) -> Dict[str, Any]:
    """高德距离测算：计算起点到终点的驾车/步行距离与耗时。

    参数:
        origins: 起点坐标，格式 "经度,纬度"，多个用分号分隔
        destination: 终点坐标，格式 "经度,纬度"
        type: 1=驾车, 3=步行
    """
    try:
        data = _amap_get("distance", {"origins": origins, "destination": destination, "type": type})
        if data.get("status") != "1":
            return {"status": "error", "message": data.get("info", "测算失败"), "distance": None}
        results = data.get("results") or []
        if not results:
            return {"status": "error", "message": "无结果", "distance": None}
        r = results[0]
        return {
            "status": "ok",
            "distance": float(r.get("distance", 0) or 0),  # 米
            "duration": int(r.get("duration", 0) or 0),   # 秒
        }
    except Exception as exc:  # noqa: BLE001
        logger.error("amap_maps_distance 异常: %s", exc)
        return {"status": "error", "message": str(exc), "distance": None}


# ----------------------------- inspect 反射工具 Schema -----------------------------

def get_tool_schema(fn: Callable[..., Any]) -> Dict[str, Any]:
    """使用 inspect 反射自动提取工具函数 JSON Schema。"""
    sig = inspect.signature(fn)
    properties: Dict[str, Any] = {}
    required: List[str] = []
    for name, param in sig.parameters.items():
        annotation = param.annotation
        if annotation is int:
            ptype = "integer"
        elif annotation is float:
            ptype = "number"
        else:
            ptype = "string"
        properties[name] = {"type": ptype, "description": ""}
        if param.default is inspect.Parameter.empty:
            required.append(name)
    return {
        "name": fn.__name__,
        "description": (inspect.getdoc(fn) or "").strip().split("\n")[0],
        "parameters": {"type": "object", "properties": properties, "required": required},
    }


TOOL_REGISTRY: Dict[str, Callable[..., Any]] = {
    "amap_maps_text_search": amap_maps_text_search,
    "amap_maps_weather": amap_maps_weather,
    "amap_maps_around_search": amap_maps_around_search,
    "amap_maps_distance": amap_maps_distance,
}

TOOL_SCHEMAS = [get_tool_schema(fn) for fn in TOOL_REGISTRY.values()]


def call_tool(name: str, args: Dict[str, Any]) -> Dict[str, Any]:
    """按名称调用注册工具，内部必须 try-except。"""
    fn = TOOL_REGISTRY.get(name)
    if fn is None:
        return {"status": "error", "message": f"未知工具: {name}"}
    try:
        return fn(**args)
    except Exception as exc:  # noqa: BLE001
        logger.error("工具 %s 调用异常: %s", name, exc)
        return {"status": "error", "message": str(exc)}