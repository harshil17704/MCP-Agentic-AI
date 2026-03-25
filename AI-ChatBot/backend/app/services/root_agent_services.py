from typing import Any, Dict, List, Tuple

from backend.app.schemas.agent import RootAgentDecision


class RootAgentService:
    """
    Root agent selector responsible for intent-driven agent selection.

    This service analyzes user query and context and outputs a structured
    decision object used by orchestration services.
    """

    AGENT_BY_INTENT: Dict[str, str] = {
        "general": "general_assistant",
        "research": "research_agent",
        "code": "code_agent",
        "data": "data_agent",
        "document": "document_agent",
        "image": "image_agent",
    }

    KEYWORDS: Dict[str, List[str]] = {
        "research": ["latest", "news", "research", "find", "search", "look up", "web"],
        "code": [
            "code",
            "debug",
            "bug",
            "stack trace",
            "implement",
            "refactor",
            "function",
            "class",
            "python",
            "java",
            "javascript",
            "api",
        ],
        "data": ["csv", "xlsx", "excel", "data", "dataset", "table", "analysis"],
        "document": ["pdf", "docx", "document", "summarize", "report", "extract"],
        "image": ["image", "photo", "picture", "visual", "diagram", "screenshot"],
    }

    FILE_INTENT_BY_EXTENSION: Dict[str, str] = {
        "csv": "data",
        "xlsx": "data",
        "pdf": "document",
        "docx": "document",
        "txt": "document",
        "md": "document",
        "jpg": "image",
        "jpeg": "image",
        "png": "image",
    }

    def _score_intents(self, query: str) -> Dict[str, int]:
        """
        Score known intents using keyword frequency.

        Args:
            query (str): User query.

        Returns:
            Dict[str, int]: Intent -> score.
        """
        lowered = query.lower()
        scores: Dict[str, int] = {intent: 0 for intent in self.KEYWORDS}
        for intent, keywords in self.KEYWORDS.items():
            scores[intent] = sum(1 for keyword in keywords if keyword in lowered)
        return scores

    def _infer_intent_from_context(self, context: Dict[str, Any]) -> Tuple[str, str]:
        """
        Infer intent from file extension context.

        Args:
            context (Dict[str, Any]): Request context.

        Returns:
            Tuple[str, str]: (intent, reasoning).
        """
        extension = str(context.get("file_extension", "")).lower()
        mapped_intent = self.FILE_INTENT_BY_EXTENSION.get(extension)
        if mapped_intent:
            return mapped_intent, f"file extension '{extension}' maps to {mapped_intent} intent"
        return "general", "no file extension-based mapping found"

    def decide(self, query: str, context: Dict[str, Any]) -> RootAgentDecision:
        """
        Decide best agent for query.

        Edge cases:
            - Empty query is rejected.
            - Unknown/ambiguous intent falls back to general agent.
            - Multi-intent picks highest-scoring dominant intent.

        Args:
            query (str): User query.
            context (Dict[str, Any]): Request context.

        Returns:
            RootAgentDecision: Structured selection decision.
        """
        cleaned_query = (query or "").strip()
        if not cleaned_query:
            raise ValueError("Query cannot be empty.")

        context_intent, context_reasoning = self._infer_intent_from_context(context=context)
        scores = self._score_intents(cleaned_query)

        dominant_intent = "general"
        dominant_score = 0
        for intent, score in scores.items():
            if score > dominant_score:
                dominant_score = score
                dominant_intent = intent

        if dominant_score == 0:
            selected_intent = context_intent if context_intent != "general" else "general"
            reasoning = (
                f"query is ambiguous; fallback to {selected_intent} intent "
                f"({context_reasoning})"
            )
            confidence = 0.35 if selected_intent == "general" else 0.55
        else:
            selected_intent = dominant_intent
            confidence = min(0.95, 0.45 + (dominant_score * 0.15))
            reasoning = (
                f"dominant intent is {selected_intent} from keyword scoring "
                f"(score={dominant_score})"
            )

        agent = self.AGENT_BY_INTENT.get(selected_intent, self.AGENT_BY_INTENT["general"])

        use_files = selected_intent in {"data", "document", "image"} or bool(
            str(context.get("file_extension", "")).strip()
        )
        use_memory = selected_intent in {"general", "research", "code", "document", "data"}

        return RootAgentDecision(
            agent=agent,
            confidence=confidence,
            reasoning=reasoning,
            use_memory=use_memory,
            use_files=use_files,
        )
