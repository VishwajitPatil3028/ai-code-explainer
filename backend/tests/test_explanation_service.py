
import asyncio
from unittest.mock import AsyncMock, MagicMock

from app.schemas.explanation import ExplainRequest, AIExplanation
from app.services import explanation_service as service_module
from app.services.explanation_service import ExplanationService


def create_mock_service(monkeypatch):
    """Create an ExplanationService without initializing a real LLM."""

    mock_explanation = AIExplanation(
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

    mock_raw_message = MagicMock()
    mock_raw_message.usage_metadata = {
        "input_tokens": 150,
        "output_tokens": 80,
        "total_tokens": 230,
    }

    mock_response = {
        "raw": mock_raw_message,
        "parsed": mock_explanation,
        "parsing_error": None,
    }

    mock_structured_llm = MagicMock()
    mock_structured_llm.ainvoke = AsyncMock(
        return_value=mock_response
    )

    mock_llm = MagicMock()
    mock_llm.with_structured_output.return_value = mock_structured_llm

    monkeypatch.setattr(
        service_module,
        "get_llm",
        lambda: mock_llm,
    )

    service = ExplanationService()

    return (
        service,
        mock_llm,
        mock_structured_llm,
        mock_explanation,
        mock_response,
    )


def test_explanation_service_returns_structured_response(monkeypatch):
    (
        service,
        mock_llm,
        mock_structured_llm,
        mock_explanation,
        _,
    ) = create_mock_service(monkeypatch)

    request = ExplainRequest(
        language="python",
        code="def add(a, b): return a + b",
    )

    result = asyncio.run(service.explain(request))

    assert result == mock_explanation

    mock_llm.with_structured_output.assert_called_once_with(
        AIExplanation,
        include_raw=True,
    )

    mock_structured_llm.ainvoke.assert_awaited_once()


def test_explanation_service_includes_code_in_prompt(monkeypatch):
    (
        service,
        _,
        mock_structured_llm,
        _,
        _,
    ) = create_mock_service(monkeypatch)

    source_code = "def multiply(a, b): return a * b"

    request = ExplainRequest(
        language="python",
        code=source_code,
    )

    asyncio.run(service.explain(request))

    messages = mock_structured_llm.ainvoke.call_args.args[0]

    prompt_content = "\n".join(
        str(message.content)
        for message in messages
    )

    assert source_code in prompt_content
    assert "python" in prompt_content


def test_explanation_service_extracts_token_usage(monkeypatch):
    (
        service,
        _,
        _,
        mock_explanation,
        _,
    ) = create_mock_service(monkeypatch)

    request = ExplainRequest(
        language="python",
        code="def add(a, b): return a + b",
    )

    result = asyncio.run(
        service.explain_with_usage(request)
    )

    assert result.explanation == mock_explanation
    assert result.input_tokens == 150
    assert result.output_tokens == 80
    assert result.total_tokens == 230


def test_explanation_service_handles_missing_usage_metadata(monkeypatch):
    (
        service,
        _,
        mock_structured_llm,
        mock_explanation,
        _,
    ) = create_mock_service(monkeypatch)

    mock_raw_message = MagicMock()
    mock_raw_message.usage_metadata = None

    mock_structured_llm.ainvoke.return_value = {
        "raw": mock_raw_message,
        "parsed": mock_explanation,
        "parsing_error": None,
    }

    request = ExplainRequest(
        language="python",
        code="print('Hello')",
    )

    result = asyncio.run(
        service.explain_with_usage(request)
    )

    assert result.explanation == mock_explanation
    assert result.input_tokens == 0
    assert result.output_tokens == 0
    assert result.total_tokens == 0


def test_explanation_service_propagates_llm_error(monkeypatch):
    (
        service,
        _,
        mock_structured_llm,
        _,
        _,
    ) = create_mock_service(monkeypatch)

    mock_structured_llm.ainvoke.side_effect = RuntimeError(
        "Simulated LLM failure"
    )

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
