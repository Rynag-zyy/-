import logging
from typing import Any, Dict, Optional

from app.config import get_settings

logger = logging.getLogger("app.tools.mcp")


class MCPClient:
    """amap-mcp-server 的 MCP Client 封装。

    - 若配置了 amap_mcp_server 启动命令，则通过 stdio 走 MCP 协议；
    - 未配置 / 连接失败时自动降级为高德 REST 兜底（_available=False）。
    """

    def __init__(self) -> None:
        settings = get_settings()
        self.server_command = settings.amap_mcp_server
        self.api_key = settings.gaode_api_key
        self._session = None
        self._context = None
        self._available = False

    @property
    def available(self) -> bool:
        return self._available

    async def connect(self) -> bool:
        if not self.server_command:
            logger.info("未配置 amap-mcp-server，使用 REST 兜底")
            return False
        try:
            from mcp import ClientSession, StdioServerParameters  # type: ignore
            from mcp.client.stdio import stdio_client  # type: ignore

            env = {"AMAP_MAPS_API_KEY": self.api_key}
            self._context = stdio_client(
                StdioServerParameters(command=self.server_command, args=[], env=env)
            )
            self._session = await self._context.__aenter__()
            await self._session.__aenter__()
            await self._session.initialize()
            self._available = True
            logger.info("amap-mcp-server 连接成功")
            return True
        except Exception as exc:  # noqa: BLE001
            logger.warning("MCP 连接失败，降级 REST: %s", exc)
            self._available = False
            return False

    async def call_tool(self, name: str, args: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        if not self._available or self._session is None:
            return None
        try:
            result = await self._session.call_tool(name, args)
            content = (result.content or [{}])[0]
            if hasattr(content, "text"):
                import json

                return json.loads(content.text)
            return {"status": "error", "message": "MCP 返回非文本"}
        except Exception as exc:  # noqa: BLE001
            logger.error("MCP 调用 %s 失败: %s", name, exc)
            return {"status": "error", "message": str(exc)}

    async def close(self) -> None:
        try:
            if self._session is not None:
                await self._session.__aexit__(None, None, None)
            if self._context is not None:
                await self._context.__aexit__(None, None, None)
        except Exception:  # noqa: BLE001
            pass
        self._available = False