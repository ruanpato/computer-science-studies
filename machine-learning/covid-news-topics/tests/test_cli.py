"""The terminal interface from end to end on the invented articles, its errors, and the demonstration."""

import contextlib
import io
import re
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from newstopics import cli, demo
from newstopics.terminal import Style


def run(*argv: str) -> tuple[int, str, str]:
    out, errors = io.StringIO(), io.StringIO()
    with contextlib.redirect_stderr(errors):
        status = cli.main(list(argv), out)
    return status, out.getvalue(), errors.getvalue()


class Commands(unittest.TestCase):
    """Fitting, reading and drawing the topics of the sixty invented articles, as a user would."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.folder.cleanup)
        cls.model = str(Path(cls.folder.name) / "model")
        cls.fit = run("fit", "--sample", "--model", cls.model)

    def sample(self, *argv: str) -> str:
        status, out, errors = run(*argv, "--sample", "--model", self.model)
        self.assertEqual((status, errors), (0, ""))
        return out

    def test_fit_lists_the_topics_and_their_sizes_add_up(self) -> None:
        status, out, _ = self.fit
        self.assertEqual(status, 0)
        sizes = [int(n) for n in re.findall(r"(\d+) documents  #", out)]
        self.assertEqual((len(sizes), sum(sizes)), (2, 60))
        self.assertIn("60 documents in the topics, 60 in the collection", out)

    def test_the_reports_before_the_topics(self) -> None:
        self.assertIn("hot_spring", run("phrases", "--sample")[1])
        self.assertRegex(run("dictionary", "--sample")[1], r"documents +60")
        status, out, _ = run("choose", "--sample", "--grid", "2,3", "--seeds", "102")
        self.assertEqual(status, 0)
        self.assertIn("chosen: 2 topics", out)

    def test_a_topic_a_document_and_the_weeks(self) -> None:
        self.assertIn("documents with the largest share", self.sample("topic", "1"))
        self.assertRegex(
            self.sample("document", "15"),
            r"topic +1[\s\S]*topic +2|topic +2[\s\S]*topic +1",
        )
        self.assertIn("2031-01-06", self.sample("weeks"))

    def test_compare_and_map(self) -> None:
        out = self.sample("compare")
        self.assertIn("LDA, variational", out)
        self.assertIn("NMF of TF-IDF", out)
        self.assertIn("topic-map.html", self.sample("map"))

    def test_mistakes_say_what_to_do(self) -> None:
        empty = str(Path(self.folder.name) / "empty")
        for argv, expected in (
            (("phrases", "--processed", empty), "run process"),
            (("topics", "--model", empty), "python -m newstopics fit"),
            (("topic", "9", "--sample", "--model", self.model), "has topics 1 to 2"),
            (("document", "999", "--sample", "--model", self.model), "no document"),
            (("fit", "--sample", "-k", "1", "--model", empty), "at least 2 topics"),
        ):
            status, _, errors = run(*argv)
            self.assertEqual(status, 2, argv)
            self.assertIn(expected, errors)
            self.assertNotIn("Traceback", errors)

    def test_a_bad_list_of_numbers(self) -> None:
        for text in ("2,x", "2,2"):
            with self.assertRaises(SystemExit):
                run("choose", "--sample", "--grid", text)

    def test_colours_only_when_asked_for(self) -> None:
        self.assertNotIn("\033", self.fit[1])
        self.assertIn("\033", Style(True).bold("x"))


class Demonstration(unittest.TestCase):
    """The demonstration plays its eight scenes without input, with no model of the real collection at hand."""

    def test_every_scene_passes(self) -> None:
        out = io.StringIO()
        with mock.patch.object(demo, "MODEL", Path("nowhere")):
            status = demo.run(out, Style(False))
        self.assertEqual(status, 0, out.getvalue()[-2000:])
        self.assertEqual(out.getvalue().count("checked: "), 8)
        self.assertIn("All 8 scenes passed.", out.getvalue())


if __name__ == "__main__":
    unittest.main()
