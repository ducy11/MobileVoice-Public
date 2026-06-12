"""
MobileVoice Backend - Voice Pipeline Orchestrator
<<<<<<< HEAD
Coordinates STT → LLM → TTS flow.
=======
Coordinates STT → Sanitize → Knowledge → LLM → Accessibility → Explainability → TTS flow.
>>>>>>> b753c5d850d6f1c2e53b9745fe663f60746f55f2
"""
import time
from typing import List, Optional

from app.core.logging import logger
<<<<<<< HEAD
from app.schemas.voice import ChatMessage, VoiceProcessResponse
from app.services.stt_service import stt_service
from app.services.llm_service import llm_service
from app.services.tts_service import tts_service


class VoicePipeline:
    """Orchestrates the complete voice processing pipeline."""
=======
from app.core.config import settings
from app.schemas.voice import ChatMessage, VoiceProcessResponse, ExplainabilityInfo, SourceCitation
from app.services.stt_service import stt_service
from app.services.llm_service import llm_service
from app.services.tts_service import tts_service
from app.services.knowledge_service import knowledge_service
from app.services.robustness_service import robustness_service
from app.services.accessibility_service import accessibility_service
from app.services.explainability_service import explainability_service


class VoicePipeline:
    """Orchestrates the complete voice processing pipeline with 5-axis support."""
>>>>>>> b753c5d850d6f1c2e53b9745fe663f60746f55f2

    async def process(
        self,
        audio_data: bytes,
        filename: str = "audio.wav",
        conversation_history: List[ChatMessage] = None,
        system_prompt: Optional[str] = None,
<<<<<<< HEAD
    ) -> VoiceProcessResponse:
        """
        Full voice pipeline: Audio → Text → AI Response → Audio Response.

        Args:
            audio_data: Raw audio bytes from the mobile app
            filename: Original filename for format detection
            conversation_history: Previous conversation messages
            system_prompt: Optional custom system prompt

        Returns:
            VoiceProcessResponse with transcript, AI response, and audio URL
        """
        pipeline_start = time.time()
        logger.info("="*60)
        logger.info("VOICE PIPELINE START")
        logger.info("="*60)

        # Step 1: Speech-to-Text
        logger.info("[1/3] Running STT (PhoWhisper)...")
=======
        mode: str = "normal",
    ) -> VoiceProcessResponse:
        pipeline_start = time.time()
        logger.info("=" * 60)
        logger.info("VOICE PIPELINE START")
        logger.info(f"  Mode: {mode}")
        logger.info("=" * 60)

        # Step 1: Speech-to-Text
        logger.info("[1/6] Running STT (PhoWhisper)...")
>>>>>>> b753c5d850d6f1c2e53b9745fe663f60746f55f2
        transcript, audio_duration = await stt_service.transcribe(audio_data, filename)

        if not transcript:
            logger.warning("STT returned empty transcript")
            return VoiceProcessResponse(
                transcript="",
                ai_response="Xin lỗi, tôi không nghe rõ. Bạn có thể nói lại được không?",
                audio_url="",
                audio_duration_seconds=0,
<<<<<<< HEAD
            )

        logger.info(f"[1/3] STT result: \"{transcript}\"")

        # Step 2: LLM Response
        logger.info("[2/3] Generating AI response (Azure OpenAI)...")
        ai_response = await llm_service.generate_response(
            user_message=transcript,
            conversation_history=conversation_history,
            system_prompt=system_prompt,
        )
        logger.info(f"[2/3] AI response: \"{ai_response[:100]}...\"")

        # Step 3: Text-to-Speech
        logger.info("[3/3] Synthesizing speech (Piper TTS)...")
        audio_filename, audio_bytes, tts_duration = await tts_service.synthesize(ai_response)
        audio_url = f"/api/v1/voice/audio/{audio_filename}"
        logger.info(f"[3/3] TTS audio: {audio_filename} ({tts_duration:.1f}s)")

        pipeline_elapsed = time.time() - pipeline_start
        logger.info("="*60)
        logger.info(f"VOICE PIPELINE COMPLETE in {pipeline_elapsed:.2f}s")
        logger.info(f"  User said: \"{transcript}\"")
        logger.info(f"  AI replied: \"{ai_response[:80]}...\"")
        logger.info("="*60)
=======
                mode=mode,
            )

        logger.info(f'[1/6] STT result: "{transcript}"')

        # Step 2: Input Sanitization (Robustness)
        logger.info("[2/6] Sanitizing input...")
        safety_result = robustness_service.sanitize_input(transcript)

        if not safety_result.is_safe:
            logger.warning(f"Unsafe input detected: {safety_result.issues}")
            explanation = explainability_service.build_explanation(
                query=transcript,
                safety_result=safety_result,
                mode=mode,
            )
            refusal = "Xin lỗi, tôi chỉ có thể trả lời về nghệ thuật Cải lương và du lịch miền Tây Nam Bộ. Bạn có muốn tìm hiểu về điểm du lịch hoặc nghệ sĩ cải lương không?"

            tts_config = accessibility_service.get_tts_config(mode)
            audio_filename, audio_bytes, tts_duration = await tts_service.synthesize(
                refusal,
                length_scale=tts_config.get("length_scale", 1.0),
                sentence_silence=tts_config.get("sentence_silence", 0.3),
            )

            return VoiceProcessResponse(
                transcript=transcript,
                ai_response=refusal,
                audio_url=f"/api/v1/voice/audio/{audio_filename}" if audio_filename else "",
                audio_duration_seconds=tts_duration,
                model_used="",
                explainability=ExplainabilityInfo(
                    sources=[],
                    knowledge_used=[],
                    confidence="blocked",
                    safety_flags=explanation.safety_flags,
                    mode_applied=mode,
                    reasoning_summary="Phát hiện nội dung không an toàn. Câu trả lời mặc định được sử dụng.",
                ),
                knowledge_used=[],
                mode=mode,
            )

        # Step 3: Knowledge Retrieval (Reliability)
        logger.info("[3/6] Searching knowledge base...")
        knowledge_context = knowledge_service.get_context_for_prompt(
            query=safety_result.cleaned_text,
            mode=mode,
        )
        logger.info(f"[3/6] Found {knowledge_context.matched_count} relevant entries")

        # Step 4: Build Safe System Prompt (Robustness + Bias)
        logger.info("[4/6] Building system prompt...")
        base_prompt = accessibility_service.get_system_prompt(mode)
        safe_prompt = robustness_service.build_safe_system_prompt(
            base_prompt=base_prompt,
            knowledge_context=knowledge_context.context_text,
            mode=mode,
            bias_guidelines=knowledge_service.get_bias_guidelines(),
        )

        # Step 5: LLM Response
        logger.info("[5/6] Generating AI response...")
        raw_ai_response = await llm_service.generate_response(
            user_message=safety_result.cleaned_text,
            conversation_history=conversation_history,
            system_prompt=safe_prompt,
        )
        logger.info(f'[5/6] AI response: "{raw_ai_response[:100]}..."')

        # Parse suggested questions
        ai_response = raw_ai_response
        suggested_questions = []
        if "[SUGGESTIONS]" in raw_ai_response:
            parts = raw_ai_response.split("[SUGGESTIONS]")
            ai_response = parts[0].strip()
            suggestions_text = parts[1].strip()
            suggested_questions = [q.strip() for q in suggestions_text.split("|") if q.strip()]

        # Post-process for accessibility
        if mode == "simple":
            ai_response = accessibility_service.simplify_response(ai_response)

        # Step 6: Build Explainability
        explanation = explainability_service.build_explanation(
            query=transcript,
            knowledge_context=knowledge_context,
            safety_result=safety_result,
            mode=mode,
            response_text=ai_response,
        )

        # Step 7: Text-to-Speech
        logger.info("[6/6] Synthesizing speech (Piper TTS)...")
        tts_config = accessibility_service.get_tts_config(mode)
        audio_filename, audio_bytes, tts_duration = await tts_service.synthesize(
            ai_response,
            length_scale=tts_config.get("length_scale", 1.0),
            sentence_silence=tts_config.get("sentence_silence", 0.3),
        )
        audio_url = f"/api/v1/voice/audio/{audio_filename}"
        logger.info(f"[6/6] TTS audio: {audio_filename} ({tts_duration:.1f}s)")

        pipeline_elapsed = time.time() - pipeline_start
        logger.info("=" * 60)
        logger.info(f"VOICE PIPELINE COMPLETE in {pipeline_elapsed:.2f}s")
        logger.info(f'  User said: "{transcript}"')
        logger.info(f'  AI replied: "{ai_response[:80]}..."')
        logger.info(f"  Confidence: {explanation.confidence}")
        logger.info(f"  KB entries used: {knowledge_context.matched_count}")
        logger.info("=" * 60)
>>>>>>> b753c5d850d6f1c2e53b9745fe663f60746f55f2

        return VoiceProcessResponse(
            transcript=transcript,
            ai_response=ai_response,
            audio_url=audio_url,
            audio_duration_seconds=tts_duration,
            model_used=llm_service.model_used,
<<<<<<< HEAD
        )


# Singleton instance
=======
            explainability=ExplainabilityInfo(
                sources=[SourceCitation(**s) for s in explanation.sources],
                knowledge_used=explanation.knowledge_used,
                confidence=explanation.confidence,
                safety_flags=explanation.safety_flags,
                mode_applied=explanation.mode_applied,
                reasoning_summary=explanation.reasoning_summary,
            ),
            knowledge_used=explanation.knowledge_used,
            mode=mode,
            suggested_questions=suggested_questions,
        )


>>>>>>> b753c5d850d6f1c2e53b9745fe663f60746f55f2
voice_pipeline = VoicePipeline()
