"""The terminal interface from end to end, on the invented gazette."""

import contextlib
import io
import os
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ptindex import cli, paths, stats
from ptindex.terminal import Style


def run(*argv: str) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stderr(err):
        status = cli.main([*argv], out)
    return status, out.getvalue(), err.getvalue()


class Commands(unittest.TestCase):
    def test_describe_counts_the_vocabulary_after_each_step(self):
        status, out, _ = run("describe", "--sample")
        self.assertEqual(status, 0)
        self.assertIn("14 documents", out)
        self.assertIn("stemming, then folding: the terms", out)

    def test_lookup_shows_where_a_phrase_is(self):
        status, out, _ = run("lookup", "--sample", "caixa", "d'água", "--show", "1")
        self.assertEqual(status, 0)
        self.assertIn("1 document, 1 occurrence", out)
        self.assertIn("A [caixa] d'[água] do bairro", out)

    def test_lookup_without_an_answer_says_what_to_do(self):
        status, out, _ = run("lookup", "--sample", "ornitorrinco")
        self.assertEqual(status, 0)
        self.assertIn("try fewer words", out)

    def test_a_query_of_stopwords_ends_with_an_error(self):
        status, _, err = run("lookup", "--sample", "o que se")
        self.assertEqual(status, 2)
        self.assertIn("only words that are not indexed", err)

    def test_an_index_that_was_not_built_says_how_to_build_it(self):
        status, _, err = run(
            "lookup", "pato", "--index", str(paths.WORK / "build" / "nowhere")
        )
        self.assertEqual(status, 2)
        self.assertIn("python -m ptindex build", err)

    def test_missing_data_says_how_to_fetch_it(self):
        missing = paths.Dataset(
            "rslp-portuguese", Path("nowhere"), "", "the file of RSLP rules"
        )
        with mock.patch.object(paths, "RULES", missing):
            status, _, err = run("stem", "patos")
        self.assertEqual(status, 2)
        self.assertIn("uv run tools/fetch_dataset.py rslp-portuguese", err)
        self.assertIn("--sample", err)

    def test_compare_and_check_end_well(self):
        for argv in (("compare", "--sample"), ("check", "--sample", "--queries", "40")):
            with self.subTest(argv[0]):
                status, out, err = run(*argv)
                if "NLTK is not installed" in err:
                    self.skipTest("NLTK is not installed")
                self.assertEqual(status, 0, out)

    def test_colours_follow_no_color(self):
        class Terminal(io.StringIO):
            def isatty(self):
                return True

        with mock.patch.dict(os.environ, {"NO_COLOR": ""}):
            self.assertTrue(Style.for_stream(Terminal()).enabled)
            self.assertFalse(Style.for_stream(Terminal(), no_color=True).enabled)
            self.assertFalse(Style.for_stream(io.StringIO()).enabled)
        with mock.patch.dict(os.environ, {"NO_COLOR": "1"}):
            self.assertFalse(Style.for_stream(Terminal()).enabled)

    def test_the_demo_plays_to_the_end(self):
        """The whole scripted session, with every check of its scenes; without the fetched files."""
        with mock.patch.object(paths, "available", return_value=False):
            status, out, _ = run("demo")
        self.assertEqual(status, 0, out)
        self.assertIn("7 scenes, every check passed.", out)


class Zipf(unittest.TestCase):
    def test_an_exact_power_law_is_found(self):
        line = stats.fit_zipf([1_000_000 / rank for rank in range(1, 5001)])
        self.assertAlmostEqual(line.exponent, 1)
        self.assertAlmostEqual(line.scale, 1_000_000, delta=1)

    def test_the_plot_has_its_size(self):
        lines = stats.zipf_plot(
            [90, 40, 30, 20, 1], stats.fit_zipf([90, 40, 30, 20, 1])
        )
        self.assertEqual(len(lines), 18)
        self.assertTrue(lines[0].startswith("90 |"))


if __name__ == "__main__":
    unittest.main()
