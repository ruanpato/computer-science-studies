"""The simulation beside the theory. The tolerance comes from the probability of rejecting a right program."""

import math
import unittest

import numpy as np

from queueing import engine, experiment, mistakes, services, theory
from queueing.experiment import FAILURE, Queue, compare, draw, queue_at, replications
from queueing.recursion import lindley
from queueing.theory import Measures

# The loads, the servers and the customers of each run. Near 1 the averages take too long to settle for a test.
CASES = (
    (0.3, 1, 5000),
    (0.5, 1, 5000),
    (0.7, 1, 10_000),
    (0.8, 1, 20_000),
    (0.9, 1, 40_000),
    (0.5, 3, 5000),
    (0.8, 3, 20_000),
    (0.9, 3, 40_000),
    (0.8, 10, 20_000),
)
RUNS = 20


class SimulationAndTheory(unittest.TestCase):
    rows: dict[tuple[float, int], np.ndarray]

    @classmethod
    def setUpClass(cls) -> None:
        # Each case has a seed of its own, so that they are independent of each other.
        cls.rows = {
            (load, servers): replications(
                queue_at(load, servers=servers), RUNS, customers, 149 + k
            )
            for k, (load, servers, customers) in enumerate(CASES)
        }

    def test_every_measure_of_every_queue(self) -> None:
        """The six measures of nine queues: the theory is inside an interval that a right program misses once in a million."""
        for (load, servers), rows in self.rows.items():
            exact = queue_at(load, servers=servers).theory
            for one in experiment.estimates(exact, rows):
                with self.subTest(load=load, servers=servers, measure=one.name):
                    self.assertTrue(one.agrees, one)
                    self.assertGreater(one.error, 0)
                    # The interval is of use: it is narrower than a fifth of what it measures.
                    self.assertLess(one.half(0.95), 0.2 * one.exact)

    def test_the_usual_intervals_miss_now_and_then(self) -> None:
        """Nine independent 95% intervals for the mean wait. With a coverage of 90% or more, 7 or more of them would miss with a
        probability below 4 in a million, so up to 6 may."""
        misses = 0
        for (load, servers), rows in self.rows.items():
            exact = queue_at(load, servers=servers).theory
            misses += not experiment.estimates(exact, rows)[0].holds(0.95)
        chance = sum(math.comb(9, k) * 0.1**k * 0.9 ** (9 - k) for k in (7, 8, 9))
        self.assertLess(chance, 4e-6)
        self.assertLessEqual(misses, 6)

    def test_the_time_averages_with_their_exact_errors(self) -> None:
        """The same, with the standard errors that the theory gives instead of the ones of the runs. They are for a long run,
        and a shorter one varies a little less."""
        for load, servers, customers in CASES:
            queue = queue_at(load, servers=servers)
            time = RUNS * customers / queue.arrival_rate
            slow = theory.settling(queue.arrival_rate, 1.0, servers)
            for name in ("queue_length", "number_inside", "utilisation"):
                error = math.sqrt(getattr(slow, name) / time)
                place = Measures._fields.index(name)
                found = self.rows[load, servers][:, place].mean()
                with self.subTest(load=load, servers=servers, measure=name):
                    exact = getattr(queue.theory, name)
                    self.assertLess(abs(found - exact), 4.9 * error)

    def test_a_wrong_program_is_noticed(self) -> None:
        """The comparison has teeth: a counter 5% slower than the theory says does not pass, nor does a counter too many."""
        for servers, other in ((1, queue_at(0.84)), (3, Queue(2.4, servers=4))):
            found = experiment.estimates(other.theory, self.rows[0.8, servers])
            self.assertFalse(found[4].agrees)
            self.assertFalse(found[0].agrees)

    def test_littles_law_in_the_steady_state(self) -> None:
        """The number inside by the clock, and the rate times the minutes of the customers, are separate accounts of nearly the
        same customers."""
        for (load, servers), rows in self.rows.items():
            queue = queue_at(load, servers=servers)
            by_customers = queue.arrival_rate * rows[:, 1].mean()
            self.assertAlmostEqual(rows[:, 3].mean() / by_customers, 1, delta=0.03)


class OtherServices(unittest.TestCase):
    def test_the_distributions(self) -> None:
        """The mean and the mean square of 400,000 draws of each kind of service, within 4.5 standard errors."""
        for law, kind in services.LAWS.items():
            one = kind(2.5)
            draws = one.sample(400_000, np.random.default_rng(11))
            self.assertGreaterEqual(draws.min(), 0)
            if law == "constant":
                self.assertEqual(set(draws), {2.5})
                continue
            for values, expected in (
                (draws, 2.5),
                (draws**2, services.second_moment(one)),
            ):
                error = values.std() / math.sqrt(len(values))
                self.assertLess(abs(values.mean() - expected), 4.5 * error)

    def test_pollaczek_and_khinchine(self) -> None:
        """One server with constant, Erlang and mixed services, at two loads."""
        for k, law in enumerate(("constant", "erlang", "mixture")):
            for load in (0.5, 0.8):
                for one in compare(queue_at(load, law), RUNS, 10_000, 1490 + k):
                    with self.subTest(law=law, load=load, measure=one.name):
                        self.assertTrue(one.agrees, one)

    def test_the_warm_up_of_the_other_services(self) -> None:
        """The exact mean at an instant is only known here for exponential services. For the others, the first wait after the
        warm-up of 40,000 runs has the steady mean."""
        for law in services.LAWS:
            queue = queue_at(0.7, law)
            warm = math.ceil(queue.arrival_rate * queue.warm_up)
            rng = np.random.default_rng(13)
            last = []
            for _ in range(20):
                shape = (2000, warm + 1)
                gaps = rng.exponential(1 / queue.arrival_rate, shape)
                work = queue.service.sample(math.prod(shape), rng).reshape(shape)
                last.append(lindley(gaps, work)[:, -1])
            waits = np.concatenate(last)
            error = waits.std() / math.sqrt(len(waits))
            self.assertLess(abs(waits.mean() - queue.theory.waiting), 4.5 * error)

    def test_a_queue_without_a_formula(self) -> None:
        """M/D/3 can be simulated, and cannot be compared."""
        queue = queue_at(0.8, "constant", servers=3)
        with self.assertRaisesRegex(ValueError, "no formula for M/D/3"):
            compare(queue, 2, 10, 1)
        self.assertEqual(replications(queue, 2, 10, 1).shape, (2, 6))
        with self.assertRaisesRegex(ValueError, "the service times are one of"):
            Queue(1.0, "psychic")


class Draws(unittest.TestCase):
    def test_a_seed_gives_the_same_run_and_another_seed_another(self) -> None:
        queue = queue_at(0.8)
        first, again, other = (replications(queue, 3, 100, seed) for seed in (1, 1, 2))
        np.testing.assert_array_equal(first, again)
        self.assertFalse((first[:, 0] == other[:, 0]).any())
        self.assertEqual(len(set(first[:, 0])), 3)

    def test_the_arrivals_do_not_depend_on_the_services(self) -> None:
        """Two queues that differ only in the services receive the same people at the same instants."""
        times = [draw(queue_at(0.8, law), 50.0, 500, 5)[0] for law in services.LAWS]
        for other in times[1:]:
            np.testing.assert_array_equal(times[0], other)

    def test_there_are_always_enough_customers(self) -> None:
        """The draws go on until the customers and the time are enough, whatever the seed."""
        queue = queue_at(0.5)
        for seed in range(200):
            arrivals, work, first = draw(queue, 3.0, 40, seed)
            self.assertEqual(len(arrivals), len(work))
            self.assertGreaterEqual(len(arrivals), first + 40)
            self.assertGreater(arrivals[-1], 3.0 + 40 / 0.5)
            self.assertGreaterEqual(arrivals[first], 3.0)
            self.assertTrue(first == 0 or arrivals[first - 1] < 3.0)
            self.assertTrue((np.diff(arrivals) >= 0).all())

    def test_the_gaps_are_exponential(self) -> None:
        """The mean and the mean square of the gaps between 400,000 arrivals at 3 per minute."""
        arrivals = draw(queue_at(0.75, servers=4), 0.0, 400_000, 17)[0]
        gaps = np.diff(arrivals)
        for values, expected in ((gaps, 1 / 3), (gaps**2, 2 / 9)):
            error = values.std() / math.sqrt(len(values))
            self.assertLess(abs(values.mean() - expected), 4.5 * error)

    def test_the_accounts_of_one_run(self) -> None:
        """The customers that count are the ones after the warm-up, and the time is the one after it."""
        queue = queue_at(0.5)
        result, found = experiment.replication(queue, 20.0, 50, 9)
        arrivals, _, first = draw(queue, 20.0, 50, 9)
        self.assertEqual(found.waiting, engine.mean(result.waits[first : first + 50]))
        self.assertAlmostEqual(result.observed, 100.0)
        self.assertEqual(len(result.waits), len(arrivals))

    def test_what_is_refused(self) -> None:
        """A load of 1 has no average to look for, and one run has no interval."""
        for load in (1.0, 1.5):
            with self.assertRaisesRegex(ValueError, "the line grows for ever"):
                replications(queue_at(load), 5, 100, 1)
        for runs, customers in ((1, 100), (5, 0)):
            with self.assertRaisesRegex(ValueError, "2 or more runs"):
                replications(queue_at(0.5), runs, customers, 1)
        with self.assertRaisesRegex(ValueError, "the warm-up has"):
            replications(queue_at(0.9999), 5, 100, 1)
        with self.assertRaisesRegex(ValueError, "a load must be above 0"):
            queue_at(0)


class Intervals(unittest.TestCase):
    def test_the_coverage_of_the_intervals(self) -> None:
        """1,000 experiments of 20 runs after a warm-up, with 2,000 customers each at a load of 0.5: the 95% interval holds the
        mean wait in 95% of them, within 4.5 standard errors."""
        found = mistakes.coverage(0.5, 2000, 1000, 0.95, 149)
        self.assertLess(abs(found.covered - 0.95), 4.5 * math.sqrt(0.95 * 0.05 / 1000))
        self.assertLess(abs(found.mean - 1), self.allowed(found))

    @staticmethod
    def allowed(one: mistakes.Verdict) -> float:
        """4.5 standard errors of the mean of the centres. The half width has 2.09 of the ones of one experiment."""
        return 4.5 * one.half / 2.09 / math.sqrt(one.experiments)

    def test_the_five_recipes(self) -> None:
        """1,000 experiments: the waits taken as independent hold the mean as rarely as the formula says, the short runs from
        empty are too low, and throwing the beginning away puts the mean in its place."""
        load, count = 0.8, 1000
        naive, short, empty, right, batches = mistakes.study(load, count, 0.95, 149)
        expected = mistakes.pretended_coverage(load, 0.95)
        error = math.sqrt(expected * (1 - expected) / count)
        self.assertLess(abs(naive.covered - expected), 4.5 * error)
        self.assertLess(expected, 0.2)
        self.assertLess(short.covered, 0.3)
        self.assertGreater(4 - short.mean, 5 * self.allowed(short))
        self.assertLess(empty.mean, right.mean)
        for one in (right, batches):
            self.assertGreater(one.covered, 0.88)
            self.assertLess(abs(one.mean - 4), self.allowed(one))

    def test_what_each_recipe_takes_for_an_observation(self) -> None:
        """Two experiments of 40,000 numbers, cut in the five ways."""
        for one in mistakes.RECIPES:
            waits = np.arange(2 * mistakes.CUSTOMERS, dtype=float)
            found = mistakes.observations(one, waits.reshape(2, one.runs, -1), 400)
            expected = {0: mistakes.CUSTOMERS, 1: one.runs}.get(one.batches, 20)
            self.assertEqual(found.shape, (2, expected))

    def test_a_warm_up_that_does_not_fit(self) -> None:
        with self.assertRaisesRegex(ValueError, "the warm-up takes"):
            mistakes.study(0.95, 10, 0.95, 1)

    def test_the_interval_of_a_test_is_wider(self) -> None:
        """The interval that is missed once in a million is 3 to 4 times the usual one, for 20 runs."""
        one = compare(queue_at(0.5), RUNS, 100, 3)[0]
        self.assertTrue(3 < one.half(1 - FAILURE) / one.half(0.95) < 4)


if __name__ == "__main__":
    unittest.main()
