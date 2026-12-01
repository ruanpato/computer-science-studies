"""The terminal interface from end to end, on the sample reviews."""

import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest import mock

from textclass.cli import main


def run(*argv: str, stdin: str = "") -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with mock.patch.object(sys, "stdin", io.StringIO(stdin)), redirect_stderr(err):
        status = main(["--no-color", *argv], out)
    return status, out.getvalue(), err.getvalue()


class Commands(unittest.TestCase):
    def test_evaluate_prints_the_baseline_both_models_and_the_matrices(self) -> None:
        status, out, _ = run("evaluate", "--sample", "--matrices")
        self.assertEqual(status, 0)
        self.assertIn("Texts: the sample reviews of Vila Marreca, 120 in all", out)
        self.assertIn("majority class", out)
        for name in ("Naive Bayes on counts", "logistic regression on tfidf"):
            self.assertIn(name, out)
        self.assertEqual(out.count("Confusion matrix:"), 4)
        self.assertNotIn("\033[", out)

    def test_compare_shows_full_agreement_with_scikit_learn(self) -> None:
        status, out, _ = run("compare", "--sample")
        self.assertEqual(status, 0)
        self.assertEqual(out.count("100.0%"), 4)

    def test_features_lists_terms_toward_each_class(self) -> None:
        status, out, _ = run("features", "--sample", "--top", "5")
        self.assertEqual(status, 0)
        self.assertIn("toward negative", out)
        self.assertIn("adorei", out)

    def test_errors_and_domains_run_on_the_sample(self) -> None:
        status, out, _ = run("errors", "--sample", "--model", "nb", "--show", "1")
        self.assertEqual(status, 0)
        self.assertIn("held-out texts misclassified", out)
        status, out, _ = run("domains", "--sample", "--model", "nb", "--folds", "4")
        self.assertEqual(status, 0)
        for place in ("cinema", "padaria", "pousada"):
            self.assertIn(place, out)

    def test_classify_explains_text_given_as_arguments(self) -> None:
        status, out, _ = run("--sample", "Que", "pão", "delicioso!")
        self.assertEqual(status, 0)
        self.assertIn("> Que pão delicioso!", out)
        self.assertIn("positive with probability", out)
        self.assertIn("delicioso", out)

    def test_the_prompt_reads_lines_until_an_empty_one(self) -> None:
        status, out, _ = run(
            "--sample", "--negation", stdin="Café frio.\nAdorei a vista\n\nignored\n"
        )
        self.assertEqual(status, 0)
        self.assertEqual(out.count("> "), 2)
        self.assertIn("negative with probability", out)
        self.assertIn("positive with probability", out)
        self.assertNotIn("ignored", out)


class Problems(unittest.TestCase):
    def test_a_missing_dataset_says_how_to_fetch_it(self) -> None:
        missing = str(Path(tempfile.gettempdir()) / "no-such-archive.zip")
        status, _, err = run("evaluate", "--data", missing)
        self.assertEqual(status, 2)
        self.assertIn(
            "uv run tools/fetch_dataset.py uci-sentiment-labelled-sentences", err
        )
        self.assertIn("--sample", err)

    def test_a_wrong_setting_is_an_error_not_a_traceback(self) -> None:
        status, _, err = run("evaluate", "--sample", "--min-df", "500")
        self.assertEqual(status, 2)
        self.assertIn("error:", err)

    def test_no_color_also_comes_from_the_environment(self) -> None:
        with mock.patch.dict(os.environ, {"NO_COLOR": "1"}):
            out = io.StringIO()
            out.isatty = lambda: True  # type: ignore[method-assign]
            main(["features", "--sample", "--top", "2"], out)
        self.assertNotIn("\033[", out.getvalue())


class Demo(unittest.TestCase):
    def test_the_demo_plays_every_scene_and_passes(self) -> None:
        status, out, _ = run("demo")
        self.assertEqual(status, 0)
        self.assertEqual(out.count("== Scene"), 8)
        self.assertNotIn("FAILED", out)
        self.assertIn("All the checks of the demo passed.", out)


if __name__ == "__main__":
    unittest.main()
