import asyncio
from unittest.mock import AsyncMock, MagicMock

from app.schemas.explanation import ExplainRequest, AIExplanation
from app.services import explanation_service as service_module
from app.services.explanation_service import ExplanationService


def create_mock_service(monkeypatch):
    """Create an ExplanationService without initializing a real LLM."""

    mock_response = AIExplanation(
        language="python",
        explanation="The function adds two numbers.",
        summary="Adds two numbers.",
        key_points=[
            "Accepts two parameters.",
            "Returns their sum.",
        ],
        complexity={
            "time": "O(1)",
            "space": "O(1)",
            "reasoning": "One addition operation is performed.",
        },
        execution_flow=[
            "The function receives two parameters.",
            "It adds the parameters.",
            "It returns the result.",
        ],
    )

    mock_structured_llm = MagicMock()
    mock_structured_llm.ainvoke = AsyncMock(return_value=mock_response)

    mock_llm = MagicMock()
    mock_llm.with_structured_output.return_value = mock_structured_llm

    monkeypatch.setattr(
        service_module,
        "get_llm",
        lambda: mock_llm,
    )

    service = ExplanationService()

    return service, mock_llm, mock_structured_llm, mock_response


def test_explanation_service_returns_structured_response(monkeypatch):
    service, mock_llm, mock_structured_llm, mock_response = create_mock_service(
        monkeypatch
    )

    request = ExplainRequest(
        language="python",
        code="def add(a, b): return a + b",
    )

    result = asyncio.run(service.explain(request))

    assert result == mock_response

    mock_llm.with_structured_output.assert_called_once_with(AIExplanation)

    mock_structured_llm.ainvoke.assert_awaited_once()


def test_explanation_service_includes_code_in_prompt(monkeypatch):
    service, _, mock_structured_llm, _ = create_mock_service(monkeypatch)

    source_code = "def multiply(a, b): return a * b"

    request = ExplainRequest(
        language="python",
        code=source_code,
    )

    asyncio.run(service.explain(request))

    messages = mock_structured_llm.ainvoke.call_args.args[0]

    prompt_content = "\n".join(str(message.content) for message in messages)

    assert source_code in prompt_content
    assert "python" in prompt_content


def test_explanation_service_propagates_llm_error(monkeypatch):
    service, _, mock_structured_llm, _ = create_mock_service(monkeypatch)

    mock_structured_llm.ainvoke.side_effect = RuntimeError("Simulated LLM failure")

    request = ExplainRequest(
        language="python",
        code="print('Hello')",
    )

    try:
        asyncio.run(service.explain(request))
    except RuntimeError as exc:
        assert str(exc) == "Simulated LLM failure"
    else:
        raise AssertionError("Expected RuntimeError was not raised")
