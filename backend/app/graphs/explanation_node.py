from app.graphs.state import CodeExplainerState
from app.schemas.explanation import ExplainRequest
from app.services.explanation_service import ExplanationService


explanation_service = ExplanationService()


async def generate_explanation(state: CodeExplainerState) -> dict:
    """Generate an explanation using the existing ExplanationService."""

    request = ExplainRequest(
        code=state["code"],
        language=state["language"],
    )

    result = await explanation_service.explain(
        request,
        ast_analysis=state.get("ast_analysis"),
    )

    return {
        "explanation": result.model_dump()
    }