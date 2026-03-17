from typing import Optional
from backend.app.core.config import settings

class FormatResolver:
    """
    Determines output file format based on user message and conversation context.
    """

    def resolve(self, user_message : str, conversation_summary : Optional[str] = None):
        """This is the function for resolving output format.

        Args:
            user_message (str): User Input Message
            conversation_summary (Optional[str], optional): Conversation Summary if present. Defaults to None.
        """
        if not user_message:
            return settings.DEFAULT_FORMAT

        message = user_message.lower()

        for fmt, keywords in settings.EXPLICIT_KEYWORDS.items():
            for keyword in keywords:
                if keyword in message:
                    return fmt

        for intent, fmt in settings.INTENT_KEYWORDS.items():
            if intent in message:
                return fmt

        if conversation_summary:
            summary = conversation_summary.lower()

            if "report" in summary:
                return "pdf"
            if "documentation" in summary:
                return "md"
            if "data" in summary:
                return "json"

        return settings.DEFAULT_FORMAT
