"""Conflict-serialisability, and what strict two-phase locking makes of schedules."""

import random
import unittest
from itertools import permutations

from transactions.disk import Disk
from transactions.engine import Engine
from transactions.interleave import interleavings, programs_of, run_schedule, take_census
from transactions.records import Value
from transactions.schedule import (
    Operation,
    Schedule,
    ScheduleError,
    conflicts,
    parse_schedule,
    serial_order,
    transactions_of,
)
from transactions.scheduler import Event, Scheduler, Step


def random_schedule(chosen: random.Random, transactions: int = 3, keys: str = "AB") -> Schedule:
    size = chosen.randint(2, 8)
    return [
        Operation(chosen.choice("rw"), f"T{chosen.randint(1, transactions)}", chosen.choice(keys))
        for _ in range(size)
    ]


PROGRAMS = [
    "r1(A) w1(A) r2(A) w2(A)",
    "r1(A) w1(A) r1(B) w1(B) r2(A) w2(A) r2(B) w2(B)",
    "r1(A) w1(B) r2(B) w2(A)",
    "r1(A) w1(B) r2(B) w2(C) r3(C) w3(A)",
    "r1(A) r1(B) w2(A) w2(B) r3(A) r3(B)",
]


def run_transfers(programs: dict[str, list[Step]], order: list[str]) -> tuple[Scheduler, list[str]]:
    """Runs steps in the order of the names given, and returns the scheduler and who committed."""
    committed: list[str] = []

    def watch(event: Event) -> None:
        if event.kind == "done" and event.step and event.step.kind == "c":
            committed.append(event.transaction)

    scheduler = Scheduler(Engine(Disk(), buffer_size=2), watch=watch)
    places = dict.fromkeys(programs, 0)
    for name in order:
        scheduler.run(programs[name][places[name]])
        places[name] += 1
    return scheduler, committed


class SchedulesTest(unittest.TestCase):
    def test_what_is_not_a_schedule(self):
        for text in ["", "r1", "x1(A)", "r1(A", "c1(A)", "r1(A) c1 w1(A)", "r(A)"]:
            with self.subTest(text=text), self.assertRaises(ScheduleError):
                parse_schedule(text)

    def test_a_schedule_is_the_same_after_being_written(self):
        text = "r1(A) w2(A) r12(total) c2 a1 c12"
        self.assertEqual(" ".join(map(str, parse_schedule(text))), text)
        self.assertEqual(parse_schedule("r1(A); w2(A), c1"), parse_schedule("r1(A) w2(A) c1"))

    def test_conflicts_by_hand(self):
        schedule = parse_schedule("r1(A) r2(A) w2(A) w3(B) w1(B) a3")
        self.assertTrue([(str(a), str(b)) for a, b in conflicts(schedule)] == [("r1(A)", "w2(A)")])

    def test_serial_orders_are_those_of_the_definition(self):
        """A schedule is conflict-serialisable when some serial schedule has its conflicts in order."""
        chosen = random.Random(82)
        found = {True: 0, False: 0}
        for _ in range(3000):
            # Each operation is different, so that a pair of them is one conflict.
            schedule = list(dict.fromkeys(random_schedule(chosen)))
            wanted = set(conflicts(schedule))

            def serial(order, schedule=schedule):
                return [
                    operation
                    for name in order
                    for operation in schedule
                    if operation.transaction == name
                ]

            names = transactions_of(schedule)
            possible = [o for o in permutations(names) if set(conflicts(serial(o))) == wanted]
            order = serial_order(schedule)
            self.assertTrue((order is None) == (not possible))
            self.assertTrue(order is None or tuple(order) in possible)
            found[order is None] += 1
        self.assertGreater(min(found.values()), 500)

    def test_every_way_to_mix_some_transactions(self):
        """Two-phase locking never ends in a schedule that is not serialisable."""
        for text in PROGRAMS:
            with self.subTest(text=text):
                schedule = parse_schedule(text)
                census = take_census(schedule)
                self.assertEqual(census.broken, 0)
                self.assertEqual(census.total, census.as_asked + census.delayed + census.deadlocked)
                self.assertTrue(0 < census.as_asked <= census.serialisable < census.total)

    def test_the_number_of_ways_to_mix_is_the_multinomial(self):
        schedule = parse_schedule("r1(A) w1(A) r2(A) w2(A)")  # 3 operations each, with the commits
        ways = [tuple(way) for way in interleavings(programs_of(schedule))]
        self.assertTrue(len(ways) == len(set(ways)) == 20)

    def test_what_the_locks_promise(self):
        """Strict: nobody reads or changes a key that an unfinished transaction changed. And nobody is
        left waiting."""
        chosen = random.Random(1)
        deadlocks = 0
        for _ in range(3000):
            outcome = run_schedule(random_schedule(chosen, transactions=4, keys="ABC"))
            deadlocks += outcome.deadlocks
            writer: dict[str, str] = {}
            for operation in outcome.done:
                if operation.key:
                    self.assertEqual(
                        writer.get(operation.key, operation.transaction), operation.transaction
                    )
                    if operation.kind == "w":
                        writer[operation.key] = operation.transaction
                else:
                    writer = {
                        k: name for k, name in writer.items() if name != operation.transaction
                    }
            ended = [o.transaction for o in outcome.done if not o.key]
            self.assertEqual(sorted(ended), sorted(transactions_of(outcome.asked)))
            self.assertEqual(outcome.rows[-1].locks, "none")
            self.assertTrue(serial_order(outcome.done) is not None)
        self.assertGreater(deadlocks, 100)

    def test_the_values_are_those_of_the_transactions_one_after_the_other(self):
        """The order is the one of the commits. Each write depends on everything that was read before."""
        chosen = random.Random(3)
        for _ in range(400):
            programs: dict[str, list[Step]] = {}
            for number in range(1, 5):
                name = f"T{number}"
                steps = [Step("b", name)]
                for _ in range(chosen.randint(1, 4)):
                    key = chosen.choice("ABC")

                    def compute(seen: dict[str, Value], number: int = number) -> Value:
                        return sum(value or 0 for value in seen.values()) * 3 + number

                    steps += [Step("r", name, key), Step("w", name, chosen.choice("ABC"), compute)]
                programs[name] = [*steps, Step("c", name)]
            order = [name for name, steps in programs.items() for _ in steps]
            chosen.shuffle(order)
            scheduler, committed = run_transfers(programs, order)
            alone, _ = run_transfers(
                {name: programs[name] for name in committed},
                [name for name in committed for _ in programs[name]],
            )
            for key in "ABC":
                self.assertEqual(scheduler.engine.peek(key), alone.engine.peek(key))
            self.assertTrue(not scheduler.locks.locks and not scheduler.runners)

    def test_a_transaction_can_give_up_while_it_waits(self):
        scheduler = Scheduler(Engine(Disk()))
        for step in (Step("b", "T1"), Step("b", "T2"), Step("w", "T1", "A"), Step("r", "T2", "A")):
            scheduler.run(step)
        scheduler.run(Step("a", "T2"))
        self.assertTrue(scheduler.locks.waits_for() == {} and list(scheduler.runners) == ["T1"])
