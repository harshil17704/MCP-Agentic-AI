from transformers import pipeline

from backend.app.core.config import settings

# class HuggingFaceSummarizer:
#     """
#     Free summarization using HuggingFace transformers.
#     """

#     def __init__(self, model_name: str = settings.SUMMERIZER_MODEL_NAME):
#         self.summarizer = pipeline("any-to-any",
#             model = model_name,
#             tokenizer = model_name
#         )

#     def summarize(self, text: str, max_length: int = 150, min_length: int = 40) -> str:
#         """This is the function used for summarizing the context of user-assistant conversation.

#         Args:
#             text (str): Conversation Messages.
#             max_length (int, optional): Max length of summary. Defaults to 150.
#             min_length (int, optional): Min length of summary. Defaults to 40.

#         Returns:
#             Summary : Generated Summary
#         """
#         if not text.strip():
#             return ""

#         result = self.summarizer(text, max_length = max_length,min_length = min_length, do_sample=False)

#         return result[0]["summary_text"]

class HuggingFaceSummarizer:
    """
    Free summarization using HuggingFace transformers.
    """

    def __init__(self):
        self.summarizer = pipeline(
            task="text-generation",
            model=settings.SUMMERIZER_MODEL_NAME,
            tokenizer=settings.SUMMERIZER_MODEL_NAME
        )

    def summarize(self, text: str, max_length: int = 150, min_length: int = 40) -> str:
        """This is the function used for summarizing the context of user-assistant conversation.
        """
        if not text.strip():
            return ""

        prompt = (
            f"Summarize the following conversation in at least {min_length} words "
            f"and no more than {max_length} words, preserving key details:\n\n"
            f"{text}\n\nSummary:"
        )

        result = self.summarizer(
            prompt,
            max_new_tokens=max_length,
            do_sample=False
        )
        
        return result[0]["generated_text"].strip()
