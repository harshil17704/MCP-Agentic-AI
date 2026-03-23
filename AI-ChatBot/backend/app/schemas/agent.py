from typing import Any, Dict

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
