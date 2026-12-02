"""The terminal interface from end to end: each test says in its docstring what it demonstrates."""

import io
import tempfile
import unittest
from pathlib import Path
from unittest import mock
from xml.etree import ElementTree

from mcmc.cli import main

EXPECTED = Path(__file__).resolve().parent / "expected"
AGREES = "All within 4.5 standard errors."
HEALTHY = "R-hat is below 1.01 and there are 400 effective draws or more."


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

    def test_sample_prints_trace_diagnostics_and_comparison(self) -> None:
        """The share of broken mugs: a trace of four chains, the autocorrelation, R-hat, and the closed form."""
        self.assert_prints("sample-mugs.txt", "sample")

    def test_balance_prints_the_worked_example_of_the_note(self) -> None:
        """Three snacks with weights 1, 2 and 3: the matrix of Metropolis and its symmetric flow."""
        self.assert_prints("balance.txt", "balance")

    def test_models_prints_the_exact_answers(self) -> None:
        """The five models with the mean, the spread and the interval that the samplers have to find."""
        self.assert_prints("models.txt", "models")

    def test_a_good_run_is_healthy_and_agrees(self) -> None:
        """Gibbs and Hamiltonian Monte Carlo on the weights of the pasteis, with three seeds each."""
        for sampler in ("gibbs", "hmc"):
            for seed in ("2026", "1", "2"):
                _, text = run("sample", "pastel", "--sampler", sampler, "--seed", seed)
                self.assertIn(AGREES, text)
                self.assertIn(HEALTHY, text)

    def test_a_bad_run_says_not_to_use_it(self) -> None:
        """Small steps between two hills: the report warns, whatever the averages look like."""
        status, text = run("sample", "hills", "--scale", "0.3", "--draws", "1000")
        self.assertEqual(status, 0)
        self.assertIn("do not use these draws.", text)

    def test_tune_finds_a_scale_in_the_middle(self) -> None:
        """Of three scales, the middle one gives the most effective draws."""
        _, text = run("tune", "--scales", "0.05", "2.4", "50", "--draws", "1000")
        self.assertIn("The most effective draws: scale 2.4.", text)

    def test_compare_explains_a_sampler_that_is_missing(self) -> None:
        """A logistic regression has no easy conditionals, and the table says so below."""
        _, text = run("compare", "shelf", "--draws", "500")
        self.assertIn("No Gibbs sampler: its conditionals are not", text)
        self.assertEqual(text.count("metropolis"), 1)

    def test_explore_shows_the_last_frame_or_redraws_every_one(self) -> None:
        """Without a terminal there is one map and no control codes. On a terminal each draw redraws it."""
        status, text = run("explore", "shelf", "--sampler", "hmc", "--steps", "30")
        self.assertEqual(status, 0)
        self.assertEqual(text.count("draw 30 of 30"), 1)
        self.assertEqual(text.count("@"), 2)
        self.assertNotIn("\033", text)
        screen = Screen()
        with mock.patch.dict("os.environ", {"NO_COLOR": ""}):
            main(["explore", "--steps", "5", "--delay", "0.001"], screen)
        self.assertEqual(screen.getvalue().count("\033[27A"), 4)

    def test_the_map_has_the_right_way_up(self) -> None:
        """The ridge climbs from the bottom left to the top right, as its positive correlation says."""
        _, text = run("explore", "ridge", "--steps", "2", "--seed", "3")
        rows = [
            line.split("|")[1] for line in text.splitlines() if line.count("|") == 2
        ]
        middle = [row.index("#") for row in rows if "#" in row]
        self.assertEqual(middle, sorted(middle, reverse=True))

    def test_wrong_values_are_refused_with_what_to_type(self) -> None:
        """Unknown names and impossible numbers each exit with 2 and a hint."""
        cases = [
            (["sample", "dice"], "use mugs, pastel, shelf, ridge, hills."),
            (["sample", "mugs", "--sampler", "gibbs"], "its only conditional is the"),
            (["sample", "--chains", "1"], "--chains must be 2 or more, not 1."),
            (["sample", "--draws", "5"], "--draws must be 100 or more, not 5."),
            (["sample", "--scale", "0"], "the scale must be above 0, not 0."),
            (["sample", "pastel", "--sampler", "gibbs", "--scale", "1"], "no scale"),
            (["explore", "mugs"], "use pastel, shelf or ridge."),
            (["compare", "--seed", "-1"], "--seed must be 0 or more, not -1."),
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
                main(["balance"], out)
            self.assertEqual("\033[" in out.getvalue(), coloured)

    def test_the_demo_plays_every_scene_and_passes(self) -> None:
        """The demo plays its scenes, checks each one, and prints only ASCII."""
        status, text = run("demo")
        self.assertEqual(status, 0)
        self.assertEqual(text.count("checked:"), text.count("== Scene"))
        self.assertTrue(text.rstrip().endswith("All 7 scenes passed."))
        self.assertTrue(text.isascii())

    def test_plot_writes_five_svg_charts(self) -> None:
        """plot writes its charts as SVG files that parse as XML."""
        try:
            import matplotlib  # noqa: F401
        except ImportError:
            self.skipTest("matplotlib is not installed; the container image has it")
        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(run("plot", "--out", folder)[0], 0)
            names = sorted(path.name for path in Path(folder).iterdir())
            charts = ["autocorrelation", "paths", "posterior", "traces", "tuning"]
            self.assertEqual(names, [f"{name}.svg" for name in charts])
            for name in names:
                root = ElementTree.parse(Path(folder) / name).getroot()
                self.assertTrue(root.tag.endswith("svg"))


if __name__ == "__main__":
    unittest.main()
