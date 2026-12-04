"""Every command from end to end, with the folder of the data in a temporary place, and the whole demo."""

import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from ptindex.paths import SAMPLE_RULES, SAMPLE_STOPWORDS
from support import WORK, needs_scraper, run

from headline_search import cli, paths


class Pipeline(unittest.TestCase):
    """From the scraper to an answer, on the recorded pages of the scraper and the small rules of ptindex."""

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.data = Path(temporary.name)
        for patch in (
            mock.patch.object(paths, "CAPTURES", self.data / "captures"),
            mock.patch.object(paths, "COLLECTION", self.data / "headlines.csv"),
            mock.patch.object(paths, "INDEX", self.data / "index"),
            mock.patch.object(
                cli,
                "analysis_files",
                lambda fetched: (SAMPLE_RULES, SAMPLE_STOPWORDS),
            ),
        ):
            patch.start()
            self.addCleanup(patch.stop)

    def refused(self, *argv: str) -> str:
        errors = io.StringIO()
        with contextlib.redirect_stderr(errors):
            self.assertEqual(cli.main([*argv], io.StringIO()), 2)
        return errors.getvalue()

    def collect(self, name: str) -> tuple[str, ...]:
        return (
            "collect",
            "--recorded",
            "--name",
            name,
            "--out",
            str(paths.CAPTURES),
        )

    @needs_scraper
    def test_collect_convert_build_and_search(self):
        """Each step says what is missing before it, and the last one finds a headline of the recorded pages."""
        self.assertIn("collect and convert", self.refused("search", "pato"))
        self.assertIn("command collect", self.refused("convert"))
        self.assertIn("collect and convert", self.refused("build"))
        self.assertIn("G1.GLOBO                2", run(*self.collect("2026-03-16")))
        self.assertIn("already there", self.refused(*self.collect("2026-03-16")))
        run("convert")
        self.assertIn("command build", self.refused("search", "pato"))
        self.assertIn("5 headlines", run("build"))
        self.assertIn("[Pato] atravessa a avenida", run("search", "pato"))
        self.assertIn("2026-03-16        1   5", run("timeline", "galinha"))
        self.assertIn("0 pairs", run("similar"))

    @needs_scraper
    def test_an_index_of_an_older_file_is_refused(self):
        """A new capture changes the collection, and the index has to be built again."""
        run(*self.collect("2026-03-16"))
        run("convert")
        run("build")
        run(*self.collect("2026-03-17"))
        run("convert")
        self.assertIn("run the command build again", self.refused("search", "pato"))
        run("build")
        self.assertIn("[Pato]", run("search", "pato"))

    def test_names_and_files_that_are_refused(self):
        """A bad name is refused before the scraper runs, and a file that is not a capture before anything is
        written."""
        with mock.patch(
            "headline_search.capture.run_scraper", side_effect=AssertionError
        ):
            for name in ("../patos", "2026-03-16-/../../patos"):
                self.assertIn("date", self.refused("collect", "--name", name))
        other = self.data / "2026-03-16.txt"
        other.write_text("nada", "utf-8")
        self.assertIn("not the output", self.refused("convert", str(other)))
        self.assertFalse(paths.COLLECTION.exists())


class Commands(unittest.TestCase):
    def test_queries_from_the_standard_input(self):
        """Without a terminal, each line is a query, and one with nothing to search does not stop the others."""
        with mock.patch("sys.stdin", io.StringIO("granizo\n\nde para\navó\n")):
            text = run("search", "--sample", "--show", "2")
        self.assertEqual(text.count("> "), 3)
        self.assertIn("not indexed", text)
        self.assertIn("M-080", text)

    def test_the_models_and_all_the_headlines(self):
        """TF-IDF answers too, and --all shows each headline on its own."""
        self.assertIn(
            "tf-idf", run("search", "--sample", "--model", "tf-idf", "granizo")
        )
        self.assertIn("similar:", run("search", "--sample", "granizo carros"))
        self.assertNotIn(
            "similar:", run("search", "--sample", "--all", "granizo carros")
        )

    def test_the_days_of_a_timeline_add_up(self):
        """Every day from the first to the last is there, also the one without captures."""
        lines = run("timeline", "--sample", "greve").splitlines()
        self.assertTrue(lines[0].startswith("5 headlines"))
        self.assertEqual(len(lines[3:]), 14)
        counts = [line.split()[1] for line in lines[3:]]
        self.assertEqual(sum(int(count) for count in counts if count != "-"), 5)
        self.assertIn("no new headlines", lines[3 + 6])

    @needs_scraper
    def test_nothing_is_written_next_to_the_scraper(self):
        """Running it from here leaves its folder as it was."""
        before = sorted(paths.SCRAPER.rglob("*"))
        with tempfile.TemporaryDirectory() as folder:
            run("collect", "--recorded", "--out", folder)
        self.assertEqual(sorted(paths.SCRAPER.rglob("*")), before)

    @needs_scraper
    def test_the_demo(self):
        """Its eight scenes run without input and every check passes."""
        text = run("demo")
        self.assertIn("8 scenes, every check passed.", text)
        self.assertEqual(text.count("   checked: "), 8)
        self.assertTrue((WORK / "build" / "demo" / "headlines.csv").is_file())


if __name__ == "__main__":
    unittest.main()
