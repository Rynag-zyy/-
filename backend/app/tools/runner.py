import logging
from typing import Any, Dict, Optional

from app.tools.amap_tools import TOOL_REGISTRY, call_tool
from app.tools.mcp_client import MCPClient

logger = logging.getLogger("app.tools.runner")


class ToolRunner:
    """统一工具执行器：优先走 MCP，失败 / 未配置时降级为高德 REST。"""

    def __init__(self, mcp_client: Optional[MCPClient] = None) -> None:
        self.mcp = mcp_client or MCPClient()
        self.mcp_connected = False

    async def connect(self) -> None:
        self.mcp_connected = await self.mcp.connect()

    def has_tool(self, name: str) -> bool:
        return name in TOOL_REGISTRY

    async def run(self, name: str, args: Dict[str, Any]) -> Dict[str, Any]:
        """调用工具。返回统一结构 {"status": "ok"|"error", ...}"""
        if self.mcp_connected and self.mcp.available:
            mcp_result = await self.mcp.call_tool(name, args)
            if mcp_result is not None and mcp_result.get("status") == "ok":
                return mcp_result
            logger.info("MCP 未返回有效结果，降级 REST 调用 %s", name)
        return call_tool(name, args)

    async def close(self) -> None:
        await self.mcp.close()