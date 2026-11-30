"""The errors of the package, each a ValueError that says what was wrong and what to try instead."""


class LinearAlgebraError(ValueError):
    """Base of the errors raised by the routines of this package."""


class ShapeError(LinearAlgebraError):
    """The arrays do not have the shapes the routine needs."""


class SingularMatrixError(LinearAlgebraError):
    """A pivot is exactly zero, so the matrix has no inverse."""


class NotPositiveDefiniteError(LinearAlgebraError):
    """Cholesky met a pivot that is not positive: the matrix is not symmetric positive definite."""


class RankDeficientError(LinearAlgebraError):
    """The columns of the least-squares matrix are dependent, up to rounding."""


class NotConvergedError(LinearAlgebraError):
    """An iteration did not meet its tolerance within the allowed number of steps."""

    def __init__(self, message: str, result: object) -> None:
        super().__init__(message)
        self.result = result
