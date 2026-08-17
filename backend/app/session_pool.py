import asyncio
import logging
import time
from collections import defaultdict
from typing import Any, Dict, Optional

from app.config import get_settings

logger = logging.getLogger("app.session")


class SessionPool:
    """基于 session_id 的 defaultdict Agent 池，带 TTL 过期回收。"""

    def __init__(self) -> None:
        self._agents: Dict[str, Dict[str, Any]] = defaultdict(dict)
        self._ttl = get_settings().session_ttl_minutes * 60

    def get(self, session_id: str) -> Dict[str, Any]:
        agent = self._agents[session_id]
        if "queue" not in agent:
            agent["queue"] = asyncio.Queue()
        if "created_at" not in agent:
            agent["created_at"] = time.time()
        agent["last_active"] = time.time()
        return agent

    def get_queue(self, session_id: str) -> asyncio.Queue:
        return self.get(session_id)["queue"]

    def cleanup(self) -> None:
        now = time.time()
        expired = [
            sid
            for sid, agent in list(self._agents.items())
            if now - agent.get("last_active", now) > self._ttl
        ]
        for sid in expired:
            del self._agents[sid]
            logger.info("会话过期回收: %s", sid)

    async def sweep_loop(self) -> None:
        while True:
            await asyncio.sleep(60)
            self.cleanup()