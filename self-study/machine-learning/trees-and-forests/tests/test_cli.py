"""The terminal interface from end to end: each test says what it demonstrates."""

import io
import tempfile
import unittest
from pathlib import Path
from unittest import mock
from xml.etree import ElementTree

import numpy as np

from trees.cli import main
from trees.data import load
from trees.experiments import (
    STUDY_SEED,
    StratifiedKFold,
    cut,
    feature_counts,
    pasture_map,
    validate,
)


def run(*argv: str) -> tuple[int, str]:
    out = io.StringIO()
    status = main(["--no-color", *argv], out)
    return status, out.getvalue()


class Terminal(unittest.TestCase):
    def test_datasets_lists_them_with_their_licence(self) -> None:
        """The two public ones say where they come from and CC BY 4.0, and the others say that they are invented."""
        status, text = run("datasets")
        self.assertEqual(status, 0)
        self.assertEqual(text.count("CC BY 4.0"), 3)
        self.assertEqual(text.count("invented:"), 5)

    def test_splits_shows_the_numbers_of_the_hand(self) -> None:
        """The best question about the ten hats is the cheese at 3.5, with 0.39 bits after it and a gain of 0.61,
        and a Gini of 1/6 after it and a gain of 1/3. The two criteria put it first."""
        for criterion in ("entropy", "gini"):
            status, text = run("splits", "--criterion", criterion)
            self.assertEqual(status, 0)
            first = text.splitlines()[3]
            self.assertIn("smell of cheese <= 3.5?", first)
            self.assertEqual(
                first.split()[-4:], ["0.3900", "0.6100", "0.1667", "0.3333"]
            )

    def test_tree_prints_a_small_tree_and_its_accuracy(self) -> None:
        """The tree of depth 2 of the public dataset has 4 leaves or fewer, and says what it gets right."""
        status, text = run("tree", "--max-depth", "2")
        self.assertEqual(status, 0)
        self.assertIn("accuracy", text)
        self.assertIn("142 test samples", text)
        self.assertLessEqual(text.count("malignant  [") + text.count("benign  ["), 4)

    def test_a_large_tree_is_not_poured_into_the_terminal(self) -> None:
        """A tree of the digits without a real limit says how many leaves it has and how to see it."""
        status, text = run("tree", "--dataset", "digits", "--max-depth", "30")
        self.assertEqual(status, 0)
        self.assertIn("too many to read", text)
        self.assertLess(len(text.splitlines()), 5)

    def test_a_tree_goes_to_a_graphviz_file(self) -> None:
        """tree --format dot --out writes the file and says so; without --out the drawing is printed."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "drawings" / "hats.dot"
            options = ("tree", "--dataset", "ten-hats", "--format", "dot")
            status, text = run(*options, "--out", str(path))
            self.assertEqual((status, text), (0, f"wrote {path}\n"))
            status, text = run(*options)
            self.assertEqual(path.read_text(encoding="utf-8"), text)
            self.assertEqual(text.count("->"), 4)

    def test_neighbours_prints_a_row_per_k(self) -> None:
        """Seven values of k; k = 1 is right on every training sample and not on the folds."""
        status, text = run("neighbours", "--dataset", "pasture")
        self.assertEqual(status, 0)
        rows = [line.split() for line in text.splitlines()[2:9]]
        self.assertEqual(
            [row[0] for row in rows], ["1", "3", "5", "9", "15", "25", "45"]
        )
        self.assertEqual(rows[0][1], "1.0000")
        self.assertLess(float(rows[0][2]), 0.9)

    def test_forest_and_oob_and_importance_print_their_tables(self) -> None:
        """Small forests of the pasture and the wardrobe: each command ends with what its columns mean."""
        for argv, words in (
            (("forest", "--dataset", "pasture", "--trees", "10"), "2 of 2 (bagging)"),
            (("oob", "--dataset", "pasture", "--trees", "30"), "out of bag: each"),
            (("importance", "--trees", "10", "--repeats", "3"), "serial number"),
            (
                ("importance", "--trees", "10", "--repeats", "1", "--top", "2"),
                "and 4 more; --top shows them",
            ),
        ):
            with self.subTest(argv=argv):
                status, text = run(*argv)
                self.assertEqual(status, 0)
                self.assertIn(words, text)

    def test_the_map_of_one_question_is_two_stripes(self) -> None:
        """A tree of depth 1 cuts the pasture once: every row or every column of the map is of one letter."""
        status, text = run("map", "--model", "stump")
        self.assertEqual(status, 0)
        rows = text.splitlines()[1:25]
        cells = np.array([list(row) for row in rows])
        self.assertEqual(cells.shape, (24, 48))
        self.assertTrue((cells == cells[0]).all() or (cells.T == cells[:, 0]).all())
        self.assertEqual(set(cells.ravel()), {"#", "."})

    def test_compare_finds_no_split_that_differs(self) -> None:
        """Seven models beside scikit-learn's, and the four trees end with 0 different."""
        status, text = run("compare", "--dataset", "sourdough", "--trees", "20")
        self.assertEqual(status, 0)
        self.assertEqual(text.count(" 0 different"), 4)
        self.assertIn("forest of 20 trees", text)

    def test_wrong_requests_are_refused_with_what_to_try(self) -> None:
        """Each impossible option exits with 2 and a message that says what is possible."""
        cases = [
            (["tree", "--max-depth", "0"], "--max-depth must be at least 1"),
            (["tree", "--min-leaf", "0"], "--min-leaf must be at least 1"),
            (["forest", "--trees", "0"], "--trees must be at least 1"),
            (["oob", "--dataset", "ten-hats"], "Try --dataset pasture"),
            (["compare", "--k", "1000"], "--k must be at most 427"),
            (["map", "--seed", "-1"], "--seed must be at least 0"),
            (["importance", "--repeats", "0"], "--repeats must be at least 1"),
        ]
        for argv, message in cases:
            with self.subTest(argv=argv):
                status, text = run(*argv)
                self.assertEqual(status, 2)
                self.assertIn(message, text)

    def test_the_demo_plays_every_scene_and_passes(self) -> None:
        """The demo plays its eight scenes, from ten hats to the public dataset, and checks each."""
        status, text = run("demo")
        self.assertEqual(status, 0, text)
        self.assertEqual(text.count("checked:"), 8)
        self.assertTrue(text.rstrip().endswith("All 8 scenes passed."))
        self.assertTrue(text.isascii())

    def test_plot_writes_the_same_five_charts_every_time(self) -> None:
        """plot writes five SVG files that parse as XML, and a chart drawn again has the same bytes."""
        from trees.plots import CHARTS, LOOK, plt

        with tempfile.TemporaryDirectory() as folder:
            status, text = run("plot", "--out", folder)
            self.assertEqual(status, 0)
            self.assertEqual(text.count("wrote "), 5)
            for name in CHARTS:
                root = ElementTree.parse(Path(folder) / name).getroot()
                self.assertTrue(root.tag.endswith("svg"))
            with plt.rc_context(LOOK):
                CHARTS["impurity.svg"](Path(folder) / "again.svg", 2026)
            self.assertEqual(
                (Path(folder) / "again.svg").read_bytes(),
                (Path(folder) / "impurity.svg").read_bytes(),
            )


class Studies(unittest.TestCase):
    def test_the_features_per_node_go_from_one_to_all(self) -> None:
        """For 30 features 1, 5, 10, 20 and 30; for 2 features only 1 and 2."""
        self.assertEqual(feature_counts(30), [1, 5, 10, 20, 30])
        self.assertEqual(feature_counts(2), [1, 2])

    def test_the_rope_is_the_truth_and_not_the_hats(self) -> None:
        """A model that memorises 300 hats agrees with the rope on less of the area than one that does not."""
        self.assertEqual(pasture_map("full-tree").training, 1.0)
        self.assertGreater(
            pasture_map("15-nn").agreement, pasture_map("full-tree").agreement
        )

    def test_the_validation_uses_the_samples_and_folds_of_the_case_study(self) -> None:
        """The four families are measured on the development part of the case study of model-validation, with
        its outer and inner folds, and the part held out there is not given to anybody."""
        seen = {}

        def note(options, X, y, outer, inner, metric):
            seen.update(families={c.family for c in options}, X=X, folds=(outer, inner))
            raise StopIteration

        with (
            mock.patch("trees.experiments.nested", note),
            self.assertRaises(StopIteration),
        ):
            validate()
        cancer = load("breast-cancer")
        development, held_out = cut(cancer.y)
        np.testing.assert_array_equal(seen["X"], cancer.X[development])
        self.assertEqual((len(development), len(held_out)), (427, 142))
        self.assertEqual(
            seen["folds"],
            (StratifiedKFold(5, STUDY_SEED), StratifiedKFold(5, STUDY_SEED + 1)),
        )
        self.assertEqual(seen["families"], {"k-NN", "tree", "forest of 50", "logistic"})


if __name__ == "__main__":
    unittest.main()
