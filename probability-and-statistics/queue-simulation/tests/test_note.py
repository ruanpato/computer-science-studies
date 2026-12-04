"""The numbers, the tables and the charts of the concept note and of the README, in both languages."""

import math
import re
import unittest
from pathlib import Path

from queueing import engine, experiment, report, theory, transient
from queueing.experiment import queue_at
from queueing.mistakes import pretended_coverage

WORK = Path(__file__).resolve().parents[1]
EXPECTED = WORK / "tests/expected"


def read(folder: Path, name: str) -> tuple[str, str]:
    return tuple(
        (folder / f"{name}{end}").read_text(encoding="utf-8")
        for end in (".md", ".pt-BR.md")
    )


NOTE = read(WORK.parent / "notes", "queueing")
README = read(WORK, "README")


def saved(name: str) -> str:
    return (EXPECTED / f"{name}.txt").read_text(encoding="utf-8")


def swapped(text: str, decimal: str = ",") -> str:
    """A number as Portuguese writes it: the comma and the point trade places."""
    return text.replace(",", ";").replace(".", decimal).replace(";", ".")


class Documents(unittest.TestCase):
    def assert_says(self, texts: tuple[str, str], *numbers: str) -> None:
        english, portuguese = texts
        for number in numbers:
            # The whole number, and not the end of a longer one.
            pattern = rf"(?<![\d.,}}]){re.escape(number)}(?!\d)"
            self.assertRegex(english, pattern)
            forms = (swapped(number), swapped(number, "{,}"))
            patterns = [rf"(?<![\d.,}}]){re.escape(form)}(?!\d)" for form in forms]
            self.assertRegex(portuguese, "|".join(patterns))

    def assert_row(self, texts: tuple[str, str], *cells: str) -> None:
        """A table has these cells, one after the other."""
        row = "| " + " | ".join(cells) + " |"
        self.assertIn(row, texts[0])
        self.assertIn(swapped(row), texts[1])

    def test_the_queue_solved_by_hand(self) -> None:
        """Every row of the table of events, and the two accounts below it."""
        one = engine.Simulation(2, [0, 1, 2, 3, 8, 8], [5, 4, 3, 1, 2, 2])
        rows = 0
        while len(one.events) > 0:
            event = one.step()
            waiting = [
                f"{later.time:g} {later.kind.name[0]}{later.customer + 1}"
                for later in one.events.waiting()
            ]
            name = f"{event.kind.name[0]}{event.customer + 1}"
            busy, line = min(one.inside, 2), len(one.line)
            cells = f"| {event.time:g} | {name} | {busy} | {line} | "
            for text, empty in zip(NOTE, ("(empty)", "(vazia)"), strict=True):
                self.assertIn(cells + (", ".join(waiting) or empty) + " |", text)
            rows += 1
        self.assertEqual(rows, 12)
        result = engine.Result(one)
        self.assertEqual(result.waits, [0, 0, 3, 2, 0, 0])
        self.assertEqual(one.time_with, [0, 3, 4, 1, 2])
        self.assert_says(NOTE, f"{result.queue_length:g}", f"{result.utilisation:g}")

    def test_the_charts(self) -> None:
        """The three charts are the ones that the command mermaid prints."""
        charts = report.charts(2026)
        self.assertEqual(len(charts), 3)
        for chart in charts.values():
            for text in NOTE:
                self.assertIn(f"```mermaid\n{chart}\n```", text)

    def test_the_worked_formulas(self) -> None:
        """Three counters on a rainy day, the four kinds of service, and the digits of a power."""
        self.assert_says(NOTE, *(f"{theory.erlang_b(k, 2.4):.4f}" for k in (1, 2, 3)))
        self.assert_says(NOTE, f"{theory.erlang_c(3, 2.4):.4f}")
        for servers in (3, 4):
            self.assert_says(NOTE, f"{theory.mmc(2.4, 1, servers).waiting:.5g}")
        self.assertEqual(theory.mmc(2.4, 1, 2).waiting, math.inf)
        self.assertEqual(len(str(180**200)), 452)
        for law in ("constant", "erlang", "exponential", "mixture"):
            queue = queue_at(0.8, law)
            wait = f"{queue.theory.waiting:g}"
            self.assert_row(NOTE, f"{queue.service.variation:g}", wait)
            self.assertIn(queue.name, NOTE[0])
        for servers, wait in ((1, 1), (2, 1 / 3)):
            self.assertAlmostEqual(queue_at(0.5, servers=servers).theory.waiting, wait)

    def test_the_warm_up(self) -> None:
        """The relaxation times, the end of the warm-up, and how near the steady state the queue is there."""
        relaxed = [f"{queue_at(load).relaxation:,.0f}" for load in (0.8, 0.9, 0.99)]
        self.assertEqual(relaxed[2], "39,800")
        self.assert_says(NOTE, "90", "380", relaxed[2])
        self.assertEqual([round(float(one), -1) for one in relaxed[:2]], [90, 380])
        queue = queue_at(0.8)
        for texts in (NOTE, README):
            self.assert_says(texts, f"{queue.warm_up:.0f}")
        inside = transient.means(0.8, 1, 1, [queue.warm_up])[0]
        self.assert_says(NOTE, f"{100 * inside / queue.theory.number_inside:.2f}%")
        one, many = theory.waits_variance(0.8), theory.waits_settling(0.8)
        self.assert_says(NOTE, f"{one:.0f}", f"{many:,.0f}", f"{many / one:.0f}")
        self.assertEqual(round(math.sqrt(many / one)), 9)
        self.assertEqual(round(100 * pretended_coverage(0.8, 0.95)), 17)
        slow = theory.waits_settling(0.9)
        self.assert_says(NOTE, f"{slow:,.0f}", f"{math.sqrt(slow / many):.1f}")

    def test_the_recipes_and_the_plan(self) -> None:
        """The tables that come from the commands mistakes and plan."""
        lines = [re.split(r"  +", line) for line in saved("mistakes").splitlines()]
        found = [cells for cells in lines if len(cells) == 5 and "%" in cells[3]]
        self.assertEqual(len(found), 5)
        for name, centre, half, held, _ in found:
            self.assertIn(f"| {name} | {centre} | {half} | {held} |", NOTE[0])
            self.assertIn(f"| {name} | {held} |", README[0])
            self.assertIn(swapped(f" | {centre} | {half} | {held} |"), NOTE[1])
            self.assertIn(swapped(f" | {held} |"), README[1])
        rows = [line.split() for line in saved("plan").splitlines()[3:8]]
        for cells in rows:
            self.assert_row(NOTE, *cells)
        self.assert_says(README, rows[-1][2])

    def test_the_results_of_the_readme(self) -> None:
        """The comparison at five loads, the first turns of the loop, one picture, and the microwave."""
        pattern = r"^(0\.\d) +waiting time Wq +(\S+) +(\S+) +(\S+)$"
        found = re.findall(pattern, saved("compare"), re.MULTILINE)
        self.assertEqual(len(found), 5)
        for cells in found:
            self.assert_row(README, *cells)
        turns = "\n".join(saved("events").splitlines()[2:8])
        picture = saved("watch").split("\n\n")[8]
        for text in README:
            self.assertIn(f"```text\n{turns}\n```", text)
            self.assertIn(f"```text\n{picture}\n```", text)
        for name in ("workload", "workload-two"):
            wait = re.search(r"waiting time (\S+) on average", saved(name))
            self.assert_says(README, wait[1])
        self.assert_says(README, f"{experiment.MOST_CUSTOMERS:,}")

    def test_the_coverage(self) -> None:
        """The table of the README is the saved report of 1,000 experiments. It takes a minute or two to compute, so only
        `test_cli.py --record` makes it again."""
        rows = [line.split() for line in saved("coverage").splitlines()[4:]]
        self.assertEqual([cells[0] for cells in rows], ["0.5", "0.8", "0.9"])
        for load, _, _, _, held, error in rows:
            self.assert_row(README, load, held, error)
        self.assert_says(NOTE, rows[1][4])


if __name__ == "__main__":
    unittest.main()
