from pydantic_ai import FunctionToolset

math_toolset = FunctionToolset()

@math_toolset.tool_plain
def add(a: float, b: float) -> float:
    """Add two numbers."""
    return a + b

@math_toolset.tool_plain
def multiply(a: float, b: float) -> float:
    """Multiply two numbers."""
    return a * b

@math_toolset.tool_plain
def substract(a: float, b: float) -> float:
    """Subtract two numbers."""
    return a - b

@math_toolset.tool_plain
def divide(a: float, b: float) -> float:
    """Divide two numbers."""
    return a / b