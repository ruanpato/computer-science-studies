"""The terminal interface from end to end: each test says in its docstring what it demonstrates."""

import io
import re
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path
from unittest import mock
from xml.etree import ElementTree

from comparison import demo
from comparison.analysis import analyse
from comparison.cli import main
from comparison.experiment import load
from comparison.wilcoxon import distribution, signed_ranks

EXPECTED = Path(__file__).resolve().parent / "expected"


def run(*argv: str) -> tuple[int, str]:
    out = io.StringIO()
    status = main(["--no-color", *argv], out)
    return status, out.getvalue()


class Screen(io.StringIO):
    """An output that says it is a terminal."""

    def isatty(self) -> bool:
        return True


class Terminal(unittest.TestCase):
    def test_the_reports(self) -> None:
        """Every report of the stored experiment, line by line: the plan, the two tests, the boxes and the rest."""
        for name, *argv in (
            ("plan", "plan"),
            ("ranks", "ranks"),
            ("pairs", "pairs"),
            ("pair", "pair", "annealing", "local"),
            ("diagram", "diagram"),
            ("boxes", "boxes"),
            ("boxes-one", "boxes", "clusters-150-120"),
            ("curves", "curves", "clusters-200-123"),
            ("choices", "choices"),
            ("signs", "signs", "-4", "-1", "3", "-6", "-2", "-5"),
            ("pitfall", "pitfall", "--repeats", "500", "--runs", "1", "15"),
        ):
            with self.subTest(name):
                status, text = run(*argv)
                self.assertEqual(status, 0)
                saved = (EXPECTED / f"{name}.txt").read_text(encoding="utf-8")
                self.assertEqual(text, saved)
                self.assertTrue(text.isascii())

    def test_typed_differences(self) -> None:
        """Negative numbers are values, 0.3 and -.3 have the same size, and the rule for zeros changes the ranks."""
        _, text = run("signs", "0.3", "-.3", "1/2", "0", "--zeros", "drop")
        self.assertIn("-3/10        1.5     -", text)
        self.assertIn("0           none", text)
        _, text = run("signs", "--zeros", "pratt", "0.3", "-.3", "1/2", "0")
        self.assertIn("-3/10        2.5     -", text)
        _, text = run("signs", "0", "0")
        self.assertIn("p = 1 = 1.0000.", text)

    def test_wrong_values_are_refused_with_what_to_type(self) -> None:
        """Names and numbers that do not exist each exit with 2 and a hint."""
        for argv, message in (
            (
                ["pair", "annealing", "walking"],
                "there is no technique walking; there are random,",
            ),
            (["pair", "tabu", "tabu"], "choose two techniques."),
            (["boxes", "narnia"], "there is no instance narnia; see the command plan."),
            (["curves", "uniform-50-101"], "the curves are of uniform-200-121 and"),
            (["signs", "1", "two"], "such as -4 or 2.5, not two."),
            (["signs", "1/0"], "not 1/0."),
            (["signs", *["1"] * 101], "100 differences at most."),
            (["pitfall", "--runs", "0"], "--runs must be between 1 and 200, not 0."),
            (["pitfall", "--spread", "-1"], "--spread must be between 0 and 100"),
            (
                ["pitfall", "--instances", "200"],
                "more than 2,000 pairs; use fewer runs.",
            ),
            (
                ["pitfall", "--repeats", "100000", "--runs", "80"],
                "too much work; use fewer repeats.",
            ),
        ):
            status, text = run(*argv)
            self.assertEqual(status, 2, argv)
            self.assertIn(message, text)

    def test_colours_need_a_terminal_and_obey_no_color(self) -> None:
        """On a terminal the headers are bold; with NO_COLOR the report is plain text."""
        for variable, coloured in (("", True), ("1", False)):
            out = Screen()
            with mock.patch.dict("os.environ", {"NO_COLOR": variable}):
                main(["ranks"], out)
            self.assertEqual("\033[" in out.getvalue(), coloured)

    def test_the_demo_plays_every_scene_and_fails_when_one_is_wrong(self) -> None:
        """The demo checks each of its ten scenes, and exits with 1 when a check does not hold."""
        status, text = run("demo")
        self.assertEqual(status, 0)
        self.assertEqual(text.count("checked:"), text.count("== Scene"))
        self.assertTrue(text.rstrip().endswith("All 10 scenes passed."))
        self.assertTrue(text.isascii())
        wrong = ("A wrong scene", "It shows nothing.", list, lambda: (False, "nothing"))
        with mock.patch.object(demo, "scenes", return_value=[wrong]):
            status, text = run("demo")
        self.assertEqual(status, 1)
        self.assertIn("WRONG: nothing.", text)

    def test_the_charts(self) -> None:
        """Five SVG files that are valid XML, and the same data give the same bytes."""
        written = []
        for _ in range(2):
            with tempfile.TemporaryDirectory() as folder:
                status, text = run("plot", "--out", folder)
                self.assertEqual(status, 0)
                files = sorted(Path(folder).glob("*.svg"))
                self.assertEqual(text.count("wrote "), len(files))
                written.append({path.name: path.read_bytes() for path in files})
        self.assertEqual(written[0], written[1])
        self.assertEqual(len(written[0]), 5)
        for data in written[0].values():
            root = ElementTree.fromstring(data)
            self.assertEqual(root.tag, "{http://www.w3.org/2000/svg}svg")


class Documents(unittest.TestCase):
    def test_the_blocks_of_the_documents_are_what_the_commands_print(self) -> None:
        """Each block of the READMEs and of the notes that starts with a command is run again and compared."""
        work = EXPECTED.parent.parent
        notes = work.parent / "notes"
        # Each command runs once, also when several documents show it.
        printed: dict[str, str] = {}
        for names in (
            (work / "README.md", work / "README.pt-BR.md"),
            (
                notes / "comparing-heuristics.md",
                notes / "comparing-heuristics.pt-BR.md",
            ),
        ):
            found = []
            for path in names:
                text = path.read_text(encoding="utf-8")
                blocks = re.findall(
                    r"```text\n\$ python -m comparison ([^\n]*)\n(.*?)```",
                    text,
                    re.DOTALL,
                )
                self.assertEqual(len(blocks), text.count("$ python -m comparison "))
                self.assertGreater(len(blocks), 2, path.name)
                found.append(blocks)
                for command, shown in blocks:
                    with self.subTest(path=path.name, command=command):
                        if command not in printed:
                            printed[command] = run(*command.split())[1]
                        self.assertEqual(printed[command], shown)
            self.assertEqual(found[0], found[1])

    def test_the_sentences_of_the_documents(self) -> None:
        """The counts of the conclusions, and the two probabilities of the note about the rules for zeros."""
        experiment = load()
        medians = dict(
            zip(
                experiment.techniques,
                zip(*experiment.summaries(), strict=True),
                strict=True,
            )
        )
        wins = {"small": 0, "large": 0}
        for i, one in enumerate(experiment.instances):
            if one.cities != 100:
                size = "small" if one.cities < 100 else "large"
                wins[size] += medians["evolution"][i] < medians["nearest"][i]
        self.assertEqual(wins, {"small": 7, "large": 0})
        self.assertEqual(sum(one.cities < 100 for one in experiment.instances), 8)
        self.assertEqual(sum(one.cities > 100 for one in experiment.instances), 12)

        found = analyse(experiment)
        self.assertEqual(sum(pair.p == found.pairs[0].p for pair in found.pairs), 19)
        for pair in found.pairs:
            assert pair.shift.interval
            weak = pair.adjusted > 0.01
            self.assertEqual(pair.shift.interval[1] >= 0, weak)
            if pair.better == "memetic":
                self.assertEqual(pair.wins[2], pair.worse == "annealing")

        for zero, probability in ((0, Fraction(13, 32)), (0.5, Fraction(27, 64))):
            ranks = signed_ranks([zero, -4, -6, 10, -9, 11], "drop")
            counts = distribution(ranks.ranks)
            as_large = sum(counts[round(2 * ranks.plus) :])
            self.assertEqual(Fraction(as_large, sum(counts)), probability)


if __name__ == "__main__":
    unittest.main()
