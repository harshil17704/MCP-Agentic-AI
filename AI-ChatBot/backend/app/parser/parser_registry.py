from typing import Dict, Type
from backend.app.core.exceptions import AppException
from backend.app.parser.base_parser import BaseParser
from backend.app.parser.pdf_parser import PDFParser
from backend.app.parser.docx_parser import DOCXParser
from backend.app.parser.text_parser import TextParser
from backend.app.parser.image_parser import ImageParser
from backend.app.parser.tabular_parser import TabularParser


class ParserRegistry:
    """
    Maps file extensions to their respective parsers.
    """

    def __init__(self):
        self._parsers: Dict[str, Type[BaseParser]] = {
            "pdf": PDFParser,
            "docx": DOCXParser,
            "txt": TextParser,
            "md": TextParser,
            "py": TextParser,
            "js": TextParser,
            "json": TextParser,
            "html": TextParser,
            "css": TextParser,
            "jpg": ImageParser,
            "jpeg": ImageParser,
            "png": ImageParser,
            "csv": TabularParser,
            "xlsx": TabularParser,
        }

    def get_parser(self, extension: str) -> BaseParser:
        """This is the function for selecting the Parser based on file extension.

        Args:
            extension (str): File Extention

        Returns:
            BaseParser: Base Parser class
        """
        ext = extension.lower()
        if ext not in self._parsers:
            raise AppException(
                status_code=400,
                message=f"No parser available for extension: {ext}"
            )

        return self._parsers[ext]()
