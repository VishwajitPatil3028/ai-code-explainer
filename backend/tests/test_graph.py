from types import SimpleNamespace

import pytest

from app.graphs import explanation_node
from app.graphs import graph as graph_module


@pytest.mark.asyncio
async def test_explanation_graph(monkeypatch):
    expected_explanation = {
        "language": "python",
        "summary": "Adds two numbers.",
        "explanation": "The function adds two inputs.",
    }

    async def mock_explain(request, ast_analysis=None):
        return SimpleNamespace(
            model_dump=lambda: expected_explanation
        )

    monkeypatch.setattr(
        explanation_node.explanation_service,
        "explain",
        mock_explain,
    )

    initial_state = {
        "session_id": "test-session",
        "code": "def add(a, b): return a + b",
        "language": "python",
        "ast_analysis": None,
        "explanation": None,
        "history": [],
    }

    # Build the graph using the graph factory
    test_graph = graph_module.build_explanation_graph()

    # Execute the graph
    result = await test_graph.ainvoke(initial_state)

    # Verify AST analysis
    assert result["ast_analysis"]["supported"] is True
    assert "add" in result["ast_analysis"]["functions"]

    # Verify explanation generation
    assert result["explanation"] == expected_explanation