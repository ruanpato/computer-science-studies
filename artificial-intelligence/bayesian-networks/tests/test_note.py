"""Every number of the worked examples of the concept note artificial-intelligence/notes/bayesian-networks.md, and the tables
of results of the README, in both languages."""

import subprocess
import sys
import unittest
from pathlib import Path

import numpy as np
from helpers import question
from test_sampling import BOTH, leaky_lamp

from bayesnet import library, render, report, theory
from bayesnet.exact import elimination, enumeration
from bayesnet.sampling import METHODS

WORK = Path(__file__).resolve().parents[1]
NOTES = WORK.parent / "notes"
ENGLISH, PORTUGUESE, README, LEIAME = (
    path.read_text(encoding="utf-8")
    for path in (
        NOTES / "bayesian-networks.md",
        NOTES / "bayesian-networks.pt-BR.md",
        WORK / "README.md",
        WORK / "README.pt-BR.md",
    )
)
COUNTS = (100, 300, 1000, 3000, 10_000)


def swapped(text: str, decimal: str = ",") -> str:
    """A number as Portuguese writes it: the comma and the point trade places."""
    return text.replace(",", ";").replace(".", decimal).replace(";", ".")


class Documents(unittest.TestCase):
    def assert_note(self, *numbers: str) -> None:
        for number in numbers:
            self.assertIn(number, ENGLISH)
            forms = (swapped(number), swapped(number, "{,}"))
            self.assertTrue(any(form in PORTUGUESE for form in forms), number)

    def assert_row(self, *cells: str) -> None:
        """A row of a table of the README ends with these cells."""
        row = " | ".join(cells) + " |"
        self.assertIn(f"| {row}", README)
        self.assertIn(f"| {swapped(row)}", LEIAME)

    def test_the_alarm_by_hand(self) -> None:
        """The world, the two sums, the posterior, and the factors of the elimination."""
        alarm, query, evidence = question("alarm")
        world = dict.fromkeys(alarm.names, 0) | {"Burglary": 1, "Earthquake": 1}
        self.assert_note(f"{alarm.probability(world):.6f}")
        answer = elimination(alarm, query, evidence)
        self.assert_note(f"{answer.evidence:.7f}", f"{answer.probabilities[0]:.4f}")
        first, second = (step.factor for step in answer.steps)
        self.assertEqual((first.names, second.names), (("Burglary", "Alarm"), (query,)))
        self.assert_note(*(f"{value:.6g}" for value in first.values.ravel()))
        self.assert_note(*(f"{value:.6g}" for value in second.values))
        joint = answer.probabilities * answer.evidence
        self.assert_note(f"{joint[0]:.9f}", f"{joint[1]:.8f}")
        slow = enumeration(alarm, query, evidence)
        self.assertEqual((answer.multiplications, slow.multiplications), (18, 30))
        printer = question("printer")
        self.assertEqual(elimination(*printer).multiplications, 170)
        self.assert_note(f"{enumeration(*printer).multiplications:,}")
        self.assertLess(elimination(alarm, "Alarm", {}).probabilities[0], 1 / 390)

    def test_explaining_away(self) -> None:
        alarm = library.load("alarm")
        for evidence in ({"Alarm": 0}, {"Alarm": 0, "Earthquake": 0}):
            found = elimination(alarm, "Burglary", evidence)
            self.assert_note(f"{found.probabilities[0]:.4f}")
        self.assertEqual(alarm.blanket("Burglary"), ("Earthquake", "Alarm"))
        given = {"Alarm": 0, "Earthquake": 1, "JohnCalls": 0}
        self.assert_note(
            f"{elimination(alarm, 'Burglary', given).probabilities[0]:.4f}"
        )

    def test_the_office(self) -> None:
        """The table of the two orders, and the sizes of the README."""
        for size in (4, 8, 16):
            trials = {
                t.how: t for t in report.race_orders(*report.gossip_question(size))
            }
            bad, good = trials["forward"], trials["min-fill"]
            self.assertEqual(bad.largest, 2 ** (size + 1))
            self.assert_note(
                f"| {size} | {bad.largest:,} | {bad.multiplications:,} | {good.largest} | {good.multiplications} |"
            )
        for text in (ENGLISH, PORTUGUESE):
            self.assertIn("Secret --> Heard03", text)

    def test_the_errors_of_theory(self) -> None:
        """The standard errors for 20,000 samples, and how many good draws they are worth."""
        for name in ("alarm", "cat", "lamp"):
            network, query, evidence = question(name)
            cells = []
            for method in METHODS:
                error = theory.expected_error(method, network, query, evidence, 20_000)
                cells.append(
                    f"{error[0]:.4f}" if np.isfinite(error[0]) else "$\\infty$"
                )
            row = " | ".join(cells) + " |"
            self.assertIn(f"| {row}", ENGLISH)
            self.assertIn(f"| {swapped(row)}", PORTUGUESE)
        network, query, evidence = question("alarm")
        p = elimination(network, query, evidence).probabilities[0]
        worth = [
            p
            * (1 - p)
            / theory.expected_error(m, network, query, evidence, 20_000)[0] ** 2
            for m in METHODS
        ]
        self.assertEqual([round(one) for one in worth[:2]], [42, 73])
        self.assert_note(f"{round(worth[2], -1):,.0f}")

    def test_the_bad_contact(self) -> None:
        """The effective draws of the lamp that disobeys now and then, alone and with both switches together."""
        for leak in (0.1, 0.01, 0.001, 0.0001):
            lamp, evidence = leaky_lamp(leak), {"Lamp": 0}
            p = elimination(lamp, "Upstairs", evidence).probabilities[0]
            cells = []
            for blocks in ((), BOTH):
                error = theory.gibbs_error(lamp, "Upstairs", evidence, 20_000, blocks)[
                    0
                ]
                cells.append(f"{p * (1 - p) / error**2:,.0f}")
            row = f"| {leak:g} | {cells[0]} | {cells[1]} |"
            self.assertIn(row, ENGLISH)
            self.assertIn(swapped(row), PORTUGUESE)

    def test_the_drawings(self) -> None:
        """The alarm in both notes and both READMEs is the one that the program draws."""
        drawn = render.mermaid(library.load("alarm"))
        for text in (ENGLISH, PORTUGUESE, README, LEIAME):
            self.assertIn(drawn, text)

    def test_the_results_of_the_readme(self) -> None:
        """The table and the chart of the errors, the orders of the printer and the gossip of twenty."""
        results = report.growth(*question("alarm"), COUNTS, 40, 2026)
        for k, count in enumerate(COUNTS):
            cells = [f"{count:,}"]
            for one in results:
                cells += [f"{one.measured[k]:.4f}", f"{one.expected[k]:.4f}"]
            self.assert_row(*cells)
        chart = render.growth_mermaid(results, "alarm, 40 runs of each sampler")
        for text in (README, LEIAME):
            self.assertIn(chart, text)
        for trial in report.race_orders(*question("printer")):
            self.assert_row(f"{trial.largest}", f"{trial.multiplications}")
        trials = report.race_orders(*report.gossip_question(20))
        self.assertIn(f"{trials[3].multiplications:,}", README)
        self.assertIn(f"{trials[2].multiplications}", README)

    def test_the_outputs_of_the_readme(self) -> None:
        """The two reports quoted in the README are the saved ones."""
        saved = WORK / "tests/expected"
        alarm = (saved / "query-alarm.txt").read_text(encoding="utf-8")
        lamp = (saved / "query-lamp.txt").read_text(encoding="utf-8")
        for text in (README, LEIAME):
            self.assertIn(alarm, text)
            self.assertIn(lamp.partition("\n\n")[2], text)

    def test_the_example_for_other_works(self) -> None:
        """The code of the last section of the README, with its result."""
        code = README.partition("```python\n")[2].partition("```")[0]
        self.assertIn(code, LEIAME)
        code = code.replace("/work/", f"{WORK.parents[1].as_posix()}/")
        code += "print(elimination(network, 'Rain', evidence).probabilities)"
        done = subprocess.run(
            [sys.executable, "-c", code], capture_output=True, text=True, check=True
        )
        for value in done.stdout.strip().strip("[]").split():
            self.assertIn(f"{float(value):.4f}", code)


if __name__ == "__main__":
    unittest.main()
