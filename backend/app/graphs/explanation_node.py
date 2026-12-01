from app.graphs.state import CodeExplainerState
from app.schemas.explanation import ExplainRequest
from app.services.explanation_service import ExplanationService

explanation_service = ExplanationService()


async def generate_explanation(state: CodeExplainerState) -> dict:
    """Generate an explanation and capture token usage."""

    request = ExplainRequest(
        code=state["code"],
        language=state["language"],
    )

    result = await explanation_service.explain_with_usage(
        request,
        ast_analysis=state.get("ast_analysis"),
    )

    return {
        "explanation": result.explanation.model_dump(),
        # Branch-specific token usage
        "explanation_input_tokens": result.input_tokens,
        "explanation_output_tokens": result.output_tokens,
        "explanation_total_tokens": result.total_tokens,
        # Backward compatibility with existing tests and code
        "input_tokens": result.input_tokens,
        "output_tokens": result.output_tokens,
        "total_tokens": result.total_tokens,
    }
