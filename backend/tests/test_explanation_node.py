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

    async def mock_explain(request, ast_analysis=None):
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
            model_dump=lambda: expected_explanation
        )

    monkeypatch.setattr(
        explanation_node.explanation_service,
        "explain",
        mock_explain,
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
        "history": [],
    }

    result = await explanation_node.generate_explanation(state)

    assert result["explanation"] == expected_explanation