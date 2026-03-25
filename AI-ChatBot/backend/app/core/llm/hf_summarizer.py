from __future__ import annotations

import torch
from transformers import (
    AutoModelForCausalLM,
    AutoModelForSeq2SeqLM,
    AutoTokenizer,
)

from backend.app.core.config import settings


class HuggingFaceSummarizer:
    """
    Free summarization using open-source HuggingFace models.

    This implementation avoids `pipeline(task=...)` so it remains compatible
    across different transformers versions.
    """

    _tokenizer_cache = {}
    _model_cache = {}

    def __init__(self) -> None:
        self.model_name = (settings.SUMMERIZER_MODEL_NAME or "").strip()
        if not self.model_name:
            self.model_name = "google/flan-t5-base"

        lowered = self.model_name.lower()
        self.is_seq2seq = any(
            key in lowered for key in ("t5", "flan", "bart", "pegasus")
        )

        if self.model_name not in self._tokenizer_cache:
            self._tokenizer_cache[self.model_name] = AutoTokenizer.from_pretrained(
                self.model_name
            )

        if self.model_name not in self._model_cache:
            if self.is_seq2seq:
                model = AutoModelForSeq2SeqLM.from_pretrained(self.model_name)
            else:
                model = AutoModelForCausalLM.from_pretrained(self.model_name)
            model.eval()
            self._model_cache[self.model_name] = model

        self.tokenizer = self._tokenizer_cache[self.model_name]
        self.model = self._model_cache[self.model_name]

    def summarize(self, text: str, max_length: int = 150, min_length: int = 40) -> str:
        """
        Summarize input text with a free local/open-source model.
        """
        if not text or not text.strip():
            return ""

        prompt = (
            "Summarize the following conversation clearly while preserving key details:\n\n"
            f"{text}\n\nSummary:"
        )

        inputs = self.tokenizer(
            prompt,
            return_tensors="pt",
            truncation=True,
            max_length=1024,
        )

        with torch.no_grad():
            if self.is_seq2seq:
                output_ids = self.model.generate(
                    **inputs,
                    max_new_tokens=max_length,
                    min_new_tokens=max(10, min_length // 2),
                    num_beams=4,
                    do_sample=False,
                    early_stopping=True,
                )
                summary = self.tokenizer.decode(
                    output_ids[0],
                    skip_special_tokens=True,
                )
                return summary.strip()

            output_ids = self.model.generate(
                **inputs,
                max_new_tokens=max_length,
                do_sample=False,
                eos_token_id=self.tokenizer.eos_token_id,
                pad_token_id=self.tokenizer.eos_token_id,
            )
            generated = self.tokenizer.decode(
                output_ids[0],
                skip_special_tokens=True,
            )
            if "Summary:" in generated:
                return generated.split("Summary:", 1)[-1].strip()
            return generated.strip()
