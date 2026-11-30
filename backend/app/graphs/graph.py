from langgraph.graph import StateGraph, START, END

from app.graphs.state import CodeExplainerState
from app.graphs.ast_node import analyze_python_code
from app.graphs.explanation_node import generate_explanation
from app.graphs.history_node import record_explanation_history


def build_explanation_graph(checkpointer=None):
    """Build and compile the code explanation workflow."""

    graph = StateGraph(CodeExplainerState)

    graph.add_node("ast_analysis", analyze_python_code)
    graph.add_node("generate_explanation", generate_explanation)
    graph.add_node("record_history", record_explanation_history)

    graph.add_edge(START, "ast_analysis")
    graph.add_edge("ast_analysis", "generate_explanation")
    graph.add_edge("generate_explanation", "record_history")
    graph.add_edge("record_history", END)
    
    return graph.compile(checkpointer=checkpointer)