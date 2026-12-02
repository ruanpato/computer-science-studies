"""The notes machine-learning/notes/supervised-learning.md and unsupervised-learning.md, in both languages: every
number computed again, every link followed, and the same structure in the two languages."""

import math
import re
import unittest
from itertools import pairwise
from pathlib import Path

import numpy as np

from capybaras import supervised, unsupervised
from capybaras.cli import EXAMPLES
from capybaras.data import COUNTS, LETTERS, NAMES, NAP, SLICES, SUN, TABLE

ROOT = Path(__file__).resolve().parents[3]
NOTES = ROOT / "machine-learning" / "notes"
WORK = ROOT / "machine-learning" / "six-capybaras"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def without_code(text: str) -> str:
    return re.sub(r"```.*?```", "", text, flags=re.DOTALL)


def anchors(path: Path) -> set[str]:
    """The anchors that GitHub gives to the headings of a Markdown file."""
    found = set()
    for heading in re.findall(r"(?m)^#+ (.*)$", without_code(read(path))):
        plain = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", heading).strip().lower()
        kept = "".join(c for c in plain if c.isalnum() or c in " -_")
        found.add(kept.replace(" ", "-"))
    return found


class Pair:
    """One note in two languages."""

    name = ""

    def setUp(self) -> None:
        self.english = read(NOTES / f"{self.name}.md")
        self.portuguese = read(NOTES / f"{self.name}.pt-BR.md")

    def assert_says(self, *texts: str) -> None:
        """The English note has each text, and the Portuguese one has it with decimal commas."""
        for text in texts:
            self.assertIn(text, self.english)
            plain = re.sub(r"(\d)\.(\d)", r"\1,\2", text)
            formula = re.sub(r"(\d)\.(\d)", r"\1{,}\2", text)
            self.assertTrue(
                plain in self.portuguese or formula in self.portuguese, msg=text
            )

    def assert_row(self, *numbers: str) -> None:
        """Some row of a table of both notes ends in, or has in a row, these cells, with or without bold."""
        wanted = " | ".join(numbers)
        for text, want in (
            (self.english, wanted),
            (self.portuguese, re.sub(r"(\d)\.(\d)", r"\1,\2", wanted)),
        ):
            self.assertTrue(f"| {want} |" in text.replace("**", ""), msg=want)

    def test_both_languages_have_the_same_structure(self) -> None:
        for pattern in (
            r"(?m)^#+ ",
            r"(?m)^\|",
            r"(?m)^- ",
            r"(?m)^\d\. ",
            r"(?m)^```",
            r"(?m)^\$\$$",
            r"\]\(",
        ):
            self.assertEqual(
                len(re.findall(pattern, self.english)),
                len(re.findall(pattern, self.portuguese)),
                msg=pattern,
            )

    def test_every_link_and_anchor_exists(self) -> None:
        """Each note links to files of its own language, and to headings that are there."""
        for suffix, text in ((".md", self.english), (".pt-BR.md", self.portuguese)):
            targets = re.findall(r"\]\(([^)\s]+)\)", without_code(text))
            self.assertGreater(len(targets), 20)
            for target in targets:
                if target.startswith("http"):
                    continue
                file, _, anchor = target.partition("#")
                path = (
                    (NOTES / file).resolve() if file else NOTES / (self.name + suffix)
                )
                self.assertTrue(path.is_file(), msg=target)
                if anchor:
                    self.assertIn(anchor, anchors(path), msg=target)
                only_english = path.suffix != ".md" or "references" in path.parts
                if target != targets[0] and not only_english:
                    self.assertEqual(path.name.endswith(".pt-BR.md"), suffix != ".md")

    def test_every_function_named_beside_a_file_is_in_it(self) -> None:
        """In "`name` in [file.py](...)", and in lists of names, the file defines each name."""
        found = 0
        for names, target in re.findall(
            r"((?:`\w+`(?:,\s+|\s+and\s+)?)+)\s+in\s+\[[\w.]+\]\(([^)]+\.py)\)",
            self.english,
        ):
            source = read((NOTES / target).resolve())
            for name in re.findall(r"`(\w+)`", names):
                self.assertRegex(source, rf"(?m)^(def|class) {name}\b")
                found += 1
        self.assertGreaterEqual(found, 4)

    def test_the_commands_exist(self) -> None:
        """Each `run name` is an example of this work."""
        commands = re.findall(r"`(?:\./run \S+ )?run (\w+)`", self.english)
        self.assertTrue(set(commands) <= set(EXAMPLES), msg=commands)
        self.assertEqual(
            commands, re.findall(r"`(?:\./run \S+ )?run (\w+)`", self.portuguese)
        )

    def test_the_formulas_avoid_what_github_refuses(self) -> None:
        for text in (self.english, self.portuguese):
            self.assertNotIn("\\operatorname", text)
            self.assertNotIn("\\%", text)


class SupervisedNote(Pair, unittest.TestCase):
    name = "supervised-learning"

    def test_the_table(self) -> None:
        self.assert_row(*NAMES)
        self.assert_row(*(f"{v:g}" for v in SUN))
        self.assert_row(*(f"{v:g}" for v in SLICES))
        self.assertIn(
            "| " + " | ".join("yes" if n else "no" for n in NAP), self.english
        )
        self.assertIn(
            "| " + " | ".join("sim" if n else "não" for n in NAP), self.portuguese
        )

    def test_regression(self) -> None:
        scores = supervised.regression_scores()
        self.assert_says(*(f"{v:.3f}" for v in scores.values()))
        for r in supervised.degrees():
            held_out = [] if r.held_out is None else [f"{r.held_out:.3f}"]
            ends = [f"{v:.1f}".replace("-", "−") for v in (r.at_zero, r.at_seven)]
            if held_out:
                self.assert_row(str(r.degree), f"{r.training:.3f}", *held_out, *ends)
            else:
                self.assert_row(str(r.degree), "0.000")
                self.assert_row(*ends)

    def test_penalties(self) -> None:
        ridges, lassos, limit = supervised.shrinkage()
        for (a, w), (b, v) in zip(ridges[1:], lassos, strict=True):
            self.assert_row(f"{a:g}", f"{w:.3f}", f"{b:g}", f"{v:.3f}")
        self.assert_says(f"{limit:.3f}")

    def test_losses(self) -> None:
        rows = np.array(supervised.losses())
        self.assert_row(*(f"{v:g}".replace("-", "−") for v in rows[:, 0]))
        self.assert_row(*(f"{v:g}" for v in rows[:, 1]))
        self.assert_row(*(f"{v:g}" for v in rows[:, 2]))
        self.assert_row(*(f"{v:.3f}" for v in rows[:, 3]))

    def test_probabilities(self) -> None:
        slope, intercept = supervised.logistic_parameters()
        self.assert_says(
            f"{slope:.3f}", f"{-intercept:.3f}", f"{-intercept / slope:.2f}"
        )
        self.assert_row(*(f"{p:.3f}" for p in supervised.probabilities()))
        means, variances, bayes = supervised.naive_bayes()
        self.assert_row(*(f"{p:.3f}" for p in bayes))
        self.assert_says(f"{means[0]:g}", f"{variances[0]:g}", f"{bayes[3]:.3f}")
        awake = math.exp(-(1.25**2) / (2 * 2.1875)) / math.sqrt(2 * math.pi * 2.1875)
        asleep = math.exp(-0.5) / math.sqrt(2 * math.pi)
        self.assert_says(f"{asleep / 3:.4f}", f"{awake * 2 / 3:.4f}")

    def test_trees(self) -> None:
        cuts = supervised.cuts()
        ranked = sorted(cuts, key=lambda cut: -cut[1])
        self.assertEqual([cut[0] for cut in ranked[:2]], [3.5, 5.5])
        self.assertEqual(max(cuts, key=lambda cut: cut[2])[0], 3.5)
        self.assert_says(
            f"{ranked[0][1]:.3f}", f"{ranked[1][1]:.3f}", f"{ranked[0][2]:.3f}"
        )
        left = supervised.boosting()
        self.assert_says(*(f"{v:.3f}" for v in left[1:]), "1.833", "2.667", "6.333")

    def test_measures(self) -> None:
        for r in supervised.thresholds():
            (tn, fp), (fn, tp) = r.matrix
            counts = [str(int(v)) for v in (tp, fp, fn, tn)]
            numbers = (r.accuracy, r.precision, r.recall, r.f1)
            self.assert_row(f"{r.threshold:g}", *counts, *(f"{v:.3f}" for v in numbers))
        self.assert_says(f"{supervised.area():.3f}")
        for prevalence in (0.5, 0.01):
            self.assert_says(f"{supervised.precision_at(prevalence, 0.9, 0.05):.3f}")
        for _, training, held_out in supervised.classifier_scores():
            self.assert_row(f"{training:.3f}", f"{held_out:.3f}")


class UnsupervisedNote(Pair, unittest.TestCase):
    name = "unsupervised-learning"

    def test_groups(self) -> None:
        run = unsupervised.groups()
        self.assert_says(*(f"| {v:.3f} |" for v in run.history))
        self.assert_says(*(f"({x:g}, {y:g})" for x, y in TABLE))
        soft = unsupervised.soft_groups()
        near = int(np.argmin(run.centres[:, 0]))
        self.assert_says(f"{soft[2, near]:.3f}", f"{soft[0, near]:.3f}")
        self.assert_says(*(f"{s:.3f}" for s in unsupervised.silhouettes().values()))
        self.assert_says(f"{unsupervised.naps_and_groups()[1]:.3f}")

    def test_components(self) -> None:
        pca = unsupervised.components()
        self.assert_says(*(f"{v:.3f}" for v in pca.variance_))
        self.assert_says(f"{100 * pca.ratio_[0]:.1f}$%")
        x, y = pca.components_[0]
        self.assert_says(f"({x:.3f}, {y:.3f})")
        _, between, up = unsupervised.slopes()
        self.assert_says(f"{between:.3f}", f"{up:.3f}")

    def test_the_letters(self) -> None:
        for number, (letter, counts) in enumerate(
            zip(LETTERS, COUNTS, strict=True), start=1
        ):
            self.assert_row(f"{number}. {letter}", *map(str, counts))

    def test_topics(self) -> None:
        values, directions = unsupervised.latent_semantics()
        for direction in directions:
            self.assert_says("(" + ", ".join(f"{v:.2f}" for v in direction) + ")")
        shares, words, left = unsupervised.nmf()
        for row in (*words, *unsupervised.lda()[1]):
            self.assert_row(*(f"{v:.2f}" for v in row))
        self.assert_says(f"{shares[5, 0]:.2f}", f"{left:.3f}")
        self.assertEqual(f"{left:.3f}", f"{np.sum(values[2:] ** 2):.3f}")
        self.assert_says(f"{unsupervised.letters_by_kmeans()[1]:.3f}")

    def test_the_sampler_and_the_coherence(self) -> None:
        dogs, trees = 0.5 * 3.5 / 15.5, 3.5 * 1.5 / 10.5
        self.assert_says(f"{dogs:.3f}", f"{trees:.3f}", f"{dogs + trees:.3f}")
        self.assert_says(f"{unsupervised.gibbs_weights()[1]:.3f}")
        self.assert_says(
            f"{unsupervised.coherence(('tail', 'walk', 'bark')):.3f}",
            f"{unsupervised.coherence(('tail', 'leaf', 'bark')):.3f}",
        )


class Readmes(unittest.TestCase):
    def test_the_links_of_the_readmes_exist(self) -> None:
        for name in ("README.md", "README.pt-BR.md"):
            for target in re.findall(
                r"\]\(([^)\s]+)\)", without_code(read(WORK / name))
            ):
                if not target.startswith("http"):
                    file, _, anchor = target.partition("#")
                    path = (WORK / file).resolve()
                    self.assertTrue(path.exists(), msg=target)
                    if anchor:
                        self.assertIn(anchor, anchors(path), msg=target)

    def test_the_examples_shown_are_what_the_program_prints(self) -> None:
        """Every line of the sample session is in the output of demo."""
        import io

        from capybaras.cli import main

        out = io.StringIO()
        self.assertEqual(main(["demo"], out), 0)
        printed = {line.strip() for line in out.getvalue().splitlines()}
        for name in ("README.md", "README.pt-BR.md"):
            block = re.search(
                r"```text\n\$ .*?\n(.*?)```", read(WORK / name), re.DOTALL
            )
            for line in block.group(1).splitlines():
                if line.strip() and line.strip() != "...":
                    self.assertIn(line.strip(), printed)

    def test_the_headings_are_the_same_in_both_languages(self) -> None:
        counts = [
            len(re.findall(r"(?m)^#+ ", without_code(read(WORK / name))))
            for name in ("README.md", "README.pt-BR.md")
        ]
        for a, b in pairwise(counts):
            self.assertEqual(a, b)


if __name__ == "__main__":
    unittest.main()
