"""
MobileVoice Backend - LLM Service
Supports Azure OpenAI and Gemini for conversational AI responses.
"""
import asyncio
import time
from typing import Any, AsyncGenerator, List, Optional

from openai import AzureOpenAI, AsyncAzureOpenAI

from app.core.config import settings
from app.core.logging import logger
from app.schemas.voice import ChatMessage

# Vector DB is now managed by the dedicated VectorDBService (lazy init, v2.6 API).
# See app.services.vector_db_service for the upgraded Milvus integration.


class LLMService:
    """Language model service with configurable Azure OpenAI/Gemini provider."""

    def __init__(self):
        self._provider = settings.LLM_PROVIDER
        self._model_name = ""
        self._client: Optional[AzureOpenAI] = None
        self._async_client: Optional[AsyncAzureOpenAI] = None
        self._gemini_client: Optional[Any] = None
        self._local_async_client: Optional[Any] = None
        self._configured = False

    def initialize(self):
        """Initialize the configured LLM provider."""
        self._configured = False
        self._provider = settings.LLM_PROVIDER
        self._model_name = ""

        try:
            if self._provider == "gemini":
                self._initialize_gemini()
            elif self._provider == "local":
                self._initialize_local()
            else:
                self._initialize_azure()
        except Exception as e:
            logger.error(f"Failed to initialize LLM service ({self._provider}): {e}")
            raise

    def _initialize_local(self):
        """Initialize Local Ollama/OpenAI-compatible client."""
        base_url = settings.LOCAL_LLM_DEVICE if "http" in settings.LOCAL_LLM_DEVICE else "http://localhost:11434/v1"
        model = settings.LOCAL_LLM_MODEL or "qwen2.5:7b"
        
        from openai import AsyncOpenAI
        
        self._local_async_client = AsyncOpenAI(
            base_url=base_url,
            api_key="local-no-key"
        )
        self._model_name = model
        self._configured = True
        logger.info(f"LLM service initialized: local (endpoint={base_url}, model={model})")

    def _initialize_azure(self):
        """Initialize Azure OpenAI clients."""
        api_key = settings.AZURE_OPENAI_API_KEY.strip()
        endpoint = settings.AZURE_OPENAI_ENDPOINT.strip().rstrip("/")
        deployment = settings.AZURE_OPENAI_DEPLOYMENT_NAME.strip()
        placeholder_endpoint = "https://your-resource.openai.azure.com"

        if (
            not api_key
            or api_key == "your-api-key-here"
            or not endpoint
            or endpoint == placeholder_endpoint
            or not deployment
        ):
            logger.warning("Azure OpenAI credentials not configured. LLM service disabled.")
            return

        self._client = AzureOpenAI(
            api_key=api_key,
            api_version=settings.AZURE_OPENAI_API_VERSION,
            azure_endpoint=endpoint,
        )
        self._async_client = AsyncAzureOpenAI(
            api_key=api_key,
            api_version=settings.AZURE_OPENAI_API_VERSION,
            azure_endpoint=endpoint,
        )
        self._model_name = deployment
        self._configured = True
        logger.info(f"LLM service initialized: azure (deployment={deployment})")

    def _initialize_gemini(self):
        """Initialize Gemini client."""
        api_key = settings.GEMINI_API_KEY.strip()
        model = settings.GEMINI_MODEL.strip() or "gemini-2.5-flash"

        if not api_key or api_key == "your-gemini-api-key-here":
            logger.warning("Gemini API key not configured. LLM service disabled.")
            return

        try:
            from google import genai
        except ImportError as e:
            raise RuntimeError(
                "Gemini SDK not installed. Run: pip install -r backend/requirements.txt"
            ) from e

        self._gemini_client = genai.Client(api_key=api_key)
        self._model_name = model
        self._configured = True
        logger.info(f"LLM service initialized: gemini (model={model})")

    @property
    def is_configured(self) -> bool:
        return self._configured

    @property
    def provider(self) -> str:
        return self._provider

    @property
    def model_used(self) -> str:
        if not self._model_name:
            return ""
        return f"{self._provider}:{self._model_name}"

    def _configuration_error(self) -> RuntimeError:
        if self._provider == "gemini":
            return RuntimeError(
                "LLM service not configured for Gemini. Set LLM_PROVIDER=gemini, "
                "GEMINI_API_KEY, and GEMINI_MODEL in backend/.env."
            )

        return RuntimeError(
            "LLM service not configured for Azure OpenAI. Set LLM_PROVIDER=azure, "
            "AZURE_OPENAI_API_KEY, AZURE_OPENAI_ENDPOINT, and "
            "AZURE_OPENAI_DEPLOYMENT_NAME in backend/.env."
        )

    def _build_messages(
        self,
        user_message: str,
        conversation_history: List[ChatMessage] = None,
        system_prompt: Optional[str] = None,
    ) -> list[dict[str, str]]:
        prompt = system_prompt or settings.SYSTEM_PROMPT
        messages = [{"role": "system", "content": prompt}]

        if conversation_history:
            for msg in conversation_history[-10:]:
                messages.append({"role": msg.role, "content": msg.content})

        messages.append({"role": "user", "content": user_message})
        return messages

    def _build_gemini_prompt(
        self,
        user_message: str,
        conversation_history: List[ChatMessage] = None,
    ) -> str:
        lines = []

        if conversation_history:
            lines.append("Lịch sử hội thoại gần đây:")
            for msg in conversation_history[-10:]:
                speaker = "Người dùng" if msg.role == "user" else "Trợ lý"
                lines.append(f"{speaker}: {msg.content}")
            lines.append("")

        lines.append(f"Người dùng: {user_message}")
        lines.append("Trợ lý:")
        return "\n".join(lines)

    async def generate_response(
        self,
        user_message: str,
        conversation_history: List[ChatMessage] = None,
        system_prompt: Optional[str] = None,
    ) -> str:
        """
        Generate a response from the configured LLM provider.
        """
        if not self._configured:
            raise self._configuration_error()

        if self._provider == "gemini":
            return await self._generate_gemini_response(
                user_message=user_message,
                conversation_history=conversation_history,
                system_prompt=system_prompt,
            )
        elif self._provider == "local":
            return await self._generate_local_response(
                user_message=user_message,
                conversation_history=conversation_history,
                system_prompt=system_prompt,
            )
        
        return await self._generate_azure_response(
            user_message=user_message,
            conversation_history=conversation_history,
            system_prompt=system_prompt,
        )

    async def _generate_local_response(
        self,
        user_message: str,
        conversation_history: List[ChatMessage] = None,
        system_prompt: Optional[str] = None,
    ) -> str:
        start_time = time.time()
        messages = self._build_messages(user_message, conversation_history, system_prompt)

        try:
            response = await self._local_async_client.chat.completions.create(
                model=self._model_name,
                messages=messages,
                max_tokens=settings.LOCAL_LLM_MAX_NEW_TOKENS,
                temperature=settings.LOCAL_LLM_TEMPERATURE,
            )

            result = response.choices[0].message.content.strip()
            elapsed = time.time() - start_time
            logger.info(f"Local LLM response in {elapsed:.2f}s | Response: {result[:100]}...")
            return result
        except Exception as e:
            logger.error(f"Local LLM generation failed: {e}")
            raise

    async def _generate_azure_response(
        self,
        user_message: str,
        conversation_history: List[ChatMessage] = None,
        system_prompt: Optional[str] = None,
    ) -> str:
        start_time = time.time()
        messages = self._build_messages(user_message, conversation_history, system_prompt)

        logger.debug(f"Azure LLM request: {len(messages)} messages, user: {user_message[:100]}...")

        try:
            response = await self._async_client.chat.completions.create(
                model=self._model_name,
                messages=messages,
                max_tokens=1024,
                temperature=0.7,
            )

            result = response.choices[0].message.content.strip()
            elapsed = time.time() - start_time

            logger.info(
                f"Azure LLM response in {elapsed:.2f}s | "
                f"Tokens: {response.usage.total_tokens} | "
                f"Response: {result[:100]}..."
            )

            return result

        except Exception as e:
            logger.error(f"Azure LLM generation failed: {e}")
            raise

    async def _generate_gemini_response(
        self,
        user_message: str,
        conversation_history: List[ChatMessage] = None,
        system_prompt: Optional[str] = None,
    ) -> str:
        start_time = time.time()

        try:
            from google.genai import types

            prompt = self._build_gemini_prompt(user_message, conversation_history)
            config = types.GenerateContentConfig(
                system_instruction=system_prompt or settings.SYSTEM_PROMPT,
                temperature=0.7,
                max_output_tokens=1024,
            )

            logger.debug(f"Gemini LLM request: model={self._model_name}, user: {user_message[:100]}...")

            response = await asyncio.to_thread(
                self._gemini_client.models.generate_content,
                model=self._model_name,
                contents=prompt,
                config=config,
            )

            result = (response.text or "").strip()
            if not result:
                raise RuntimeError("Gemini returned an empty response.")

            elapsed = time.time() - start_time
            usage = getattr(response, "usage_metadata", None)
            total_tokens = getattr(usage, "total_token_count", "unknown")

            logger.info(
                f"Gemini LLM response in {elapsed:.2f}s | "
                f"Tokens: {total_tokens} | "
                f"Response: {result[:100]}..."
            )

            return result

        except Exception as e:
            logger.error(f"Gemini LLM generation failed: {e}")
            raise

    async def generate_response_stream(
        self,
        user_message: str,
        conversation_history: List[ChatMessage] = None,
        system_prompt: Optional[str] = None,
    ) -> AsyncGenerator[str, None]:
        """
        Stream a response from the configured provider.

        Gemini currently yields the full generated response as one chunk.
        """
        if not self._configured:
            raise self._configuration_error()

        if self._provider == "gemini":
            yield await self.generate_response(
                user_message=user_message,
                conversation_history=conversation_history,
                system_prompt=system_prompt,
            )
            return

        messages = self._build_messages(user_message, conversation_history, system_prompt)

        try:
            stream = await self._async_client.chat.completions.create(
                model=self._model_name,
                messages=messages,
                max_tokens=1024,
                temperature=0.7,
                stream=True,
            )

            async for chunk in stream:
                if chunk.choices and chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content

        except Exception as e:
            logger.error(f"LLM streaming failed: {e}")
            raise


# Singleton instance
llm_service = LLMService()