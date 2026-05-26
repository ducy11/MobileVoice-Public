"""
MobileVoice Backend - FastAPI Application Entry Point
<<<<<<< HEAD
Vietnamese Voice Assistant Server
=======
Smart Voice Travel Assistant for Cai Luong Art at Western Vietnam Heritage Sites
>>>>>>> b753c5d850d6f1c2e53b9745fe663f60746f55f2
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.logging import logger
from app.api.v1.router import api_router
from app.services.stt_service import stt_service
from app.services.llm_service import llm_service
from app.services.tts_service import tts_service
<<<<<<< HEAD
=======
from app.services.knowledge_service import knowledge_service
from app.services.robustness_service import robustness_service
from app.middleware.rate_limit import RateLimitMiddleware
>>>>>>> b753c5d850d6f1c2e53b9745fe663f60746f55f2


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifecycle: load models on startup, cleanup on shutdown."""
<<<<<<< HEAD
    logger.info("="*60)
    logger.info("🚀 MobileVoice Backend Starting...")
    logger.info("="*60)
=======
    logger.info("=" * 60)
    logger.info("MobileVoice Backend Starting...")
    logger.info("=" * 60)
>>>>>>> b753c5d850d6f1c2e53b9745fe663f60746f55f2

    # Initialize services
    try:
        logger.info("Loading STT model (PhoWhisper)...")
        stt_service.load_model()
    except Exception as e:
<<<<<<< HEAD
        logger.error(f"❌ STT model failed to load: {e}")
=======
        logger.error(f"STT model failed to load: {e}")
>>>>>>> b753c5d850d6f1c2e53b9745fe663f60746f55f2
        logger.warning("STT service will be unavailable")

    try:
        logger.info(f"Initializing LLM service ({settings.LLM_PROVIDER})...")
        llm_service.initialize()
    except Exception as e:
<<<<<<< HEAD
        logger.error(f"❌ LLM service failed to initialize: {e}")
=======
        logger.error(f"LLM service failed to initialize: {e}")
>>>>>>> b753c5d850d6f1c2e53b9745fe663f60746f55f2

    try:
        logger.info("Initializing TTS service (Piper)...")
        tts_service.initialize()
    except Exception as e:
<<<<<<< HEAD
        logger.error(f"❌ TTS service failed to initialize: {e}")

    logger.info("="*60)
    logger.info("✅ MobileVoice Backend Ready!")
    logger.info(f"   STT:  {'✅ Loaded' if stt_service.is_loaded else '❌ Not loaded'}")
    llm_model = f":{llm_service.model_used.split(':', 1)[1]}" if llm_service.model_used else ""
    logger.info(
        f"   LLM:  {'✅ Configured' if llm_service.is_configured else '❌ Not configured'} "
        f"({llm_service.provider}{llm_model})"
    )
    logger.info(f"   TTS:  {'✅ Available' if tts_service.is_loaded else '❌ Not available'}")
    logger.info(f"   URL:  http://{settings.HOST}:{settings.PORT}")
    logger.info(f"   Docs: http://{settings.HOST}:{settings.PORT}/docs")
    logger.info("="*60)
=======
        logger.error(f"TTS service failed to initialize: {e}")

    try:
        logger.info("Loading knowledge base (Cai Luong & Heritage Sites)...")
        knowledge_service.load()
    except Exception as e:
        logger.error(f"Knowledge base failed to load: {e}")
        logger.warning("Knowledge service will be unavailable")

    robustness_service.initialize()

    logger.info("=" * 60)
    logger.info("MobileVoice Backend Ready!")
    logger.info(f"   STT:       {'Loaded' if stt_service.is_loaded else 'Not loaded'}")
    llm_model = f":{llm_service.model_used.split(':', 1)[1]}" if llm_service.model_used else ""
    logger.info(
        f"   LLM:       {'Configured' if llm_service.is_configured else 'Not configured'} "
        f"({llm_service.provider}{llm_model})"
    )
    logger.info(f"   TTS:       {'Available' if tts_service.is_loaded else 'Not available'}")
    logger.info(f"   Knowledge: {'Loaded' if knowledge_service.is_loaded else 'Not loaded'} ({knowledge_service.stats})")
    logger.info(f"   Robustness: Injection detection={'ON' if settings.ENABLE_INJECTION_DETECTION else 'OFF'}, Rate limit={settings.RATE_LIMIT_RPM}rpm")
    logger.info(f"   URL:       http://{settings.HOST}:{settings.PORT}")
    logger.info(f"   Docs:      http://{settings.HOST}:{settings.PORT}/docs")
    logger.info("=" * 60)
>>>>>>> b753c5d850d6f1c2e53b9745fe663f60746f55f2

    yield  # App is running

    # Shutdown
<<<<<<< HEAD
    logger.info("🛑 MobileVoice Backend Shutting Down...")
    tts_service.cleanup_old_files(max_age_seconds=0)  # Clean all temp files
=======
    logger.info("MobileVoice Backend Shutting Down...")
    tts_service.cleanup_old_files(max_age_seconds=0)
>>>>>>> b753c5d850d6f1c2e53b9745fe663f60746f55f2


# Create FastAPI application
app = FastAPI(
<<<<<<< HEAD
    title="MobileVoice API",
    description=(
        "Vietnamese Voice Assistant Backend. "
        "Provides Speech-to-Text (PhoWhisper), AI Chat (Azure OpenAI), "
        "and Text-to-Speech (Piper TTS) services."
    ),
    version="0.1.0",
    lifespan=lifespan,
)

=======
    title="MobileVoice API - Cai Luong Heritage Assistant",
    description=(
        "Hệ thống trợ lý du lịch thông minh bằng giọng nói giới thiệu và quảng bá "
        "nghệ thuật Cải lương tại các điểm di sản miền Tây. "
        "Provides Speech-to-Text (PhoWhisper), AI Chat (Gemini/Azure OpenAI), "
        "Text-to-Speech (Piper TTS), and Heritage Knowledge Base services."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# Rate limiting middleware (Robustness axis)
app.add_middleware(RateLimitMiddleware, rpm=settings.RATE_LIMIT_RPM)

>>>>>>> b753c5d850d6f1c2e53b9745fe663f60746f55f2
# CORS middleware - allow mobile app to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(api_router)


# Root endpoint
@app.get("/", tags=["root"])
async def root():
    """Root endpoint with API information."""
    return {
<<<<<<< HEAD
        "name": "MobileVoice API",
        "version": "0.1.0",
        "description": "Vietnamese Voice Assistant Backend",
        "docs": "/docs",
        "health": "/api/v1/health",
=======
        "name": "MobileVoice API - Cai Luong Heritage Assistant",
        "version": "1.0.0",
        "description": "Trợ lý du lịch thông minh - Cải lương & Di sản miền Tây",
        "docs": "/docs",
        "health": "/api/v1/health",
        "heritage": "/api/v1/heritage/sites",
>>>>>>> b753c5d850d6f1c2e53b9745fe663f60746f55f2
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
    )
