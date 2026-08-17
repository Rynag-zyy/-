import asyncio
import json
import logging
from typing import Any, AsyncGenerator, Dict, List

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel, Field

from app.agents.graph import build_graph
from app.agents.state import PlanState
from app.config import get_settings
from app.harness.harness import AgentHarness
from app.llm import LLMClient
from app.models import PlanRequest, PlanResult
from app.session_pool import SessionPool
from app.storage.sqlite_store import SQLiteStore
from app.tools.runner import ToolRunner

logger = logging.getLogger("app.routers.trip")

router = APIRouter(prefix="/trip", tags=["trip"])


def sse_format(data: Dict[str, Any]) -> str:
    return f"data: {json.dumps(data, ensure_ascii=False)}\n\n"


def _build_plan_result(req: PlanRequest, state: PlanState) -> PlanResult:
    plan = state.get("plan") or {}
    itinerary = list(plan.get("itinerary", []))
    # 合并主控优化结果（每日里程 / 顺路美食 / 推荐酒店）
    routes = state.get("optimized_routes", []) or []
    for i, day in enumerate(itinerary):
        if i < len(routes):
            r = routes[i]
            if day.get("distance_km") is None:
                day["distance_km"] = r.get("distance_km")
            if not day.get("dining"):
                day["dining"] = r.get("dining", [])
            if day.get("hotel") is None:
                day["hotel"] = r.get("hotel")
    result = PlanResult(
        session_id=req.session_id,
        destination=req.destination,
        days=req.days,
        budget=req.budget,
        preferences=req.preferences,
        itinerary=itinerary,
        attractions=state.get("attractions", []),
        weather=state.get("weather", []),
        budget_breakdown=plan.get("budget_breakdown", {}),
        source=state.get("source", "fallback"),
        suggestion=plan.get("suggestion", ""),
        tool_calls=state.get("tool_calls", []),
        optimized=bool(state.get("optimized", False)),
        total_distance_km=float(state.get("total_distance_km", 0.0) or 0.0),
        optimization_note=state.get("optimization_note", ""),
    )
    try:
        from app.services.knowledge_graph import build_knowledge_graph

        result.graph = build_knowledge_graph(result.model_dump())
    except Exception:  # noqa: BLE001 - 图谱构建失败不影响主结果
        result.graph = None
    return result


def _make_state(req: PlanRequest, queue: asyncio.Queue) -> PlanState:
    return PlanState(
        session_id=req.session_id,
        destination=req.destination,
        days=req.days,
        budget=req.budget,
        start_date=req.start_date,
        preferences=req.preferences,
        intent="full_plan",
        tasks=[],
        attractions=[],
        restaurants=[],
        hotels=[],
        weather=[],
        optimized_routes=[],
        total_distance_km=0.0,
        optimized=False,
        optimization_note="",
        plan=None,
        review="",
        revision_count=0,
        event_queue=queue,
        errors=[],
        tool_calls=[],
        source="fallback",
    )


def _get_deps():
    """获取全局单例（由 main.py 注入）。"""
    from app.deps import get_graph, get_harness, get_llm, get_pool, get_runner, get_store

    return (
        get_graph(),
        get_harness(),
        get_llm(),
        get_pool(),
        get_runner(),
        get_store(),
    )


@router.post("/plan")
async def plan(req: PlanRequest, stream: bool = False):
    """接收用户输入。stream=true 时返回 SSE 流式响应，否则返回完整 JSON。"""
    graph, harness, llm, pool, runner, store = _get_deps()

    if stream:
        return StreamingResponse(
            _plan_events(req, graph, harness, pool, store),
            media_type="text/event-stream",
            headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
        )

    queue = pool.get_queue(req.session_id)
    state = _make_state(req, queue)
    try:
        await runner.connect()
    except Exception:  # noqa: BLE001
        pass
    result_state = await graph.ainvoke(state)
    result = _build_plan_result(req, result_state)
    store.save_plan(
        req.session_id,
        req.destination,
        req.days,
        req.budget,
        result.model_dump(),
    )
    return result


async def _plan_events(
    req: PlanRequest,
    graph,
    harness: AgentHarness,
    pool: SessionPool,
    store: SQLiteStore,
) -> AsyncGenerator[str, None]:
    queue = pool.get_queue(req.session_id)
    state = _make_state(req, queue)

    # 越狱检测 + 敏感脱敏
    check = harness.validate_input(req.destination)
    if check:
        yield sse_format({"step": check, "progress": 0, "error": True})
        return
    req.destination = harness.mask_sensitive(req.destination)

    yield sse_format({"step": "收到规划请求，启动多智能体...", "progress": 5})

    from app.deps import get_runner

    runner = get_runner()

    async def run_graph():
        try:
            await runner.connect()
            return await graph.ainvoke(state)
        except Exception as exc:  # noqa: BLE001
            logger.exception("规划管线异常")
            return {"errors": [str(exc)]}

    task = asyncio.create_task(run_graph())

    # 边执行边推送节点进度事件
    while not task.done():
        try:
            event = await asyncio.wait_for(queue.get(), timeout=1)
        except asyncio.TimeoutError:
            continue
        yield sse_format(event)
        if event.get("error"):
            task.cancel()
            return

    result_state = await task

    # 消费队列中可能残留的事件
    while not queue.empty():
        try:
            yield sse_format(queue.get_nowait())
        except asyncio.QueueEmpty:
            break

    try:
        result = _build_plan_result(req, result_state)
        store.save_plan(
            req.session_id,
            req.destination,
            req.days,
            req.budget,
            result.model_dump(),
        )
        yield sse_format({"step": "行程规划完成！", "progress": 100, "result": result.model_dump()})
    except Exception as exc:  # noqa: BLE001 - 结果组装/落库异常时优雅降级
        logger.exception("结果组装异常，已降级返回")
        try:
            fallback = _build_plan_result(req, {"plan": None, "attractions": [], "weather": [], "source": "fallback", "tool_calls": []})
            yield sse_format({"step": "行程生成失败，已返回兜底方案", "progress": 100, "result": fallback.model_dump()})
        except Exception:  # noqa: BLE001
            yield sse_format({"step": f"行程生成失败：{exc}", "progress": 100, "error": True})


@router.get("/stream")
async def stream_progress(session_id: str):
    """实时推送 Agent 执行进度（SSE）。"""
    pool = _get_deps()[3]

    async def gen() -> AsyncGenerator[str, None]:
        queue = pool.get_queue(session_id)
        while True:
            try:
                event = await asyncio.wait_for(queue.get(), timeout=60)
            except asyncio.TimeoutError:
                yield sse_format({"step": "会话超时", "progress": -1})
                break
            yield sse_format(event)
            if event.get("progress") == 100 or event.get("error"):
                break

    return StreamingResponse(
        gen(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@router.get("/history")
async def history(session_id: str):
    pool = _get_deps()[3]
    store = _get_deps()[5]
    rows = store.list_plans(session_id)
    return {"items": rows}


class ChatRequest(BaseModel):
    """伴游问答请求"""
    message: str = Field(..., description="用户提问")
    plan: Dict[str, Any] = Field(..., description="当前行程结果（PlanResult JSON）")
    history: List[Dict[str, str]] = Field(default_factory=list, description="历史对话 [{'role','content'}]")


@router.post("/chat")
async def trip_chat(req: ChatRequest):
    """沉浸式伴游 AI 问答：基于当前行程用 DeepSeek 答疑。"""
    from app.deps import get_llm

    llm = get_llm()
    if not llm.is_available():
        return {"success": False, "reply": "AI 服务暂不可用，请稍后再试"}

    system = (
        "你是一位贴心、专业的旅行伴游 AI「TripStar 旅行管家」。用户正在查看一份已生成的旅行计划。\n"
        "请基于提供的【当前旅行计划】回答用户问题。规则：\n"
        "1. 行程数据中有信息的，精确引用并详细回答；\n"
        "2. 没有明确信息的，可基于常识合理建议，但需说明“行程中未提供该信息，以下是建议”；\n"
        "3. 回答有温度、条理清晰，可适度使用 emoji；\n"
        "4. 控制在 200 字以内，除非用户要求展开；\n"
        "5. 使用中文回答。"
    )
    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": f"【当前旅行计划】\n```json\n{json.dumps(req.plan, ensure_ascii=False)}\n```"},
    ]
    messages.extend(req.history or [])
    messages.append({"role": "user", "content": req.message})

    try:
        result = await llm.achat(messages, max_tokens=1024)
        reply = (result.get("content") or "").strip()
        return {"success": True, "reply": reply}
    except Exception as exc:  # noqa: BLE001
        logger.exception("伴游问答失败")
        return {"success": False, "reply": f"抱歉，AI 暂时开小差了，请稍后重试 🙏（{exc}）"}


class XhsNoteRequest(BaseModel):
    """小红书笔记生成请求"""
    plan: Dict[str, Any] = Field(..., description="当前行程结果（PlanResult JSON）")
    style: str = Field(default="种草攻略", description="笔记风格：种草攻略/避坑指南/亲子游记/情侣旅行")


@router.post("/xhs")
async def gen_xhs_note(req: XhsNoteRequest):
    """用 DeepSeek 生成小红书风格笔记（替代真实小红书 API）。"""
    from app.deps import get_llm

    llm = get_llm()
    if not llm.is_available():
        return {"success": False, "note": "AI 服务暂不可用，请稍后再试"}

    system = (
        f"你是小红书爆款旅行笔记写手。请基于【当前旅行计划】生成一篇「{req.style}」风格的笔记。\n"
        "要求：\n"
        "1. 开头用 emoji + 吸睛标题；\n"
        "2. 分点总结行程亮点、必去景点（含地址/预约提醒）、当地美食与酒店；\n"
        "3. 给出预算与避坑 Tips；\n"
        "4. 结尾带 3-5 个相关话题标签（#xxx）；\n"
        "5. 语言活泼、有网感，排版用 emoji 和换行，纯文本输出，不要用 markdown 代码块。"
    )
    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": f"【当前旅行计划】\n```json\n{json.dumps(req.plan, ensure_ascii=False)}\n```"},
    ]
    try:
        result = await llm.achat(messages, max_tokens=1600)
        note = (result.get("content") or "").strip().strip("`")
        return {"success": True, "note": note}
    except Exception as exc:  # noqa: BLE001
        logger.exception("小红书笔记生成失败")
        return {"success": False, "note": f"生成失败：{exc}"}