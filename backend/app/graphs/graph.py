from langgraph.graph import StateGraph, START, END

from app.graphs.state import CodeExplainerState
from app.graphs.ast_node import analyze_python_code
from app.graphs.explanation_node import generate_explanation
from app.graphs.optimization_node import generate_optimization
from app.graphs.merge_node import merge_results
from app.graphs.history_node import record_explanation_history


def build_explanation_graph(checkpointer=None):
    """Build and compile the code explanation and optimization workflow."""

    graph = StateGraph(CodeExplainerState)

    graph.add_node("ast_analysis", analyze_python_code)
    graph.add_node("generate_explanation", generate_explanation)
    graph.add_node("generate_optimization", generate_optimization)
    graph.add_node("merge_results", merge_results)
    graph.add_node("record_history", record_explanation_history)

    # Initial flow
    graph.add_edge(START, "ast_analysis")

    # Parallel execution after AST analysis
    graph.add_edge("ast_analysis", "generate_explanation")
    graph.add_edge("ast_analysis", "generate_optimization")

    # Wait for both branches before merging
    graph.add_edge(
        ["generate_explanation", "generate_optimization"],
        "merge_results",
    )

    # Final processing
    graph.add_edge("merge_results", "record_history")
    graph.add_edge("record_history", END)

    return graph.compile(checkpointer=checkpointer)
