import ast
import operator
import math

# Allowed binary operators
_ALLOWED_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
}

# Allowed unary operators
_ALLOWED_UNARY_OPERATORS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}

# Allowed named constants
_ALLOWED_NAMES = {
    "pi": math.pi,
    "e": math.e,
}

# Allowed simple functions (1-arg, except log which is handled specially)
_ALLOWED_FUNCTIONS = {
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "log": math.log,      # natural log when used as log(x)
    "sqrt": math.sqrt,
    "exp": math.exp,
    "log10": math.log10,  # base-10 log
}


class CalculatorError(Exception):
    """Custom exception for calculator errors."""
    pass


def _eval_ast(node):
    """Recursively evaluate an AST node representing an expression."""
    if isinstance(node, ast.Expression):
        return _eval_ast(node.body)

    # numbers: Python 3.8+ uses ast.Constant
    if isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float)):
            return node.value
        raise CalculatorError("Only numeric constants are allowed.")

    # binary operations: a + b, a * b, etc.
    if isinstance(node, ast.BinOp):
        left = _eval_ast(node.left)
        right = _eval_ast(node.right)
        op_type = type(node.op)

        if op_type in _ALLOWED_OPERATORS:
            try:
                return _ALLOWED_OPERATORS[op_type](left, right)
            except ZeroDivisionError:
                raise CalculatorError("Division by zero.")
        raise CalculatorError(f"Operator {op_type.__name__} is not allowed.")

    # unary operations: -x, +x
    if isinstance(node, ast.UnaryOp):
        operand = _eval_ast(node.operand)
        op_type = type(node.op)

        if op_type in _ALLOWED_UNARY_OPERATORS:
            return _ALLOWED_UNARY_OPERATORS[op_type](operand)
        raise CalculatorError(f"Unary operator {op_type.__name__} is not allowed.")

    # named constants like pi, e
    if isinstance(node, ast.Name):
        if node.id in _ALLOWED_NAMES:
            return _ALLOWED_NAMES[node.id]
        raise CalculatorError(f"Unknown identifier: {node.id}")

    # function calls like sin(x), log(x), log2(x), etc.
    if isinstance(node, ast.Call):
        # Only allow simple names like sin, cos, not attributes like module.func
        if not isinstance(node.func, ast.Name):
            raise CalculatorError("Only simple function calls are allowed.")

        func_name = node.func.id
        args = [_eval_ast(arg) for arg in node.args]

        # --- log base N: log2(x), log10(x), log5(x) ---
        if func_name.startswith("log") and func_name[3:].isdigit():
            base = int(func_name[3:])
            if len(args) != 1:
                raise CalculatorError(f"{func_name}(x) expects exactly 1 argument.")
            return math.log(args[0], base)

        # --- regular log(x) or log(x, base) ---
        if func_name == "log":
            if len(args) == 1:
                return math.log(args[0])          # natural log
            if len(args) == 2:
                return math.log(args[0], args[1]) # log base args[1]
            raise CalculatorError("log(x) or log(x, base) expected.")

        # --- other allowed functions ---
        if func_name not in _ALLOWED_FUNCTIONS:
            raise CalculatorError(f"Function '{func_name}' is not allowed.")

        if len(args) != 1:
            raise CalculatorError(f"Function '{func_name}' expects 1 argument.")

        return _ALLOWED_FUNCTIONS[func_name](args[0])

    # anything else (attributes, subscripts, etc.) is not allowed
    raise CalculatorError(f"Unsupported expression element: {type(node).__name__}")


def evaluate_expression(expr: str) -> float:
    """
    Safely evaluate a mathematical expression given as a string.

    Supported:
      - +, -, *, /, ** (power)
      - parentheses
      - unary - and + (e.g. -3, +5)
      - integers and decimals
      - pi, e
      - sin, cos, tan, log, log10, sqrt, exp
      - log2(x), log3(x), etc.
      - log(x, base)

    Raises CalculatorError on invalid input.
    """
    if not isinstance(expr, str):
        raise CalculatorError("Expression must be a string.")

    expr = expr.strip()
    if not expr:
        raise CalculatorError("Empty expression.")

    try:
        parsed = ast.parse(expr, mode="eval")
    except SyntaxError:
        raise CalculatorError("Invalid syntax.")

    return _eval_ast(parsed)