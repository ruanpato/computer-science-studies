"""The terminal interface from end to end: each test says what it demonstrates."""

import io
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock
from xml.etree import ElementTree

import numpy as np

from clusters.cli import main, matched
from clusters.data import SOCKS
from clusters.draw import digit, scatter
from clusters.mixture import Mixture


def run(*argv: str) -> tuple[int, str]:
    out = io.StringIO()
    status = main(["--no-color", *argv], out)
    return status, out.getvalue()


class Pictures(unittest.TestCase):
    def test_three_points_and_a_centre(self) -> None:
        """A sample in two corners and one in the middle, where the centre is drawn over it."""
        X = np.array([[0.0, 0.0], [2.0, 2.0], [1.0, 1.0]])
        picture = scatter(X, np.array([0, 1, 0]), np.array([[1.0, 1.0]]), 5, 3)
        self.assertEqual(picture, ["|    b|", "|  A  |", "|a    |"])

    def test_the_shades_of_a_digit(self) -> None:
        """0 is blank and 16 is the darkest letter, and what a projection sends beyond them is clipped."""
        values = np.zeros(64)
        values[:3] = [16, 20, -5]
        picture = digit(values)
        self.assertEqual(picture[0], "@@@@" + " " * 12)
        self.assertEqual(len(picture), 8)

    def test_components_are_matched_by_their_means(self) -> None:
        """The true mixture with its components in another order comes back in the true order."""
        order = [2, 0, 1]
        turned = Mixture(
            SOCKS.weights[order], SOCKS.means[order], SOCKS.covariances[order]
        )
        np.testing.assert_array_equal(matched(turned, SOCKS).weights, SOCKS.weights)


class Terminal(unittest.TestCase):
    def test_datasets_lists_them_with_their_licence(self) -> None:
        """The digits say where they come from and CC BY 4.0, and the other three that they are invented."""
        status, text = run("datasets")
        self.assertEqual(status, 0)
        self.assertEqual(text.count("CC BY 4.0"), 2)
        self.assertEqual(text.count("invented:"), 3)

    def test_kmeans_draws_the_five_hives(self) -> None:
        """Five groups, each with a capital letter in the picture, and the index of a perfect grouping."""
        status, text = run("kmeans")
        self.assertEqual(status, 0)
        picture = "".join(line for line in text.splitlines() if line.startswith("|"))
        self.assertEqual(sorted(c for c in picture if c.isupper()), list("ABCDE"))
        self.assertIn("adjusted Rand index beside the true groups 1.000", text)

    def test_kmeans_of_one_group_has_no_silhouette(self) -> None:
        """One group is allowed, and its scores say nothing about a silhouette."""
        status, text = run("kmeans", "--k", "1")
        self.assertEqual(status, 0)
        self.assertNotIn("silhouette", text)

    def test_starts_and_choose_print_their_tables(self) -> None:
        """A row per kind of start, and a row per number of groups with what each criterion chose."""
        status, text = run("starts", "--descents", "30")
        self.assertEqual(status, 0)
        names = [line.split()[0] for line in text.splitlines()[2:4]]
        self.assertEqual(names, ["k-means++", "random"])
        status, text = run("choose", "--dataset", "socks", "--max-k", "5")
        self.assertEqual(status, 0)
        self.assertIn("the BIC 3 with full covariances", text)

    def test_pca_draws_a_digit_from_few_numbers(self) -> None:
        """Ten components by default and four pictures of one digit; the socks have two components and no picture."""
        status, text = run("pca")
        self.assertEqual(status, 0)
        self.assertIn("the first 10 of 64 principal components", text)
        self.assertIn("all 64 pixels", text)
        status, text = run("pca", "--dataset", "socks")
        self.assertEqual(status, 0)
        self.assertIn("the first 2 of 2 principal components", text)
        self.assertNotIn("pixels", text)

    def test_em_sets_the_learned_mixture_beside_the_true_one(self) -> None:
        """The socks have a table for each; another number of components has only the learned one."""
        status, text = run("em")
        self.assertEqual(status, 0)
        self.assertIn("\nlearned\n", text)
        self.assertIn("\ntrue\n", text)
        status, text = run("em", "--k", "2", "--shape", "diagonal")
        self.assertEqual(status, 0)
        self.assertNotIn("\ntrue\n", text)

    def test_watch_prints_a_few_frames_without_a_terminal(self) -> None:
        """The first iterations, one in the middle and the last, for both models, without codes that move the cursor."""
        for model, word in (("kmeans", "inertia"), ("em", "ln p(X)")):
            status, text = run("watch", "--model", model, "--seed", "3")
            self.assertEqual(status, 0)
            self.assertLessEqual(text.count(word), 5)
            self.assertIn(f"iteration 0: {word}", text)
            self.assertNotIn("\033", text)

    def test_watch_is_a_film_on_a_terminal(self) -> None:
        """On a terminal every iteration is drawn over the one before, with a pause between them."""

        class Screen(io.StringIO):
            def isatty(self) -> bool:
                return True

        out = Screen()
        colours = {k: v for k, v in os.environ.items() if k != "NO_COLOR"}
        with (
            mock.patch.dict(os.environ, colours, clear=True),
            mock.patch("clusters.cli.time.sleep") as pause,
        ):
            self.assertEqual(main(["watch", "--model", "kmeans"], out), 0)
        text = out.getvalue()
        frames = text.count(", iteration ")
        self.assertGreater(frames, 2)
        self.assertEqual(text.count("\033[21A"), frames - 1)
        self.assertEqual(pause.call_count, frames - 1)

    def test_hmm_shows_the_same_numbers_twice(self) -> None:
        """The responsibilities and the posteriors of the five most doubtful socks are the same on each line."""
        status, text = run("hmm")
        self.assertEqual(status, 0)
        rows = [line.split() for line in text.splitlines()[4:9]]
        for row in rows:
            self.assertEqual(len(row), 7)
            self.assertEqual(row[1:4], row[4:7])

    def test_digits_shows_the_groups_beside_the_digits(self) -> None:
        """A table of ten digits by ten groups that adds up to the 1797 samples."""
        status, text = run("digits")
        self.assertEqual(status, 0)
        lines = text.splitlines()
        start = next(
            i for i, line in enumerate(lines) if line.startswith("The mixture")
        )
        table = [line.split()[1:] for line in lines[start + 2 : start + 12]]
        self.assertEqual([len(row) for row in table], [10] * 10)
        self.assertEqual(sum(int(v) for row in table for v in row if v != "."), 1797)

    def test_wrong_requests_are_refused_with_what_to_try(self) -> None:
        """Each impossible option exits with 2 and a message that says what is possible."""
        cases = [
            (["kmeans", "--k", "0"], "--k must be at least 1"),
            (["kmeans", "--k", "27"], "named by letters"),
            (["kmeans", "--restarts", "0"], "--restarts must be at least 1"),
            (["choose", "--max-k", "2"], "--max-k must be at least 3"),
            (["pca", "--components", "65"], "--components must be at most 64"),
            (["em", "--seed", "-1"], "--seed must be at least 0"),
            (["watch", "--delay", "-1"], "--delay must be at least 0"),
        ]
        for argv, message in cases:
            with self.subTest(argv=argv):
                status, text = run(*argv)
                self.assertEqual(status, 2)
                self.assertIn(message, text)

    def test_the_demo_plays_every_scene_and_passes(self) -> None:
        """The demo plays its eight scenes, from six snails to the digits, and checks each."""
        status, text = run("demo")
        self.assertEqual(status, 0, text)
        self.assertEqual(text.count("checked:"), 8)
        self.assertTrue(text.rstrip().endswith("All 8 scenes passed."))
        self.assertTrue(text.isascii())

    def test_plot_writes_four_charts_and_two_animations(self) -> None:
        """The SVG files parse as XML, the GIF files have more than five frames, and a chart drawn again has the same
        bytes."""
        from PIL import Image

        from clusters.plots import ANIMATIONS, CHARTS, LOOK, plt

        with tempfile.TemporaryDirectory() as folder:
            status, text = run("plot", "--out", folder)
            self.assertEqual(status, 0)
            self.assertEqual(text.count("wrote "), 6)
            for name in CHARTS:
                root = ElementTree.parse(Path(folder) / name).getroot()
                self.assertTrue(root.tag.endswith("svg"))
            for name in ANIMATIONS:
                with Image.open(Path(folder) / name) as film:
                    self.assertGreater(film.n_frames, 5)
            with plt.rc_context(LOOK):
                CHARTS["likelihood.svg"](Path(folder) / "again.svg", 0)
            self.assertEqual(
                (Path(folder) / "again.svg").read_bytes(),
                (Path(folder) / "likelihood.svg").read_bytes(),
            )


if __name__ == "__main__":
    unittest.main()
