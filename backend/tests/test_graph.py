from types import SimpleNamespace

import pytest

from app.graphs import explanation_node
from app.graphs import graph as graph_module

from app.graphs import optimization_node


@pytest.mark.asyncio
async def test_explanation_graph(monkeypatch):
    expected_explanation = {
        "language": "python",
        "summary": "Adds two numbers.",
        "explanation": "The function adds two inputs.",
    }

    async def mock_explain_with_usage(request, ast_analysis=None):
        return SimpleNamespace(
            explanation=SimpleNamespace(model_dump=lambda: expected_explanation),
            input_tokens=100,
            output_tokens=50,
            total_tokens=150,
        )

    async def mock_optimize_with_usage(request, ast_analysis=None):
        return SimpleNamespace(
            optimization=SimpleNamespace(
                optimized_code="def add(a, b):\n    return a + b",
                optimization_notes=["Mock optimization"],
            ),
            input_tokens=0,
            output_tokens=0,
            total_tokens=0,
        )

    monkeypatch.setattr(
        optimization_node.optimization_service,
        "optimize_with_usage",
        mock_optimize_with_usage,
    )

    monkeypatch.setattr(
        explanation_node.explanation_service,
        "explain_with_usage",
        mock_explain_with_usage,
    )

    initial_state = {
        "session_id": "test-session",
        "code": "def add(a, b): return a + b",
        "language": "python",
        "ast_analysis": None,
        "explanation": None,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "history": [],
    }

    test_graph = graph_module.build_explanation_graph()

    result = await test_graph.ainvoke(initial_state)

    # Verify AST analysis
    assert result["ast_analysis"]["supported"] is True
    assert "add" in result["ast_analysis"]["functions"]

    # Verify explanation generation
    assert result["explanation"] == expected_explanation

    # Verify token usage
    assert result["input_tokens"] == 100
    assert result["output_tokens"] == 50
    assert result["total_tokens"] == 150
