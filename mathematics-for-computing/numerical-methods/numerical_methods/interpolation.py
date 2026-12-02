"""The polynomial of degree at most n - 1 through n points, in the Lagrange form and in the Newton form."""

from dataclasses import dataclass

import numpy as np

from numerical_methods.errors import InvalidInputError, RepeatedNodeError


def _points(nodes: object, values: object = None) -> tuple[np.ndarray, np.ndarray]:
    """Float copies of the nodes and the values, checked: same length, finite, no node twice."""
    x = np.array(nodes, dtype=float)
    y = np.zeros_like(x) if values is None else np.array(values, dtype=float)
    if x.ndim != 1 or x.size == 0 or x.shape != y.shape:
        raise InvalidInputError(
            f"Interpolation needs a list of nodes and as many values, not shapes {x.shape} and {y.shape}."
        )
    if not (np.all(np.isfinite(x)) and np.all(np.isfinite(y))):
        raise InvalidInputError("The nodes and the values must be finite numbers.")
    order = np.argsort(x, kind="stable")
    equal = np.flatnonzero(np.diff(x[order]) == 0)
    if equal.size:
        first, second = sorted(order[equal[0] : equal[0] + 2])
        raise RepeatedNodeError(
            f"Nodes {first + 1} and {second + 1} are both {x[first]:g}. Each x may appear once; remove one, or "
            "fit a curve by least squares when the same x was measured twice."
        )
    return x, y


def lagrange_basis(nodes: object, t: object) -> np.ndarray:
    """l_i(t) = product over j != i of (t - x_j) / (x_i - x_j): one row per t, one column per node.

    Each l_i is 1 at its own node and 0 at the others.
    """
    x, _ = _points(nodes)
    points = np.atleast_1d(np.asarray(t, dtype=float))
    basis = np.ones((len(points), len(x)))
    for i in range(len(x)):
        for j in range(len(x)):
            if j != i:
                basis[:, i] *= (points - x[j]) / (x[i] - x[j])
    return basis


def lagrange(nodes: object, values: object, t: object) -> np.ndarray:
    """p(t) = sum of y_i l_i(t): nothing to prepare, and O(n^2) operations for each t."""
    _, y = _points(nodes, values)
    return lagrange_basis(nodes, t) @ y


def lebesgue_constant(nodes: object, points: object) -> float:
    """The largest sum of |l_i(t)| over the points: by how much the polynomial can amplify errors in the values."""
    return float(np.max(np.sum(np.abs(lagrange_basis(nodes, points)), axis=1)))


def divided_differences(nodes: object, values: object) -> np.ndarray:
    """The table of divided differences: row i, column k holds f[x_i, ..., x_(i+k)], and nan where there is none.

    f[x_i] = y_i, and f[x_i, ..., x_j] = (f[x_(i+1), ..., x_j] - f[x_i, ..., x_(j-1)]) / (x_j - x_i).
    """
    x, y = _points(nodes, values)
    n = len(x)
    table = np.full((n, n), np.nan)
    table[:, 0] = y
    for k in range(1, n):
        table[: n - k, k] = (table[1 : n - k + 1, k - 1] - table[: n - k, k - 1]) / (
            x[k:] - x[: n - k]
        )
    return table


@dataclass(frozen=True)
class NewtonPolynomial:
    """p(t) = c_0 + c_1 (t - x_0) + c_2 (t - x_0)(t - x_1) + ..., evaluated from the inside out in O(n)."""

    nodes: np.ndarray
    coefficients: np.ndarray

    def __call__(self, t: object) -> np.ndarray:
        points = np.asarray(t, dtype=float)
        total = np.full_like(points, self.coefficients[-1])
        for node, coefficient in zip(
            self.nodes[-2::-1], self.coefficients[-2::-1], strict=True
        ):
            total = total * (points - node) + coefficient
        return total

    def add(self, node: float, value: float) -> "NewtonPolynomial":
        """The polynomial through one more point: one more coefficient, and the others do not change."""
        nodes, _ = _points([*self.nodes, node])
        missing = value - float(self(node))
        coefficient = missing / float(np.prod(node - self.nodes))
        return NewtonPolynomial(nodes, np.append(self.coefficients, coefficient))


def newton_polynomial(nodes: object, values: object) -> NewtonPolynomial:
    x, _ = _points(nodes, values)
    return NewtonPolynomial(x, divided_differences(nodes, values)[0].copy())


def equispaced(a: float, b: float, n: int) -> np.ndarray:
    """n equally spaced nodes, both ends included."""
    return np.linspace(a, b, n)


def chebyshev(a: float, b: float, n: int) -> np.ndarray:
    """The n roots of the Chebyshev polynomial T_n, moved to [a, b]: crowded near the ends, which they leave out."""
    angles = (2 * np.arange(n, 0, -1) - 1) * np.pi / (2 * n)
    return (a + b) / 2 + (b - a) / 2 * np.cos(angles)
