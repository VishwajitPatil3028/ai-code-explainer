from fastapi import APIRouter, Request

router = APIRouter()


@router.post("/conversations")
async def create_conversation(request: Request):
    conversation_service = request.app.state.conversation_service

    conversation = await conversation_service.create_conversation()

    return conversation


@router.get("/conversations")
async def get_all_conversations(request: Request):
    conversation_service = request.app.state.conversation_service

    conversations = await conversation_service.get_all_conversations()

    return conversations


@router.get("/conversations/{conversation_id}")
async def get_conversation(
    conversation_id: str,
    request: Request,
):
    conversation_service = request.app.state.conversation_service

    conversation = await conversation_service.get_conversation(conversation_id)

    if conversation is None:
        return {"error": "Conversation not found"}

    return conversation


@router.delete("/conversations/{conversation_id}")
async def delete_conversation(
    conversation_id: str,
    request: Request,
):
    conversation_service = request.app.state.conversation_service

    deleted = await conversation_service.delete_conversation(conversation_id)

    if not deleted:
        return {"error": "Conversation not found"}

    return {
        "message": "Conversation deleted successfully",
        "conversation_id": conversation_id,
    }
