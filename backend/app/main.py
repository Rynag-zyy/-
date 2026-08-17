import logging
import logging.config
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.deps import get_pool, get_runner, get_vector_store
from app.models import HealthResponse
from app.routers.trip import router as trip_router

settings = get_settings()

os.makedirs("logs", exist_ok=True)

logging.basicConfig(
    level=getattr(logging, settings.log_level.upper(), logging.INFO),
    format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
)
file_handler = logging.FileHandler("logs/app.log", encoding="utf-8")
file_handler.setFormatter(
    logging.Formatter("%(asctime)s | %(levelname)-7s | %(name)s | %(message)s")
)
logging.getLogger().addHandler(file_handler)


@asynccontextmanager
async def lifespan(app: FastAPI):
    runner = get_runner()
    try:
        await runner.connect()
    except Exception:  # noqa: BLE001
        logging.getLogger("app.main").warning("MCP 未连接，使用 REST 兜底")
    pool = get_pool()
    sweep = __import__("asyncio").get_event_loop().create_task(pool.sweep_loop())
    # 预热向量库
    get_vector_store()
    yield
    sweep.cancel()
    await runner.close()


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.cors_origins.split(",") if o.strip()] or ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(trip_router, prefix="/api")


@app.get("/health", response_model=HealthResponse, tags=["system"])
async def health() -> HealthResponse:
    from app.deps import get_llm

    return HealthResponse(
        status="ok",
        version=settings.app_version,
        services={
            "llm": "deepseek" if get_llm().is_available() else "unavailable",
            "amap": "mcp" if get_runner().mcp.available else "rest",
            "vector_store": get_vector_store().backend,
            "langgraph": "ok",
        },
    )