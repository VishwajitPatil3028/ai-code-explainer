from fastapi.testclient import TestClient
from unittest.mock import AsyncMock

from app.main import app
from app.schemas.explanation import ExplainResponse

client = TestClient(app)


def create_mock_graph(monkeypatch, result=None, side_effect=None):
    """Create and inject a mock LangGraph workflow."""

    mock_graph = AsyncMock()

    if side_effect:
        mock_graph.ainvoke.side_effect = side_effect
    else:
        mock_graph.ainvoke.return_value = {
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
            "explanation": result.model_dump(),
            "input_tokens": 150,
            "output_tokens": 80,
            "total_tokens": 230,
            "history": [
                {
                    "code": "def add(a, b): return a + b",
                    "language": "python",
                    "explanation": result.model_dump(),
                    "timestamp": "2026-11-30T12:00:00+00:00",
                }
            ],
        }

    monkeypatch.setattr(
        app.state,
        "explanation_graph",
        mock_graph,
        raising=False,
    )

    return mock_graph


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_valid_request_reaches_endpoint(monkeypatch):
    mock_response = ExplainResponse(
        language="python",
        explanation="The function adds two numbers and returns the result.",
        summary="Adds two numbers.",
        key_points=[
            "The function accepts two parameters.",
            "It returns their sum.",
        ],
        complexity={
            "time": "O(1)",
            "space": "O(1)",
            "reasoning": "The function performs one addition operation.",
        },
        execution_flow=[
            "The function receives two parameters.",
            "It adds the parameters.",
            "It returns the sum.",
        ],
    )

    mock_graph = create_mock_graph(
        monkeypatch,
        result=mock_response,
    )

    response = client.post(
        "/api/v1/explain",
        json={
            "code": "def add(a, b): return a + b",
            "language": "python",
        },
    )

    assert response.status_code == 200

    body = response.json()

    # Existing response assertions
    assert body["language"] == "python"
    assert body["summary"] == "Adds two numbers."
    assert body["complexity"]["time"] == "O(1)"
    assert "history" in body
    assert len(body["history"]) == 1
    assert body["history"][0]["code"] == "def add(a, b): return a + b"
    assert body["history"][0]["language"] == "python"

    # New token usage assertions
    assert body["token_usage"]["input_tokens"] == 150
    assert body["token_usage"]["output_tokens"] == 80
    assert body["token_usage"]["total_tokens"] == 230

    mock_graph.ainvoke.assert_awaited_once()


def test_empty_code_returns_validation_error():
    response = client.post(
        "/api/v1/explain",
        json={
            "code": "",
            "language": "python",
        },
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_whitespace_code_returns_validation_error():
    response = client.post(
        "/api/v1/explain",
        json={
            "code": "   ",
            "language": "python",
        },
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_invalid_language_returns_specific_error():
    response = client.post(
        "/api/v1/explain",
        json={
            "code": "print('Hello')",
            "language": "java",
        },
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "INVALID_LANGUAGE"


def test_code_too_large_returns_413():
    response = client.post(
        "/api/v1/explain",
        json={
            "code": "a" * 10_001,
            "language": "python",
        },
    )

    assert response.status_code == 413
    assert response.json()["error"]["code"] == "CODE_TOO_LARGE"


def test_unknown_endpoint_returns_standard_error():
    response = client.get("/does-not-exist")

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"


def test_ai_service_failure_returns_503(monkeypatch):
    mock_graph = create_mock_graph(
        monkeypatch,
        side_effect=RuntimeError("OpenAI API connection failed"),
    )

    response = client.post(
        "/api/v1/explain",
        json={
            "code": "print('Hello World')",
            "language": "python",
        },
    )

    assert response.status_code == 503

    body = response.json()

    assert body["error"]["code"] == "LLM_ERROR"
    assert (
        body["error"]["message"]
        == "The AI explanation service is temporarily unavailable."
    )

    mock_graph.ainvoke.assert_awaited_once()
