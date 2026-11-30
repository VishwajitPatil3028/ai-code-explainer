import pytest
from pydantic import ValidationError

from app.schemas.explanation import (
    ComplexityAnalysis,
    ExplainRequest,
    ExplainResponse,
)


def test_valid_python_request():
    request = ExplainRequest(
        code="def add(a, b): return a + b",
        language="python",
    )

    assert request.language == "python"
    assert request.code == "def add(a, b): return a + b"


def test_valid_javascript_request():
    request = ExplainRequest(
        code="function add(a, b) { return a + b; }",
        language="javascript",
    )

    assert request.language == "javascript"


def test_empty_code_is_rejected():
    with pytest.raises(ValidationError):
        ExplainRequest(
            code="",
            language="python",
        )


def test_whitespace_only_code_is_rejected():
    with pytest.raises(ValidationError):
        ExplainRequest(
            code="   \n\t",
            language="python",
        )


def test_unsupported_language_is_rejected():
    with pytest.raises(ValidationError):
        ExplainRequest(
            code="print('Hello')",
            language="java",
        )


def test_code_over_limit_is_rejected():
    code = "a" * 10_001

    with pytest.raises(ValidationError):
        ExplainRequest(
            code=code,
            language="python",
        )


def test_unexpected_field_is_rejected():
    with pytest.raises(ValidationError):
        ExplainRequest(
            code="print('Hello')",
            language="python",
            extra_field="unexpected",
        )


def test_valid_explanation_response():
    response = ExplainResponse(
        language="python",
        explanation="The function adds two numbers.",
        summary="Adds two numbers.",
        key_points=[
            "Accepts two parameters",
            "Adds the parameters",
            "Returns the result",
        ],
        complexity=ComplexityAnalysis(
            time="O(1)",
            space="O(1)",
            reasoning="The function performs one addition.",
        ),
        execution_flow=[
            "The function receives two parameters.",
            "It adds the parameters.",
            "It returns the result.",
        ],
    )

    assert response.language == "python"
    assert response.complexity.time == "O(1)"
    assert len(response.key_points) == 3
