import json
import csv
import io
from typing import Tuple


class OutputValidator:
    """
    This is the validator class used to validate generated content based on output format.
    """

    @staticmethod
    def validate(format: str, content: str) -> Tuple[bool, str | None]:
        """This is the fucntion used to validate the generated file format.

        Args:
            format (str): File Format (Extention)
            content (str): Generated File Content

        Returns:
            Tuple[bool, str | None]:
                - (True, None) if valid
                - (False, reason) if invalid
        """
        print(content)
        
        if not content or not content.strip():
            return False, "Empty output"

        try:
            if format == "json":
                return OutputValidator._validate_json(content)

            if format == "csv":
                return OutputValidator._validate_csv(content)

            if format == "md":
                return OutputValidator._validate_markdown(content)

            if format == "txt":
                return OutputValidator._validate_text(content)

            if format == "pdf":
                return OutputValidator._validate_pdf_source(content)

            return False, f"Unsupported format: {format}"

        except Exception as exc:
            return False, str(exc)


    # Helper Functions

    @staticmethod
    def _validate_json(content: str) -> Tuple[bool, str | None]:
        """This is the function used to validate the json file.

        Args:
            content (str): Generated Content
        """
        try:
            parsed = json.loads(content)
            if not isinstance(parsed, dict):
                return False, "JSON root must be an object"
            return True, None
        except json.JSONDecodeError as e:
            return False, f"Invalid JSON: {str(e)}"

    @staticmethod
    def _validate_csv(content: str) -> Tuple[bool, str | None]:
        """This is the function used to validate the csv file.

        Args:
            content (str): Generated Content
        """
        reader = csv.reader(io.StringIO(content))
        rows = list(reader)

        if len(rows) < 2:
            return False, "CSV must contain header and at least one data row"

        header_length = len(rows[0])
        if header_length == 0:
            return False, "CSV header is empty"

        for idx, row in enumerate(rows[1:], start=2):
            if len(row) != header_length:
                return False, f"Row {idx} has inconsistent column count"

        return True, None

    @staticmethod
    def _validate_markdown(content: str) -> Tuple[bool, str | None]:
        """This is the function used to validate the markdown file.

        Args:
            content (str): Generated Content
        """

        if "#" not in content and "-" not in content:
            return False, "Markdown appears unstructured"
        return True, None

    @staticmethod
    def _validate_text(content: str) -> Tuple[bool, str | None]:
        """This is the function used to validate the text file.

        Args:
            content (str): Generated Content
        """
        if len(content.strip()) < 10:
            return False, "Text content too short"
        return True, None

    @staticmethod
    def _validate_pdf_source(content: str) -> Tuple[bool, str | None]:
        """This is the function used to validate the pdf files.

        Args:
            content (str): Generated Content
        """
        if len(content.strip()) < 20:
            return False, "PDF content too short"
        return True, None
