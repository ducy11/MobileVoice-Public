"""
MobileVoice Backend - Voice Pipeline Orchestrator
Coordinates STT → LLM → TTS flow.
"""
import time
from typing import List, Optional

from app.core.logging import logger
from app.schemas.voice import ChatMessage, VoiceProcessResponse
from app.services.stt_service import stt_service
from app.services.llm_service import llm_service
from app.services.tts_service import tts_service


class VoicePipeline:
    """Orchestrates the complete voice processing pipeline."""

    async def process(
        self,
        audio_data: bytes,
        filename: str = "audio.wav",
        conversation_history: List[ChatMessage] = None,
        system_prompt: Optional[str] = None,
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
        transcript, audio_duration = await stt_service.transcribe(audio_data, filename)

        if not transcript:
            logger.warning("STT returned empty transcript")
            return VoiceProcessResponse(
                transcript="",
                ai_response="Xin lỗi, tôi không nghe rõ. Bạn có thể nói lại được không?",
                audio_url="",
                audio_duration_seconds=0,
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

        return VoiceProcessResponse(
            transcript=transcript,
            ai_response=ai_response,
            audio_url=audio_url,
            audio_duration_seconds=tts_duration,
            model_used=llm_service.model_used,
        )


# Singleton instance
voice_pipeline = VoicePipeline()
