"""
MobileVoice Backend - FastAPI Application Entry Point
Vietnamese Voice Assistant Server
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


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifecycle: load models on startup, cleanup on shutdown."""
    logger.info("="*60)
    logger.info("🚀 MobileVoice Backend Starting...")
    logger.info("="*60)

    # Initialize services
    try:
        logger.info("Loading STT model (PhoWhisper)...")
        stt_service.load_model()
    except Exception as e:
        logger.error(f"❌ STT model failed to load: {e}")
        logger.warning("STT service will be unavailable")

    try:
        logger.info(f"Initializing LLM service ({settings.LLM_PROVIDER})...")
        llm_service.initialize()
    except Exception as e:
        logger.error(f"❌ LLM service failed to initialize: {e}")

    try:
        logger.info("Initializing TTS service (Piper)...")
        tts_service.initialize()
    except Exception as e:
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

    yield  # App is running

    # Shutdown
    logger.info("🛑 MobileVoice Backend Shutting Down...")
    tts_service.cleanup_old_files(max_age_seconds=0)  # Clean all temp files


# Create FastAPI application
app = FastAPI(
    title="MobileVoice API",
    description=(
        "Vietnamese Voice Assistant Backend. "
        "Provides Speech-to-Text (PhoWhisper), AI Chat (Azure OpenAI), "
        "and Text-to-Speech (Piper TTS) services."
    ),
    version="0.1.0",
    lifespan=lifespan,
)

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
        "name": "MobileVoice API",
        "version": "0.1.0",
        "description": "Vietnamese Voice Assistant Backend",
        "docs": "/docs",
        "health": "/api/v1/health",
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
    )
