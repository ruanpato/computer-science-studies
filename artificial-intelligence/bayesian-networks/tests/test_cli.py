"""The terminal interface from end to end: each test says in its docstring what it demonstrates."""

import io
import tempfile
import unittest
from pathlib import Path
from unittest import mock
from xml.etree import ElementTree

from bayesnet.cli import main

EXPECTED = Path(__file__).resolve().parent / "expected"


def run(*argv: str, typed: str = "") -> tuple[int, str]:
    out = io.StringIO()
    status = main(["--no-color", *argv], out, io.StringIO(typed))
    return status, out.getvalue()


class Screen(io.StringIO):
    """An output that says it is a terminal."""

    def isatty(self) -> bool:
        return True


class Terminal(unittest.TestCase):
    def assert_prints(self, name: str, *argv: str, typed: str = "") -> None:
        status, text = run(*argv, typed=typed)
        self.assertEqual(status, 0)
        self.assertEqual(text, (EXPECTED / name).read_text(encoding="utf-8"))

    def test_steps_of_the_alarm(self) -> None:
        """Variable elimination on the worked example of the note, factor by factor."""
        self.assert_prints("steps-alarm.txt", "steps")

    def test_query_of_the_alarm(self) -> None:
        """Five methods on one question, with the warnings about the two that had too few useful worlds."""
        self.assert_prints("query-alarm.txt", "query")

    def test_query_of_the_lamp(self) -> None:
        """Gibbs sampling stuck on two islands, and how the report says it."""
        self.assert_prints("query-lamp.txt", "query", "lamp")

    def test_grow_of_the_cat(self) -> None:
        """The table and the chart of the errors, from 100 to 10,000 samples."""
        self.assert_prints("grow-cat.txt", "grow", "cat")

    def test_show_prints_every_table(self) -> None:
        """The structure and the tables of the alarm."""
        self.assert_prints("show-alarm.txt", "show")

    def test_explore_keeps_the_evidence(self) -> None:
        """A session at the prompt: two observations, a question, two mistakes, something forgotten and a clean table."""
        typed = (
            "JohnCalls=yes\nwhy Burglary Earthquake\nAlarm=maybe\nwhat?\nforget Alarm\n"
            "Alarm=yes\nforget JohnCalls\nclear\nlist\nquit\n"
        )
        self.assert_prints("explore-alarm.txt", "explore", typed=typed)

    def test_explore_refuses_what_cannot_happen(self) -> None:
        """Impossible evidence is refused, the one from before stays, an empty line does nothing, and the end of the input ends the session."""
        status, text = run(
            "explore", "lamp", typed="Lamp=on Upstairs=up\n\nDownstairs=up\n"
        )
        self.assertEqual(status, 0)
        self.assertIn("cannot happen in lamp: its probability is 0", text)
        self.assertEqual(text.count("observed\n"), 2)

    def test_networks_and_a_network_in_a_file(self) -> None:
        """What show --as text prints is a file that the program reads, and the answer does not change."""
        status, text = run("networks")
        self.assertEqual(status, 0)
        self.assertIn("13 variables, 19 arrows, 78 numbers instead of 41,471", text)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "copy.net"
            path.write_text(run("show", "cat", "--as", "text")[1], encoding="utf-8")
            question = ("Mood", "--given", "Rug=coffee", "--method", "exact")
            self.assertEqual(
                run("query", str(path), *question), run("query", "cat", *question)
            )
            status, text = run("query", str(path))
            self.assertEqual(status, 2)
            self.assertIn("say which variable to ask about: Day, Breakfast", text)

    def test_orders_and_gossip(self) -> None:
        """The orders of elimination with their cost; the times vary, the counts do not."""
        _, text = run("orders")
        self.assertRegex(text, r"min-size +36 +166 +[\d.]+ ms")
        _, text = run("gossip", "--sizes", "4", "40")
        self.assertRegex(text, r"40 +2,199,023,255,552 +not run +- +4 +320 ")

    def test_separated_names_what_closes_each_trail(self) -> None:
        """Two trails between the mood and the mug, closed by what was observed and by a collider."""
        _, text = run("separated", "cat", "Mood", "Mug", "--given", "Breakfast")
        self.assertIn(
            "closed  Mood <- Breakfast <- Day -> Mug: Breakfast is observed", text
        )
        self.assertIn("Crash is a collider, and neither it nor anything below", text)
        self.assertIn("Mood and Mug are independent given Breakfast", text)
        self.assertIn("moves Mood by at most 0.\n", text)

    def test_mermaid(self) -> None:
        """The drawing of a network and the chart of the errors, as Mermaid."""
        _, text = run("show", "lamp", "--as", "mermaid")
        self.assertIn("flowchart TD\n    Upstairs(Upstairs)\n", text)
        self.assertIn("    Downstairs --> Lamp\n", text)
        _, text = run(
            "grow", "cat", "--mermaid", "--counts", "10", "100", "--runs", "5"
        )
        self.assertTrue(text.startswith("xychart-beta\n"))
        self.assertEqual(text.count("    line ["), 3)

    def test_wrong_values_are_refused_with_what_to_type(self) -> None:
        """Unknown names and impossible numbers each exit with 2 and a hint."""
        cases = [
            (["query", "toaster"], "use alarm, cat, printer, lamp, gossip or the path"),
            (
                ["query", "alarm", "Dog"],
                "it has Burglary, Earthquake, Alarm, JohnCalls",
            ),
            (["query", "alarm", "Alarm", "--given", "Alarm=yes"], "take it out of one"),
            (["query", "alarm", "Alarm", "--given", "Burglary"], "as Name=state, not"),
            (["query", "alarm", "Alarm", "--given", "Burglary=cat"], "it has yes, no."),
            (["query", "cat", "Mug", "--given", "Rug=clean", "Rug=coffee"], "twice."),
            (["query", "--samples", "0"], "between 1 and 2,000,000, not 0."),
            (["query", "--samples", "50"], "Gibbs sampling needs --samples 80 or more"),
            (["query", "lamp", "--block", "Upstairs,Cat"], "has no variable 'Cat'"),
            (["query", "--seed", "-1"], "--seed must be between 0 and"),
            (["grow", "--counts", "10"], "two or more different numbers above 0."),
            (["grow", "--counts", "10", "1000000"], "too many to keep"),
            (["grow", "lamp"], "cannot reach every world"),
            (["grow", "gossip"], "too many to list"),
            (["gossip", "--sizes", "0"], "--sizes must be between 1 and 99."),
            (["separated", "cat", "Mug", "Mug"], "two different variables"),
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
                main(["steps"], out)
            self.assertEqual("\033[" in out.getvalue(), coloured)

    def test_the_demo_plays_every_scene_and_passes(self) -> None:
        """The demo plays its scenes, checks each one, and prints only ASCII."""
        status, text = run("demo")
        self.assertEqual(status, 0)
        self.assertEqual(text.count("checked:"), text.count("== Scene"))
        self.assertTrue(text.rstrip().endswith("All 9 scenes passed."))
        self.assertTrue(text.isascii())

    def test_plot_writes_three_svg_charts(self) -> None:
        """plot writes its charts as SVG files that parse as XML."""
        try:
            import matplotlib  # noqa: F401
        except ImportError:
            self.skipTest("matplotlib is not installed; the container image has it")
        from bayesnet import plots

        with (
            tempfile.TemporaryDirectory() as folder,
            mock.patch.object(plots, "COUNTS", (100, 1000)),
        ):
            self.assertEqual(run("plot", "--out", folder)[0], 0)
            names = sorted(path.name for path in Path(folder).iterdir())
            self.assertEqual(names, ["errors.svg", "orders.svg", "running.svg"])
            for name in names:
                root = ElementTree.parse(Path(folder) / name).getroot()
                self.assertTrue(root.tag.endswith("svg"))


if __name__ == "__main__":
    unittest.main()
