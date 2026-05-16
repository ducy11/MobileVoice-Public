"""
MobileVoice Backend - Chat API Endpoints (Text-only)
"""
from fastapi import APIRouter, HTTPException

from app.core.logging import logger
from app.schemas.voice import ChatRequest, ChatResponse, ErrorResponse
from app.services.llm_service import llm_service

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post(
    "/message",
    response_model=ChatResponse,
    responses={500: {"model": ErrorResponse}},
    summary="Text Chat",
    description="Send a text message to the AI assistant",
)
async def chat_message(request: ChatRequest):
    """Send a text message and get an AI response (no voice)."""
    try:
        response = await llm_service.generate_response(
            user_message=request.message,
            conversation_history=request.conversation_history,
        )

        return ChatResponse(response=response, model=llm_service.model_used)

    except Exception as e:
        logger.error(f"Chat error: {e}", exc_info=True)
        status_code = 503 if isinstance(e, RuntimeError) else 500
        raise HTTPException(status_code=status_code, detail=str(e))
