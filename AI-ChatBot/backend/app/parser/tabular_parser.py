import pandas as pd
from backend.app.parser.base_parser import BaseParser


class TabularParser(BaseParser):
    """
    Parser class for parsing csv and xlsx files.
    """
    async def parse(self, file_path: str) -> str:
        if file_path.endswith(".csv"):
            df = pd.read_csv(file_path)
        else:
            df = pd.read_excel(file_path)

        return df.to_string(index=False)
