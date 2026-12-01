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
    """Explain submitted source code using the LangGraph workflow."""

    logger.info(
        "Explanation request received for language: %s",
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
        }

        # Execute the graph using the session ID as the checkpoint thread
        result = await explanation_graph.ainvoke(
            initial_state,
            config={
                "configurable": {
                    "thread_id": session_id,
                }
            },
        )

        explanation_data = result["explanation"].copy()

        explanation_data["session_id"] = session_id
        explanation_data["history"] = result.get("history", [])

        explanation_data["token_usage"] = {
            "input_tokens": result.get("input_tokens", 0),
            "output_tokens": result.get("output_tokens", 0),
            "total_tokens": result.get("total_tokens", 0),
        }

        response = ExplainResponse(**explanation_data)

        # Save explanation to persistent conversation history
        if request.conversation_id:
            conversation_service = app_request.app.state.conversation_service

            # Persist the LangGraph session ID for this conversation
            await conversation_service.update_session_id(
                conversation_id=request.conversation_id,
                session_id=session_id,
            )

            await conversation_service.save_message(
                conversation_id=request.conversation_id,
                code=request.code,
                language=request.language,
                explanation=result["explanation"],
            )

        return response

    except Exception:
        logger.exception("Failed to generate code explanation")

        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="The AI explanation service is temporarily unavailable.",
        )
