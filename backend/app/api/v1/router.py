"""
MobileVoice Backend - API Router Aggregation
"""
from fastapi import APIRouter

<<<<<<< HEAD
from app.api.v1.endpoints import voice, chat, health
=======
from app.api.v1.endpoints import voice, chat, health, heritage
>>>>>>> b753c5d850d6f1c2e53b9745fe663f60746f55f2

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(voice.router)
api_router.include_router(chat.router)
api_router.include_router(health.router)
<<<<<<< HEAD
=======
api_router.include_router(heritage.router)
>>>>>>> b753c5d850d6f1c2e53b9745fe663f60746f55f2
