"""
MobileVoice Backend - Pydantic Schemas for Voice endpoints
"""
from typing import Optional, List
from pydantic import BaseModel


class TranscriptionResponse(BaseModel):
    """Response from STT (speech-to-text) service."""
    text: str
    language: str = "vi"
    duration_seconds: float = 0.0


class ChatMessage(BaseModel):
    """A single message in the conversation."""
    role: str  # "user" or "assistant"
    content: str


class ChatRequest(BaseModel):
    """Request for text-only chat."""
    message: str
    conversation_history: List[ChatMessage] = []


class ChatResponse(BaseModel):
    """Response from LLM service."""
    response: str
    model: str = ""


class SynthesizeRequest(BaseModel):
    """Request to convert text to speech."""
    text: str
    voice: Optional[str] = None
    speaker_id: Optional[int] = None


class SynthesizeResponse(BaseModel):
    """Response from TTS service."""
    audio_url: str
    text: str
    duration_seconds: float = 0.0


class VoiceProcessResponse(BaseModel):
    """Full voice pipeline response (STT → LLM → TTS)."""
    # STT result
    transcript: str
    # LLM result
    ai_response: str
    # TTS result
    audio_url: str
    audio_duration_seconds: float = 0.0
    # Metadata
    model_used: str = ""


class ErrorResponse(BaseModel):
    """Standard error response."""
    error: str
    detail: Optional[str] = None


class HealthResponse(BaseModel):
    """Health check response."""
    status: str = "ok"
    stt_loaded: bool = False
    tts_loaded: bool = False
    llm_configured: bool = False
    llm_provider: str = ""
    llm_model: str = ""
