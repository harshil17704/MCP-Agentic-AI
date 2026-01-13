from core.base_tool import BaseTool
from core.response import ResponseModel

class FileReaderTool(BaseTool):
    """This tool is used to read the content of the specfied file.
    """

    name = 'file_reader'
    description = 'Reads the content of a specified file'
    input_schema = {
        'path': 'string'
    }

    def execute(self, path: str) -> ResponseModel:
        """This function reads the content of the specified file.

        Args:
            path (str): The path of the file to be read.

        Returns:
            ResponseModel: The response model containing the file content or error message.
        """
        try:
            with open(path, 'r') as file:
                content = file.read()
            return ResponseModel.success_response(status=200, tool=self.name, data={"content": content})
        except FileNotFoundError:
            return ResponseModel.error_message(status=404, tool=self.name, message="File not found.")
        except Exception as e:
            return ResponseModel.error_message(status=500, tool=self.name, message=str(e))
