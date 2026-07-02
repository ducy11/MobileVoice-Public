"""
MobileVoice Backend - Core Configuration
"""
import json
import os
from typing import List
from pydantic_settings import BaseSettings
from pydantic import field_validator


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    DEBUG: bool = False

    # LLM provider: "azure" or "gemini"
    LLM_PROVIDER: str = "local"

    # Local LLM (Owen via transformers)
    LOCAL_LLM_MODEL: str = "Qwen/Qwen2.5-1.5B-Instruct"
    LOCAL_LLM_DEVICE: str = "cuda"
    LOCAL_LLM_MAX_NEW_TOKENS: int = 96
    LOCAL_LLM_TEMPERATURE: float = 0.7
    LOCAL_LLM_TOP_P: float = 0.9
    LOCAL_LLM_USE_FP16: bool = True
    LOCAL_LLM_MAX_INPUT_TOKENS: int = 1024
    
    # Azure OpenAI
    AZURE_OPENAI_API_KEY: str = ""
    AZURE_OPENAI_ENDPOINT: str = ""
    AZURE_OPENAI_API_VERSION: str = "2024-12-01-preview"
    AZURE_OPENAI_DEPLOYMENT_NAME: str = "gpt-4o-mini"

    # Gemini
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-2.5-flash"

    # STT (PhoWhisper via faster-whisper)
    STT_MODEL_SIZE: str = "small"
    STT_DEVICE: str = "auto"
    STT_COMPUTE_TYPE: str = "float16"

    # TTS (Piper)
    TTS_VOICE: str = "vi_VN-vais1000-medium"
    TTS_SPEAKER_ID: int = 0
    TTS_VOICE_DIR: str = "./models/piper"
    TTS_OUTPUT_DIR: str = "./audio_cache"

    # General
    MAX_AUDIO_DURATION_SECONDS: int = 60
    CORS_ORIGINS: List[str] = ["*"]

    # Knowledge base
    KNOWLEDGE_DATA_DIR: str = "./app/data"

    # Milvus
    MILVUS_HOST: str = "milvus"
    MILVUS_PORT: str = "19530"
    MILVUS_COLLECTION_NAME: str = "heritage_qa_collection"
    MILVUS_DIMENSION: int = 384  

    # Embedding model
    EMBEDDING_MODEL_NAME: str = "sentence-transformers/all-MiniLM-L6-v2"
    EMBEDDING_DEVICE: str = "cuda" 
    VECTOR_SEARCH_TOP_K: int = 5
    VECTOR_SEARCH_ENABLED: bool = True

    # Hugging Face Hub token (enables authenticated requests / higher rate limits)
    HF_TOKEN: str = ""

    # Accessibility
    DEFAULT_MODE: str = "normal"

    # Robustness
    MAX_INPUT_LENGTH: int = 500
    RATE_LIMIT_RPM: int = 30
    ENABLE_INJECTION_DETECTION: bool = True

    # Domain-specific system prompt for Cai Luong heritage tourism assistant
    SYSTEM_PROMPT: str = (
        "Bạn là trợ lý du lịch thông minh chuyên về nghệ thuật Cải lương "
        "và các di tích văn hóa vùng Tây Nam Bộ (miền Tây) Việt Nam. "
        "Bạn trả lời các câu hỏi liên quan đến Cải lương, di tích văn hóa, "
        "du lịch miền Tây, nghệ sĩ, tác phẩm, và các chủ đề liên quan. "
        "Khi trả lời, hãy ưu tiên dựa trên thông tin được cung cấp trong phần DỮ LIỆU THAM KHẢO. "
        "Nếu không có dữ liệu tham khảo phù hợp, hãy nói rõ rằng bạn không có thông tin chính xác. "
        "Luôn trích dẫn nguồn khi có. "
        "Trả lời ngắn gọn, chính xác, thân thiện, tự nhiên như đang trò chuyện."
    )

    SYSTEM_PROMPT_SIMPLE: str = (
        "Bạn là hướng dẫn viên du lịch thân thiện. "
        "Bạn nói đơn giản, dễ hiểu, dùng câu ngắn. "
        "Bạn giúp người lớn tuổi và trẻ em tìm hiểu về Cải lương và các nơi đẹp ở miền Tây. "
        "Dùng từ ngữ đơn giản, tránh từ chuyên môn. "
        "Nếu phải dùng từ khó, hãy giải thích ngay."
    )

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors_origins(cls, v):
        if isinstance(v, str):
            try:
                return json.loads(v)
            except json.JSONDecodeError:
                return [origin.strip() for origin in v.split(",")]
        return v

    @field_validator("LLM_PROVIDER")
    @classmethod
    def validate_llm_provider(cls, v):
        provider = v.strip().lower()
        if provider not in {"azure", "gemini", "local"}:
            raise ValueError("LLM_PROVIDER must be either 'azure' or 'gemini'")
        return provider

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()

if settings.HF_TOKEN:
    os.environ.setdefault("HF_TOKEN", settings.HF_TOKEN)
