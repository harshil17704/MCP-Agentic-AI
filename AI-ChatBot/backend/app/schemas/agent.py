from typing import Any, Dict, List, Optional

from pydantic import field_validator
from sqlmodel import Field, SQLModel


class AgentQueryRequest(SQLModel):
    """
    Request schema for agent query endpoint.
    """

    query: str
    context: Dict[str, Any] = Field(default_factory=dict)

    @field_validator("query")
    @classmethod
    def validate_query(cls, value: str) -> str:
        """
        Validate query is not empty.

        Args:
            value (str): Raw query value.

        Returns:
            str: Trimmed query value.
        """
        trimmed = value.strip()
        if not trimmed:
            raise ValueError("Query cannot be empty.")
        return trimmed


class RootAgentDecision(SQLModel):
    """
    Structured root-agent decision payload.

    Attributes:
        agent (str): Selected agent name.
        confidence (float): Confidence score in [0, 1].
        reasoning (str): Short selection rationale.
        use_memory (bool): Whether memory tools should be used.
        use_files (bool): Whether file/vector tools should be used.
    """

    agent: str
    confidence: float
    reasoning: str
    use_memory: bool = True
    use_files: bool = False


class AgentStatus(SQLModel):
    """
    Runtime status metadata for observability and UI.

    Attributes:
        active_agent (str): Active agent used for the request.
        status (str): processing/completed/failed.
        steps (List[str]): Execution step trace.
    """

    active_agent: str
    status: str
    steps: List[str] = Field(default_factory=list)


class MentionParseResult(SQLModel):
    """
    Parsed @mention information.

    Attributes:
        cleaned_query (str): Query with @mentions removed.
        mentions (List[str]): Mention tokens discovered in order.
        selected_agent (Optional[str]): Resolved agent from last valid mention.
        suggestions (List[str]): Suggested agent names for invalid/partial mention.
        invalid_mentions (List[str]): Mentions that did not resolve to valid agent.
    """

    cleaned_query: str
    mentions: List[str] = Field(default_factory=list)
    selected_agent: Optional[str] = None
    suggestions: List[str] = Field(default_factory=list)
    invalid_mentions: List[str] = Field(default_factory=list)
