"""The terminal interface, the page and the charts from end to end: each test says what it demonstrates."""

import io
import json
import re
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path
from unittest import mock
from xml.etree import ElementTree

import numpy as np

from svm import page
from svm.cli import main
from svm.data import PLANE, fresh, load
from svm.draw import picture
from svm.experiments import STUDY_SEED, StratifiedKFold, cut, validate
from svm.kernels import Kernel
from svm.machine import KernelSVM


def run(*argv: str) -> tuple[int, str]:
    out = io.StringIO()
    status = main(["--no-color", *argv], out)
    return status, out.getvalue()


class Terminal(unittest.TestCase):
    def test_datasets_lists_them_with_their_licence(self) -> None:
        """The two public ones say where they come from and CC BY 4.0, and the other seven that they are invented."""
        status, text = run("datasets")
        self.assertEqual(status, 0)
        self.assertEqual(text.count("CC BY 4.0"), 3)
        self.assertEqual(text.count("invented:"), 7)

    def test_hand_prints_the_fractions_of_the_paper(self) -> None:
        """The six stakes have the multipliers 1/8, 1/8 and 1/4 and w = (1/2, 1/2); the four corners have 1/8 four times
        and one feature with a weight."""
        status, text = run("hand")
        self.assertEqual(status, 0)
        self.assertEqual(text.count("support vector"), 3)
        self.assertIn("w = (1/2, 1/2), b = -2", text)
        self.assertIn("primal 1/4, dual 1/4", text)
        status, text = run("hand", "--dataset", "four-corners")
        self.assertEqual(status, 0)
        self.assertEqual(text.count("    1/8"), 4)
        self.assertIn("0.7071 on sqrt(2) x y\n", text)

    def test_road_draws_the_village_by_both_solvers(self) -> None:
        """The two solvers draw the same picture, 24 rows of 72 letters, and both say 2.85 m."""
        pictures = []
        for solver in ("smo", "descent"):
            status, text = run("road", "--solver", solver)
            self.assertEqual(status, 0)
            rows = [line for line in text.splitlines() if line.startswith("|")]
            self.assertEqual({len(row) for row in rows}, {74})
            self.assertEqual(len(rows), 24)
            self.assertRegex(text, r"the road is 2\.8\d+ m wide")
            pictures.append([row.lower() for row in rows])
        self.assertEqual(*pictures)

    def test_a_road_that_bends_and_a_road_that_is_not(self) -> None:
        """The RBF kernel draws the pond and gives no width in metres. The linear one finds no road there."""
        status, text = run(
            "road", "--dataset", "pond", "--kernel", "rbf", "--gamma", "0.05"
        )
        self.assertEqual(status, 0)
        self.assertNotIn("m wide", text)
        status, text = run("road", "--dataset", "pond")
        self.assertEqual(status, 0)
        self.assertIn("there is no road", text)

    def test_the_picture_keeps_every_sample_in_its_place(self) -> None:
        """With few samples each one is drawn once, the geese to the south and the support vectors as capitals."""
        data = load("six-stakes")
        model = KernelSVM(1.0, "linear").fit(data.X, data.y)
        rows = picture(model.decision_function, data.X, data.y, model.support_)
        letters = "".join(rows)
        counts = {letter: letters.count(letter) for letter in "gGtT"}
        self.assertEqual(counts, {"g": 1, "G": 2, "t": 2, "T": 1})
        south = [i for i, row in enumerate(rows) if "g" in row.lower()]
        north = [i for i, row in enumerate(rows) if "t" in row.lower()]
        self.assertGreater(min(south), max(north))

    def test_the_tables_end_with_what_their_columns_mean(self) -> None:
        """knobs, kernels, race, compare and problems on an invented dataset."""
        for argv, words in (
            (("knobs", "--dataset", "ditches"), "Large gamma"),
            (("kernels", "--C", "0.5"), "pair steps of SMO"),
            (("race", "--dataset", "village"), "at most that far from the best one"),
            (("compare", "--dataset", "sourdough"), "with repeated samples"),
            (("problems",), "LinearSVC charges for the intercept"),
        ):
            with self.subTest(argv=argv):
                status, text = run(*argv)
                self.assertEqual(status, 0)
                self.assertIn(words, text)
                self.assertTrue(text.isascii())

    def test_wrong_requests_are_refused_with_what_to_try(self) -> None:
        """Each impossible option exits with 2 and a message that says what is possible."""
        bent = ["road", "--kernel"]
        for argv, message in (
            (["road", "--C", "0"], "--C must be a positive number"),
            (["road", "--C", "inf"], "--C must be a positive number"),
            ([*bent, "rbf", "--gamma", "-1"], "--gamma must be a positive"),
            ([*bent, "poly", "--degree", "0"], "--degree must be at least 1"),
            ([*bent, "rbf", "--solver", "descent"], "or --solver smo"),
            (["compare", "--seed", "-1"], "--seed must be at least 0"),
        ):
            with self.subTest(argv=argv):
                status, text = run(*argv)
                self.assertEqual(status, 2)
                self.assertIn(message, text)

    def test_the_demo_plays_every_scene_and_passes(self) -> None:
        """The demo plays its eight scenes, from six stakes to the small print, and checks each."""
        status, text = run("demo")
        self.assertEqual(status, 0, text)
        self.assertEqual(text.count("checked:"), 8)
        self.assertTrue(text.rstrip().endswith("All 8 scenes passed."))
        self.assertTrue(text.isascii())

    def test_plot_writes_the_same_five_charts_every_time(self) -> None:
        """plot writes five SVG files that parse as XML, and a chart drawn again has the same bytes."""
        from svm.plots import CHARTS, LOOK, plt

        with tempfile.TemporaryDirectory() as folder:
            status, text = run("plot", "--out", folder)
            self.assertEqual(status, 0)
            self.assertEqual(text.count("wrote "), 5)
            for name in CHARTS:
                root = ElementTree.parse(Path(folder) / name).getroot()
                self.assertTrue(root.tag.endswith("svg"))
            with plt.rc_context(LOOK):
                CHARTS["road.svg"](Path(folder) / "again.svg")
            self.assertEqual(
                (Path(folder) / "again.svg").read_bytes(),
                (Path(folder) / "road.svg").read_bytes(),
            )


class Labels(HTMLParser):
    """Counts the controls of a page, and those that are not inside a label."""

    def __init__(self) -> None:
        super().__init__()
        self.inside, self.bare, self.controls = False, 0, 0

    def handle_starttag(self, tag: str, attrs: list) -> None:
        if tag == "label":
            self.inside = True
        if tag in ("input", "select"):
            self.controls += 1
            self.bare += not self.inside

    def handle_endtag(self, tag: str) -> None:
        if tag == "label":
            self.inside = False


class Page(unittest.TestCase):
    """The page with sliders, in the short version that fits two prices and two gammas."""

    @classmethod
    def setUpClass(cls) -> None:
        with tempfile.TemporaryDirectory() as folder:
            path = page.write_page(Path(folder) / "new" / "road.html", quick=True)
            cls.text = path.read_text(encoding="utf-8")
        found = re.search(r"const data = (\{.*\});\n", cls.text)
        cls.data = json.loads(found.group(1))

    def test_it_holds_a_machine_for_every_place_of_the_sliders(self) -> None:
        """Four days, and for each the three kernels without gamma with one row and the RBF with a row per gamma."""
        self.assertEqual(list(self.data["days"]), list(page.DAYS))
        for day in self.data["days"].values():
            shape = {name: (len(m), len(m[0])) for name, m in day["models"].items()}
            flat = dict.fromkeys(("linear", "poly2", "poly3"), (1, 2))
            self.assertEqual(shape, {**flat, "rbf": (2, 2)})

    def test_the_numbers_of_the_page_are_the_machine(self) -> None:
        """f computed from the support vectors, the multipliers and the intercept in the page gives the value at the well
        that the program wrote there, which is what the page itself checks when it opens."""
        for day in self.data["days"].values():
            X = np.array(day["X"])
            for name, rows in day["models"].items():
                options = page.KERNELS[name]
                for model in (m for row in rows for m in row):
                    kernel = Kernel(
                        options["kernel"], model["gamma"], options.get("degree", 3)
                    )
                    products = kernel(page.PROBE, X[model["i"]])[0]
                    f = float(products @ np.array(model["beta"]) + model["b"])
                    self.assertAlmostEqual(
                        f, model["probe"], delta=1e-3 * max(1.0, abs(f))
                    )

    def test_it_asks_for_nothing_on_the_network(self) -> None:
        """No address, no file beside it, and every control is inside a label."""
        self.assertNotRegex(self.text, r"https?:|fetch\(|<link|\bsrc=|@import")
        seen = Labels()
        seen.feed(self.text)
        self.assertEqual((seen.controls, seen.bare), (4, 0))

    def test_the_command_writes_where_it_is_told(self) -> None:
        """page --out gives the path to the writer and says how to open the file."""
        with mock.patch("svm.page.write_page", side_effect=lambda path: path) as writer:
            status, text = run("page", "--out", "somewhere/road.html")
        self.assertEqual(status, 0)
        writer.assert_called_once_with(Path("somewhere/road.html"))
        self.assertIn("Open it in a browser", text)


class Studies(unittest.TestCase):
    def test_new_samples_are_new(self) -> None:
        """None of the 4,000 samples that judge a machine is one of those it learned from."""
        for name in PLANE:
            if name in ("six-stakes", "four-corners"):
                with self.assertRaisesRegex(ValueError, "no recipe"):
                    fresh(name)
                continue
            known = {tuple(x) for x in load(name).X}
            self.assertFalse(known & {tuple(x) for x in fresh(name).X})

    def test_a_calm_day_has_room_for_two_metres(self) -> None:
        """The recipe keeps everybody a metre away from the line of the surveyor, so the widest road has 2 m or more."""
        data = load("village")
        model = KernelSVM(1e3, "linear").fit(data.X, data.y)
        self.assertGreaterEqual(2 * model.half_width_, 2.0)
        self.assertTrue(np.all(model.predict(data.X) == data.y))

    def test_the_validation_uses_the_samples_and_folds_of_the_case_study(self) -> None:
        """The machines are measured on the development part of the case study of model-validation, with its outer and
        inner folds, and the part held out there is not given to anybody."""
        seen = {}

        def note(options, X, y, outer, inner, metric):
            seen.update(families={c.family for c in options}, X=X, folds=(outer, inner))
            raise StopIteration

        with (
            mock.patch("svm.experiments.nested", note),
            self.assertRaises(StopIteration),
        ):
            validate()
        cancer = load("breast-cancer")
        development, _ = cut(cancer.y)
        np.testing.assert_array_equal(seen["X"], cancer.X[development])
        self.assertEqual(
            seen["folds"],
            (StratifiedKFold(5, STUDY_SEED), StratifiedKFold(5, STUDY_SEED + 1)),
        )
        self.assertEqual(seen["families"], {"SVM, linear", "SVM, rbf", "logistic"})


if __name__ == "__main__":
    unittest.main()
