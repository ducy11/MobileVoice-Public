"""
MobileVoice Backend - Explainability Service
Builds explainability metadata for AI responses.
"""
from typing import Dict, List, Optional
from dataclasses import dataclass, field

from app.services.knowledge_service import KnowledgeContext
from app.services.robustness_service import SanitizedInput


@dataclass
class ExplainabilityResult:
    sources: List[Dict] = field(default_factory=list)
    knowledge_used: List[str] = field(default_factory=list)
    confidence: str = "generated"
    safety_flags: List[str] = field(default_factory=list)
    mode_applied: str = "normal"
    reasoning_summary: str = ""


class ExplainabilityService:
    """Tracks and formats explainability metadata for responses."""

    def build_explanation(
        self,
        query: str,
        knowledge_context: Optional[KnowledgeContext] = None,
        safety_result: Optional[SanitizedInput] = None,
        mode: str = "normal",
        response_text: str = "",
    ) -> ExplainabilityResult:
        sources = []
        knowledge_used = []
        safety_flags = []
        confidence = "generated"

        if knowledge_context and knowledge_context.matched_count > 0:
            sources = knowledge_context.sources
            knowledge_used = knowledge_context.matched_ids
            confidence = "grounded"

        if safety_result:
            safety_flags = safety_result.issues

        reasoning = self._build_reasoning_summary(
            query=query,
            knowledge_context=knowledge_context,
            confidence=confidence,
            mode=mode,
        )

        return ExplainabilityResult(
            sources=sources,
            knowledge_used=knowledge_used,
            confidence=confidence,
            safety_flags=safety_flags,
            mode_applied=mode,
            reasoning_summary=reasoning,
        )

    def _build_reasoning_summary(
        self,
        query: str,
        knowledge_context: Optional[KnowledgeContext],
        confidence: str,
        mode: str,
    ) -> str:
        parts = []

        if confidence == "grounded" and knowledge_context:
            entity_names = []
            for src in knowledge_context.sources[:3]:
                entity_names.append(src.get("source_name", ""))
            unique_sources = list(dict.fromkeys(entity_names))
            if unique_sources:
                sources_str = ", ".join(unique_sources[:3])
                parts.append(f"Trả lời dựa trên dữ liệu từ: {sources_str}")
            parts.append(f"Số mục dữ liệu phù hợp: {knowledge_context.matched_count}")
        else:
            parts.append("Trả lời dựa trên kiến thức chung của AI, không có dữ liệu tham khảo cụ thể")

        if mode == "simple":
            parts.append("Chế độ ngôn ngữ đơn giản được áp dụng")

        return ". ".join(parts) + "."


explainability_service = ExplainabilityService()
