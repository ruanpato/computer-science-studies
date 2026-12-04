"""Sequential minimal optimisation, against an exact solver and in the corners where it could go wrong."""

import unittest
from fractions import Fraction
from itertools import product

import numpy as np

from svm.data import DATASETS, PLANE, Standardiser, load
from svm.machine import KernelSVM
from svm.objective import certificate, signs
from svm.smo import pair_step, solve


def eliminate(A: list[list[Fraction]], b: list[Fraction]) -> list[Fraction] | None:
    """Solve A x = b with fractions, or None when A is singular."""
    rows = [[*line, value] for line, value in zip(A, b, strict=True)]
    for c in range(len(rows)):
        pivot = next((r for r in range(c, len(rows)) if rows[r][c] != 0), None)
        if pivot is None:
            return None
        rows[c], rows[pivot] = rows[pivot], rows[c]
        rows[c] = [v / rows[c][c] for v in rows[c]]
        for r in range(len(rows)):
            if r != c and rows[r][c]:
                factor = rows[r][c]
                rows[r] = [
                    v - factor * p for v, p in zip(rows[r], rows[c], strict=True)
                ]
    return [line[-1] for line in rows]


def exact_value(X: list[tuple[int, int]], s: list[int], C: Fraction) -> Fraction:
    """The value of the linear problem with rational numbers, by trying every way to put each alpha at 0, at C or
    between them. Each way gives a system of linear equations, and the one whose answer breaks no condition is optimal:
    the problem is convex, so the conditions are enough."""
    n = len(s)
    K = [[Fraction(a[0] * b[0] + a[1] * b[1]) for b in X] for a in X]
    for state in product((0, 1, 2), repeat=n):  # 0: alpha = 0; 1: alpha = C; 2: free
        free = [i for i in range(n) if state[i] == 2]
        beta = [C * s[i] if state[i] == 1 else Fraction(0) for i in range(n)]
        fixed = sum(beta)
        if free:
            A = [[K[i][j] for j in free] + [Fraction(1)] for i in free]
            A.append([Fraction(1)] * len(free) + [Fraction(0)])
            right = [
                s[i] - sum(K[i][j] * beta[j] for j in range(n) if state[j] == 1)
                for i in free
            ]
            found = eliminate(A, [*right, -fixed])
            if found is None:
                continue
            for i, value in zip(free, found, strict=False):
                beta[i] = value
            b = found[-1]
        else:
            if fixed != 0:
                continue
            # The intercept may be anywhere between the corners that the conditions leave.
            edge = [s[i] - sum(K[i][j] * beta[j] for j in range(n)) for i in range(n)]
            lows = [edge[i] for i in range(n) if (state[i] == 0) == (s[i] > 0)]
            highs = [edge[i] for i in range(n) if (state[i] == 0) != (s[i] > 0)]
            if lows and highs and max(lows) > min(highs):
                continue
            b = max(lows) if lows else min(highs)
        if any(not 0 <= s[i] * beta[i] <= C for i in free):
            continue
        margins = [
            s[i] * (sum(K[i][j] * beta[j] for j in range(n)) + b) for i in range(n)
        ]
        if all(
            (state[i] == 0 and margins[i] >= 1)
            or (state[i] == 1 and margins[i] <= 1)
            or state[i] == 2
            for i in range(n)
        ):
            square = sum(
                beta[i] * K[i][j] * beta[j] for i in range(n) for j in range(n)
            )
            return square / 2 + C * sum(max(Fraction(0), 1 - m) for m in margins)
    raise AssertionError("no way was optimal")


class AgainstFractions(unittest.TestCase):
    def test_small_problems_have_the_exact_value(self) -> None:
        """Sixty problems of 5 samples on a grid of whole numbers, separable or not, many with repeated samples: the
        value of SMO is the exact one, a fraction found by trying the 243 ways to place the multipliers."""
        rng = np.random.default_rng(1)
        repeated = 0
        for k in range(60):
            X = rng.integers(0, 4, (5, 2))
            s = rng.choice([-1, 1], 5)
            s[:2] = -1, 1
            C = Fraction(int(rng.integers(1, 9)), 4)
            exact = exact_value([tuple(map(int, x)) for x in X], s.tolist(), C)
            model = KernelSVM(float(C), "linear", tol=1e-10).fit(X, s)
            self.assertAlmostEqual(
                model.certificate_.primal, float(exact), places=7, msg=f"problem {k}"
            )
            self.assertAlmostEqual(model.certificate_.dual, float(exact), places=7)
            repeated += len(np.unique(X, axis=0)) < 5
        self.assertGreater(repeated, 20)

    def test_the_exact_solver_knows_the_six_stakes(self) -> None:
        """The helper of these tests gives 1/4 for them, as the paper does."""
        data = load("six-stakes")
        X = [tuple(map(int, x)) for x in data.X]
        s = [int(v) for v in signs(data.y)[1]]
        self.assertEqual(exact_value(X, s, Fraction(1)), Fraction(1, 4))


class PairStep(unittest.TestCase):
    def test_the_step_is_the_best_one_of_its_line(self) -> None:
        """For 500 random slopes, curvatures (negative, zero and positive) and amounts of room, no move on a fine grid
        gains more than the step."""
        rng = np.random.default_rng(2)
        for k in range(500):
            slope, room = rng.uniform(0.01, 3.0, 2)
            curvature = (0.0, rng.uniform(-2, 0), rng.uniform(0, 5))[k % 3]
            t = pair_step(slope, curvature, room)
            self.assertTrue(0.0 < t <= room)
            moves = np.linspace(0.0, room, 400)
            gains = slope * moves - 0.5 * curvature * moves**2
            self.assertGreaterEqual(
                slope * t - 0.5 * curvature * t**2, gains.max() - 1e-12
            )

    def test_every_step_raises_the_dual(self) -> None:
        """Stopped after 0, 1, 2, ... 60 steps, the dual value grows each time, the multipliers stay within the limits
        and their sum stays 0."""
        data = load("windy")
        _, s = signs(data.y)
        K = np.exp(-0.05 * ((data.X[:, None] - data.X[None]) ** 2).sum(axis=2))
        for selection in ("slope", "gain"):
            last = -1.0
            for steps in range(61):
                found = solve(K, s, 2.0, 1e-9, steps, selection)
                proof = certificate(K, s, 2.0, found.beta, found.b)
                self.assertEqual(found.steps, steps)
                self.assertGreater(proof.dual, last)
                self.assertEqual(proof.outside, 0.0)
                self.assertLess(proof.balance, 1e-12)
                last = proof.dual


class Certified(unittest.TestCase):
    def test_every_dataset_and_kernel_ends_with_a_proof(self) -> None:
        """Nine datasets, four kernels and three prices: the conditions hold to the tolerance, the multipliers respect
        the limits, and the gap is at most what that tolerance allows, n C tol."""
        for name in DATASETS:
            data = load(name)
            X = data.X
            if name not in PLANE:
                X = Standardiser().fit(X).transform(X)
            for options in (
                {"kernel": "linear"},
                {"kernel": "poly", "degree": 2},
                {"kernel": "poly", "degree": 3},
                {"kernel": "rbf"},
            ):
                for C in (0.01, 0.3, 3.0):
                    with self.subTest(name=name, C=C, **options):
                        model = KernelSVM(C, tol=1e-4, **options).fit(X, data.y)
                        proof = model.certificate_
                        self.assertTrue(model.converged_)
                        self.assertLess(proof.kkt, 1.01e-4)
                        self.assertEqual(proof.outside, 0.0)
                        self.assertLess(proof.balance, 1e-10 * max(1.0, C) * len(X))
                        self.assertLess(proof.gap, 1.01e-4 * C * len(X))
                        self.assertGreater(proof.gap, -1e-9 * len(X))

    def test_the_two_selections_reach_the_same_machine(self) -> None:
        """By the slope or by the gain, f is the same on the pond to a thousandth."""
        data = load("pond")
        one, other = (
            KernelSVM(1.0, "rbf", tol=1e-6, selection=selection).fit(data.X, data.y)
            for selection in ("slope", "gain")
        )
        np.testing.assert_allclose(
            one.decision_function(data.X), other.decision_function(data.X), atol=1e-3
        )


class Corners(unittest.TestCase):
    def test_a_goose_and_a_tomato_on_the_same_spot(self) -> None:
        """Nothing can separate them: their curvature is 0, both multipliers go to C, f is 0 there and each one costs
        C."""
        X, y = np.array([[1.0, 2.0], [1.0, 2.0]]), np.array([0, 1])
        for kernel in ("linear", "poly", "rbf"):
            model = KernelSVM(2.5, kernel, gamma=1.0).fit(X, y)
            self.assertEqual(np.abs(model.beta_).tolist(), [2.5, 2.5])
            self.assertTrue(model.bounded_.all())
            self.assertAlmostEqual(float(model.decision_function(X)[0]), 0.0)
            self.assertAlmostEqual(model.certificate_.primal, 5.0)

    def test_everybody_on_the_same_spot(self) -> None:
        """Seven samples in one place, five of one class: w is 0 and the larger class gets the place."""
        X, y = np.full((7, 2), 3.0), np.array([0, 0, 1, 1, 1, 1, 1])
        model = KernelSVM(1.0, "linear").fit(X, y)
        self.assertLess(model.norm_, 1e-6)
        self.assertEqual(model.predict(X).tolist(), [1] * 7)
        self.assertAlmostEqual(model.certificate_.primal, 4.0)

    def test_a_matrix_that_is_no_kernel(self) -> None:
        """With a curvature below 0 the step goes to the limit, the solver stops, and the dual has grown. Such a matrix
        has no primal, so nothing else is promised."""
        K = np.array([[1.0, 2.0], [2.0, 1.0]])
        s = np.array([-1.0, 1.0])
        found = solve(K, s, 3.0)
        self.assertEqual(found.beta.tolist(), [-3.0, 3.0])
        self.assertTrue(found.converged)
        self.assertEqual(certificate(K, s, 3.0, found.beta, found.b).dual, 6.0 + 9.0)

    def test_two_copies_are_one_sample_that_costs_twice(self) -> None:
        """The samples repeated with the price C give the same f as once with 2 C. The multipliers of two copies may be
        shared in many ways, so only their sum is compared."""
        data = load("windy")
        once = KernelSVM(0.6, "rbf", gamma=0.1, tol=1e-7).fit(data.X, data.y)
        X2, y2 = np.vstack([data.X, data.X]), np.append(data.y, data.y)
        twice = KernelSVM(0.3, "rbf", gamma=0.1, tol=1e-7).fit(X2, y2)
        np.testing.assert_allclose(
            once.decision_function(data.X), twice.decision_function(data.X), atol=1e-5
        )
        n = len(data.y)
        beta1, beta2 = np.zeros(n), np.zeros(2 * n)
        beta1[once.support_], beta2[twice.support_] = once.beta_, twice.beta_
        np.testing.assert_allclose(beta2[:n] + beta2[n:], beta1, atol=1e-4)

    def test_above_the_largest_multiplier_the_price_does_not_matter(self) -> None:
        """The stakes need multipliers up to 1/4: with C = 1/4 and with a million the road is the same. Below 1/4 the
        road gets wider and somebody stands on it."""
        data = load("six-stakes")
        for C in (0.25, 1.0, 1e6):
            model = KernelSVM(C, "linear", tol=1e-9).fit(data.X, data.y)
            self.assertAlmostEqual(model.half_width_, np.sqrt(2.0), places=6)
            self.assertEqual(model.support_.tolist(), [0, 1, 3])
        cheap = KernelSVM(0.1, "linear", tol=1e-9).fit(data.X, data.y)
        self.assertGreater(cheap.half_width_, 1.6)
        self.assertGreater(int(cheap.bounded_.sum()), 0)

    def test_a_tiny_price_puts_the_smaller_class_at_the_limit(self) -> None:
        """With C = 1e-5 in the pond, the 39 geese have alpha = C, the tomatoes match their sum, and the answer is
        tomato everywhere."""
        data = load("pond")
        model = KernelSVM(1e-5, "rbf").fit(data.X, data.y)
        geese = data.y[model.support_] == 0
        self.assertEqual(geese.sum(), 39)
        self.assertTrue(model.bounded_[geese].all())
        self.assertEqual(set(model.predict(data.X).tolist()), {1})

    def test_the_others_could_go_home(self) -> None:
        """Trained again with its support vectors alone, the machine is the same, for every kernel."""
        data = load("ditches")
        for kernel in ("linear", "poly", "rbf"):
            model = KernelSVM(1.0, kernel, gamma=0.1, tol=1e-7).fit(data.X, data.y)
            self.assertLess(len(model.support_), len(data.y))
            alone = KernelSVM(1.0, kernel, gamma=0.1, tol=1e-7).fit(
                model.support_vectors_, data.y[model.support_]
            )
            np.testing.assert_allclose(
                model.decision_function(data.X),
                alone.decision_function(data.X),
                atol=1e-4,
            )

    def test_four_corners_need_a_kernel(self) -> None:
        """The linear machine finds w = 0. With (x.z + 1)^2 the four multipliers are 1/8 and f(x, y) = x y."""
        data = load("four-corners")
        self.assertEqual(KernelSVM(1.0, "linear").fit(data.X, data.y).norm_, 0.0)
        model = KernelSVM(1.0, "poly", gamma=1.0, degree=2, tol=1e-12).fit(
            data.X, data.y
        )
        np.testing.assert_allclose(np.abs(model.beta_), 1 / 8)
        points = np.random.default_rng(3).uniform(-2, 2, (50, 2))
        np.testing.assert_allclose(
            model.decision_function(points), points.prod(axis=1), atol=1e-9
        )

    def test_a_solver_that_is_stopped_says_so(self) -> None:
        """Ten steps are not enough for the ditches, and one selection does not exist."""
        data = load("ditches")
        model = KernelSVM(10.0, "rbf", max_steps=10).fit(data.X, data.y)
        self.assertFalse(model.converged_)
        self.assertEqual(model.steps_, 10)
        with self.assertRaisesRegex(ValueError, "slope, gain"):
            KernelSVM(selection="luck").fit(data.X, data.y)


if __name__ == "__main__":
    unittest.main()
