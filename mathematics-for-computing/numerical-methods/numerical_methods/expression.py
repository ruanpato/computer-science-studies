"""Formulas typed at the terminal, such as "x**3 - 3*x**2 + 1", and their exact derivatives.

The text is parsed by Python's `ast` and only numbers, the names given, + - * / **, and the functions below are
accepted: nothing of it is ever run as Python.
"""

import ast
import operator
from collections.abc import Callable

import numpy as np

from numerical_methods.errors import NumericalError

Value = np.ndarray | np.floating

CONSTANTS = {"pi": np.pi, "e": np.e}
# each function with its derivative
FUNCTIONS: dict[str, tuple[Callable, Callable]] = {
    "sin": (np.sin, np.cos),
    "cos": (np.cos, lambda x: -np.sin(x)),
    "tan": (np.tan, lambda x: 1 / np.cos(x) ** 2),
    "atan": (np.arctan, lambda x: 1 / (1 + x * x)),
    "exp": (np.exp, np.exp),
    "log": (np.log, lambda x: 1 / x),
    "sqrt": (np.sqrt, lambda x: 0.5 / np.sqrt(x)),
    "sinh": (np.sinh, np.cosh),
    "cosh": (np.cosh, np.sinh),
    "tanh": (np.tanh, lambda x: 1 / np.cosh(x) ** 2),
    "abs": (np.abs, np.sign),
}
OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
}


class ExpressionError(NumericalError):
    """The text is not a formula this module reads; the message says which part."""


def _check(node: ast.AST, names: tuple[str, ...], depth: int = 0) -> None:
    if depth > 50:
        raise ExpressionError("The formula is nested too deeply.")
    match node:
        case ast.Constant(value=value) if type(value) in (int, float):
            return
        case ast.Name(id=name):
            if name not in names and name not in CONSTANTS:
                known = ", ".join([*names, *CONSTANTS])
                raise ExpressionError(
                    f"Unknown name '{name}'. This formula may use {known}."
                )
            return
        case ast.BinOp(left=left, op=op, right=right):
            if type(op) is ast.BitXor:
                raise ExpressionError("Write a power as x**2, not x^2.")
            if type(op) in OPERATORS:
                _check(left, names, depth + 1)
                _check(right, names, depth + 1)
                return
        case ast.UnaryOp(op=ast.USub() | ast.UAdd(), operand=operand):
            _check(operand, names, depth + 1)
            return
        case ast.Call(func=ast.Name(id=name), args=[argument], keywords=[]):
            if name not in FUNCTIONS:
                raise ExpressionError(
                    f"Unknown function '{name}'. There are {', '.join(FUNCTIONS)}."
                )
            _check(argument, names, depth + 1)
            return
    raise ExpressionError(
        "Only numbers, variables, + - * / **, parentheses and functions of one argument are read."
    )


class Expression:
    """A formula in the given variables, called with one value, or one array, for each."""

    def __init__(self, text: str, variables: tuple[str, ...] = ("x",)) -> None:
        self.text = text
        self.variables = variables
        try:
            self._tree = ast.parse(text.strip(), mode="eval").body
        except (SyntaxError, ValueError, RecursionError, MemoryError) as error:
            raise ExpressionError(
                f"'{text}' is not a formula. Write it as in Python, for example x**3 - 3*x**2 + 1."
            ) from error
        _check(self._tree, variables)

    def __call__(self, *values: object) -> Value:
        with np.errstate(all="ignore"):
            return self._value(self._tree, self._bind(values))

    def derivative(self, *values: object) -> Value:
        """The exact derivative in the first variable, by the rules of calculus applied to each operation."""
        with np.errstate(all="ignore"):
            return self._slope(self._tree, self._bind(values))

    def _bind(self, values: tuple[object, ...]) -> dict[str, Value]:
        if len(values) != len(self.variables):
            raise ExpressionError(
                f"The formula needs a value for {', '.join(self.variables)}."
            )
        numbers = (
            v if isinstance(v, (np.floating, np.ndarray)) else np.float64(v)
            for v in values
        )
        return dict(zip(self.variables, numbers, strict=True))

    def _value(self, node: ast.AST, names: dict[str, Value]) -> Value:
        match node:
            case ast.Constant(value=value):
                return np.float64(value)
            case ast.Name(id=name):
                return names[name] if name in names else np.float64(CONSTANTS[name])
            case ast.BinOp(left=left, op=op, right=right):
                return OPERATORS[type(op)](
                    self._value(left, names), self._value(right, names)
                )
            case ast.UnaryOp(op=op, operand=operand):
                value = self._value(operand, names)
                return -value if type(op) is ast.USub else value
            case ast.Call(func=ast.Name(id=name), args=[argument]):
                return FUNCTIONS[name][0](self._value(argument, names))
        raise AssertionError("every other node was refused when the text was read")

    def _depends(self, node: ast.AST) -> bool:
        return any(
            isinstance(part, ast.Name) and part.id == self.variables[0]
            for part in ast.walk(node)
        )

    def _slope(self, node: ast.AST, names: dict[str, Value]) -> Value:
        if not self._depends(node):
            return np.float64(0.0)
        match node:
            case ast.Name():
                return np.float64(1.0)
            case ast.UnaryOp(op=op, operand=operand):
                slope = self._slope(operand, names)
                return -slope if type(op) is ast.USub else slope
            case ast.Call(func=ast.Name(id=name), args=[argument]):
                outer = FUNCTIONS[name][1](self._value(argument, names))
                return outer * self._slope(argument, names)
            case ast.BinOp(left=left, op=op, right=right):
                u, v = self._value(left, names), self._value(right, names)
                du, dv = self._slope(left, names), self._slope(right, names)
                match op:
                    case ast.Add():
                        return du + dv
                    case ast.Sub():
                        return du - dv
                    case ast.Mult():
                        return du * v + u * dv
                    case ast.Div():
                        return (du * v - u * dv) / (v * v)
                    case ast.Pow() if not self._depends(right):
                        return v * u ** (v - 1) * du
                    case ast.Pow():
                        return u**v * (dv * np.log(u) + v * du / u)
        raise AssertionError("every other node was refused when the text was read")
