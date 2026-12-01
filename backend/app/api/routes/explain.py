import logging
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Request, status

from app.schemas.explanation import ExplainRequest, ExplainResponse

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post(
    "/explain",
    response_model=ExplainResponse,
    status_code=status.HTTP_200_OK,
)
async def explain_code(
    request: ExplainRequest,
    app_request: Request,
) -> ExplainResponse:
    """Explain and optimize submitted source code using the LangGraph workflow."""

    logger.info(
        "Explanation and optimization request received for language: %s",
        request.language,
    )

    try:
        explanation_graph = app_request.app.state.explanation_graph

        # Reuse the provided session ID or create a new one
        session_id = request.session_id or str(uuid4())

        initial_state = {
            "session_id": session_id,
            "code": request.code,
            "language": request.language,
            "ast_analysis": None,
            "explanation": None,
            "optimized_code": None,
            "optimization_notes": [],
            "explanation_input_tokens": 0,
            "explanation_output_tokens": 0,
            "explanation_total_tokens": 0,
            "optimization_input_tokens": 0,
            "optimization_output_tokens": 0,
            "optimization_total_tokens": 0,
            "input_tokens": 0,
            "output_tokens": 0,
            "total_tokens": 0,
            "history": [],
        }

        # Execute LangGraph workflow
        result = await explanation_graph.ainvoke(
            initial_state,
            config={
                "configurable": {
                    "thread_id": session_id,
                }
            },
        )

        explanation_data = result["explanation"].copy()

        # Session metadata
        explanation_data["session_id"] = session_id
        explanation_data["history"] = result.get("history", [])

        # Combined token usage
        explanation_data["token_usage"] = {
            "input_tokens": result.get("input_tokens", 0),
            "output_tokens": result.get("output_tokens", 0),
            "total_tokens": result.get("total_tokens", 0),
        }

        # Optimization results
        optimized_code = result.get("optimized_code") or request.code

        optimization_notes = result.get("optimization_notes") or []

        explanation_data["optimized_code"] = optimized_code
        explanation_data["optimization_notes"] = optimization_notes

        response = ExplainResponse(**explanation_data)

        # Save explanation and optimization results
        if request.conversation_id:
            conversation_service = app_request.app.state.conversation_service

            # Persist LangGraph session ID
            await conversation_service.update_session_id(
                conversation_id=request.conversation_id,
                session_id=session_id,
            )

            # Persist all generated results
            await conversation_service.save_message(
                conversation_id=request.conversation_id,
                code=request.code,
                language=request.language,
                explanation=result["explanation"],
                optimized_code=optimized_code,
                optimization_notes=optimization_notes,
            )

        return response

    except Exception:
        logger.exception("Failed to generate code explanation or optimization")

        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="The AI explanation service is temporarily unavailable.",
        )
