from langgraph.checkpoint.memory import InMemorySaver
from langgraph.constants import Send
from langgraph.graph import END, START, StateGraph

from my_agent.planner import planner
from my_agent.reflector import reflect
from my_agent.researcher import research
from my_agent.state import ResearchState
from my_agent.verifier import verify_report
from my_agent.writer import write_report


def fan_out_research(state: ResearchState):
    """Create one parallel research branch per sub-question."""
    return [
        Send("research", {"sub_question": question})
        for question in state["sub_questions"]
    ]


def route_after_reflection(state: ResearchState):
    """Either research important gaps or continue to the writer."""
    if (
        state["verdict"] == "research"
        and state["round"] < 2
        and state["sub_questions"]
    ):
        return "research_again"

    return "done"


def route_after_verification(state: ResearchState):
    """Pass, rewrite once, or stop after the rewrite attempt."""
    if state["verdict"] == "pass":
        return "pass"

    if state.get("rewrite_count", 0) < 1:
        return "rewrite"

    return "stop"


def prepare_rewrite(state: ResearchState):
    """Increment the rewrite counter before returning to the writer."""
    return {
        "rewrite_count": state.get("rewrite_count", 0) + 1,
    }


def build_graph():
    builder = StateGraph(ResearchState)

    # Nodes
    builder.add_node("planner", planner)
    builder.add_node("research", research)
    builder.add_node("reflect", reflect)
    builder.add_node("research_router", lambda state: {})
    builder.add_node("writer", write_report)
    builder.add_node("verify", verify_report)
    builder.add_node("prepare_rewrite", prepare_rewrite)

    # Initial planning
    builder.add_edge(START, "planner")

    # Parallel research fan-out
    builder.add_conditional_edges(
        "planner",
        fan_out_research,
    )

    # Every completed research branch feeds the reflection step.
    builder.add_edge("research", "reflect")

    # Reflection either triggers another parallel research round
    # or continues to report generation.
    builder.add_conditional_edges(
        "reflect",
        route_after_reflection,
        {
            "research_again": "research_router",
            "done": "writer",
        },
    )

    # Fan out again for reflection-generated gap questions.
    builder.add_conditional_edges(
        "research_router",
        fan_out_research,
    )

    # Verify every generated report.
    builder.add_edge("writer", "verify")

    # A failed report receives at most one rewrite.
    builder.add_conditional_edges(
        "verify",
        route_after_verification,
        {
            "pass": END,
            "rewrite": "prepare_rewrite",
            "stop": END,
        },
    )

    builder.add_edge("prepare_rewrite", "writer")

    checkpointer = InMemorySaver()
    return builder.compile(checkpointer=checkpointer)


graph = build_graph()