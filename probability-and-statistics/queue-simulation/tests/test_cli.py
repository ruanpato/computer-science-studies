"""The terminal interface from end to end: each test says in its docstring what it demonstrates.

python tests/test_cli.py --record writes the files of expected/ again, from what the commands print now.
"""

import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock
from xml.etree import ElementTree

from queueing import ROOT
from queueing.cli import main

EXPECTED = Path(__file__).resolve().parent / "expected"
LUNCH = str(ROOT / "operating-systems/cpu-scheduling/workloads/office-microwave.txt")
TWO = ("--arrival-rate", "1.6", "--servers", "2")
SESSIONS = {
    "theory": ("theory", "--arrival-rate", "2.4", "--servers", "2", "3", "4", "5"),
    "run": ("run",),
    "run-overloaded": ("run", "--arrival-rate", "1.2"),
    "run-without-formula": ("run", "--servers", "3", "--service", "mixture"),
    "run-nobody": ("run", "--customers", "0"),
    "events": ("events", *TWO),
    "watch": ("watch", *TWO, "--events", "12"),
    "compare": ("compare",),
    "compare-three": ("compare", "--servers", "3", "--loads", "0.5", "0.8"),
    "services": ("services",),
    "empty": ("empty",),
    "mistakes": ("mistakes",),
    "plan": ("plan",),
    "workload": ("workload", LUNCH),
    "workload-two": ("workload", LUNCH, "--servers", "2"),
}
# Saved too, and quoted in the README, but too slow for the tests to run again.
SLOW = {
    "coverage": ("coverage", "--customers", "20000", "--experiments", "1000"),
}


def run(*argv: str) -> tuple[int, str]:
    out = io.StringIO()
    status = main(["--no-color", *argv], out)
    return status, out.getvalue()


class Screen(io.StringIO):
    """An output that says it is a terminal."""

    def isatty(self) -> bool:
        return True


class Terminal(unittest.TestCase):
    def assert_prints(self, *names: str) -> None:
        for name in names:
            with self.subTest(session=name):
                status, text = run(*SESSIONS[name])
                self.assertEqual(status, 0)
                saved = (EXPECTED / f"{name}.txt").read_text(encoding="utf-8")
                self.assertEqual(text, saved)

    def test_the_formulas(self) -> None:
        """The measures for 2 to 5 counters, where two are not enough, and the customers that a precise answer needs."""
        self.assert_prints("theory", "plan")

    def test_one_run(self) -> None:
        """A day beside the steady state, an overloaded day, a queue without a formula, and a day when nobody comes."""
        self.assert_prints("run", "run-overloaded", "run-without-formula", "run-nobody")

    def test_the_event_loop(self) -> None:
        """The same twelve events as a table and as pictures."""
        self.assert_prints("events", "watch")

    def test_the_comparison(self) -> None:
        """M/M/1 at five loads, M/M/3 at two, and four kinds of service, beside the formulas and with intervals."""
        self.assert_prints("compare", "compare-three", "services")

    def test_the_mistakes(self) -> None:
        """What an empty beginning does, and five ways to write an interval from the same customers."""
        self.assert_prints("empty", "mistakes")

    def test_the_scheduler(self) -> None:
        """Five lunches and one microwave, or two, from the files of the CPU scheduler."""
        self.assert_prints("workload", "workload-two")
        saved = Path(__file__).parent / "cpu-scheduling/office-microwave.csv"
        text = run("workload", LUNCH, "--csv")[1]
        self.assertEqual(text, saved.read_text(encoding="utf-8"))

    def test_the_other_commands(self) -> None:
        """The commands with no saved output run, and say what they should."""
        small = ("--runs", "3", "--customers", "50")
        cases = [
            (("coverage", "--loads", "0.5", "--experiments", "20"), "8,000"),
            (("compare", *small, "--service", "constant"), "M/D/1: the simulation"),
            (("compare", *small, "--level", "0.5"), "Of right intervals at 50%"),
            (("run", "--service", "erlang", "--customers", "1"), "1 customer in"),
            (("run", "--arrival-rate", "1"), "With a load of 1 the line has no"),
            (("events", "--events", "1"), "A3 is the arrival of customer 3"),
            (("plan", "--servers", "10", "--loads", "0.8"), "M/M/10: customers"),
            (("mermaid",), "xychart-beta"),
        ]
        for argv, text in cases:
            status, printed = run(*argv)
            self.assertEqual(status, 0, argv)
            self.assertIn(text, printed)

    def test_wrong_values_are_refused_with_what_to_type(self) -> None:
        """Impossible numbers each exit with 2 and a hint."""
        cases = [
            (["theory", "--arrival-rate", "0"], "the arrival rate must be above 0"),
            (["theory", "--servers", "2", "0"], "--servers must be between 1 and"),
            (["run", "--service-rate", "-1"], "the service rate must be above 0"),
            (["run", "--customers", "-1"], "--customers must be between 0 and"),
            (["run", "--seed", "-1"], "--seed must be between 0 and"),
            (["compare", "--loads", "1"], "for ever, and there is no average"),
            (["compare", "--loads", "0"], "a load must be between 0.01 and 10"),
            (["compare", "--loads", "nan"], "a load must be between 0.01 and 10"),
            (["compare", "--runs", "1"], "--runs must be between 2 and 10,000"),
            (["compare", "--loads", "0.9999"], "use fewer runs or customers, or"),
            (["compare", "--level", "95"], "the level must be between 0 and 1"),
            (
                ["compare", "--servers", "2", "--service", "constant"],
                "there is no formula for M/D/2; use one server, or",
            ),
            (["services", "--load", "1.2"], "see the command empty."),
            (["mistakes", "--load", "0.95"], "the warm-up takes"),
            (["mistakes", "--load", "1"], "use a load below 1."),
            (["coverage", "--loads", "2"], "use a load below 1."),
            (["coverage", "--customers", "0"], "--customers must be between 1 and"),
            (
                ["coverage", "--customers", "2000000", "--experiments", "1000"],
                "use fewer experiments or customers.",
            ),
            (["empty", "--times", "0"], "--times must be above 0 and up to"),
            (["plan", "--precision", "0"], "--precision must be between 0.0001"),
            (["watch", "--delay", "-1"], "--delay must be between 0 and 10"),
            (["events", "--events", "0"], "--events must be between 1 and"),
            (["workload", "dinner.txt"], "dinner.txt could not be read."),
        ]
        for argv, message in cases:
            status, text = run(*argv)
            self.assertEqual(status, 2, argv)
            self.assertIn(message, text)

    def test_colours_need_a_terminal_and_obey_no_color(self) -> None:
        """On a terminal the headers are bold; with NO_COLOR the report is plain text."""
        for variable, coloured in (("", True), ("1", False)):
            out = Screen()
            with mock.patch.dict("os.environ", {"NO_COLOR": variable}):
                main(["theory"], out)
            self.assertEqual("\033[" in out.getvalue(), coloured)

    def test_the_animation(self) -> None:
        """On a terminal each picture clears the screen and waits. Without a delay, or in a file, the pictures follow each other.
        The clock of the machine is not asked."""
        naps: list[float] = []
        with mock.patch("queueing.animation.time.sleep", naps.append):
            out = Screen()
            main(["--no-color", "watch", "--events", "5", "--delay", "0.2"], out)
            self.assertEqual(out.getvalue().count("\033[H\033[J"), 5)
            self.assertEqual(naps, [0.2] * 5)
            still = Screen()
            main(["--no-color", "watch", "--events", "5", "--delay", "0"], still)
            self.assertNotIn("\033", still.getvalue())
            self.assertEqual(run("watch", "--events", "5")[1], still.getvalue())
        self.assertEqual(len(naps), 5)

    def test_the_animation_is_interrupted(self) -> None:
        """Ctrl-C in the middle of the animation ends the program, without a trace."""
        with mock.patch("queueing.animation.time.sleep", side_effect=KeyboardInterrupt):
            self.assertEqual(main(["watch"], Screen()), 130)

    def test_the_demo_plays_every_scene_and_passes(self) -> None:
        """The demo plays its scenes, checks each one, and prints only ASCII."""
        status, text = run("demo")
        self.assertEqual(status, 0)
        self.assertEqual(text.count("checked:"), text.count("== Scene"))
        self.assertTrue(text.rstrip().endswith("All 9 scenes passed."))
        self.assertTrue(text.isascii())

    def test_the_charts(self) -> None:
        """The three charts are SVG files that can be read."""
        with tempfile.TemporaryDirectory() as folder:
            status, text = run("plot", "--out", folder)
            self.assertEqual(status, 0)
            files = sorted(Path(folder).iterdir())
            names = [path.name for path in files]
            self.assertEqual(names, ["beginning.svg", "measures.svg", "services.svg"])
            self.assertEqual(text.count("wrote "), 3)
            for path in files:
                root = ElementTree.parse(path).getroot()
                self.assertTrue(root.tag.endswith("svg"))

    def test_the_charts_without_matplotlib(self) -> None:
        with mock.patch.dict("sys.modules", {"queueing.plots": None}):
            status, text = run("plot")
        self.assertEqual(status, 3)
        self.assertIn("pip install matplotlib", text)


def record() -> None:
    EXPECTED.mkdir(exist_ok=True)
    for name, argv in (SESSIONS | SLOW).items():
        path = EXPECTED / f"{name}.txt"
        path.write_text(run(*argv)[1], encoding="utf-8", newline="\n")
        print(f"wrote {path.name}")


if __name__ == "__main__":
    if "--record" in sys.argv:
        record()
    else:
        unittest.main()
