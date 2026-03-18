from typing import List, Dict


class TokenCounter:
    """
    Model-agnostic token counter.
    Uses safe approximation suitable for free / open-source LLMs.
    Rule: ~4 characters = 1 token (conservative).
    """

    def __init__(self, chars_per_token: int = 4):
        self.chars_per_token = chars_per_token

    def count_tokens(self, text: str) -> int:
        """
        Approximate token count for a single text string.
        """
        if not text:
            return 0

        return max(1, len(text) // self.chars_per_token)

    def count_message(self, role: str, content: str) -> int:
        """
        Count tokens for a single chat message.
        """
        return (
            self.count_tokens(role) +
            self.count_tokens(content)
        )

    def count_messages(self, messages: List[Dict[str, str]]) -> int:
        """
        Count tokens for list of messages.
        """
        total_tokens = 0

        for message in messages:
            total_tokens += self.count_message(
                role=getattr(message, "role", ""),
                content=getattr(message, "content", "")
            )

        return total_tokens
