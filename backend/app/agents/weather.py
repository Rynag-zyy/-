import logging
from typing import Any, Dict, List

from app.agents.state import PlanState
from app.harness.harness import AgentHarness, emit
from app.llm import LLMClient
from app.tools.runner import ToolRunner

logger = logging.getLogger("app.agents.weather")

LOCAL_WEATHER = {
    "成都": [{"day_weather": "多云", "night_weather": "多云", "day_temp": "27", "night_temp": "19", "day_wind": "东风2级"}],
    "杭州": [{"day_weather": "晴", "night_weather": "晴", "day_temp": "29", "night_temp": "21", "day_wind": "东南风2级"}],
    "北京": [{"day_weather": "晴", "night_weather": "晴", "day_temp": "26", "night_temp": "17", "day_wind": "北风2级"}],
    "上海": [{"day_weather": "多云", "night_weather": "多云", "day_temp": "28", "night_temp": "22", "day_wind": "东风3级"}],
    "西安": [{"day_weather": "晴", "night_weather": "晴", "day_temp": "25", "night_temp": "15", "day_wind": "西南风2级"}],
    "重庆": [{"day_weather": "阵雨", "night_weather": "阴", "day_temp": "30", "night_temp": "23", "day_wind": "微风"}],
    "南京": [{"day_weather": "多云", "night_weather": "多云", "day_temp": "28", "night_temp": "20", "day_wind": "东南风2级"}],
    "广州": [{"day_weather": "雷阵雨", "night_weather": "多云", "day_temp": "31", "night_temp": "25", "day_wind": "南风2级"}],
}


class WeatherAgent:
    """Weather 节点：查询目的地天气（高德/MCP，失败本地兜底）。"""

    def __init__(self, llm: LLMClient, harness: AgentHarness, runner: ToolRunner) -> None:
        self.llm = llm
        self.harness = harness
        self.runner = runner

    async def run(self, state: PlanState) -> Dict[str, Any]:
        queue = state.get("event_queue")
        destination = state.get("destination", "")
        await emit(queue, f"查询{destination}天气...", progress=60)

        weather: List[Dict[str, Any]] = []
        try:
            result = await self.runner.run("amap_maps_weather", {"city": destination})
            if result.get("status") == "ok" and result.get("forecast"):
                weather = result["forecast"]
                await emit(queue, f"{destination}未来 {len(weather)} 天天气预报获取成功", progress=65)
        except Exception as exc:  # noqa: BLE001
            logger.error("天气查询异常: %s", exc)

        if not weather:
            base = LOCAL_WEATHER.get(destination, LOCAL_WEATHER["杭州"])
            weather = [
                {**base[0], "date": f"第{i+1}天"}
                for i in range(state.get("days", 3))
            ]
            await emit(queue, f"高德天气不可用，使用本地天气兜底（{destination}）", progress=65)

        logger.info("Weather 完成：%d 天", len(weather))
        return {"weather": weather}