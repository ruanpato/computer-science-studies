"""The formulas, against exact fractions, linear algebra and SciPy."""

import math
import unittest
from fractions import Fraction

import numpy as np
from scipy import integrate, linalg, stats

from queueing import services, theory, transient
from queueing.experiment import queue_at
from queueing.recursion import lindley

LOADS = (0.3, 0.5, 0.7, 0.8, 0.9, 0.95)


def exact_erlang(servers: int, offered: Fraction) -> tuple[Fraction, Fraction]:
    """B and C from their sums, without any rounding."""
    terms = [Fraction(1)]
    for k in range(1, servers + 1):
        terms.append(terms[-1] * offered / k)
    waiting = terms[-1] * servers / (servers - offered)
    return terms[-1] / sum(terms), waiting / (sum(terms[:-1]) + waiting)


def generator(arrival_rate: float, servers: int, top: int) -> np.ndarray:
    """The rates of the chain with 0 to `top` customers, at a service rate of 1."""
    rates = np.zeros((top + 1, top + 1))
    for n in range(top):
        rates[n, n + 1] = arrival_rate
        rates[n + 1, n] = min(n + 1, servers)
    return rates - np.diag(rates.sum(axis=1))


class Formulas(unittest.TestCase):
    def test_erlang_against_exact_sums(self) -> None:
        """Both formulas with fractions, for 1 to 12 servers and for 200."""
        for servers in (*range(1, 13), 200):
            for load in (Fraction(1, 10), Fraction(1, 2), Fraction(9, 10)):
                offered = load * servers
                blocked, waits = exact_erlang(servers, offered)
                a = float(offered)
                self.assertAlmostEqual(
                    theory.erlang_b(servers, a) / float(blocked), 1, places=12
                )
                self.assertAlmostEqual(
                    theory.erlang_c(servers, a) / float(waits), 1, places=12
                )

    def test_many_servers_do_not_overflow(self) -> None:
        """a^c / c! does not fit in a float with 200 servers, and the recurrence does not need it. SciPy has B as a ratio of
        Poisson probabilities."""
        with self.assertRaises(OverflowError):
            180.0**200 / math.factorial(200)
        for servers, offered in ((200, 180.0), (1000, 990.0), (5000, 4990.0)):
            poisson = stats.poisson(offered)
            expected = poisson.pmf(servers) / poisson.cdf(servers)
            found = theory.erlang_b(servers, offered)
            self.assertAlmostEqual(found / expected, 1, places=9)

    def test_one_server_is_mm1(self) -> None:
        """The general formulas with c = 1 are the ones of every book on M/M/1."""
        for load in LOADS:
            one = theory.mmc(3 * load, 3.0)
            rest = 1 - load
            expected = (
                load / (3 * rest),
                1 / (3 * rest),
                load**2 / rest,
                load / rest,
                load,
                load,
            )
            np.testing.assert_allclose(one, expected, rtol=1e-12)

    def test_two_servers_by_hand(self) -> None:
        """With c = 2 and a load r, C = 2 r^2 / (1 + r) and Wq = r^2 / (1 - r^2)."""
        for load in LOADS:
            one = theory.mmc(2 * load, 1.0, 2)
            self.assertAlmostEqual(one.wait_probability, 2 * load**2 / (1 + load))
            self.assertAlmostEqual(one.waiting, load**2 / (1 - load**2))

    def test_the_states(self) -> None:
        """The shares of the time add up to 1, balance the flows between neighbours, and give the averages."""
        for servers in (1, 2, 7, 300):
            for load in (0.3, 0.9):
                arrivals = load * servers
                top = theory.enough_states(arrivals, 1.0, servers)
                p = theory.states(arrivals, 1.0, servers, top)
                n = np.arange(top + 1)
                busy = np.minimum(n, servers)
                np.testing.assert_allclose(arrivals * p[:-1], (busy * p)[1:], rtol=1e-9)
                one = theory.mmc(arrivals, 1.0, servers)
                found = (
                    p.sum(),
                    (n - busy) @ p,
                    n @ p,
                    busy @ p / servers,
                    p[servers:].sum(),
                )
                expected = (
                    1,
                    one.queue_length,
                    one.number_inside,
                    load,
                    one.wait_probability,
                )
                np.testing.assert_allclose(found, expected, rtol=1e-9, atol=1e-15)
        self.assertEqual(len(theory.states(0.5, 1.0, 9, 3)), 4)

    def test_the_law_of_the_wait(self) -> None:
        """The area under P(wait > t) is the mean wait."""
        for servers in (1, 4):
            rates = (0.8 * servers, 1.0, servers)
            area, _ = integrate.quad(theory.waits_longer, 0, np.inf, args=rates)
            self.assertAlmostEqual(area, theory.mmc(*rates).waiting, places=7)

    def test_pollaczek_and_khinchine(self) -> None:
        """With exponential services it is M/M/1, with constant ones it is half of that wait, and the wait depends on the luck
        only through the second moment."""
        for load in LOADS:
            exponential = theory.mmc(load, 1.0)
            np.testing.assert_allclose(theory.mg1(load, 1.0, 2.0), exponential)
            constant = theory.mg1(load, 1.0, 1.0)
            self.assertAlmostEqual(constant.waiting, exponential.waiting / 2)
            for law in services.LAWS:
                queue = queue_at(load, law, 2.0)
                factor = (1 + queue.service.variation) / 2
                self.assertAlmostEqual(
                    queue.theory.waiting, factor * exponential.waiting / 2
                )

    def test_a_load_of_one_or_more(self) -> None:
        """There is no steady state: every counter is always busy, everybody waits, and no average is finite."""
        for arrivals, servers in ((1.0, 1), (3.0, 3), (5.0, 2)):
            one = theory.mmc(arrivals, 1.0, servers)
            self.assertEqual(one, theory.NEVER_SETTLES)
            self.assertEqual((one.utilisation, one.wait_probability), (1, 1))
            self.assertEqual(one.waiting, math.inf)
            self.assertEqual(theory.waits_longer(1e6, arrivals, 1.0, servers), 1)
            with self.assertRaisesRegex(ValueError, "no steady state"):
                theory.states(arrivals, 1.0, servers, 5)
            with self.assertRaisesRegex(ValueError, "no steady state"):
                theory.enough_states(arrivals, 1.0, servers)
        self.assertEqual(theory.mg1(1.0, 1.0, 1.0), theory.NEVER_SETTLES)

    def test_impossible_rates(self) -> None:
        for rates in ((0, 1), (-1, 1), (math.inf, 1), (1, 0), (1, math.nan)):
            with self.assertRaisesRegex(ValueError, "rate must be above 0"):
                theory.mmc(*rates)
        with self.assertRaisesRegex(ValueError, "1 or more servers, not 0"):
            theory.mmc(1, 1, 0)


class Settling(unittest.TestCase):
    """How slowly the averages settle."""

    def test_the_number_inside_mm1(self) -> None:
        """For one server there is a short formula, 2 r (1 + r) / (1 - r)^4."""
        for load in (*LOADS, 0.99):
            expected = 2 * load * (1 + load) / (1 - load) ** 4
            found = theory.settling(load, 1.0).number_inside
            self.assertAlmostEqual(found / expected, 1, places=9)

    def test_against_linear_algebra(self) -> None:
        """The variance of a time average of any finite chain is 2 (p f) Z f, with Z the inverse of (the rows p) - Q and f
        without its mean."""
        for servers in (1, 2, 5):
            arrivals = 0.5 * servers
            top = 100
            p = theory.states(arrivals, 1.0, servers, top)
            rows = np.tile(p, (top + 1, 1))
            z = np.linalg.inv(rows - generator(arrivals, servers, top))
            n = np.arange(top + 1)
            found = theory.settling(arrivals, 1.0, servers)
            for values, name in (
                (np.maximum(0, n - servers), "queue_length"),
                (n, "number_inside"),
                (np.minimum(n, servers) / servers, "utilisation"),
            ):
                f = values - values @ p
                expected = 2 * (p * f) @ z @ f
                self.assertAlmostEqual(getattr(found, name) / expected, 1, places=6)

    def test_the_average_of_neighbouring_waits(self) -> None:
        """4,000 runs of 4,000 waits each: the variance of their means, times 4,000, is the one of the formula, and not the one
        of a single wait."""
        runs, size, warm, load = 4000, 4000, 200, 0.5
        rng = np.random.default_rng(7)
        means, singles = [], []
        for _ in range(8):
            shape = (runs // 8, warm + size)
            waits = lindley(rng.exponential(1 / load, shape), rng.exponential(1, shape))
            means.append(waits[:, warm:].mean(axis=1))
            singles.append(waits[:, warm])
        found = np.concatenate(means).var(ddof=1) * size
        # The standard error of a variance is sqrt(2 / runs) of it, for numbers that are nearly normal.
        near = 4.5 * math.sqrt(2 / runs)
        self.assertAlmostEqual(found / theory.waits_settling(load), 1, delta=near)
        self.assertGreater(theory.waits_settling(load), 9 * theory.waits_variance(load))
        one = np.concatenate(singles)
        spread = ((one - one.mean()) ** 2).std() / math.sqrt(runs)
        self.assertAlmostEqual(
            one.var(), theory.waits_variance(load), delta=4.5 * spread
        )

    def test_the_customers_that_a_precise_answer_needs(self) -> None:
        """Half of the width takes four times the customers, and a load of 0.9 takes many times those of 0.5."""
        wide = theory.needed_customers(0.5, 0.05, 1.96)
        self.assertAlmostEqual(
            theory.needed_customers(0.5, 0.025, 1.96) / wide, 4, places=3
        )
        self.assertGreater(theory.needed_customers(0.9, 0.05, 1.96), 30 * wide)


class Beginning(unittest.TestCase):
    """A queue that opens empty."""

    def test_against_the_exponential_of_a_matrix(self) -> None:
        """The probabilities at time t are the first row of e^(Qt). SciPy computes it, for loads below, at and above 1."""
        times = [0.5, 4.0, 30.0]
        for servers, load in ((1, 0.8), (3, 1.0), (2, 1.3)):
            arrivals, top = load * servers, 260
            n = np.arange(top + 1)
            found = transient.means(arrivals, 1.0, servers, times)
            rates = generator(arrivals, servers, top)
            expected = [linalg.expm(rates * time)[0] @ n for time in times]
            np.testing.assert_allclose(found, expected, rtol=1e-9)

    def test_it_ends_at_the_steady_state(self) -> None:
        for servers in (1, 4):
            found = transient.means(0.7 * servers, 1.0, servers, [2000.0])[0]
            self.assertAlmostEqual(
                found, theory.mmc(0.7 * servers, 1.0, servers).number_inside, places=8
            )

    def test_from_a_load_of_one_on_it_does_not_end(self) -> None:
        """At a load of 1 the mean grows like 2 sqrt(t / pi), and above it by the customers that nobody can serve."""
        found = transient.means(1.0, 1.0, 1, [4000.0])[0]
        self.assertAlmostEqual(found / (2 * math.sqrt(4000 / math.pi)), 1, delta=0.02)
        early, late = transient.means(1.2, 1.0, 1, [1000.0, 2000.0])
        self.assertAlmostEqual((late - early) / 1000, 0.2, places=5)

    def test_the_warm_up_is_long_enough(self) -> None:
        """At the end of the warm-up, the exact means are within 0.5% of the steady number inside, and within 1% of the line."""
        for servers in (1, 2, 3, 10, 30):
            for load in LOADS:
                queue = queue_at(load, servers=servers)
                arguments = (queue.arrival_rate, 1.0, servers, [queue.warm_up])
                inside = transient.means(*arguments)[0]
                self.assertGreater(inside / queue.theory.number_inside, 0.995)
                if queue.theory.queue_length > 1e-3:
                    line = transient.means(
                        *arguments, lambda n, c=servers: np.maximum(0, n - c)
                    )[0]
                    self.assertGreater(line / queue.theory.queue_length, 0.99)

    def test_wrong_instants(self) -> None:
        for times in ([], [0.0], [2.0, 1.0], [1.0, 1.0]):
            with self.assertRaisesRegex(ValueError, "in increasing order"):
                transient.means(0.5, 1.0, 1, times)


if __name__ == "__main__":
    unittest.main()
