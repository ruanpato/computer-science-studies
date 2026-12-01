"""The terminal interface from end to end, on the Capybara Courier and the sample lexicon."""

import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path

from newsprep.cli import main


def run(*argv: str) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with redirect_stderr(err):
        status = main(["--no-color", *argv], out)
    return status, out.getvalue(), err.getvalue()


class Commands(unittest.TestCase):
    def test_describe_counts_rows_drops_and_months(self) -> None:
        status, out, _ = run("describe", "--sample")
        self.assertEqual(status, 0)
        self.assertIn("Collection: the sample collection of the Capybara Courier", out)
        self.assertRegex(out, r"duplicates\s+1 ")
        self.assertIn("2020-04       4", out)
        self.assertNotIn("\033[", out)

    def test_process_writes_the_three_files(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            status, out, _ = run(
                "process", "--sample", "--lexicon", "sample", "--out", folder
            )
            self.assertEqual(status, 0)
            self.assertIn(
                "8 rows, 6 kept, 1 duplicates dropped, malformed rows dropped: 6", out
            )
            manifest = json.loads(
                (Path(folder) / "manifest.json").read_text(encoding="utf-8")
            )
            self.assertEqual(manifest["documents"], 6)
            self.assertEqual(manifest["lexicon"]["name"], "mini-lexicon.txt")

    def test_show_traces_every_field_of_one_article(self) -> None:
        status, out, _ = run("show", "--sample", "--lexicon", "sample", "4")
        self.assertEqual(status, 0)
        for heading in ("title", "description", "text", "no stopwords (", "lemmas ("):
            self.assertIn(heading, out)
        self.assertIn("library lend book bicycle courier", out)

    def test_show_an_unknown_id_says_what_ids_are(self) -> None:
        status, _, err = run("show", "--sample", "--lexicon", "sample", "6")
        self.assertEqual(status, 2)
        self.assertIn("no article with the id 6; ids are the first column", err)

    def test_check_puts_raw_and_processed_side_by_side(self) -> None:
        status, out, _ = run("check", "--sample", "--lexicon", "sample", "-n", "3")
        self.assertEqual(status, 0)
        self.assertEqual(out.count("title, raw"), 3)
        self.assertEqual(out.count("title, processed"), 3)
        self.assertIn("not in the lexicon, kept as they are", out)

    def test_text_explains_each_lemma(self) -> None:
        status, out, _ = run(
            "text", "--lexicon", "sample", "The", "ducks", "drove", "tractors"
        )
        self.assertEqual(status, 0)
        self.assertIn("drove -> drive: verb 'drive' (from the exception list)", out)

    def test_lemma_lists_every_candidate_and_marks_the_choice(self) -> None:
        status, out, _ = run("lemma", "--lexicon", "sample", "springs")
        self.assertEqual(status, 0)
        self.assertRegex(out, r"noun\s+spring\s+rule\s+5\s+<- chosen")
        self.assertRegex(out, r"verb\s+spring\s+rule\s+2\s*\n")

    def test_stats_lists_each_step(self) -> None:
        status, out, _ = run("stats", "--sample", "--lexicon", "sample", "--top", "3")
        self.assertEqual(status, 0)
        for step in ("tokens", "lower case", "words", "no stopwords", "lemmas"):
            self.assertIn(step, out)

    def test_a_missing_wordnet_says_how_to_fetch_it(self) -> None:
        status, _, err = run(
            "lemma",
            "--lexicon",
            "wordnet",
            "--wordnet",
            "nowhere/WordNet-3.0.tar.gz",
            "ducks",
        )
        self.assertEqual(status, 2)
        self.assertIn("uv run tools/fetch_dataset.py wordnet", err)

    def test_a_missing_csv_is_an_error_not_a_traceback(self) -> None:
        status, _, err = run("describe", "--csv", "nowhere.csv")
        self.assertEqual(status, 2)
        self.assertIn("newsprep:", err)


class Demo(unittest.TestCase):
    def test_the_demo_plays_every_scene_and_checks_each(self) -> None:
        """The scripted tour runs without input and every one of its checks passes."""
        status, out, _ = run("demo")
        self.assertEqual(status, 0)
        self.assertIn("All 7 scenes passed.", out)
        self.assertNotIn("FAILED", out)


if __name__ == "__main__":
    unittest.main()
