"""The event list, the event loop and the accounts that it keeps."""

import itertools
import math
import random
import unittest

import numpy as np

from queueing import recursion
from queueing.engine import Simulation, mean, simulate
from queueing.events import EventList, Kind

# Solved by hand in the concept note: two counters and six customers, in whole minutes.
ARRIVALS = [0, 1, 2, 3, 8, 8]
SERVICES = [5, 4, 3, 1, 2, 2]


def whole_numbers(rng: random.Random) -> tuple[int, list[int], list[int]]:
    """A small queue where many things happen at the same instant."""
    count = rng.randint(1, 60)
    arrivals = sorted(rng.randint(0, 2 * count) for _ in range(count))
    return (
        rng.randint(1, 5),
        arrivals,
        [rng.randint(0, 7) for _ in range(count)],
    )


class Events(unittest.TestCase):
    def test_the_soonest_event_comes_first(self) -> None:
        """A thousand events scheduled in any order come out in order of time, and move the clock."""
        rng, events = random.Random(1), EventList()
        times = [rng.random() for _ in range(1000)]
        for k, time in enumerate(times):
            events.schedule(time, Kind.ARRIVAL, k)
        self.assertEqual([one.time for one in events.waiting()], sorted(times))
        taken = [events.next() for _ in range(1000)]
        self.assertEqual([one.time for one in taken], sorted(times))
        self.assertEqual(events.now, max(times))
        self.assertEqual(len(events), 0)

    def test_a_tie_has_a_rule(self) -> None:
        """At one instant the departures go first, and then each kind in the order in which it was scheduled."""
        events = EventList()
        for kind, customer in (
            (Kind.ARRIVAL, 9),
            (Kind.DEPARTURE, 5),
            (Kind.ARRIVAL, 3),
            (Kind.DEPARTURE, 4),
        ):
            events.schedule(7.0, kind, customer)
        self.assertEqual([events.next().customer for _ in range(4)], [5, 4, 9, 3])

    def test_the_clock_does_not_go_back(self) -> None:
        events = EventList()
        events.schedule(3.0, Kind.ARRIVAL, 0)
        events.next()
        events.schedule(3.0, Kind.ARRIVAL, 1)
        for time in (2.9, math.nan, math.inf):
            with self.assertRaisesRegex(ValueError, "the clock does not go back"):
                events.schedule(time, Kind.ARRIVAL, 2)


class Loop(unittest.TestCase):
    def test_the_example_solved_by_hand(self) -> None:
        """Six customers and two counters, with a tie between a departure and two arrivals."""
        result = simulate(2, ARRIVALS, SERVICES)
        one = result.simulation
        self.assertEqual(one.started, [0, 1, 5, 5, 8, 8])
        self.assertEqual(one.finished, [5, 5, 8, 6, 10, 10])
        self.assertEqual(one.server, [0, 1, 0, 1, 0, 1])
        self.assertEqual(result.waits, [0, 0, 3, 2, 0, 0])

    def test_two_other_algorithms_find_the_same_waits(self) -> None:
        """300 queues in whole minutes, full of ties, against the recursions, with no tolerance."""
        rng = random.Random(149)
        for _ in range(300):
            servers, arrivals, services = whole_numbers(rng)
            waits = simulate(servers, arrivals, services).waits
            again = recursion.kiefer_wolfowitz(servers, arrivals, services)
            self.assertEqual(waits, again)
            if servers == 1:
                gaps = np.diff(np.array(arrivals), prepend=0)
                self.assertEqual(
                    waits, recursion.lindley(gaps, np.array(services)).tolist()
                )

    def test_the_recursions_and_the_events_agree_on_random_times(self) -> None:
        """20,000 customers with exponential times, for 1 to 8 servers."""
        rng = np.random.default_rng(149)
        for servers in (1, 2, 8):
            gaps = rng.exponential(1 / (0.9 * servers), 20_000)
            services = rng.exponential(1, 20_000)
            arrivals = np.cumsum(gaps).tolist()
            result = simulate(servers, arrivals, services.tolist())
            again = recursion.kiefer_wolfowitz(servers, arrivals, services.tolist())
            np.testing.assert_allclose(result.waits, again, atol=1e-8)
            if servers == 1:
                np.testing.assert_allclose(
                    result.waits, recursion.lindley(gaps, services), atol=1e-8
                )

    def test_what_always_holds(self) -> None:
        """The line is served in order, no counter has two customers, and nobody waits beside a free counter."""
        rng = random.Random(3)
        for _ in range(200):
            servers, arrivals, services = whole_numbers(rng)
            one = simulate(servers, arrivals, services).simulation
            self.assertEqual(one.started, sorted(one.started))
            for server in range(servers):
                mine = [k for k, s in enumerate(one.server) if s == server]
                for before, after in itertools.pairwise(mine):
                    self.assertLessEqual(one.finished[before], one.started[after])
            for k, start in enumerate(one.started):
                if start > arrivals[k]:
                    for minute in range(arrivals[k], start):
                        busy = sum(
                            s <= minute < f
                            for s, f in zip(one.started, one.finished, strict=True)
                        )
                        self.assertEqual(busy, servers)

    def test_the_time_with_each_number_inside(self) -> None:
        """The clock's account against a count, minute by minute, of who is inside; also for a part of the time."""
        rng = random.Random(4)
        for _ in range(200):
            servers, arrivals, services = whole_numbers(rng)
            start, end = sorted((rng.randint(0, 100), rng.randint(0, 100)))
            one = simulate(servers, arrivals, services, start, end).simulation
            expected = [0] * len(one.time_with)
            for minute in range(start, min(end, one.clock)):
                inside = sum(
                    a <= minute < f for a, f in zip(arrivals, one.finished, strict=True)
                )
                expected[inside] += 1
            self.assertEqual(one.time_with, expected)

    def test_littles_law(self) -> None:
        """From an empty room to an empty room, the minutes of the clock are the minutes of the customers, exactly."""
        rng = random.Random(5)
        for _ in range(200):
            servers, arrivals, services = whole_numbers(rng)
            result = simulate(servers, arrivals, services)
            times = list(enumerate(result.simulation.time_with))
            self.assertEqual(sum(n * t for n, t in times), sum(result.sojourns))
            in_line = sum(max(0, n - servers) * t for n, t in times)
            self.assertEqual(in_line, sum(result.waits))

    def test_step_by_step_is_the_same_run(self) -> None:
        """Taking the events one at a time, with a look at the state between them, changes nothing."""
        one = Simulation(2, ARRIVALS, SERVICES)
        while len(one.events) > 0:
            one.step()
            busy = one.servers - len(one.free)
            self.assertEqual(one.inside, busy + len(one.line))
            self.assertTrue(busy == one.servers or not one.line)
        again = simulate(2, ARRIVALS, SERVICES).simulation
        self.assertEqual(one.finished, again.finished)


class Edges(unittest.TestCase):
    def test_nobody_comes(self) -> None:
        """Without customers there are no events: the clock stays at 0 and no average is a number."""
        result = simulate(3, [], [])
        self.assertEqual(result.simulation.clock, 0)
        self.assertEqual(result.waits, [])
        self.assertTrue(math.isnan(mean(result.waits)))
        self.assertTrue(math.isnan(result.utilisation))
        self.assertTrue(math.isnan(result.queue_length))

    def test_one_customer(self) -> None:
        result = simulate(1, [4], [6])
        self.assertEqual(result.waits, [0])
        self.assertEqual((result.observed, result.utilisation), (10, 0.6))

    def test_arriving_when_a_counter_becomes_free(self) -> None:
        """The departure goes first, so the customer does not wait, and the counter does not rest."""
        result = simulate(1, [0, 5], [5, 5])
        self.assertEqual(result.waits, [0, 0])
        self.assertEqual(result.simulation.time_with, [0, 10])
        self.assertEqual(result.utilisation, 1)

    def test_everybody_at_once(self) -> None:
        """Ten customers at the same instant wait in the order of the line, and services of 0 minutes are allowed."""
        self.assertEqual(simulate(1, [2] * 10, [3] * 10).waits, list(range(0, 30, 3)))
        self.assertEqual(simulate(2, [2] * 10, [0] * 10).waits, [0] * 10)

    def test_more_counters_than_customers(self) -> None:
        self.assertEqual(simulate(60, [0] * 50, [9] * 50).waits, [0] * 50)

    def test_what_is_refused(self) -> None:
        cases = [
            ((0, [1], [1]), "1 or more servers, not 0"),
            ((1, [1, 2], [1]), "an arrival and a service time"),
            ((1, [2, 1], [1, 1]), "the clock does not go back"),
            ((1, [0], [-1]), "the clock does not go back"),
        ]
        for arguments, message in cases:
            with self.assertRaisesRegex(ValueError, message):
                simulate(*arguments)


if __name__ == "__main__":
    unittest.main()
