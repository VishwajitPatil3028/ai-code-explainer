from app.graphs.state import CodeExplainerState
from app.schemas.explanation import ExplainRequest
from app.services.optimization_service import OptimizationService

optimization_service = OptimizationService()


async def generate_optimization(state: CodeExplainerState) -> dict:
    """Generate optimized code and capture token usage."""

    request = ExplainRequest(
        code=state["code"],
        language=state["language"],
    )

    result = await optimization_service.optimize_with_usage(
        request,
        ast_analysis=state.get("ast_analysis"),
    )

    return {
        "optimized_code": result.optimization.optimized_code,
        "optimization_notes": result.optimization.optimization_notes,
        "optimization_input_tokens": result.input_tokens,
        "optimization_output_tokens": result.output_tokens,
        "optimization_total_tokens": result.total_tokens,
    }
