"""Computational linear algebra from scratch, on NumPy arrays.

NumPy holds the arrays and does the vector arithmetic (slices, `@`, `outer`); every algorithm of
`numpy.linalg` used here is written in this package, and NumPy serves as the reference in the tests.

Other works import it with this folder on the path, for example
`PYTHONPATH=<repository>/mathematics-for-computing/linear-algebra`:

    from linear_algebra import lstsq_qr, solve, symmetric_eigenpairs
"""

from linear_algebra.cholesky import cholesky, cholesky_solve
from linear_algebra.conditioning import (
    condition_number,
    hilbert,
    lauchli,
    norm_1,
    norm_inf,
)
from linear_algebra.eigen import (
    EigenPair,
    inverse_iteration,
    power_method,
    symmetric_eigenpairs,
)
from linear_algebra.elimination import (
    back_substitution,
    forward_substitution,
    gaussian_elimination,
)
from linear_algebra.errors import (
    LinearAlgebraError,
    NotConvergedError,
    NotPositiveDefiniteError,
    RankDeficientError,
    ShapeError,
    SingularMatrixError,
)
from linear_algebra.least_squares import (
    evaluate_polynomial,
    fit_polynomial,
    lstsq_normal,
    lstsq_qr,
    vandermonde,
)
from linear_algebra.lu import LU, determinant, inverse, lu_decompose, solve
from linear_algebra.qr import QR, qr_decompose

__all__ = [
    "LU",
    "QR",
    "EigenPair",
    "LinearAlgebraError",
    "NotConvergedError",
    "NotPositiveDefiniteError",
    "RankDeficientError",
    "ShapeError",
    "SingularMatrixError",
    "back_substitution",
    "cholesky",
    "cholesky_solve",
    "condition_number",
    "determinant",
    "evaluate_polynomial",
    "fit_polynomial",
    "forward_substitution",
    "gaussian_elimination",
    "hilbert",
    "inverse",
    "inverse_iteration",
    "lauchli",
    "lstsq_normal",
    "lstsq_qr",
    "lu_decompose",
    "norm_1",
    "norm_inf",
    "power_method",
    "qr_decompose",
    "solve",
    "symmetric_eigenpairs",
    "vandermonde",
]
