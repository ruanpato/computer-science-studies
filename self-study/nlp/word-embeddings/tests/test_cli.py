"""The terminal interface from end to end, on the invented text, and the comparison with the saved measures of gensim."""

import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest import mock

import numpy as np

WORK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WORK))

from wordvec import cli, corpora, runs, village
from wordvec.evaluation import purity, solve, total
from wordvec.runs import PLANS, load_run, relations_of
from wordvec.vectors import Vectors

EXPECTED = WORK / "tests" / "expected"


def call(*argv: str) -> tuple[int, str]:
    out = io.StringIO()
    return cli.main(argv, out), out.getvalue()


class VillageTest(unittest.TestCase):
    """Every command on vectors of the invented text, learned once into a folder of the tests."""

    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.folder = Path(folder.name)
        patch = mock.patch.object(runs, "BUILD", cls.folder)
        patch.start()
        cls.addClassCleanup(patch.stop)
        cls.status, cls.printed = call("train", "--corpus", "village")
        cls.path = cls.folder / "village-skipgram.txt"

    def test_training_says_what_it_did_and_writes_the_vectors_and_the_run(self):
        self.assertEqual(self.status, 0)
        self.assertIn("108,000 words of text, 110 in the vocabulary", self.printed)
        self.assertIn("100% of the training", self.printed)
        self.assertEqual(Vectors.load(self.path).matrix.shape, (110, 30))
        run = load_run(self.path)
        self.assertEqual(run.plan, PLANS["village"])
        self.assertEqual(run.analogies[-1][1:], (1.0, 1.0))

    def test_the_answers_of_the_prompt_are_those_of_the_commands(self):
        code = "import sys; from wordvec.cli import main; sys.exit(main())"
        lines = "pastel\ngato gatinho pato\nPastel pudim\nganso\na b c d\n\n"
        asked = subprocess.run(
            [sys.executable, "-c", code, "ask", "--vectors", str(self.path)],
            input=lines,
            capture_output=True,
            encoding="utf-8",
            cwd=WORK,
            env={**os.environ, "PYTHONIOENCODING": "utf-8"},
            check=True,
        ).stdout
        _, neighbours = call("neighbours", "--corpus", "village", "pastel")
        _, analogy = call("analogy", "--corpus", "village", "gato", "gatinho", "pato")
        self.assertIn(neighbours, asked)
        self.assertIn(analogy, asked)
        self.assertRegex(asked, r"cosine of pastel and pudim: 0\.9\d\d")
        self.assertIn("'ganso' is not one of the words that have a vector.", asked)
        self.assertIn("Type one word, two or three.", asked)

    def test_the_neighbours_of_a_food_are_the_other_foods(self):
        _, printed = call("neighbours", "--corpus", "village", "pastel", "--top", "5")
        found = {line.split()[1] for line in printed.splitlines()[1:]}
        self.assertEqual(found, set(village.GROUPS["food"]) - {"pastel"})

    def test_the_report_of_the_measures(self):
        status, printed = call("evaluate", "--corpus", "village")
        expected = (EXPECTED / "evaluate-village.txt").read_text(encoding="utf-8")
        self.assertEqual((status, printed), (0, expected))

    def test_the_charts_have_the_words_and_the_curves(self):
        status, _ = call(
            "plot", "--corpus", "village", "--out", str(self.folder / "plots")
        )
        self.assertEqual(status, 0)
        for name in ("village-map.svg", "village-training.svg"):
            chart = (self.folder / "plots" / name).read_text(encoding="utf-8")
            self.assertTrue(chart.startswith("<?xml"))
            self.assertGreater(len(chart), 10_000)

    def test_gensim_on_the_same_text_finds_the_same_structure(self):
        """The saved run of gensim, with the same settings on the same sentences: both solve every planted analogy and
        keep every group together, and the neighbours of a food are the same five."""
        saved = json.loads(cli.GENSIM.read_text(encoding="utf-8"))
        self.assertTrue(saved["files"]["gensim_reads_this_work"])
        self.assertTrue(saved["files"]["this_work_reads_gensim"])
        runs_of_village = [r for r in saved["runs"] if r["corpus"] == "village"]
        self.assertEqual(len(runs_of_village), 2)
        mine = Vectors.load(self.path)
        score = total(solve(mine, relations_of("village")))
        for run in runs_of_village:
            with self.subTest(model=run["model"]):
                self.assertEqual(run["vocabulary"], len(mine))
                asked, solved, _, baseline = run["analogies"]["animal and its young"]
                self.assertEqual((asked, baseline), (score.asked, score.baseline))
                self.assertEqual(solved, score.solved)
                self.assertEqual(run["purity"], purity(mine, village.GROUPS))
                theirs = set(run["neighbours"]["pastel"][:5])
                ours = {word for word, _ in mine.neighbours("pastel", 5)}
                self.assertEqual(theirs, ours)


class MessagesTest(unittest.TestCase):
    def test_vectors_that_were_not_learned(self):
        with (
            tempfile.TemporaryDirectory() as folder,
            mock.patch.object(runs, "BUILD", Path(folder)),
        ):
            status, printed = call("evaluate", "--model", "cbow")
        self.assertEqual(status, 2)
        self.assertIn("word-embeddings run train --model cbow", printed)
        self.assertIn("--corpus village", printed)

    def test_a_text_that_was_not_fetched(self):
        missing = corpora.Dataset("nothing", "here.conllu", "0" * 64)
        with mock.patch.object(corpora, "BOSQUE", missing):
            status, printed = call("train", "--corpus", "bosque")
        self.assertEqual(status, 2)
        self.assertIn("uv run tools/fetch_dataset.py nothing", printed)

    def test_a_number_that_makes_no_sense(self):
        error = io.StringIO()
        with self.assertRaises(SystemExit) as stop, redirect_stderr(error):
            call("train", "--window", "0")
        self.assertEqual(stop.exception.code, 2)
        self.assertIn("must be 1 or more", error.getvalue())


class ScenesTest(unittest.TestCase):
    def test_the_gradients_command_passes(self):
        status, printed = call("gradients")
        self.assertEqual(status, 0)
        self.assertEqual(len(printed.splitlines()), 5)

    def test_the_demo_checks_every_scene(self):
        status, printed = call("demo")
        self.assertEqual(status, 0, printed)
        self.assertIn("7 scenes, all checked.", printed)
        self.assertEqual(printed.count("checked: "), 7)


class SmallTextTest(unittest.TestCase):
    def test_a_text_without_the_words_of_the_questions_is_reported_and_not_divided_by_zero(
        self,
    ):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "v.txt"
            Vectors(("um", "dois"), np.eye(2)).save(path)
            status, printed = call("evaluate", "--vectors", str(path))
        self.assertEqual(status, 0)
        self.assertIn("No question has vectors for its four words.", printed)
        self.assertIn("The words of the groups have no vectors.", printed)


if __name__ == "__main__":
    unittest.main()
