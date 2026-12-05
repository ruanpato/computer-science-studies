"""The terminal interface from end to end, on the collection that needs no file."""

import io
import os
import subprocess
import sys
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest import mock

from ptindex.paths import Dataset
from support import WORK, needs, paths, village

from dense import cli, reference, store


def run(*argv: str, stdin: str = "") -> tuple[int, str]:
    out = io.StringIO()
    with mock.patch.object(sys, "stdin", io.StringIO(stdin)):
        status = cli.main(argv, out)
    return status, out.getvalue()


GONE = Dataset("nothing", Path("/nowhere/at-all"), "0" * 64, "the missing model")


class CommandsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        village()  # the word vectors are learned once

    def test_the_prompt_answers_until_an_empty_line(self):
        status, text = run("ask", "--collection", "village", stdin="Que dia levo o alicate?\nprocesso 1987\n\nignored\n")  # fmt: skip
        self.assertEqual(status, 0)
        self.assertIn("read by the closest sentence", text)
        self.assertEqual(text.count("Passages used"), 2)
        self.assertIn("V-01", text)
        self.assertIn("V-15", text)

    def test_one_question_is_answered_with_its_passages(self):
        status, text = run(
            "ask", "--collection", "village", "--passages", "2", "Quem", "ensina", "viola?"
        )  # fmt: skip
        self.assertEqual(status, 0)
        self.assertIn("Quincas", text.splitlines()[0])
        self.assertIn("[2]", text)
        self.assertNotIn("[3]", text)

    def test_search_shows_passages_or_says_that_there_are_none(self):
        for way, inside in (("idf", "V-01"), ("terms", "No passage")):
            status, text = run("search", "--collection", "village", "--by", way, "alicate")  # fmt: skip
            self.assertEqual(status, 0)
            self.assertIn(inside, text)

    def test_questions_end_with_a_table_of_every_search(self):
        status, text = run("questions", "--collection", "village")
        self.assertEqual(status, 0)
        self.assertIn("10 questions", text)
        self.assertIn("BM25 and vectors", text.splitlines()[-1])

    def test_a_missing_file_says_how_to_fetch_it(self):
        with mock.patch.object(store, "SENTENCE", (GONE,)):
            status, text = run("ask", "--collection", "gazette", "Quem?")
        self.assertEqual(status, 2)
        self.assertIn("the missing model is not in data/", text)
        self.assertIn("tools/fetch_dataset.py", text)
        self.assertIn("--collection village", text)

    def test_missing_word_vectors_say_how_to_learn_them(self):
        with mock.patch.object(store, "WORD_VECTORS", Path("/nowhere/at-all")):
            status, text = run("search", "--by", "idf", "capivara")
        self.assertEqual(status, 2)
        self.assertIn("run self-study/nlp/word-embeddings run train", text)

    def test_the_closest_sentence_needs_vectors(self):
        status, text = run("ask", "--collection", "village", "--by", "terms", "Quem?")
        self.assertEqual(status, 2)
        self.assertIn("--by words", text)

    def test_a_wrong_collection_is_refused(self):
        with self.assertRaises(SystemExit), redirect_stderr(io.StringIO()):
            run("search", "--collection", "moon", "queijo")

    def test_a_difference_from_the_library_is_an_error(self):
        wrong = [("tokens", reference.Compared(False, "3 texts"))]
        with (
            mock.patch.object(reference, "differences", lambda: iter(wrong)),
            mock.patch.object(cli, "SENTENCE", ()),
            mock.patch.object(cli, "LANGUAGE", ()),
        ):
            status, text = run("check")
        self.assertEqual(status, 1)
        self.assertIn("DIFFERENT", text)

    @needs(*paths.SENTENCE)
    def test_the_sentence_model_finds_a_passage_that_shares_no_word(self):
        status, text = run("search", "--by", "sentences", "--count", "1", "roedor com prioridade no trânsito")  # fmt: skip
        self.assertEqual(status, 0)
        self.assertIn("B-01", text)


class ProcessTest(unittest.TestCase):
    def python(self, *argv: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, "-m", "dense", *argv],
            check=False,
            cwd=WORK,
            env={**os.environ, "PYTHONIOENCODING": "utf-8"},
            capture_output=True,
            encoding="utf-8",
            timeout=600,
        )

    def test_the_demo_plays_to_the_end(self):
        done = self.python("demo")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(done.stdout.count("checked: "), 6)
        self.assertNotIn("\033[", done.stdout)

    def test_the_help_names_every_command(self):
        done = self.python("--help")
        self.assertEqual(done.returncode, 0)
        for name in cli.COMMANDS:
            self.assertIn(name, done.stdout)


if __name__ == "__main__":
    unittest.main()
