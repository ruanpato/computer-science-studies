"""The terminal interface from end to end: each test says in its docstring what it demonstrates."""

import contextlib
import io
import unittest
from pathlib import Path
from unittest import mock

from ngram.cli import main

EXPECTED = Path(__file__).resolve().parent / "expected"


def run(*argv: str, stdin: str | None = None) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.ExitStack() as stack:
        stack.enter_context(contextlib.redirect_stderr(err))
        if stdin is not None:
            stack.enter_context(mock.patch("sys.stdin", io.StringIO(stdin)))
        status = main(["--no-color", *argv], out)
    return status, out.getvalue(), err.getvalue()


class Terminal(unittest.TestCase):
    def test_compare_prints_the_table_of_tests_expected(self) -> None:
        """On the sample text, the split, the vocabulary and the perplexity table are the same every time."""
        status, text, _ = run("compare", "--sample")
        self.assertEqual(status, 0)
        self.assertEqual(
            text, (EXPECTED / "compare-sample.txt").read_text(encoding="utf-8")
        )

    def test_generate_with_a_seed_prints_the_sentences_of_tests_expected(self) -> None:
        """A trigram Kneser-Ney model of Vila Marreca, with seed 5, writes the same three sentences."""
        status, text, _ = run("generate", "--sample", "--seed", "5")
        self.assertEqual(status, 0)
        self.assertEqual(
            text, (EXPECTED / "generate-sample.txt").read_text(encoding="utf-8")
        )

    def test_suggest_after_o_pato(self) -> None:
        """After 'o pato', the sample text has only seen Quincas, so he leads the suggestions."""
        status, text, _ = run("suggest", "--sample", "o", "pato")
        self.assertEqual(status, 0)
        self.assertTrue(text.startswith("quincas "), text)

    def test_suggest_reads_one_prompt_per_line_and_stops_at_an_empty_line(self) -> None:
        """Lines piped into the prompt are echoed with their suggestions; an empty line ends the session."""
        status, text, _ = run(
            "suggest", "--sample", stdin="O gato\nA Dona\n\nnever read\n"
        )
        self.assertEqual(status, 0)
        self.assertEqual(text.count("> "), 2)
        self.assertIn("> A Dona\n  marreca ", text)

    def test_without_a_command_the_arguments_go_to_suggest(self) -> None:
        """'python -m ngram --sample a dona' suggests the words after 'a dona', as the run command does."""
        status, text, _ = run("--sample", "a", "dona")
        self.assertEqual(status, 0)
        self.assertTrue(text.startswith("marreca "), text)

    def test_letters_generate_text_from_letter_trigrams(self) -> None:
        """With --unit letters, the same models write letter by letter and join words at the _ marks."""
        status, text, _ = run(
            "generate", "--sample", "--unit", "letters", "--order", "4", "--seed", "1"
        )
        self.assertEqual(status, 0)
        self.assertEqual(len(text.splitlines()), 3)
        self.assertNotIn("_", text)

    def test_counts_lists_the_most_frequent_bigrams(self) -> None:
        """The most frequent bigram of the sample is the full stop before the end of a sentence."""
        status, text, _ = run("counts", "--sample", "--top", "3")
        self.assertEqual(status, 0)
        self.assertIn(". </s>", text.splitlines()[1])

    def test_a_missing_corpus_says_how_to_fetch_it(self) -> None:
        """Without the corpus, the program exits with 2 and names the command that fetches it."""
        status, text, err = run("compare", "--corpus", "no/such/file.conllu")
        self.assertEqual(status, 2)
        self.assertEqual(text, "")
        self.assertIn("tools/fetch_dataset.py ud-portuguese-bosque", err)
        self.assertIn("--sample", err)

    def test_a_bad_parameter_is_reported_without_a_traceback(self) -> None:
        """A discount of 1 is refused for the backoff model with a message, not a traceback."""
        status, _, err = run(
            "generate", "--sample", "--method", "kn-backoff", "--parameter", "1"
        )
        self.assertEqual(status, 2)
        self.assertIn("error: a backoff model needs d < 1", err)

    def test_demo_plays_every_scene_and_passes_its_checks(self) -> None:
        """The scripted demo on the sample text runs its seven scenes and every check passes."""
        status, text, _ = run("demo", "--sample")
        self.assertEqual(status, 0, text)
        self.assertEqual(text.count("checked: "), 7)
        self.assertNotIn("FAILED", text)
        self.assertTrue(text.rstrip().endswith("All the checks of the demo passed."))


if __name__ == "__main__":
    unittest.main()
