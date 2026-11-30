"""The special functions against closed forms computed with exact fractions."""

import unittest
from fractions import Fraction
from math import asin, comb, nextafter, pi, sqrt
from pathlib import Path

from beta_binomial.special import binomial_pmf, incomplete_beta, inverse_incomplete_beta

SHARED_CASES = (
    Path(__file__).resolve().parents[4]
    / "probability-and-statistics"
    / "binomial-distribution"
    / "tests"
    / "cases.tsv"
)


def binomial_tail(a: int, b: int, x: Fraction) -> Fraction:
    """For whole a and b, I_x(a, b) = P(Y >= a) for Y ~ B(a + b - 1, x), exactly."""
    n = a + b - 1
    return sum(
        (comb(n, j) * x**j * (1 - x) ** (n - j) for j in range(a, n + 1)), Fraction(0)
    )


class IncompleteBeta(unittest.TestCase):
    def test_whole_parameters_match_the_binomial_tail_exactly(self) -> None:
        for a in (1, 2, 3, 7, 15, 30):
            for b in (1, 2, 5, 13, 30):
                for text in ("0.001", "0.1", "0.37", "0.5", "0.9", "0.999"):
                    want = float(binomial_tail(a, b, Fraction(text)))
                    got = incomplete_beta(float(text), a, b)
                    self.assertAlmostEqual(
                        got, want, delta=1e-13 + 1e-12 * want, msg=f"{a} {b} {text}"
                    )

    def test_half_parameters_match_the_arcsine_law(self) -> None:
        for x in (0.01, 0.2, 0.5, 0.75, 0.99):
            self.assertAlmostEqual(
                incomplete_beta(x, 0.5, 0.5), 2 / pi * asin(sqrt(x)), delta=1e-13
            )

    def test_symmetry_and_the_ends(self) -> None:
        for a, b, x in ((2.5, 7.0, 0.3), (40.0, 3.5, 0.8), (0.7, 0.4, 0.6)):
            self.assertAlmostEqual(
                incomplete_beta(x, a, b), 1 - incomplete_beta(1 - x, b, a), delta=1e-13
            )
        self.assertEqual(incomplete_beta(0.0, 2, 3), 0.0)
        self.assertEqual(incomplete_beta(1.0, 2, 3), 1.0)
        with self.assertRaises(ValueError):
            incomplete_beta(0.5, 0, 1)

    def test_the_inverse_is_as_close_as_a_double_can_be(self) -> None:
        """q lies between I at the double just below x and I at the double just above it."""
        for a, b in ((1, 1), (0.5, 0.5), (17, 13), (2, 300), (500, 480)):
            for q in (1e-6, 0.025, 0.5, 0.975, 1 - 1e-6):
                x = inverse_incomplete_beta(q, a, b)
                below = incomplete_beta(nextafter(x, 0.0), a, b)
                above = incomplete_beta(nextafter(x, 1.0), a, b)
                self.assertLessEqual(below, q + 1e-15, msg=f"{a} {b} {q}")
                self.assertGreaterEqual(above, q - 1e-15, msg=f"{a} {b} {q}")
                self.assertAlmostEqual(
                    incomplete_beta(x, a, b), q, delta=1e-10, msg=f"{a} {b} {q}"
                )
        self.assertEqual(inverse_incomplete_beta(0.0, 3, 4), 0.0)
        self.assertEqual(inverse_incomplete_beta(1.0, 3, 4), 1.0)


class Likelihood(unittest.TestCase):
    def test_the_binomial_likelihood_gives_the_shared_cases_of_the_calculator(
        self,
    ) -> None:
        """The same P(X = x) as the C, Fortran and web calculators check in cases.tsv."""
        rows = [
            line.split("\t")
            for line in SHARED_CASES.read_text(encoding="utf-8").splitlines()
            if line and not line.startswith(("#", "name\t"))
        ]
        self.assertEqual(len(rows), 13)
        for name, n, x, p, exactly, *_ in rows:
            want = float(exactly)
            got = binomial_pmf(int(n), int(x), float(p))
            self.assertAlmostEqual(got, want, delta=1e-12 * want, msg=name)

    def test_outside_the_support_the_likelihood_is_zero(self) -> None:
        self.assertEqual(binomial_pmf(5, 6, 0.5), 0.0)
        self.assertEqual(binomial_pmf(5, -1, 0.5), 0.0)
        self.assertEqual(binomial_pmf(5, 0, 0.0), 1.0)
        self.assertEqual(binomial_pmf(5, 5, 1.0), 1.0)


if __name__ == "__main__":
    unittest.main()
