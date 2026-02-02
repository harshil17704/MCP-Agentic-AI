from transformers import pipeline

from backend.app.core.config import settings

class HuggingFaceSummarizer:
    """
    Free summarization using HuggingFace transformers.
    """

    def __init__(self, model_name: str = settings.SUMMERIZER_MODEL_NAME):
        self.summarizer = pipeline(
            task = "summarization",
            model = model_name,
            tokenizer = model_name
        )

    def summarize(self, text: str, max_length: int = 150, min_length: int = 40) -> str:
        """This is the function used for summarizing the context of user-assistant conversation.

        Args:
            text (str): Conversation Messages.
            max_length (int, optional): Max length of summary. Defaults to 150.
            min_length (int, optional): Min length of summary. Defaults to 40.

        Returns:
            Summary : Generated Summary
        """
        if not text.strip():
            return ""

        result = self.summarizer(text, max_length = max_length,min_length = min_length, do_sample=False)

        return result[0]["summary_text"]
