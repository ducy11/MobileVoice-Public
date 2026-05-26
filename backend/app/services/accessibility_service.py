"""
MobileVoice Backend - Accessibility Service
Manages accessibility modes for different user groups (elderly, children, etc.).
"""
from app.core.config import settings
from app.core.logging import logger


class AccessibilityService:
    """Provides accessibility adjustments for vulnerable user groups."""

    def get_system_prompt(self, mode: str = "normal") -> str:
        if mode == "simple":
            return settings.SYSTEM_PROMPT_SIMPLE
        return settings.SYSTEM_PROMPT

    def simplify_response(self, text: str) -> str:
        if not text:
            return text

        sentences = []
        for part in text.replace("。", ".").split("."):
            part = part.strip()
            if not part:
                continue
            if len(part) > 150:
                sub_parts = part.split(",")
                for sp in sub_parts:
                    sp = sp.strip()
                    if sp:
                        sentences.append(sp)
            else:
                sentences.append(part)

        return ". ".join(sentences).strip()

    def get_tts_config(self, mode: str = "normal") -> dict:
        if mode == "simple":
            return {
                "length_scale": 1.3,
                "sentence_silence": 0.5,
            }
        return {
            "length_scale": 1.0,
            "sentence_silence": 0.3,
        }


accessibility_service = AccessibilityService()
