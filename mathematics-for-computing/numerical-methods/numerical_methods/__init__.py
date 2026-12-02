"""Classic numerical methods from scratch, with the order of convergence of each one measured.

It stands on the linear_algebra package of the folder next to it. Other works import it with both folders on
the path, for example
`PYTHONPATH=<repository>/mathematics-for-computing/numerical-methods:<repository>/mathematics-for-computing/linear-algebra`:

    from numerical_methods import newton, gauss_seidel, rk4
"""

from numerical_methods.errors import (
    CycleError,
    DivergedError,
    InvalidInputError,
    NoSignChangeError,
    NotARootError,
    NotConvergedError,
    NumericalError,
    RepeatedNodeError,
    UndefinedValueError,
    ZeroDerivativeError,
    ZeroDiagonalError,
)
from numerical_methods.interpolation import (
    NewtonPolynomial,
    chebyshev,
    divided_differences,
    equispaced,
    lagrange,
    lagrange_basis,
    lebesgue_constant,
    newton_polynomial,
)
from numerical_methods.linear_systems import (
    Convergence,
    Sweeps,
    convergence,
    dominant_order,
    gauss_seidel,
    is_dominant,
    iteration_matrix,
    spectral_radius,
)
from numerical_methods.ode import Trajectory, adaptive, euler, rk4, solve_fixed
from numerical_methods.quadrature import doubling_estimate, simpson, trapezoid
from numerical_methods.roots import Root, Step, bisection, newton, secant

__all__ = [
    "Convergence",
    "CycleError",
    "DivergedError",
    "InvalidInputError",
    "NewtonPolynomial",
    "NoSignChangeError",
    "NotARootError",
    "NotConvergedError",
    "NumericalError",
    "RepeatedNodeError",
    "Root",
    "Step",
    "Sweeps",
    "Trajectory",
    "UndefinedValueError",
    "ZeroDerivativeError",
    "ZeroDiagonalError",
    "adaptive",
    "bisection",
    "chebyshev",
    "convergence",
    "divided_differences",
    "dominant_order",
    "doubling_estimate",
    "equispaced",
    "euler",
    "gauss_seidel",
    "is_dominant",
    "iteration_matrix",
    "lagrange",
    "lagrange_basis",
    "lebesgue_constant",
    "newton",
    "newton_polynomial",
    "rk4",
    "secant",
    "simpson",
    "solve_fixed",
    "spectral_radius",
    "trapezoid",
]
