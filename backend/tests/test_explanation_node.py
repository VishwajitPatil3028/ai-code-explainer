from types import SimpleNamespace

import pytest

from app.graphs import explanation_node


@pytest.mark.asyncio
async def test_generate_explanation(monkeypatch):
    expected_explanation = {
        "language": "python",
        "summary": "Adds two numbers.",
        "explanation": "The function adds two inputs.",
    }

    async def mock_explain_with_usage(request, ast_analysis=None):
        assert request.code == "def add(a, b): return a + b"
        assert request.language == "python"

        assert ast_analysis == {
            "supported": True,
            "functions": ["add"],
            "classes": [],
            "imports": [],
            "function_count": 1,
            "class_count": 0,
        }

        return SimpleNamespace(
            explanation=SimpleNamespace(model_dump=lambda: expected_explanation),
            input_tokens=150,
            output_tokens=80,
            total_tokens=230,
        )

    monkeypatch.setattr(
        explanation_node.explanation_service,
        "explain_with_usage",
        mock_explain_with_usage,
    )

    state = {
        "session_id": "test-session",
        "code": "def add(a, b): return a + b",
        "language": "python",
        "ast_analysis": {
            "supported": True,
            "functions": ["add"],
            "classes": [],
            "imports": [],
            "function_count": 1,
            "class_count": 0,
        },
        "explanation": None,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "history": [],
    }

    result = await explanation_node.generate_explanation(state)

    # Explanation is propagated
    assert result["explanation"] == expected_explanation

    # Token usage is propagated
    assert result["input_tokens"] == 150
    assert result["output_tokens"] == 80
    assert result["total_tokens"] == 230
