from docx import Document
from backend.app.parser.base_parser import BaseParser


class DOCXParser(BaseParser):
    """
    Parser class for parsing docx files.
    """
    async def parse(self, file_path: str) -> str:
        doc = Document(file_path)
        return "\n".join([para.text for para in doc.paragraphs])
