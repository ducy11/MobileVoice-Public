"""
MobileVoice Backend - Voice API Endpoints
Handles audio upload, transcription, synthesis, and full pipeline processing.
"""
import json
from typing import List, Optional
from pathlib import Path

from fastapi import APIRouter, File, Form, UploadFile, HTTPException
from fastapi.responses import FileResponse, StreamingResponse

from app.core.config import settings
from app.core.logging import logger
from app.schemas.voice import (
    TranscriptionResponse,
    ChatMessage,
    ChatRequest,
    ChatResponse,
    SynthesizeRequest,
    SynthesizeResponse,
    VoiceProcessResponse,
    ErrorResponse,
)
from app.services.stt_service import stt_service
from app.services.llm_service import llm_service
from app.services.tts_service import tts_service
from app.services.voice_pipeline import voice_pipeline

router = APIRouter(prefix="/voice", tags=["voice"])


@router.post(
    "/process",
    response_model=VoiceProcessResponse,
    responses={400: {"model": ErrorResponse}, 500: {"model": ErrorResponse}},
    summary="Full Voice Pipeline",
<<<<<<< HEAD
    description="Upload audio → STT → LLM → TTS → Return text + audio response",
=======
    description="Upload audio → STT → Sanitize → Knowledge → LLM → TTS → Return text + audio response",
>>>>>>> b753c5d850d6f1c2e53b9745fe663f60746f55f2
)
async def process_voice(
    file: UploadFile = File(..., description="Audio file (WAV, M4A, MP3, etc.)"),
    conversation_history: Optional[str] = Form(
        default=None,
        description="JSON array of previous messages [{role, content}]",
    ),
<<<<<<< HEAD
):
    """Process voice input through the full pipeline."""
    try:
        # Validate file
        if not file.filename:
            raise HTTPException(status_code=400, detail="No audio file provided")

        # Read audio data
=======
    mode: str = Form(
        default="normal",
        description="Accessibility mode: 'normal' or 'simple' (for elderly/children)",
    ),
):
    """Process voice input through the full pipeline."""
    try:
        if not file.filename:
            raise HTTPException(status_code=400, detail="No audio file provided")

>>>>>>> b753c5d850d6f1c2e53b9745fe663f60746f55f2
        audio_data = await file.read()
        if len(audio_data) == 0:
            raise HTTPException(status_code=400, detail="Empty audio file")

<<<<<<< HEAD
        logger.info(f"Voice process request: {file.filename} ({len(audio_data)} bytes)")

        # Parse conversation history if provided
=======
        logger.info(f"Voice process request: {file.filename} ({len(audio_data)} bytes), mode={mode}")

>>>>>>> b753c5d850d6f1c2e53b9745fe663f60746f55f2
        history = []
        if conversation_history:
            try:
                raw_history = json.loads(conversation_history)
                history = [ChatMessage(**msg) for msg in raw_history]
            except (json.JSONDecodeError, ValueError) as e:
                logger.warning(f"Failed to parse conversation history: {e}")

<<<<<<< HEAD
        # Run the pipeline
=======
>>>>>>> b753c5d850d6f1c2e53b9745fe663f60746f55f2
        result = await voice_pipeline.process(
            audio_data=audio_data,
            filename=file.filename,
            conversation_history=history,
<<<<<<< HEAD
=======
            mode=mode,
>>>>>>> b753c5d850d6f1c2e53b9745fe663f60746f55f2
        )

        return result

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Voice processing error: {e}", exc_info=True)
        status_code = 503 if isinstance(e, RuntimeError) else 500
        raise HTTPException(status_code=status_code, detail=str(e))


@router.post(
    "/transcribe",
    response_model=TranscriptionResponse,
    summary="Speech-to-Text Only",
    description="Upload audio → Get Vietnamese text transcription",
)
async def transcribe_audio(
    file: UploadFile = File(..., description="Audio file to transcribe"),
):
    """Transcribe audio to Vietnamese text (STT only)."""
    try:
        audio_data = await file.read()
        if len(audio_data) == 0:
            raise HTTPException(status_code=400, detail="Empty audio file")

        text, duration = await stt_service.transcribe(audio_data, file.filename)

        return TranscriptionResponse(
            text=text,
            language="vi",
            duration_seconds=duration,
        )

    except Exception as e:
        logger.error(f"Transcription error: {e}", exc_info=True)
        status_code = 503 if isinstance(e, RuntimeError) else 500
        raise HTTPException(status_code=status_code, detail=str(e))


@router.post(
    "/synthesize",
    response_model=SynthesizeResponse,
    summary="Text-to-Speech Only",
    description="Send Vietnamese text → Get audio file",
)
async def synthesize_speech(request: SynthesizeRequest):
    """Convert text to speech audio (TTS only)."""
    try:
        if not request.text.strip():
            raise HTTPException(status_code=400, detail="Empty text")

        audio_filename, audio_bytes, duration = await tts_service.synthesize(
            text=request.text,
            voice=request.voice,
            speaker_id=request.speaker_id,
        )

        return SynthesizeResponse(
            audio_url=f"/api/v1/voice/audio/{audio_filename}",
            text=request.text,
            duration_seconds=duration,
        )

    except Exception as e:
        logger.error(f"Synthesis error: {e}", exc_info=True)
        status_code = 503 if isinstance(e, RuntimeError) else 500
        raise HTTPException(status_code=status_code, detail=str(e))


@router.get(
    "/audio/{filename}",
    summary="Get Audio File",
    description="Download a generated TTS audio file",
)
async def get_audio(filename: str):
    """Serve a generated audio file."""
    audio_path = tts_service.get_audio_path(filename)

    if audio_path is None:
        raise HTTPException(status_code=404, detail="Audio file not found")

    return FileResponse(
        path=str(audio_path),
        media_type="audio/wav",
        filename=filename,
    )
