"""Gaussian elimination and the substitutions on small systems whose answers are known exactly."""

import unittest
from fractions import Fraction

import numpy as np

from linear_algebra.elimination import (
    Step,
    back_substitution,
    forward_substitution,
    gaussian_elimination,
)
from linear_algebra.errors import ShapeError, SingularMatrixError


def exact_solve(a: list[list[int]], b: list[int]) -> list[Fraction]:
    """Gauss-Jordan in exact fractions, the answer the floating-point solver is held to."""
    n = len(a)
    rows = [[Fraction(v) for v in row] + [Fraction(b[i])] for i, row in enumerate(a)]
    for k in range(n):
        p = next(i for i in range(k, n) if rows[i][k] != 0)
        rows[k], rows[p] = rows[p], rows[k]
        rows[k] = [v / rows[k][k] for v in rows[k]]
        for i in range(n):
            if i != k:
                rows[i] = [
                    v - rows[i][k] * w for v, w in zip(rows[i], rows[k], strict=True)
                ]
    return [row[n] for row in rows]


class Substitution(unittest.TestCase):
    def test_back_substitution_solves_an_upper_triangular_system(self) -> None:
        u = np.array([[2.0, 1.0, -1.0], [0.0, 3.0, 2.0], [0.0, 0.0, 4.0]])
        x = np.array([1.0, -2.0, 3.0])
        np.testing.assert_allclose(back_substitution(u, u @ x), x, rtol=0, atol=1e-15)

    def test_forward_substitution_with_and_without_the_unit_diagonal(self) -> None:
        lower = np.array([[2.0, 0.0], [3.0, 5.0]])
        x = np.array([4.0, -1.0])
        np.testing.assert_allclose(forward_substitution(lower, lower @ x), x)
        unit = np.array([[7.0, 0.0], [3.0, 9.0]])  # the diagonal is ignored
        np.testing.assert_allclose(
            forward_substitution(unit, [1.0, 5.0], unit_diagonal=True), [1.0, 2.0]
        )

    def test_a_zero_on_the_diagonal_is_refused(self) -> None:
        with self.assertRaises(SingularMatrixError):
            back_substitution(np.array([[1.0, 2.0], [0.0, 0.0]]), np.array([1.0, 1.0]))


class Elimination(unittest.TestCase):
    def test_the_potion_shop_has_the_exact_answer(self) -> None:
        a = [[0, 1, 4], [2, 1, 3], [1, 3, 1]]
        b = [13, 19, 21]
        self.assertEqual(exact_solve(a, b), [4, 5, 2])
        np.testing.assert_allclose(
            gaussian_elimination(a, b), [4, 5, 2], rtol=0, atol=1e-14
        )

    def test_integer_systems_match_exact_fractions(self) -> None:
        rng = np.random.default_rng(7)
        for n in range(1, 7):
            for _ in range(20):
                a = rng.integers(-9, 10, (n, n))
                if round(np.linalg.det(a)) == 0:
                    continue
                b = rng.integers(-9, 10, n)
                want = [float(v) for v in exact_solve(a.tolist(), b.tolist())]
                np.testing.assert_allclose(
                    gaussian_elimination(a, b), want, rtol=1e-9, atol=1e-9
                )

    def test_several_right_sides_are_solved_at_once(self) -> None:
        a = np.array([[4.0, -2.0], [1.0, 1.0]])
        x = np.array([[1.0, 0.0, 2.0], [3.0, -1.0, 5.0]])
        np.testing.assert_allclose(gaussian_elimination(a, a @ x), x, atol=1e-15)

    def test_without_pivoting_a_tiny_pivot_loses_the_answer(self) -> None:
        a = np.array([[1e-20, 1.0], [1.0, 1.0]])
        b = np.array([1.0, 2.0])
        self.assertEqual(gaussian_elimination(a, b, pivoting="none")[0], 0.0)
        np.testing.assert_allclose(gaussian_elimination(a, b), [1.0, 1.0], atol=1e-15)

    def test_a_zero_pivot_without_pivoting_suggests_partial_pivoting(self) -> None:
        with self.assertRaisesRegex(SingularMatrixError, "Partial pivoting"):
            gaussian_elimination([[0, 1], [1, 0]], [1, 2], pivoting="none")
        np.testing.assert_allclose(
            gaussian_elimination([[0, 1], [1, 0]], [1, 2]), [2, 1]
        )

    def test_a_singular_matrix_is_refused(self) -> None:
        with self.assertRaises(SingularMatrixError):
            gaussian_elimination([[1, 2], [2, 4]], [3, 6])
        with self.assertRaises(SingularMatrixError):
            gaussian_elimination([[0, 0], [0, 0]], [0, 0])

    def test_the_trace_records_swaps_and_row_operations(self) -> None:
        trace: list[Step] = []
        gaussian_elimination(
            [[0, 1, 4], [2, 1, 3], [1, 3, 1]], [13, 19, 21], trace=trace
        )
        self.assertEqual(
            [(step.kind, step.column) for step in trace],
            [("swap", 0), ("eliminate", 0), ("swap", 1), ("eliminate", 1)],
        )
        self.assertEqual(trace[0].operations, ("R1 <-> R2",))
        self.assertEqual(trace[1].operations, ("R3 <- R3 - (0.5) R1",))
        last = trace[-1].augmented
        np.testing.assert_allclose(np.tril(last[:, :3], -1), 0.0)

    def test_partial_pivoting_keeps_every_multiplier_within_one(self) -> None:
        rng = np.random.default_rng(11)
        trace: list[Step] = []
        gaussian_elimination(
            rng.standard_normal((8, 8)), rng.standard_normal(8), trace=trace
        )
        for step in trace:
            for operation in step.operations:
                if "<-" in operation and "<->" not in operation:
                    multiplier = float(operation.split("(")[1].split(")")[0])
                    self.assertLessEqual(abs(multiplier), 1.0)

    def test_wrong_shapes_are_refused_with_the_shape(self) -> None:
        with self.assertRaisesRegex(ShapeError, "square"):
            gaussian_elimination(np.ones((2, 3)), [1, 2])
        with self.assertRaisesRegex(ShapeError, "2 rows"):
            gaussian_elimination(np.eye(2), [1, 2, 3])
        with self.assertRaisesRegex(ShapeError, "not a number"):
            gaussian_elimination([[1, np.nan], [0, 1]], [1, 2])
        with self.assertRaisesRegex(ShapeError, "pivoting"):
            gaussian_elimination(np.eye(2), [1, 2], pivoting="full")

    def test_the_input_is_not_changed(self) -> None:
        a = np.array([[0.0, 1.0], [1.0, 1.0]])
        b = np.array([1.0, 2.0])
        gaussian_elimination(a, b)
        np.testing.assert_array_equal(a, [[0.0, 1.0], [1.0, 1.0]])
        np.testing.assert_array_equal(b, [1.0, 2.0])


if __name__ == "__main__":
    unittest.main()
