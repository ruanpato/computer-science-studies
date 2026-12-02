"""The terminal interface from end to end: each test says in its docstring what it demonstrates."""

import io
import tempfile
import unittest
from pathlib import Path
from unittest import mock
from xml.etree import ElementTree

from markov.cli import main

EXPECTED = Path(__file__).resolve().parent / "expected"
AGREES = "All within 4.5 standard errors."


def run(*argv: str) -> tuple[int, str]:
    out = io.StringIO()
    status = main(["--no-color", *argv], out)
    return status, out.getvalue()


class Screen(io.StringIO):
    """An output that says it is a terminal."""

    def isatty(self) -> bool:
        return True


class Terminal(unittest.TestCase):
    def assert_prints(self, name: str, *argv: str) -> None:
        status, text = run(*argv)
        self.assertEqual(status, 0)
        self.assertEqual(text, (EXPECTED / name).read_text(encoding="utf-8"))

    def test_ruin_prints_the_formulas_and_the_games(self) -> None:
        """Three coins, a goal of ten and a fair game: 0.7 and 21 beside 20,000 games with seed 2026."""
        self.assert_prints("ruin.txt", "ruin")

    def test_search_shows_what_the_links_change(self) -> None:
        """Capybaras in the lake: the decree cited by others goes from second to first."""
        self.assert_prints("search.txt", "search", "capivaras", "no", "lago")

    def test_chains_prints_a_chain_and_its_classes(self) -> None:
        """The paperwork of the town hall: four states that are left for good and two ends."""
        self.assert_prints("chains-paperwork.txt", "chains", "paperwork")

    def test_every_simulation_agrees_with_its_exact_result(self) -> None:
        """Each report compares what it drew with what it computed, for the default seed and for two others."""
        for argv in (
            ["stationary"],
            ["stationary", "elevator", "--start", "second"],
            ["pagerank"],
            ["pagerank", "trap", "--to", "home", "shop"],
            ["ruin", "--p", "0.47", "--start", "8", "--goal", "20"],
            ["absorb"],
            ["absorb", "--start", "parrot"],
            ["walk", "--steps", "200"],
            ["walk", "--steps", "200", "--dimension", "3"],
            ["poisson"],
            ["poisson", "--rate", "0.5", "--hours", "3000", "--window", "4"],
        ):
            for seed in ("2026", "1", "2"):
                status, text = run(*argv, "--seed", seed)
                self.assertEqual(status, 0, argv)
                self.assertIn(AGREES, text, f"{argv} with seed {seed}")

    def test_the_diagram_is_ready_to_paste(self) -> None:
        """chains --mermaid prints the flowchart that the concept note uses."""
        status, text = run("chains", "weather", "--mermaid")
        self.assertEqual(status, 0)
        self.assertTrue(text.startswith("flowchart LR\n"))

    def test_wrong_values_are_refused_with_what_to_type(self) -> None:
        """Unknown names and impossible numbers each exit with 2 and a hint."""
        cases = [
            (["stationary", "dog"], "use cat, elevator, paperwork, weather or a"),
            (["stationary", "cat", "--start", "fly"], "it has nap, box, hunt, mug."),
            (["stationary", "paperwork"], "2 closed classes"),
            (["absorb", "--start", "lost"], "start from counter, stamp, parrot"),
            (["absorb", "cat"], "at least one state that it never leaves"),
            (["pagerank", "web"], "use brejo, trap or a text file."),
            (["pagerank", "--to", "B-99"], "the graph has no page 'B-99'"),
            (["pagerank", "--damping", "1.2"], "between 0 and 1, not 1.2."),
            (["ruin", "--start", "11"], "between 0 and 10 coins"),
            (["ruin", "--games", "0"], "--games must be at least 2, not 0."),
            (["walk", "--dimension", "4"], "1, 2 or 3 dimensions, not 4."),
            (["walk", "--seed", "-1"], "--seed must be 0 or more, not -1."),
            (["poisson", "--rate", "0"], "the rate must be above 0, not 0."),
            (["poisson", "--hours", "1"], "use a longer time or a higher rate."),
            (["search", "de"], "write other words."),
            (["search", "lago", "--weight", "-1"], "0 or more, not -1."),
        ]
        for argv, message in cases:
            status, text = run(*argv)
            self.assertEqual(status, 2, argv)
            self.assertIn(message, text)

    def test_a_query_without_answers_says_so(self) -> None:
        """A word that no act has gets a sentence instead of an empty table."""
        status, text = run("search", "submarino")
        self.assertEqual((status, text), (0, "No act has a word of the query.\n"))

    def test_colours_need_a_terminal_and_obey_no_color(self) -> None:
        """On a terminal the headers are bold; with NO_COLOR the report is plain text."""
        for variable, coloured in (("", True), ("1", False)):
            out = Screen()
            with mock.patch.dict("os.environ", {"NO_COLOR": variable}):
                main(["ruin", "--games", "100"], out)
            self.assertEqual("\033[" in out.getvalue(), coloured)

    def test_the_demo_plays_every_scene_and_passes(self) -> None:
        """The demo plays its eight scenes, checks each one, and prints only ASCII."""
        status, text = run("demo")
        self.assertEqual(status, 0)
        self.assertEqual(text.count("checked:"), 8)
        self.assertTrue(text.rstrip().endswith("All 8 scenes passed."))
        self.assertTrue(text.isascii())

    def test_plot_writes_five_svg_charts(self) -> None:
        """plot writes its charts as SVG files that parse as XML, the same ones for the same seed."""
        try:
            import matplotlib  # noqa: F401
        except ImportError:
            self.skipTest("matplotlib is not installed; the container image has it")
        with tempfile.TemporaryDirectory() as folder:
            places = [Path(folder) / "one", Path(folder) / "two"]
            for place in places:
                self.assertEqual(run("plot", "--out", str(place))[0], 0)
            names = sorted(path.name for path in places[0].iterdir())
            charts = ["convergence", "poisson", "returns", "ruin", "walk"]
            self.assertEqual(names, [f"{name}.svg" for name in charts])
            for name in names:
                one, two = ((place / name).read_bytes() for place in places)
                self.assertTrue(ElementTree.fromstring(one).tag.endswith("svg"))
                self.assertEqual(one, two)


if __name__ == "__main__":
    unittest.main()
