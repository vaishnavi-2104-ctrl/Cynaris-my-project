"""
Calculator tool — safe mathematical expression evaluator.
Uses ast.literal_eval + a whitelist approach; never executes arbitrary code.
"""

import ast
import operator
import math
from .base_tool import BaseTool

SAFE_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
    ast.FloorDiv: operator.floordiv,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}

SAFE_FUNCTIONS = {
    "abs": abs, "round": round, "min": min, "max": max,
    "sqrt": math.sqrt, "log": math.log, "log10": math.log10,
    "sin": math.sin, "cos": math.cos, "tan": math.tan,
    "pi": math.pi, "e": math.e, "ceil": math.ceil, "floor": math.floor,
}


def _safe_eval(node):
    """Recursively evaluate an AST node using only safe operations."""
    if isinstance(node, ast.Expression):
        return _safe_eval(node.body)
    elif isinstance(node, ast.Constant):
        return node.value
    elif isinstance(node, ast.Name):
        if node.id in SAFE_FUNCTIONS:
            return SAFE_FUNCTIONS[node.id]
        raise ValueError(f"Unknown name: '{node.id}'")
    elif isinstance(node, ast.BinOp):
        op_type = type(node.op)
        if op_type not in SAFE_OPERATORS:
            raise ValueError(f"Unsupported operator: {op_type.__name__}")
        left = _safe_eval(node.left)
        right = _safe_eval(node.right)
        return SAFE_OPERATORS[op_type](left, right)
    elif isinstance(node, ast.UnaryOp):
        op_type = type(node.op)
        if op_type not in SAFE_OPERATORS:
            raise ValueError(f"Unsupported unary operator: {op_type.__name__}")
        operand = _safe_eval(node.operand)
        return SAFE_OPERATORS[op_type](operand)
    elif isinstance(node, ast.Call):
        func = _safe_eval(node.func)
        if not callable(func):
            raise ValueError("Not a callable")
        args = [_safe_eval(a) for a in node.args]
        return func(*args)
    else:
        raise ValueError(f"Unsupported expression type: {type(node).__name__}")


class CalculatorTool(BaseTool):
    name = "calculator"
    description = (
        "Perform safe mathematical calculations. "
        "Supports basic arithmetic, powers, sqrt, log, sin, cos, tan, pi, e."
    )
    parameters_schema = {
        "type": "object",
        "properties": {
            "expression": {
                "type": "string",
                "description": "Mathematical expression to evaluate, e.g. '2 + 2' or 'sqrt(16)'",
            }
        },
        "required": ["expression"],
    }

    def execute(self, expression: str, **kwargs) -> dict:
        if not expression or not isinstance(expression, str):
            return {"success": False, "result": None, "error": "Expression must be a non-empty string"}

        # Strip whitespace and limit length
        expr = expression.strip()
        if len(expr) > 500:
            return {"success": False, "result": None, "error": "Expression too long"}

        try:
            tree = ast.parse(expr, mode="eval")
            result = _safe_eval(tree)
            # Round floating point results for display
            if isinstance(result, float):
                display = round(result, 10)
            else:
                display = result
            return {
                "success": True,
                "result": display,
                "expression": expr,
                "message": f"{expr} = {display}",
            }
        except ZeroDivisionError:
            return {"success": False, "result": None, "error": "Division by zero"}
        except (ValueError, TypeError) as exc:
            return {"success": False, "result": None, "error": f"Invalid expression: {exc}"}
        except Exception as exc:
            return {"success": False, "result": None, "error": f"Calculation error: {exc}"}
