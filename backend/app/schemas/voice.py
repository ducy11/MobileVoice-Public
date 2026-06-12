"""
MobileVoice Backend - Pydantic Schemas for Voice endpoints
"""
<<<<<<< HEAD
from typing import Optional, List
=======
from typing import Dict, Optional, List
>>>>>>> b753c5d850d6f1c2e53b9745fe663f60746f55f2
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


<<<<<<< HEAD
=======
class SourceCitation(BaseModel):
    """A single source citation for explainability."""
    source_name: str
    entity_type: str  # "site", "artist", "piece", "terminology", "art_form"
    entity_id: str


class ExplainabilityInfo(BaseModel):
    """Explainability metadata attached to responses."""
    sources: List[SourceCitation] = []
    knowledge_used: List[str] = []
    confidence: str = "generated"  # "grounded", "generated", or "blocked"
    safety_flags: List[str] = []
    mode_applied: str = "normal"
    reasoning_summary: str = ""


>>>>>>> b753c5d850d6f1c2e53b9745fe663f60746f55f2
class ChatRequest(BaseModel):
    """Request for text-only chat."""
    message: str
    conversation_history: List[ChatMessage] = []
<<<<<<< HEAD
=======
    mode: str = "normal"  # "normal" or "simple"
>>>>>>> b753c5d850d6f1c2e53b9745fe663f60746f55f2


class ChatResponse(BaseModel):
    """Response from LLM service."""
    response: str
    model: str = ""
<<<<<<< HEAD
=======
    explainability: Optional[ExplainabilityInfo] = None
    mode: str = "normal"
    suggested_questions: Optional[List[str]] = None
    audio_url: str = ""
    audio_duration_seconds: float = 0.0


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
<<<<<<< HEAD
=======
    # Explainability (optional, backward-compatible)
    explainability: Optional[ExplainabilityInfo] = None
    knowledge_used: Optional[List[str]] = None
    mode: str = "normal"
    suggested_questions: Optional[List[str]] = None
>>>>>>> b753c5d850d6f1c2e53b9745fe663f60746f55f2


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
<<<<<<< HEAD
=======
    knowledge_loaded: bool = False
    knowledge_stats: Optional[Dict] = None
>>>>>>> b753c5d850d6f1c2e53b9745fe663f60746f55f2
