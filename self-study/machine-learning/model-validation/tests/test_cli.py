"""The case study and the terminal interface from end to end: each test says what it demonstrates."""

import io
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest import mock
from xml.etree import ElementTree

import numpy as np

from validation import case_study, curves
from validation.cli import main, text_chart


def run(*argv: str) -> tuple[int, str]:
    out = io.StringIO()
    status = main(["--no-color", *argv], out)
    return status, out.getvalue()


class CaseStudy(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.study = case_study.run("sourdough")

    def test_the_part_held_out_is_apart_and_keeps_the_classes(self) -> None:
        """The two parts share no loaf and cover all of them, and a quarter of each class, to within one loaf,
        is held out."""
        study = self.study
        both = np.sort(np.concatenate([study.development, study.held_out]))
        np.testing.assert_array_equal(both, np.arange(240))
        y = study.dataset.y
        for label in (0, 1):
            self.assertLess(
                abs(np.sum(y[study.held_out] == label) - np.sum(y == label) / 4), 1
            )

    def test_what_is_held_out_changes_no_choice(self) -> None:
        """With every label of the part held out turned around, the search, the nested estimate and the
        winner stay the same; only the last measurement changes, from a to 1 - a."""
        dataset = self.study.dataset
        turned = dataset.y.copy()
        turned[self.study.held_out] = 1 - turned[self.study.held_out]
        parts = self.study.development, self.study.held_out
        with (
            mock.patch.dict(
                case_study.DATASETS, sourdough=lambda: replace(dataset, y=turned)
            ),
            mock.patch.object(case_study, "cut", lambda y, seed: parts),
        ):
            other = case_study.run("sourdough")
        np.testing.assert_array_equal(
            other.search.validation, self.study.search.validation
        )
        np.testing.assert_array_equal(other.nested.outer, self.study.nested.outer)
        self.assertEqual(other.search.chosen, self.study.search.chosen)
        self.assertAlmostEqual(
            other.measurements[-1].accuracy, 1 - self.study.measurements[-1].accuracy
        )

    def test_the_same_seed_gives_the_same_study(self) -> None:
        """Two runs agree number for number, and another seed cuts the data elsewhere."""
        again = case_study.run("sourdough")
        np.testing.assert_array_equal(
            again.search.validation, self.study.search.validation
        )
        np.testing.assert_array_equal(again.nested.inner, self.study.nested.inner)
        other, _ = case_study.cut(self.study.dataset.y, 1)
        self.assertFalse(np.array_equal(other, self.study.development))

    def test_the_candidates_fit_the_number_of_features(self) -> None:
        """30 features give 21 candidates in five families; 2 features give no selection of 5, 10 or 20."""
        wide, narrow = case_study.candidates(30), case_study.candidates(2)
        self.assertEqual(len(wide), 21)
        self.assertEqual(len(case_study.families(wide)), 5)
        self.assertEqual(len(narrow), 9)
        self.assertNotIn("select + logistic", case_study.families(narrow))

    def test_no_curve_reads_the_part_held_out(self) -> None:
        """The curves of breast-cancer use the 427 samples of the development part of the study."""
        cancer = case_study.DATASETS["breast-cancer"]()
        development, _ = case_study.cut(cancer.y)
        X, y = curves.development()
        np.testing.assert_array_equal(X, cancer.X[development])
        np.testing.assert_array_equal(y, cancer.y[development])
        self.assertEqual(len(y), 427)


class Terminal(unittest.TestCase):
    def test_folds_shows_why_to_stratify(self) -> None:
        """In their order, the plain folds hold 5 of the 6 positives in one fold; the stratified ones spread
        them 2 1 1 1 1."""
        status, text = run("folds", "--ordered")
        self.assertEqual(status, 0)
        rows = [line.split() for line in text.splitlines()[1:]]
        self.assertEqual(rows[0][1:6], ["5/5", "1/5", "0/5", "0/4", "0/4"])
        self.assertEqual(rows[1][1:6], ["2/5", "1/5", "1/5", "1/4", "1/4"])
        self.assertEqual(text.count("disjoint, cover all"), 2)

    def test_compare_lists_the_seven_comparisons(self) -> None:
        """compare prints a row per tool with its counterpart in scikit-learn."""
        status, text = run("compare")
        self.assertEqual(status, 0)
        self.assertEqual(len(text.splitlines()), 8)
        self.assertIn("GridSearchCV in cross_val_score", text)

    def test_tradeoff_names_the_best_degree(self) -> None:
        """tradeoff prints a row per degree and says that degree 5 has the smallest exact error."""
        status, text = run("tradeoff", "--repeats", "50")
        self.assertEqual(status, 0)
        self.assertIn("Degree 5 has the smallest exact error", text)

    def test_the_curves_print_a_table_and_a_chart(self) -> None:
        """Both curves of both datasets print the two scores and a chart with the letters t and v."""
        for command, dataset, rows in (
            ("learning-curve", "rooster", 5),
            ("learning-curve", "breast-cancer", 5),
            ("validation-curve", "rooster", 13),
            ("validation-curve", "breast-cancer", 6),
        ):
            with self.subTest(command=command, dataset=dataset):
                status, text = run(command, "--dataset", dataset)
                self.assertEqual(status, 0)
                self.assertEqual(text.splitlines().index(""), rows + 2)
                self.assertIn("t training, v validation", text)

    def test_a_text_chart_by_hand(self) -> None:
        """Two series of two values on three rows: 0 then 1, and 2 then 1, which meet in the middle row."""
        chart = text_chart({"t": np.array([0.0, 1.0]), "v": np.array([2.0, 1.0])}, 3)
        self.assertEqual(
            chart, ["       2 |  v", "         |        *", "       0 |  t"]
        )

    def test_intervals_and_budget_print_their_tables(self) -> None:
        """Both simulations run with a small size and print one row per interval and per budget."""
        status, text = run("intervals", "--simulations", "20")
        self.assertEqual(status, 0)
        self.assertIn("bootstrap of the out-of-fold results", text)
        status, text = run("budget", "--datasets", "3")
        self.assertEqual(status, 0)
        self.assertEqual(
            [line.split()[0] for line in text.splitlines()[2:6]], ["4", "9", "16", "25"]
        )

    def test_the_case_study_prints_its_five_steps(self) -> None:
        """case-study on the bakery goes from the split to one measurement, with the chosen setting marked."""
        status, text = run("case-study", "--dataset", "sourdough")
        self.assertEqual(status, 0)
        for step in ("Step 1.", "Steps 2 and 3.", "Step 4.", "Step 5.", "<- chosen"):
            self.assertIn(step, text)

    def test_wrong_requests_are_refused_with_what_to_try(self) -> None:
        """Each impossible option exits with 2 and a message that says what is possible."""
        cases = [
            (["folds", "--k", "10"], "Try a smaller --k"),
            (["folds", "--positives", "23"], "--positives must be between 1 and 22"),
            (["folds", "--seed", "-1"], "--seed must be at least 0"),
            (["tradeoff", "--max-degree", "25"], "lower --max-degree"),
            (["tradeoff", "--repeats", "1"], "--repeats must be at least 2"),
            (["learning-curve", "--degree", "20"], "--degree must be from 0 to 19"),
            (
                ["learning-curve", "--dataset", "breast-cancer", "--C", "0"],
                "--C must be above 0",
            ),
            (["leakage", "--contests", "0"], "--contests must be at least 1"),
            (["intervals", "--samples", "10"], "--samples must be at least 60"),
            (["budget", "--datasets", "0"], "--datasets must be at least 1"),
        ]
        for argv, message in cases:
            with self.subTest(argv=argv):
                status, text = run(*argv)
                self.assertEqual(status, 2)
                self.assertIn(message, text)

    def test_the_demo_plays_every_scene_and_passes(self) -> None:
        """The demo plays its seven scenes, the last one the whole case study on real data, and checks each."""
        status, text = run("demo")
        self.assertEqual(status, 0, text)
        self.assertEqual(text.count("checked:"), 7)
        self.assertTrue(text.rstrip().endswith("All 7 scenes passed."))
        self.assertTrue(text.isascii())

    def test_plot_writes_the_same_six_charts_every_time(self) -> None:
        """plot writes six SVG files that parse as XML, and a chart drawn again has the same bytes."""
        from validation.plots import CHARTS, LOOK, plt

        with tempfile.TemporaryDirectory() as folder:
            status, text = run("plot", "--out", folder)
            self.assertEqual(status, 0)
            self.assertEqual(text.count("wrote "), 6)
            for name in CHARTS:
                root = ElementTree.parse(Path(folder) / name).getroot()
                self.assertTrue(root.tag.endswith("svg"))
            with plt.rc_context(LOOK):
                CHARTS["mornings.svg"](Path(folder) / "again.svg", 2026)
            self.assertEqual(
                (Path(folder) / "again.svg").read_bytes(),
                (Path(folder) / "mornings.svg").read_bytes(),
            )


if __name__ == "__main__":
    unittest.main()
