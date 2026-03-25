import re
from difflib import get_close_matches
from typing import Dict, List, Optional

from backend.app.schemas.agent import MentionParseResult


class AgentMentionService:
    """
    Service for parsing and resolving @agent mentions.

    Supports:
    - case-insensitive matching
    - partial matching
    - multiple mentions (last valid wins)
    - malformed mentions with safe fallback suggestions
    """

    MENTION_PATTERN = re.compile(r"(?<!\S)@([A-Za-z0-9_]*)")

    def __init__(self) -> None:
        """
        Initialize mention aliases for supported agents.
        """
        self.alias_to_agent: Dict[str, str] = {
            "general": "general_assistant",
            "generalagent": "general_assistant",
            "general_assistant": "general_assistant",
            "assistant": "general_assistant",
            "research": "research_agent",
            "researchagent": "research_agent",
            "research_agent": "research_agent",
            "code": "code_agent",
            "codeagent": "code_agent",
            "code_agent": "code_agent",
            "data": "data_agent",
            "dataagent": "data_agent",
            "data_agent": "data_agent",
            "document": "document_agent",
            "documentagent": "document_agent",
            "document_agent": "document_agent",
            "image": "image_agent",
            "imageagent": "image_agent",
            "image_agent": "image_agent",
        }
        self.valid_agents = sorted(set(self.alias_to_agent.values()))

    def _normalize(self, raw: str) -> str:
        return raw.strip().lower().replace("-", "_")

    def _resolve_mention(self, mention: str) -> Optional[str]:
        """
        Resolve a mention token to canonical agent name.

        Args:
            mention (str): Mention token without @.

        Returns:
            Optional[str]: Canonical agent name if resolved.
        """
        token = self._normalize(mention)
        if not token:
            return None

        if token in self.alias_to_agent:
            return self.alias_to_agent[token]

        for alias, agent in self.alias_to_agent.items():
            if alias.startswith(token):
                return agent
        return None

    def suggest_agents(self, partial: str, top_k: int = 6) -> List[str]:
        """
        Return top matching agent suggestions for partial mention.

        Args:
            partial (str): Partial mention token.
            top_k (int): Maximum suggestions.

        Returns:
            List[str]: Suggested canonical agent names.
        """
        token = self._normalize(partial)
        if not token:
            return self.valid_agents[:top_k]

        prefix_matches = []
        for alias, agent in self.alias_to_agent.items():
            if alias.startswith(token) and agent not in prefix_matches:
                prefix_matches.append(agent)
        if prefix_matches:
            return prefix_matches[:top_k]

        aliases = list(self.alias_to_agent.keys())
        fuzzy = get_close_matches(token, aliases, n=top_k, cutoff=0.4)
        suggestions = []
        for alias in fuzzy:
            agent = self.alias_to_agent[alias]
            if agent not in suggestions:
                suggestions.append(agent)
        return suggestions[:top_k]

    def parse(self, query: str) -> MentionParseResult:
        """
        Parse mentions from query and return normalized parse result.

        Edge cases:
            - '@' returns suggestions but no forced agent.
            - unknown mentions populate invalid_mentions and suggestions.
            - multiple mentions use the last valid mention.

        Args:
            query (str): Raw input query.

        Returns:
            MentionParseResult: Parsed mention payload.
        """
        raw_query = query or ""
        mentions = self.MENTION_PATTERN.findall(raw_query)

        selected_agent: Optional[str] = None
        suggestions: List[str] = []
        invalid_mentions: List[str] = []

        for mention in mentions:
            resolved = self._resolve_mention(mention=mention)
            if resolved:
                selected_agent = resolved
                continue

            invalid_mentions.append(mention)
            suggestion_batch = self.suggest_agents(partial=mention)
            for suggested in suggestion_batch:
                if suggested not in suggestions:
                    suggestions.append(suggested)

        cleaned_query = self.MENTION_PATTERN.sub("", raw_query)
        cleaned_query = re.sub(r"\s{2,}", " ", cleaned_query).strip()

        return MentionParseResult(
            cleaned_query=cleaned_query,
            mentions=mentions,
            selected_agent=selected_agent,
            suggestions=suggestions[:6],
            invalid_mentions=invalid_mentions,
        )
