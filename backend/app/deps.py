from functools import lru_cache

from app.config import get_settings
from app.harness.harness import AgentHarness
from app.llm import LLMClient
from app.session_pool import SessionPool
from app.storage.sqlite_store import SQLiteStore
from app.storage.vector_store import VectorStore
from app.tools.runner import ToolRunner

_settings = get_settings()


@lru_cache
def get_llm() -> LLMClient:
    return LLMClient()


@lru_cache
def get_harness() -> AgentHarness:
    return AgentHarness()


@lru_cache
def get_runner() -> ToolRunner:
    return ToolRunner()


@lru_cache
def get_pool() -> SessionPool:
    return SessionPool()


@lru_cache
def get_store() -> SQLiteStore:
    return SQLiteStore(_settings.database_url.replace("sqlite:///", ""))


@lru_cache
def get_vector_store() -> VectorStore:
    return VectorStore(_settings.vector_store_dir)


_graph = None


def get_graph():
    global _graph
    if _graph is None:
        from app.agents.graph import build_graph

        _graph = build_graph(get_llm(), get_harness(), get_runner())
    return _graph