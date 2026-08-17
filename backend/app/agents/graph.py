import logging

from langgraph.graph import END, START, StateGraph

from app.agents.planner import PlannerAgent
from app.agents.reviewer import ReviewerAgent, route_reviewer, route_supervisor
from app.agents.searcher import SearcherAgent
from app.agents.state import PlanState
from app.agents.supervisor import SupervisorAgent
from app.agents.weather import WeatherAgent
from app.agents.optimizer import OptimizerAgent
from app.harness.harness import AgentHarness
from app.llm import LLMClient
from app.tools.runner import ToolRunner

logger = logging.getLogger("app.agents.graph")


def build_graph(llm: LLMClient, harness: AgentHarness, runner: ToolRunner):
    """构建 LangGraph 多智能体协作图（StateGraph + Conditional Edge）。"""
    supervisor = SupervisorAgent(llm, harness)
    searcher = SearcherAgent(llm, harness, runner)
    weather = WeatherAgent(llm, harness, runner)
    optimizer = OptimizerAgent(llm, harness, runner)
    planner = PlannerAgent(llm, harness)
    reviewer = ReviewerAgent(harness)

    async def supervisor_node(state: PlanState) -> dict:
        return await harness.run("supervisor", supervisor.run(state), state.get("event_queue"))

    async def searcher_node(state: PlanState) -> dict:
        return await harness.run("searcher", searcher.run(state), state.get("event_queue"))

    async def weather_node(state: PlanState) -> dict:
        return await harness.run("weather", weather.run(state), state.get("event_queue"))

    async def optimizer_node(state: PlanState) -> dict:
        return await harness.run("optimizer", optimizer.run(state), state.get("event_queue"))

    async def planner_node(state: PlanState) -> dict:
        return await harness.run("planner", planner.run(state), state.get("event_queue"))

    async def reviewer_node(state: PlanState) -> dict:
        return await harness.run("reviewer", reviewer.run(state), state.get("event_queue"))

    graph = StateGraph(PlanState)
    graph.add_node("supervisor", supervisor_node)
    graph.add_node("searcher", searcher_node)
    graph.add_node("weather", weather_node)
    graph.add_node("optimizer", optimizer_node)
    graph.add_node("planner", planner_node)
    graph.add_node("reviewer", reviewer_node)

    graph.add_edge(START, "supervisor")

    # Supervisor → 按意图条件路由
    graph.add_conditional_edges(
        "supervisor",
        route_supervisor,
        {"research": "searcher", "weather_only": "weather", "attraction_only": "searcher"},
    )
    graph.add_edge("searcher", "weather")
    graph.add_edge("weather", "optimizer")
    graph.add_edge("optimizer", "planner")
    graph.add_edge("planner", "reviewer")

    # Reviewer → 条件路由：质量问题回 Planner 重写，否则结束
    graph.add_conditional_edges("reviewer", route_reviewer, {"planner": "planner", "end": END})

    return graph.compile()