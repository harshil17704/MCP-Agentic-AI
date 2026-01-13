from core.base_tool import BaseTool
from core.response import ResponseModel

class CalculatorTool(BaseTool):
    """
    This tool performs basic arithmetic operations such as addition, subtraction, multiplication and division.
    """
    name = 'calculator'
    description = 'Performs basic arithmetic operations'
    input_schema = {
        'a': 'number',
        'b': 'number',
        'operation': 'add | subtract | multiply | divide'
    }

    def execute(self, a: float, b: float, operation: str) -> ResponseModel:
        """This function executes the arithmetic operation based on the input parameters.

        Args:
            a (float): The first number.
            b (float): The second number.
            operation (str): The arithmetic operation to be performed.

        Returns:
            ResponseModel: The response model containing the result or error message.
        """
        try:
            if operation == 'add':
                result = a + b
            elif operation == 'subtract':
                result = a - b
            elif operation == 'multiply':
                result = a * b
            elif operation == 'divide':
                if b == 0:
                    return ResponseModel.error_message(status=400, tool=self.name, message="Division by zero is not allowed.")
                result = a / b
            else:
                return ResponseModel.error_message(status=400, tool=self.name, message="Invalid operation specified.")

            return ResponseModel.success_response(status=200, tool=self.name, data={"result": result})

        except Exception as e:
            return ResponseModel.error_message(status=500, tool=self.name, message=str(e))
