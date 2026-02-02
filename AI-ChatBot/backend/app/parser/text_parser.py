from backend.app.parser.base_parser import BaseParser


class TextParser(BaseParser):
    """
    Parser class for parsing Text files.
    """
    async def parse(self, file_path: str) -> str:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()
