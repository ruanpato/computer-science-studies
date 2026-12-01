"""The data, the split and the scalers, and the terminal interface from end to end."""

import io
import tempfile
import unittest
import zipfile
from pathlib import Path

import numpy as np
from test_reference import HAVE_AIRFOIL

from regression.cli import main
from regression.data import (
    AIRFOIL_ZIP,
    MissingDatasetError,
    Scaler,
    airfoil,
    load,
    pumpkin_fair,
    split,
)


def run(*argv: str) -> tuple[int, str]:
    out = io.StringIO()
    status = main(["--no-color", *argv], out)
    return status, out.getvalue()


class DataTest(unittest.TestCase):
    def test_invented_datasets_have_their_shapes_and_are_made_from_the_seed(self):
        for name, shape in (("ice-cream", (200, 5)), ("pumpkin-fair", (120, 12))):
            a, b = load(name), load(name)
            self.assertEqual(a.X.shape, shape)
            self.assertEqual(len(a.feature_names), shape[1])
            np.testing.assert_array_equal(a.X, b.X)
        self.assertFalse(np.array_equal(pumpkin_fair(seed=1).y, pumpkin_fair().y))

    def test_split_covers_every_row_once(self):
        train, test = split(10, 0.7, 3)
        self.assertEqual((len(train), len(test)), (7, 3))
        np.testing.assert_array_equal(
            np.sort(np.concatenate([train, test])), np.arange(10)
        )

    def test_scalers(self):
        X = np.array([[0.0, 5.0], [2.0, 5.0], [4.0, 5.0]])
        np.testing.assert_allclose(
            Scaler("standard").fit(X).transform(X)[:, 0], [-1.2247449, 0.0, 1.2247449]
        )
        np.testing.assert_allclose(
            Scaler("min-max").fit(X).transform(X)[:, 0], [0.0, 0.5, 1.0]
        )
        np.testing.assert_array_equal(Scaler("none").fit(X).transform(X), X)
        np.testing.assert_array_equal(Scaler().fit(X).transform(X)[:, 1], 0.0)
        with self.assertRaises(ValueError):
            Scaler("log").fit(X)

    def test_unknown_dataset(self):
        with self.assertRaisesRegex(ValueError, "choose one of"):
            load("titanic")

    def test_missing_airfoil_says_how_to_fetch_it(self):
        with (
            tempfile.TemporaryDirectory() as folder,
            self.assertRaisesRegex(MissingDatasetError, "fetch_dataset"),
        ):
            airfoil(Path(folder))

    def test_a_different_airfoil_file_is_refused(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / AIRFOIL_ZIP
            path.parent.mkdir(parents=True)
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr(
                    "airfoil_self_noise.dat",
                    "800\t0\t0.3048\t71.3\t0.00266337\t126.201\n",
                )
            with self.assertRaisesRegex(MissingDatasetError, "SHA-256"):
                airfoil(Path(folder))

    @unittest.skipUnless(HAVE_AIRFOIL, "Airfoil Self-Noise is not in data/")
    def test_airfoil_has_1503_rows_of_five_features(self):
        data = load("airfoil")
        self.assertEqual(data.X.shape, (1503, 5))
        self.assertAlmostEqual(float(data.y.min()), 103.38)
        self.assertAlmostEqual(float(data.y.max()), 140.987)


class InterfaceTest(unittest.TestCase):
    def test_datasets_lists_all_three(self):
        status, text = run("datasets")
        self.assertEqual(status, 0)
        for name in ("ice-cream", "pumpkin-fair", "airfoil", "CC BY 4.0"):
            self.assertIn(name, text)

    def test_compare_prints_every_solver_beside_scikit_learn(self):
        status, text = run("compare", "--dataset", "pumpkin-fair")
        self.assertEqual(status, 0)
        for solver in (
            "normal equation, Cholesky",
            "stochastic descent",
            "ridge, QR",
            "lasso, coordinate descent",
        ):
            self.assertIn(solver, text)
        self.assertIn("Lasso set 7 of 12 coefficients to exactly 0.", text)

    def test_descent_prints_the_loss_epoch_by_epoch(self):
        status, text = run(
            "descent",
            "--batch",
            "16",
            "--schedule",
            "exponential",
            "--decay",
            "0.9",
            "--epochs",
            "10",
        )
        self.assertEqual(status, 0)
        self.assertIn("mini-batch 16", text)
        self.assertIn("exponential schedule, decay 0.9", text)
        epochs = [
            line.split()[0] for line in text.splitlines() if line[:7].strip().isdigit()
        ]
        self.assertEqual(epochs, ["0", "1", "2", "3", "5", "10"])

    def test_path_marks_the_zeros_of_lasso(self):
        status, text = run("path")
        self.assertEqual(status, 0)
        self.assertIn("x12: ribbons on the fence", text)
        self.assertIn(".", text.splitlines()[2])
        status, text = run("path", "--kind", "ridge", "--dataset", "ice-cream")
        self.assertEqual(status, 0)
        self.assertIn("Ridge path on ice-cream", text)

    def test_scaling_and_timing_on_invented_data(self):
        status, text = run(
            "scaling", "--dataset", "ice-cream", "--max-iterations", "2000"
        )
        self.assertEqual(status, 0)
        self.assertIn("standard", text)
        self.assertIn("> 2000", text)
        status, text = run("timing", "--dataset", "pumpkin-fair", "--batches", "32,all")
        self.assertEqual(status, 0)
        self.assertIn("first rate", text)

    def test_wrong_requests_say_what_to_do(self):
        self.assertEqual(run("compare", "--ridge-alpha", "0")[0], 2)
        status, text = run("descent", "--schedule", "inverse", "--decay", "-1")
        self.assertEqual(status, 2)
        self.assertIn("decay above 0", text)
        self.assertEqual(
            run("scaling", "--dataset", "ice-cream", "--max-iterations", "0")[0], 2
        )
        with self.assertRaises(SystemExit):
            run("timing", "--batches", "1,zero")

    def test_plot_writes_svg_files(self):
        with tempfile.TemporaryDirectory() as folder:
            status, _ = run("plot", "--out", folder)
            self.assertEqual(status, 0)
            files = sorted(p.name for p in Path(folder).iterdir())
            self.assertIn("path-lasso-pumpkin-fair.svg", files)
            self.assertIn("loss-ice-cream.svg", files)
            self.assertEqual(len(files), 7 if HAVE_AIRFOIL else 3)
            self.assertTrue(
                all(
                    (Path(folder) / f).read_text().lstrip().startswith("<?xml")
                    for f in files
                )
            )

    def test_demo_plays_every_scene_and_passes(self):
        """The demo is also a test: it returns 1 at the first check that fails."""
        status, text = run("demo")
        self.assertEqual(status, 0, text)
        self.assertIn("All 7 scenes passed.", text)


if __name__ == "__main__":
    unittest.main()
