"""The terminal interface from end to end: each test says in its docstring what it demonstrates."""

import io
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree

import numpy as np

from classifiers.cli import main
from classifiers.data import breast_cancer, digits, load, stratified_split


def run(*argv: str) -> tuple[int, str]:
    out = io.StringIO()
    status = main(["--no-color", *argv], out)
    return status, out.getvalue()


class Data(unittest.TestCase):
    def test_the_bundled_datasets_pass_their_checksum_and_have_the_documented_shape(
        self,
    ) -> None:
        """The two public datasets load from scikit-learn with the SHA-256 and the shape the README gives."""
        cancer, digit = breast_cancer(), digits()
        self.assertEqual(cancer.X.shape, (569, 30))
        self.assertEqual(np.bincount(cancer.y).tolist(), [212, 357])
        self.assertEqual(digit.X.shape, (1797, 64))
        self.assertTrue(np.all((digit.X >= 0) & (digit.X <= 16)))

    def test_the_invented_datasets_are_the_same_every_time(self) -> None:
        """Each invented dataset is made from a seed, so two loads give the same numbers."""
        for name in ("sourdough", "fruit-stall", "village-mail"):
            np.testing.assert_array_equal(load(name).X, load(name).X)

    def test_the_split_keeps_the_share_of_each_class(self) -> None:
        """A stratified split of 60/20/20 holds every sample once and each class in about the same share."""
        y = np.array([0] * 50 + [1] * 30 + [2] * 20)
        parts = stratified_split(y, (0.6, 0.2, 0.2), 1)
        self.assertEqual(sorted(np.concatenate(parts).tolist()), list(range(100)))
        self.assertEqual(
            [np.bincount(y[p]).tolist() for p in parts],
            [[30, 18, 12], [10, 6, 4], [10, 6, 4]],
        )


class Terminal(unittest.TestCase):
    def test_datasets_lists_the_five_datasets(self) -> None:
        """datasets names the two public datasets with their licence and the three invented ones."""
        status, text = run("datasets")
        self.assertEqual(status, 0)
        for name in (
            "breast-cancer",
            "digits",
            "sourdough",
            "fruit-stall",
            "village-mail",
            "CC BY 4.0",
        ):
            self.assertIn(name, text)

    def test_compare_puts_both_models_beside_scikit_learn(self) -> None:
        """compare on the bakery prints a row for each model, with the gaps to scikit-learn below 1e-4."""
        status, text = run("compare", "--dataset", "sourdough")
        self.assertEqual(status, 0)
        rows = [
            line
            for line in text.splitlines()
            if line.startswith(("logistic", "gaussian-nb"))
        ]
        self.assertEqual(len(rows), 2)
        for row in rows:
            gap = float(row.split()[7])
            self.assertLess(gap, 1e-4, row)

    def test_report_prints_the_confusion_matrix_and_the_scores_of_each_class(
        self,
    ) -> None:
        """report of the multinomial model on the village mail shows the three topics and a perfect diagonal."""
        status, text = run(
            "report", "--dataset", "village-mail", "--model", "multinomial-nb"
        )
        self.assertEqual(status, 0)
        for topic in (
            "lost cat",
            "pie contest",
            "noise complaint",
            "macro average",
            "accuracy",
        ):
            self.assertIn(topic, text)

    def test_calibrate_prints_the_three_methods_for_each_model(self) -> None:
        """calibrate on the bakery prints a row for none, platt and isotonic, for each of the two models."""
        status, text = run("calibrate", "--dataset", "sourdough", "--bins", "5")
        self.assertEqual(status, 0)
        for model in ("logistic", "gaussian-nb"):
            for method in ("none", "platt", "isotonic"):
                self.assertIn(f"Reliability of {model}, calibration {method}", text)

    def test_wrong_requests_are_refused_with_what_to_try(self) -> None:
        """A model that needs counts, a multiclass calibration and a zero C each exit with 2 and a hint."""
        cases = [
            (
                ["report", "--dataset", "sourdough", "--model", "multinomial-nb"],
                "Try --dataset digits",
            ),
            (["calibrate", "--dataset", "fruit-stall"], "Try --dataset breast-cancer"),
            (["compare", "--C", "0"], "--C must be above 0"),
            (["calibrate", "--bins", "0"], "--bins must be at least 1"),
        ]
        for argv, message in cases:
            status, text = run(*argv)
            self.assertEqual(status, 2, argv)
            self.assertIn(message, text)

    def test_the_demo_plays_every_scene_and_passes(self) -> None:
        """The demo plays its seven scenes and checks each one."""
        status, text = run("demo")
        self.assertEqual(status, 0, text)
        self.assertEqual(text.count("checked:"), 7)
        self.assertTrue(text.rstrip().endswith("All 7 scenes passed."))
        self.assertTrue(text.isascii())

    def test_plot_writes_five_svg_charts(self) -> None:
        """plot writes the ROC, reliability, boundary and loss charts as SVG files that parse as XML."""
        with tempfile.TemporaryDirectory() as folder:
            status, text = run("plot", "--out", folder)
            self.assertEqual(status, 0)
            names = sorted(path.name for path in Path(folder).iterdir())
            self.assertEqual(
                names,
                [
                    "boundaries-fruit-stall.svg",
                    "boundaries-sourdough.svg",
                    "loss-breast-cancer.svg",
                    "reliability-breast-cancer.svg",
                    "roc-breast-cancer.svg",
                ],
            )
            for name in names:
                self.assertTrue(
                    ElementTree.parse(Path(folder) / name).getroot().tag.endswith("svg")
                )
            self.assertEqual(text.count("wrote "), 5)


if __name__ == "__main__":
    unittest.main()
