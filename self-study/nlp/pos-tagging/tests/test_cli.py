"""The terminal interface from end to end: each test says in its docstring what it demonstrates."""

import io
import unittest
from pathlib import Path
from unittest import mock

from postag.cli import main

EXPECTED = Path(__file__).resolve().parent / "expected"


class Screen(io.StringIO):
    """An output that says it is a terminal."""

    def isatty(self) -> bool:
        return True


def run(*argv: str, typed: str = "") -> tuple[int, str]:
    out = io.StringIO()
    with mock.patch("sys.stdin", io.StringIO(typed)):
        status = main(["--no-color", *argv], out)
    return status, out.getvalue()


class Terminal(unittest.TestCase):
    def assert_prints(self, name: str, *argv: str) -> None:
        status, text = run(*argv)
        self.assertEqual(status, 0)
        self.assertEqual(text, (EXPECTED / name).read_text(encoding="utf-8"))

    def test_tag_shows_each_word_with_its_tag_and_its_probability(self) -> None:
        """'O pato não nada nada.' on the sample text: a verb, then a pronoun."""
        self.assert_prints(
            "tag-sample.txt", "tag", "--sample", "O", "pato", "não", "nada", "nada."
        )

    def test_evaluate_prints_accuracy_matrix_scores_and_mistakes(self) -> None:
        """The bigram model on the sample text, beside the most frequent tag."""
        self.assert_prints(
            "evaluate-sample.txt", "evaluate", "--sample", "--order", "2"
        )

    def test_compare_prints_one_row_for_each_addition(self) -> None:
        """From the baseline to trigrams, on the sample text."""
        self.assert_prints("compare-sample.txt", "compare", "--sample")

    def test_the_prompt_tags_each_line_until_an_empty_one(self) -> None:
        """Two sentences typed at the prompt, one with a contraction, then an empty line."""
        status, text = run(
            "tag", "--sample", typed="O gato dorme.\nNa lagoa, o pato canta.\n\n"
        )
        self.assertEqual(status, 0)
        self.assertIn("> O/DET gato/NOUN dorme/VERB ./PUNCT\n", text)
        self.assertIn("> Em/ADP a/DET lagoa/NOUN ,/PUNCT o/DET pato/NOUN", text)

    def test_tune_shows_the_choices_on_the_development_part(self) -> None:
        """The grid runs on the sample text, starting from the settings of the program."""
        status, text = run("tune", "--sample", "--order", "2")
        self.assertEqual(status, 0)
        self.assertIn("start", text)
        self.assertIn("suffix_strength", text)
        self.assertNotIn("trigram_strength", text)

    def test_a_missing_corpus_is_reported_with_the_command_that_fetches_it(
        self,
    ) -> None:
        """Without the treebank, the message names the file, the script and --sample."""
        missing = {part: Path(__file__).parents[4] / "data" / "no" for part in "abc"}
        with mock.patch("postag.data.FILES", missing):
            status, text = run("evaluate")
        self.assertEqual(status, 2)
        self.assertIn("tools/fetch_dataset.py ud-portuguese-bosque", text)
        self.assertIn("--sample", text)

    def test_colours_need_a_terminal_and_obey_no_color(self) -> None:
        """On a terminal each tag has its colour; with NO_COLOR the line is plain text."""
        for variable, coloured in (("", True), ("1", False)):
            out = Screen()
            with mock.patch.dict("os.environ", {"NO_COLOR": variable}):
                main(["tag", "--sample", "O", "pato", "nada."], out)
            self.assertEqual("\033[32mpato\033[0m" in out.getvalue(), coloured)

    def test_nothing_to_tag_is_said(self) -> None:
        _, text = run("tag", "--sample", " ")
        self.assertIn("There is no word to tag.", text)

    def test_the_demo_plays_every_scene_and_passes(self) -> None:
        """The demo plays its six scenes on the sample text and checks each one."""
        status, text = run("demo")
        self.assertEqual(status, 0)
        self.assertEqual(text.count("checked:"), 6)
        self.assertTrue(text.rstrip().endswith("All 6 scenes passed."))


if __name__ == "__main__":
    unittest.main()
