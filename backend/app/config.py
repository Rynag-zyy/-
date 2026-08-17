from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """应用配置，所有敏感信息通过环境变量 / .env 读取。"""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "AI 智能旅游规划系统"
    app_version: str = "1.0.0"

    # ---------------- LLM（DeepSeek，支持环境变量切换） ----------------
    llm_api_key: str = ""
    llm_base_url: str = "https://api.deepseek.com"
    llm_model: str = "deepseek-chat"
    llm_temperature: float = 0.7
    llm_max_tokens: int = 2048

    # ---------------- 高德地图 ----------------
    gaode_api_key: str = ""
    # 若配置为 amap-mcp-server 的启动命令（如 npx amap-mcp-server），优先走 MCP；
    # 留空则自动降级为高德 REST API 兜底。
    amap_mcp_server: str = ""

    # ---------------- 存储 ----------------
    database_url: str = "sqlite:///./data/travel.db"
    vector_store_dir: str = "./data/chroma"

    # ---------------- 会话 ----------------
    session_ttl_minutes: int = 60

    # ---------------- 服务 ----------------
    log_level: str = "INFO"
    cors_origins: str = "*"


@lru_cache
def get_settings() -> Settings:
    return Settings()