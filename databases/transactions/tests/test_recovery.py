"""The engine crashes at every point of scripted and random workloads, and recovers.

The right values come from a run without a crash, and not from the log: transactions.crashes says how.
"""

import random
import unittest
from dataclasses import replace

from transactions.cli import FOLDER, read_lines
from transactions.crashes import (
    OperationCounter,
    Workload,
    check,
    crash_everywhere,
    crash_in_recovery,
    measure,
    run_until,
    survivors,
)
from transactions.disk import Crash, Disk
from transactions.engine import RULES, Engine, EngineError
from transactions.records import Commit, Compensation, Update, encode, read_entries
from transactions.recovery import find_losers, recover
from transactions.scenario import Session

KEYS = "ABCDE"


def random_workload(seed: int) -> list[str]:
    """Some transactions at the same time, that commit, give up, wait, or are still there at the end."""
    chosen = random.Random(seed)
    lines = [f"buffer {chosen.randint(1, 4)}", "set A=1 B=2 C=3 D=4"]
    active: list[str] = []
    begun = 0
    checkpoint = False
    for _ in range(chosen.randint(15, 45)):
        action = chosen.random()
        if not active or (action < 0.12 and len(active) < 3):
            begun += 1
            active.append(f"T{begun}")
            lines.append(f"T{begun} begin")
        elif action < 0.65:
            key, name = chosen.choice(KEYS), chosen.choice(active)
            lines.append(
                chosen.choice(
                    [f"{name} write {key} = {chosen.randint(10, 99)}"] * 4
                    + [f"{name} delete {key}", f"{name} read {key}"]
                )
            )
        elif action < 0.78:
            lines.append(f"write back {chosen.choice(KEYS)}")
        elif action < 0.86:
            lines.append("checkpoint end" if checkpoint else "checkpoint start")
            checkpoint = not checkpoint
        else:
            name = active.pop(chosen.randrange(len(active)))
            lines.append(f"{name} {'commit' if action < 0.96 else 'abort'}")
    return lines


def assert_all_right(workload: Workload) -> int:
    results = list(crash_everywhere(workload))
    assert [result for result in results if result.problem] == []
    return len(results)


def count_undone(disk: Disk) -> int:
    return sum(isinstance(entry.record, Compensation) for entry in read_entries(disk.log, 0))


class RecoveryTest(unittest.TestCase):
    def test_a_crash_at_every_point_of_each_scenario(self):
        """The database has the changes of the committed transactions, and nothing else."""
        for path in sorted(FOLDER.glob("*.txt")):
            with self.subTest(path=str(path)):
                lines = path.read_text(encoding="utf-8").splitlines()
                crash = next(
                    (i for i, line in enumerate(lines) if line.startswith("crash")), len(lines)
                )
                self.assertGreater(assert_all_right(measure(lines[:crash])), 10)

    def test_a_crash_at_every_point_of_random_workloads(self):
        for seed in range(100):
            with self.subTest(seed=seed):
                assert_all_right(measure(random_workload(seed)))

    def test_the_random_workloads_have_what_they_should_have(self):
        """They wait, have deadlocks, steal blocks and undo, so that the test above means something."""
        results, names = [], []
        events: list[str] = []
        for seed in range(100):
            session = Session(observe=lambda event: events.append(event.kind))
            for line in random_workload(seed):
                session.execute(line)
            workload = measure(random_workload(seed))
            names += workload.operations
            results += crash_everywhere(workload, thorough=False)
        self.assertGreater(events.count("waits"), 100)
        self.assertGreater(events.count("deadlock"), 10)
        self.assertTrue(sum(result.report.undone > 0 for result in results) > 500)
        self.assertTrue(sum(result.report.repeated > 0 for result in results) > 500)
        self.assertTrue(sum(result.report.checkpoint is not None for result in results) > 500)
        self.assertTrue(sum(name.startswith("write the block") for name in names) > 500)

    def test_a_log_cut_at_every_byte(self):
        """With every block only in memory, any beginning of the log may be all that is left."""
        lines = [
            line for line in read_lines("workload") if not line.startswith(("write", "checkpoint"))
        ]
        workload = measure(
            ["buffer 10", *(line for line in lines if not line.startswith("buffer"))]
        )
        disk, _ = run_until(workload, len(workload.operations))
        self.assertEqual(disk.moving_blocks, {})
        for size in range(len(disk.log) + 1):
            left = Disk(safe_log=disk.log[:size], safe_blocks=dict(disk.safe_blocks))
            result = check(workload, 0, "", 0, left)
            self.assertEqual(result.problem, "")
            whole = [e for e in read_entries(disk.log, 0) if e.end <= size]
            self.assertTrue(result.found == sum(isinstance(e.record, Commit) for e in whole))
            self.assertTrue(result.report.cut_bytes == size - (whole[-1].end if whole else 0))

    def test_a_crash_at_every_point_of_every_recovery(self):
        """A recovery that crashes starts again, and gives the same values."""
        workload = measure(read_lines("workload"))
        crashes = 0
        for point in range(len(workload.operations) + 1):
            disk, answered = run_until(workload, point)
            for _, log_bytes, blocks in list(survivors(disk))[:3]:
                for left in crash_in_recovery(workload, disk.crash(log_bytes, blocks)):
                    self.assertEqual(check(workload, point, "", answered, left).problem, "")
                    crashes += 1
        self.assertGreater(crashes, 3000)

    def test_a_recovery_that_crashes_many_times_undoes_each_change_once(self):
        chosen = random.Random(81)
        engine = Engine(Disk(), buffer_size=2)
        engine.begin("T1")
        for number in range(40):
            engine.write("T1", chosen.choice(KEYS), number)
        engine.disk.flush_log()
        disk, before = engine.disk.crash(), []
        while True:
            before.append(count_undone(disk))
            # Enough for the redo phase and for a part of the undo phase.
            disk.before = OperationCounter(chosen.randint(1, 60))
            try:
                recovered, report = recover(disk, buffer_size=2)
                break
            except Crash:
                disk = disk.crash(len(disk.moving_log), list(disk.moving_blocks))
        self.assertGreater(len(set(before)), 3)  # it went on from where it was some times
        self.assertEqual(report.undone, 40 - before[-1])
        records = [entry.record for entry in read_entries(disk.log, 0)]
        undone = [record.undoes for record in records if isinstance(record, Compensation)]
        self.assertTrue(len(undone) == len(set(undone)) == 40)
        self.assertTrue(all(recovered.peek(key) is None for key in KEYS))

    def test_a_crash_loses_what_was_not_safe(self):
        """The disk forgets a commit that nobody flushed and a block that nobody synced."""
        disk = Disk()
        engine = Engine(disk)
        engine.begin("T1")
        engine.write("T1", "A", 1)
        engine.write_back("A")  # the record of the change goes first, and is safe
        disk.append_log(encode(Commit("T1")))
        self.assertEqual(disk.read_block("A"), b"1")
        after = disk.crash()
        self.assertTrue(after.read_block("A") is None)
        self.assertTrue([type(e.record) for e in read_entries(after.log, 0)][-1] is Update)
        self.assertEqual(recover(after)[1].losers, ["T1"])

    def test_without_a_rule_some_crash_ends_wrong(self):
        """The three rules are needed, and the test that crashes everywhere notices when one is missing."""
        for rule in RULES:
            with self.subTest(rule=rule):
                results = list(crash_everywhere(measure(read_lines("workload"), [rule])))
                self.assertTrue(any(result.problem for result in results))

    def test_the_log_before_the_checkpoint_is_not_needed(self):
        """What is before the place where the recovery starts to read can be anything."""
        workload = measure(read_lines("workload"))
        disk, answered = run_until(workload, len(workload.operations))
        disk = disk.crash()
        _, report = recover(disk.crash(), workload.buffer_size)
        self.assertTrue(0 < report.read_from <= report.checkpoint)
        spoilt = replace(disk, safe_log=b"?" * report.read_from + disk.safe_log[report.read_from :])
        engine, again = recover(spoilt, workload.buffer_size)
        self.assertEqual(again.entries, report.entries)
        self.assertTrue(
            {key: engine.peek(key) for key in workload.keys} == workload.states[answered]
        )

    def test_the_log_after_a_recovery_tells_the_whole_story(self):
        """It can be read from its first byte to its last, and every transaction in it has an end."""
        workload = measure(read_lines("workload"))
        for point in range(len(workload.operations) + 1):
            disk, _ = run_until(workload, point)
            for kept in (0, len(disk.moving_log) // 2, len(disk.moving_log)):
                engine, _ = recover(disk.crash(kept), workload.buffer_size)
                entries = list(read_entries(engine.disk.log, 0))
                self.assertEqual(entries[-1].end, engine.disk.log_size)
                self.assertEqual(find_losers(entries, None), [])

    def test_the_second_recovery_has_nothing_to_do(self):
        workload = measure(read_lines("workload"))
        disk, _ = run_until(workload, len(workload.operations))
        engine, first = recover(disk.crash(), workload.buffer_size)
        _, second = recover(engine.disk.crash(), workload.buffer_size)
        self.assertTrue(first.repeated > 0 and first.undone > 0)
        self.assertEqual(
            (second.repeated, second.undone, second.losers, len(second.entries)), (0, 0, [], 2)
        )

    def test_the_database_goes_on_after_a_recovery(self):
        """The name of a transaction that was undone can be used again."""
        engine = Engine(Disk())
        engine.begin("T1")
        engine.write("T1", "A", "lost")
        engine.disk.flush_log()
        engine, _ = recover(engine.disk.crash())
        engine.begin("T1")
        self.assertTrue(engine.read("T1", "A") is None)
        engine.write("T1", "A", "kept")
        engine.commit("T1")
        engine.begin("T1")
        engine.write("T1", "A", "lost again")
        engine.disk.flush_log()
        engine, report = recover(engine.disk.crash())
        self.assertEqual(engine.peek("A"), "kept")
        self.assertEqual((report.winners, report.losers), (["T1"], ["T1"]))

    def test_requests_that_make_no_sense(self):
        engine = Engine(Disk())
        with self.assertRaisesRegex(EngineError, "did not begin"):
            engine.write("T1", "A", 1)
        with self.assertRaisesRegex(EngineError, "no checkpoint started"):
            engine.end_checkpoint()
        engine.begin("T1")
        with self.assertRaisesRegex(EngineError, "already began"):
            engine.begin("T1")
        engine.start_checkpoint()
        with self.assertRaisesRegex(EngineError, "already started"):
            engine.start_checkpoint()
        with self.assertRaisesRegex(EngineError, "at least one block"):
            Engine(Disk(), buffer_size=0)
