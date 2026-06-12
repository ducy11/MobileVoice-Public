"""
MobileVoice Backend - Chat API Endpoints (Text-only)
<<<<<<< HEAD
=======
Enhanced with knowledge grounding, robustness, and explainability.
>>>>>>> b753c5d850d6f1c2e53b9745fe663f60746f55f2
"""
from fastapi import APIRouter, HTTPException

from app.core.logging import logger
<<<<<<< HEAD
from app.schemas.voice import ChatRequest, ChatResponse, ErrorResponse
from app.services.llm_service import llm_service
=======
from app.schemas.voice import ChatRequest, ChatResponse, ErrorResponse, ExplainabilityInfo, SourceCitation
from app.services.llm_service import llm_service
from app.services.tts_service import tts_service
from app.services.knowledge_service import knowledge_service
from app.services.robustness_service import robustness_service
from app.services.accessibility_service import accessibility_service
from app.services.explainability_service import explainability_service
>>>>>>> b753c5d850d6f1c2e53b9745fe663f60746f55f2

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post(
    "/message",
    response_model=ChatResponse,
    responses={500: {"model": ErrorResponse}},
    summary="Text Chat",
<<<<<<< HEAD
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
=======
    description="Send a text message to the AI assistant with knowledge grounding and explainability",
)
async def chat_message(request: ChatRequest):
    """Send a text message and get an AI response with explainability metadata."""
    try:
        mode = request.mode or "normal"

        safety_result = robustness_service.sanitize_input(request.message)

        if not safety_result.is_safe:
            explanation = explainability_service.build_explanation(
                query=request.message,
                safety_result=safety_result,
                mode=mode,
            )
            return ChatResponse(
                response="Xin lỗi, tôi chỉ có thể trả lời về nghệ thuật Cải lương và du lịch miền Tây Nam Bộ. Bạn có muốn tìm hiểu về điểm du lịch hoặc nghệ sĩ cải lương không?",
                model="",
                explainability=ExplainabilityInfo(
                    confidence="blocked",
                    safety_flags=explanation.safety_flags,
                    mode_applied=mode,
                    reasoning_summary="Phát hiện nội dung không an toàn. Câu trả lời mặc định được sử dụng.",
                ),
                mode=mode,
            )

        knowledge_context = knowledge_service.get_context_for_prompt(
            query=safety_result.cleaned_text,
            mode=mode,
        )

        base_prompt = accessibility_service.get_system_prompt(mode)
        safe_prompt = robustness_service.build_safe_system_prompt(
            base_prompt=base_prompt,
            knowledge_context=knowledge_context.context_text,
            mode=mode,
            bias_guidelines=knowledge_service.get_bias_guidelines(),
        )

        raw_response = await llm_service.generate_response(
            user_message=safety_result.cleaned_text,
            conversation_history=request.conversation_history,
            system_prompt=safe_prompt,
        )

        response = raw_response
        suggested_questions = []
        if "[SUGGESTIONS]" in raw_response:
            parts = raw_response.split("[SUGGESTIONS]")
            response = parts[0].strip()
            suggestions_text = parts[1].strip()
            suggested_questions = [q.strip() for q in suggestions_text.split("|") if q.strip()]

        if mode == "simple":
            response = accessibility_service.simplify_response(response)

        explanation = explainability_service.build_explanation(
            query=request.message,
            knowledge_context=knowledge_context,
            safety_result=safety_result,
            mode=mode,
            response_text=response,
        )

        # TTS: synthesize response to audio
        audio_url = ""
        audio_duration = 0.0
        if tts_service.is_loaded:
            try:
                tts_config = accessibility_service.get_tts_config(mode)
                audio_filename, _, audio_duration = await tts_service.synthesize(
                    response,
                    length_scale=tts_config.get("length_scale", 1.0),
                    sentence_silence=tts_config.get("sentence_silence", 0.3),
                )
                audio_url = f"/api/v1/voice/audio/{audio_filename}"
            except Exception as e:
                logger.warning(f"TTS failed for chat response: {e}")

        return ChatResponse(
            response=response,
            model=llm_service.model_used,
            explainability=ExplainabilityInfo(
                sources=[SourceCitation(**s) for s in explanation.sources],
                knowledge_used=explanation.knowledge_used,
                confidence=explanation.confidence,
                safety_flags=explanation.safety_flags,
                mode_applied=explanation.mode_applied,
                reasoning_summary=explanation.reasoning_summary,
            ),
            mode=mode,
            suggested_questions=suggested_questions,
            audio_url=audio_url,
            audio_duration_seconds=audio_duration,
        )
>>>>>>> b753c5d850d6f1c2e53b9745fe663f60746f55f2

    except Exception as e:
        logger.error(f"Chat error: {e}", exc_info=True)
        status_code = 503 if isinstance(e, RuntimeError) else 500
        raise HTTPException(status_code=status_code, detail=str(e))
