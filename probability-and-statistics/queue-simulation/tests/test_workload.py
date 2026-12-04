"""The files of the CPU scheduling simulator, served as a queue.

The folder cpu-scheduling/ has what that program printed, which is written in C and does not run in this image. The work in
c-checks/ runs it, and says whether the files are still what it prints.
"""

import random
import unittest
from pathlib import Path

from queueing import ROOT, recursion, workload

SAVED = Path(__file__).resolve().parent / "cpu-scheduling"
SAMPLES = ROOT / "operating-systems/cpu-scheduling/workloads"


class Scheduler(unittest.TestCase):
    def test_the_times_of_the_scheduler(self) -> None:
        """The four samples of the scheduler and a busy afternoon of 40 processes: the same start, finish and waiting times as
        `schedule run --policy fcfs --csv`, to the last byte."""
        files = [*sorted(SAMPLES.glob("*.txt")), SAVED / "busy-afternoon.txt"]
        self.assertEqual(len(files), 5)
        for path in files:
            saved = (SAVED / f"{path.stem}.csv").read_bytes().decode()
            found = "\n".join(workload.csv(workload.read(path))) + "\n"
            self.assertEqual(found, saved, path.name)

    def test_the_order_of_the_line(self) -> None:
        """By arrival, whatever the order of the file, and by the file for those who arrive together."""
        text = ["late 5 1", "first 0 2", "second 0 1", "third 0 9"]
        processes = workload.parse(text, "-")
        self.assertEqual(workload.line_up(processes), [1, 2, 3, 0])
        result, customers = workload.serve(processes)
        started = [result.simulation.started[k] for k in customers]
        self.assertEqual(started, [12, 0, 2, 3])

    def test_more_servers_than_the_scheduler_has(self) -> None:
        """The waits with 2 and 3 servers are the ones of the other algorithm, and every server more helps or changes nothing."""
        processes = workload.read(SAVED / "busy-afternoon.txt")
        order = workload.line_up(processes)
        arrivals = [processes[k].arrival for k in order]
        bursts = [processes[k].burst for k in order]
        totals = []
        for servers in (1, 2, 3):
            waits = workload.serve(processes, servers)[0].waits
            self.assertEqual(
                waits, recursion.kiefer_wolfowitz(servers, arrivals, bursts)
            )
            totals.append(sum(waits))
        self.assertGreater(totals[0], totals[1])
        self.assertGreaterEqual(totals[1], totals[2])


class Files(unittest.TestCase):
    def test_what_a_line_may_have(self) -> None:
        """Comments, blank lines, tabs, a missing priority and the line ends of Windows."""
        text = "# snacks\r\n\r\n toast\t0  2 # burnt\r\nsoup 1 1 7\r\n"
        self.assertEqual(
            workload.parse(text.splitlines(), "-"),
            [workload.Process("toast", 0, 2, 0), workload.Process("soup", 1, 1, 7)],
        )

    def test_what_is_refused(self) -> None:
        """Each message names the line and says what it should have."""
        cases = [
            ("", "x: no process; each line is 'name arrival burst [priority]'"),
            ("toast 0 2\nsoup 1", "x:2: expected 'name arrival burst [priority]'"),
            ("toast 0 2 1 1", "x:1: expected 'name arrival burst [priority]'"),
            ("toast 0 0", "x:1: the burst time '0' is not a whole number from 1"),
            ("toast -1 2", "x:1: the arrival time '-1' is not a whole number"),
            ("toast 0 1.5", "x:1: the burst time '1.5' is not a whole number"),
            ("toast 0 2 100", "x:1: the priority '100' is not a whole number"),
            ("p@stel 0 2", "x:1: the name 'p@stel' needs at most 15 letters"),
            ("toast 0 2\ntoast 1 2", "x:2: two processes are called 'toast'"),
            ("a 0 9999999\nb 0 2", "x: the burst times add up to more than 10000000"),
        ]
        for text, message in cases:
            with self.assertRaises(ValueError) as caught:
                workload.parse(text.splitlines(), "x")
            self.assertTrue(str(caught.exception).startswith(message), text)

    def test_the_largest_file(self) -> None:
        """10,000 processes are read and served, and one more is refused."""
        rng = random.Random(6)
        lines = [f"p{k} {rng.randint(0, 50_000)} 5" for k in range(10_000)]
        result, _ = workload.serve(workload.parse(lines, "-"))
        self.assertEqual(len(result.waits), 10_000)
        with self.assertRaisesRegex(ValueError, "more than 10000 processes"):
            workload.parse([*lines, "sock 0 1"], "-")


if __name__ == "__main__":
    unittest.main()
