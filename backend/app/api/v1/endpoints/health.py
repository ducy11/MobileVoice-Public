"""
MobileVoice Backend - Health Check Endpoint
"""
from fastapi import APIRouter

from app.schemas.voice import HealthResponse
from app.services.stt_service import stt_service
from app.services.llm_service import llm_service
from app.services.tts_service import tts_service
<<<<<<< HEAD
=======
from app.services.knowledge_service import knowledge_service
>>>>>>> b753c5d850d6f1c2e53b9745fe663f60746f55f2

router = APIRouter(tags=["health"])


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Health Check",
    description="Check the status of all services",
)
async def health_check():
    """Return the health status of all AI services."""
    return HealthResponse(
        status="ok",
        stt_loaded=stt_service.is_loaded,
        tts_loaded=tts_service.is_loaded,
        llm_configured=llm_service.is_configured,
        llm_provider=llm_service.provider,
        llm_model=llm_service.model_used,
<<<<<<< HEAD
=======
        knowledge_loaded=knowledge_service.is_loaded,
        knowledge_stats=knowledge_service.stats if knowledge_service.is_loaded else None,
>>>>>>> b753c5d850d6f1c2e53b9745fe663f60746f55f2
    )
