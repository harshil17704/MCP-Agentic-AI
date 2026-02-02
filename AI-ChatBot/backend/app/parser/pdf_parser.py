import PyPDF2
from backend.app.parser.base_parser import BaseParser


class PDFParser(BaseParser):
    """
    Parser Class for parsing pdf files.
    """
    async def parse(self, file_path: str) -> str:
        text = ""

        with open(file_path, "rb") as file:
            reader = PyPDF2.PdfReader(file)
            for page in reader.pages:
                text += page.extract_text() or ""

        return text
