def build_memory_extraction_prompt(summary: str) -> str:
    """
    This is the function providing prompt for extracting long-term memories from conversation summary.
    """

    return f"""
            You are extracting LONG-TERM USER MEMORY.

            From the summary below, extract ONLY information that should be remembered
            across future conversations.

            Rules:
            - Extract user preferences, stable facts, goals, corrections.
            - Ignore greetings, chit-chat, temporary context.
            - Write each memory as a single, clear sentence.
            - Classify each memory.

            Return JSON only in the following format:

            [
            {{
                "memory_type": "preference | fact | summary | correction",
                "content": "..."
            }}
            ]

            SUMMARY:
            {summary}
            """
