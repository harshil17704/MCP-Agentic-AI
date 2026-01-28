from abc import ABC, abstractmethod


class BaseParser(ABC):
    """
    Abstract Base Parser Class for all the parsers.
    """

    @abstractmethod
    async def parse(self, file_path: str) -> str:
        """
        Extract and return raw text from the file.
        """
        pass
