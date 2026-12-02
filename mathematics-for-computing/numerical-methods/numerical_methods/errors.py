"""The errors of the package, each a ValueError that says what was wrong and what to try instead."""


class NumericalError(ValueError):
    """Base of the errors raised by the routines of this package."""


class InvalidInputError(NumericalError):
    """An argument the method cannot work with: a tolerance, a number of steps, the shape of an array."""


class NoSignChangeError(NumericalError):
    """Bisection was given an interval at whose ends the function has the same sign."""


class NotARootError(NumericalError):
    """Bisection closed in on a change of sign where the function does not cross zero: a pole or a jump."""


class ZeroDerivativeError(NumericalError):
    """Newton met a horizontal tangent, or the secant method a horizontal secant: the next step is undefined."""


class UndefinedValueError(NumericalError):
    """The function has no finite value at a point where the method needs one."""


class ZeroDiagonalError(NumericalError):
    """Gauss-Seidel divides by each entry of the diagonal, and one of them is zero."""


class RepeatedNodeError(NumericalError):
    """Two interpolation nodes are equal, so no polynomial, or more than one, passes through the points."""


class NotConvergedError(NumericalError):
    """An iteration did not meet its tolerance within the allowed steps; `result` holds where it stopped."""

    def __init__(self, message: str, result: object = None) -> None:
        super().__init__(message)
        self.result = result


class CycleError(NotConvergedError):
    """Newton came back to a point it had already visited, so it would repeat the same steps for ever."""


class DivergedError(NotConvergedError):
    """The values of an iteration grew without bound."""
