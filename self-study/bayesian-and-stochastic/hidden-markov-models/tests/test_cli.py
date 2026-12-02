"""The terminal interface from end to end: each test says in its docstring what it demonstrates."""

import io
import re
import tempfile
import unittest
from pathlib import Path
from unittest import mock
from xml.etree import ElementTree

from hmm.cli import main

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
    def assert_prints(self, name: str, *argv: str) -> None:
        status, text = run(*argv)
        self.assertEqual(status, 0)
        self.assertEqual(text, (EXPECTED / name).read_text(encoding="utf-8"))

    def test_likelihood_prints_the_table_worked_by_hand(self) -> None:
        """Nap, box, splash: alpha, beta and the likelihood 0.0244, found in four ways."""
        self.assert_prints("likelihood-weather.txt", "likelihood")

    def test_decode_shows_a_path_that_the_machine_cannot_follow(self) -> None:
        """The coffee machine: Viterbi gives a possible path, the state-by-state choice does not."""
        self.assert_prints("decode-coffee.txt", "decode", "--model", "coffee")

    def test_trellis_draws_one_frame_for_each_step_and_the_path(self) -> None:
        """Three steps forward and one backwards, the path in brackets and '='."""
        self.assert_prints("trellis-weather.txt", "trellis")

    def test_decode_marks_the_guesses_on_a_sample(self) -> None:
        """120 rolls drawn with seed 2026: the truth and both guesses, aligned in strips."""
        status, text = run("decode", "--model", "dice", "--sample", "120")
        self.assertEqual(status, 0)
        for name in ("truth", "Viterbi", "posterior"):
            strip = "".join(re.findall(rf"^{name} +([FL]+)$", text, re.MULTILINE))
            self.assertEqual(len(strip), 120)
        self.assertIn("of 120 positions", text)

    def test_learn_shows_a_history_that_never_goes_down(self) -> None:
        """Baum-Welch on 300 symbols of the weather model: the printed ln P(data) only grows."""
        status, text = run(
            "learn", "--model", "weather", "--length", "300", "--restarts", "2"
        )
        self.assertEqual(status, 0)
        history = text[text.index("iteration      ") : text.index("True model:")]
        values = [float(line.split()[1]) for line in history.split("\n")[1:] if line]
        self.assertGreater(len(values), 5)
        self.assertEqual(values, sorted(values))
        self.assertIn("Learned model, states matched by their emissions:", text)

    def test_a_sample_can_be_given_back_to_the_program(self) -> None:
        """The first line of sample is a sequence that likelihood accepts."""
        _, text = run("sample", "--length", "8", "--seed", "5")
        status, report = run("likelihood", *text.splitlines()[0].split())
        self.assertEqual(status, 0)
        self.assertIn("all 256 paths, one by one", report)

    def test_a_long_sequence_gets_a_summary_instead_of_a_table(self) -> None:
        """2,000 naps: a probability below the smallest double is shown by its logarithm."""
        status, text = run("likelihood", *["nap"] * 2000)
        self.assertEqual(status, 0)
        self.assertNotIn("alpha, forward", text)
        self.assertIn("below 1e-308", text)
        self.assertIn("2^2000 paths", text)

    def test_wrong_values_are_refused_with_what_to_type(self) -> None:
        """An unknown symbol, an unknown model and impossible numbers each exit with 2 and a hint."""
        cases = [
            (["decode", "meow"], "it has nap, box, splash."),
            (["likelihood", "--model", "snow"], "use coffee, dice, weather or a .json"),
            (["sample", "--length", "0"], "--length must be at least 1, not 0."),
            (["learn", "--seed", "-1"], "--seed must be 0 or more, not -1."),
            (["decode", "nap", "--sample", "5"], "not both."),
            (["trellis", *["nap"] * 13], "at most 12 observations"),
        ]
        for argv, message in cases:
            status, text = run(*argv)
            self.assertEqual(status, 2, argv)
            self.assertIn(message, text)

    def test_colours_need_a_terminal_and_obey_no_color(self) -> None:
        """On a terminal the trellis is redrawn in colour; with NO_COLOR it is plain text."""
        for variable, coloured in (("", True), ("1", False)):
            out = Screen()
            with mock.patch.dict("os.environ", {"NO_COLOR": variable}):
                main(["trellis", "--delay", "0.001"], out)
            self.assertEqual("\033[" in out.getvalue(), coloured)

    def test_the_demo_plays_every_scene_and_passes(self) -> None:
        """The demo plays its six scenes, checks each one, and prints only ASCII."""
        status, text = run("demo")
        self.assertEqual(status, 0)
        self.assertEqual(text.count("checked:"), 6)
        self.assertTrue(text.rstrip().endswith("All 6 scenes passed."))
        self.assertTrue(text.isascii())

    def test_plot_writes_two_svg_charts(self) -> None:
        """plot writes the learning curves and the posteriors as SVG files that parse as XML."""
        try:
            import matplotlib  # noqa: F401
        except ImportError:
            self.skipTest("matplotlib is not installed; the container image has it")
        with tempfile.TemporaryDirectory() as folder:
            status, _ = run(
                "plot", "--length", "200", "--iterations", "20", "--out", folder
            )
            self.assertEqual(status, 0)
            names = sorted(path.name for path in Path(folder).iterdir())
            self.assertEqual(names, ["baum-welch.svg", "posterior.svg"])
            for name in names:
                root = ElementTree.parse(Path(folder) / name).getroot()
                self.assertTrue(root.tag.endswith("svg"))


if __name__ == "__main__":
    unittest.main()
