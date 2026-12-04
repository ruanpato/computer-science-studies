"""Kernels: the product of two samples after a map that is never computed."""

from dataclasses import dataclass
from itertools import combinations_with_replacement
from math import comb, factorial

import numpy as np

NAMES = ("linear", "poly", "rbf")


def scale_gamma(X: np.ndarray) -> float:
    """1 / (d Var(X)), the gamma="scale" of scikit-learn: the products of the kernel are then of the size of 1,
    whatever the units are. The variance is over every number of X."""
    variance = float(np.var(X))
    return 1.0 / (X.shape[1] * variance) if variance > 0 else 1.0


@dataclass(frozen=True)
class Kernel:
    """linear: x.z    poly: (gamma x.z + coef0)^degree    rbf: exp(-gamma |x - z|^2)

    With gamma > 0, coef0 >= 0 and a whole degree, the matrix of any samples is positive semidefinite, which is what
    makes the dual problem concave.
    """

    name: str = "linear"
    gamma: float = 1.0
    degree: int = 3
    coef0: float = 1.0

    def __post_init__(self) -> None:
        if self.name not in NAMES:
            raise ValueError(
                f"the kernel must be one of {', '.join(NAMES)}, not {self.name!r}"
            )
        if not self.gamma > 0:
            raise ValueError(f"gamma must be positive, not {self.gamma}")
        if self.degree < 1 or self.degree != int(self.degree):
            raise ValueError(
                f"the degree must be a whole number from 1 up, not {self.degree}"
            )
        if self.coef0 < 0:
            raise ValueError(
                f"coef0 must be 0 or more, not {self.coef0}: below 0 the kernel may not be a product"
            )

    def __call__(self, X: np.ndarray, Z: np.ndarray) -> np.ndarray:
        """The matrix of K(x, z), one row per row of X and one column per row of Z."""
        products = X @ Z.T
        if self.name == "linear":
            return products
        if self.name == "poly":
            return (self.gamma * products + self.coef0) ** self.degree
        squares = (X**2).sum(axis=1)[:, None] + (Z**2).sum(axis=1)[None, :]
        return np.exp(-self.gamma * np.maximum(squares - 2.0 * products, 0.0))

    def __str__(self) -> str:
        if self.name == "poly":
            return f"poly, degree {self.degree}, gamma {self.gamma:.4g}, coef0 {self.coef0:g}"
        return "linear" if self.name == "linear" else f"rbf, gamma {self.gamma:.4g}"


def polynomial_features(
    X: np.ndarray, degree: int, gamma: float, coef0: float
) -> np.ndarray:
    """The map behind the polynomial kernel, written out: the products of the rows of this matrix are K.

    By the multinomial theorem, (gamma x.z + c)^p is the sum, over the exponents e_1 + ... + e_d = k <= p, of
    c^(p-k) gamma^k C(p, k) k! / (e_1! ... e_d!) times the monomials of x and of z. Each column is one monomial with
    the square root of its number; there are C(d + p, p) of them, which is why the kernel is better.
    """
    n, d = X.shape
    columns = []
    for k in range(degree + 1):
        for chosen in combinations_with_replacement(range(d), k):
            exponents = np.bincount(chosen, minlength=d) if k else np.zeros(d, int)
            ways = factorial(k)
            for e in exponents:
                ways //= factorial(int(e))
            weight = coef0 ** (degree - k) * gamma**k * comb(degree, k) * ways
            columns.append(np.sqrt(weight) * np.prod(X**exponents, axis=1))
    return np.column_stack(columns).reshape(n, -1)
