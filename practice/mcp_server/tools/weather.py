from core.base_tool import BaseTool
from core.response import ResponseModel

class WeatherTool(BaseTool):
    """This tool provides weather information for a given location.
    """
    name = 'weather'
    description = 'Provides weather information for a given location'
    input_schema = {
        'location': 'string'
    }

    def execute(self, location: str) -> ResponseModel:
        """This function fetches the weather information for the specified location.

        Args:
            location (str): The location for which weather information is to be fetched.

        Returns:
            ResponseModel: The response model containing the weather information or error message.
        """
        try:
            data = {
                "location": location,
                "temperature": "25°C",
                "condition": "Sunny",
                "humidity": "60%"
            }
            return ResponseModel.success_response(status=200, tool=self.name, data=data)
        except Exception as e:
            return ResponseModel.error_message(status=500, tool=self.name, message=str(e))
