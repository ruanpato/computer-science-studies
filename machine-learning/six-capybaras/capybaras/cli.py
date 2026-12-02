"""The terminal interface: python -m capybaras shows every example, or only the ones named; demo also checks them."""

import argparse
import itertools
import sys
from collections.abc import Callable, Sequence
from typing import TextIO

import numpy as np

from capybaras import supervised, unsupervised
from capybaras.data import LETTERS, NAMES, NAP, SLICES, SUN, WORDS


def table(header: Sequence[str], rows: Sequence[Sequence[str]]) -> list[str]:
    """Aligned columns: the first to the left, the others to the right."""
    widths = [max(map(len, column)) for column in zip(header, *rows, strict=True)]

    def line(cells: Sequence[str]) -> str:
        first, *others = zip(cells, widths, strict=True)
        return "  ".join(
            [f"{first[0]:<{first[1]}}", *(f"{cell:>{width}}" for cell, width in others)]
        ).rstrip()

    return [line(header), *map(line, rows)]


def herd() -> list[str]:
    rows = [
        [name, f"{sun:g}", f"{slices:g}", "asleep" if nap else "awake"]
        for name, sun, slices, nap in zip(NAMES, SUN, SLICES, NAP, strict=True)
    ]
    return table(
        ["capybara", "hours of sun", "slices of watermelon", "afterwards"], rows
    )


def losses() -> list[str]:
    rows = [
        [f"{m:g}", f"{w:g}", f"{h:g}", f"{c:.3f}"] for m, w, h, c in supervised.losses()
    ]
    return table(["margin y z", "mistake", "hinge", "log loss"], rows)


def line() -> list[str]:
    slope, intercept = supervised.line()
    scores = supervised.regression_scores()
    return [
        f"slices = {slope:.3f} sun + {intercept:.3f}",
        "  ".join(f"{name} {value:.3f}" for name, value in scores.items()),
    ]


def degrees() -> list[str]:
    rows = [
        [
            str(r.degree),
            f"{r.training:.3f}",
            "-" if r.held_out is None else f"{r.held_out:.3f}",
            f"{r.at_zero:.1f}",
            f"{r.at_seven:.1f}",
        ]
        for r in supervised.degrees()
    ]
    header = ["degree", "MSE, training", "MSE, held out", "slices at 0 h", "at 7 h"]
    return table(header, rows)


def shrinkage() -> list[str]:
    ridges, lassos, limit = supervised.shrinkage()
    return [
        "Ridge: " + ", ".join(f"alpha {a:g} gives {w:.3f}" for a, w in ridges),
        "Lasso: " + ", ".join(f"alpha {a:g} gives {w:.3f}" for a, w in lassos),
        f"The slope of the Lasso is exactly 0 from alpha {limit:.3f} on.",
    ]


def classifiers() -> list[str]:
    rows = [[n, f"{a:.3f}", f"{b:.3f}"] for n, a, b in supervised.classifier_scores()]
    return table(["classifier", "right, training", "right, held out"], rows)


def probabilities() -> list[str]:
    slope, intercept = supervised.logistic_parameters()
    logistic, (means, variances, bayes) = (
        supervised.probabilities(),
        supervised.naive_bayes(),
    )
    rows = [
        [name, f"{sun:g}", f"{p:.3f}", f"{q:.3f}"]
        for name, sun, p, q in zip(NAMES, SUN, logistic, bayes, strict=True)
    ]
    return [
        f"log-odds of a nap = {slope:.3f} sun {intercept:+.3f}",
        (
            f"hours of sun of the awake: mean {means[0]:g}, variance {variances[0]:g}; "
            f"of the asleep: mean {means[1]:g}, variance {variances[1]:g}"
        ),
        "",
        *table(["capybara", "sun", "P(nap), logistic", "P(nap), Naive Bayes"], rows),
    ]


def thresholds() -> list[str]:
    rows = []
    for r in supervised.thresholds():
        (tn, fp), (fn, tp) = r.matrix
        numbers = (r.accuracy, r.precision, r.recall, r.f1)
        counts = [str(int(v)) for v in (tp, fp, fn, tn)]
        rows.append([f"{r.threshold:g}", *counts, *(f"{v:.3f}" for v in numbers)])
    header = [
        "threshold",
        "TP",
        "FP",
        "FN",
        "TN",
        "accuracy",
        "precision",
        "recall",
        "F1",
    ]
    common, rare = (supervised.precision_at(p, 0.9, 0.05) for p in (0.5, 0.01))
    return [
        *table(header, rows),
        f"area under the ROC curve: {supervised.area():.3f}",
        (
            f"recall 0.9 with 5 false alarms in 100: precision {common:.3f} when half are positive, "
            f"{rare:.3f} when 1 in 100 is"
        ),
    ]


def cuts() -> list[str]:
    rows = [[f"sun <= {t:g}", f"{g:.3f}", f"{h:.3f}"] for t, g, h in supervised.cuts()]
    return table(["question", "gain, Gini", "gain, entropy"], rows)


def boosting() -> list[str]:
    left = supervised.boosting()
    return [
        "Sum of squares left after each tree of one question: "
        + ", ".join(f"{v:.3f}" for v in left)
    ]


def groups() -> list[str]:
    run = unsupervised.groups()
    soft = unsupervised.soft_groups()
    (near, far), rand = (
        np.argsort(run.centres[:, 0]),
        unsupervised.naps_and_groups()[1],
    )
    rows = [
        [name, str(1 if label == near else 2), f"{r[near]:.3f}", f"{r[far]:.3f}"]
        for name, label, r in zip(NAMES, run.labels, soft, strict=True)
    ]
    scores = unsupervised.silhouettes()
    return [
        "inertia of k-means: " + ", ".join(f"{v:.3f}" for v in run.history),
        *(
            f"centre {k}: ({run.centres[c, 0]:.3f}, {run.centres[c, 1]:.3f})"
            for k, c in enumerate((near, far), start=1)
        ),
        "",
        *table(["capybara", "group", "shares of two wide Gaussians", ""], rows),
        "",
        "silhouette: "
        + ", ".join(f"{s:.3f} for {k} groups" for k, s in scores.items()),
        f"adjusted Rand index between the groups and the naps: {rand:.3f}",
    ]


def components() -> list[str]:
    pca = unsupervised.components()
    down, between, up = unsupervised.slopes()
    first = pca.components_[0]
    return [
        (
            f"variances {pca.variance_[0]:.3f} and {pca.variance_[1]:.3f}: the first component has "
            f"{100 * pca.ratio_[0]:.1f}% of the total"
        ),
        f"first component ({first[0]:.3f}, {first[1]:.3f}), a slope of {between:.3f}",
        f"slope of the regression of slices on sun {down:.3f}, and of sun on slices {up:.3f}",
    ]


def topics() -> list[str]:
    labels, inertia = unsupervised.letters_by_kmeans()
    values, directions = unsupervised.latent_semantics()
    shares, words, left = unsupervised.nmf()
    letters, topic_words = unsupervised.lda()
    rows = [
        [f"{i}. {text}", str(g + 1), f"{z[0]:.2f}", f"{t[0]:.2f}"]
        for i, (text, g, z, t) in enumerate(
            zip(LETTERS, labels, shares, letters, strict=True), start=1
        )
    ]

    def words_of(name: str, weights: np.ndarray) -> list[list[str]]:
        return [
            [f"{name} {k}", *(f"{w:.2f}" for w in row)]
            for k, row in enumerate(weights, 1)
        ]

    rest = float(np.sum(values[2:] ** 2))
    return [
        *table(["letter", "k-means", "topic 1, NMF", "topic 1, LDA"], rows),
        "",
        *table(
            ["", *WORDS],
            words_of("SVD", directions)
            + words_of("NMF topic", words)
            + words_of("LDA topic", topic_words),
        ),
        "",
        f"sum of squares left, of {np.sum(values**2):.0f}: k-means {inertia:.3f}, NMF {left:.3f}, SVD {rest:.3f}",
    ]


def sampler() -> list[str]:
    dogs, trees = unsupervised.gibbs_weights()
    good = unsupervised.coherence(("tail", "walk", "bark"))
    bad = unsupervised.coherence(("tail", "leaf", "bark"))
    return [
        f"The bark of letter 4, with every other word settled: dogs {dogs:.3f}, trees {trees:.3f}",
        f"UMass coherence of tail, walk, bark: {good:.3f}; of tail, leaf, bark: {bad:.3f}",
    ]


EXAMPLES: dict[str, tuple[str, Callable[[], list[str]]]] = {
    "herd": ("The six capybaras", herd),
    "losses": ("What each loss charges for a margin", losses),
    "line": ("A line by least squares, and its errors", line),
    "degrees": (
        "Polynomials: the training error falls, the error held out does not",
        degrees,
    ),
    "shrinkage": ("Ridge and the Lasso on the slope", shrinkage),
    "probabilities": ("Two ways to the probability of a nap", probabilities),
    "thresholds": ("The same probabilities, cut at two places", thresholds),
    "cuts": ("The first question of a tree", cuts),
    "classifiers": ("Right on the six, and right when held out", classifiers),
    "boosting": ("Trees that correct the trees before them", boosting),
    "groups": ("Two groups, hard and soft", groups),
    "components": ("The first component is not the regression line", components),
    "topics": ("Six letters and a word with two meanings", topics),
    "sampler": ("One step of a Gibbs sampler, and the coherence of a topic", sampler),
}


def checks() -> list[tuple[str, bool]]:
    """What the examples must show, whatever the last digits."""
    rows = supervised.degrees()
    held_out = [r.held_out for r in rows if r.held_out is not None]
    scores = supervised.classifier_scores()
    first, second = supervised.thresholds()
    shares = unsupervised.nmf()[0]
    return [
        ("the line is slices = sun + 1", np.allclose(supervised.line(), 1)),
        (
            "the training error falls with every degree",
            all(a.training > b.training for a, b in itertools.pairwise(rows)),
        ),
        ("the error held out is smallest for the line", int(np.argmin(held_out)) == 1),
        (
            "no classifier beats the majority on capybaras held out",
            max(held for _, _, held in scores) == scores[0][2],
        ),
        (
            "a lower threshold trades false alarms for recall",
            second.recall > first.recall and second.threshold < first.threshold,
        ),
        (
            "k-means never raises the inertia",
            unsupervised.groups().history
            == sorted(unsupervised.groups().history, reverse=True),
        ),
        (
            "letter 6 is half of each topic, and k-means must choose one",
            0.45 < shares[5, 0] < 0.55,
        ),
        (
            "the bark of letter 4 belongs to the trees",
            unsupervised.gibbs_weights()[1] > 0.8,
        ),
    ]


def main(argv: Sequence[str] | None = None, out: TextIO = sys.stdout) -> int:
    parser = argparse.ArgumentParser(
        prog="capybaras",
        description="The worked examples of the notes on supervised and unsupervised learning.",
        epilog="Examples: " + ", ".join(EXAMPLES) + ". Without a name, all of them.",
    )
    parser.add_argument("names", nargs="*", metavar="NAME", help="an example, or demo")
    names = parser.parse_args(argv).names
    demo = names == ["demo"]
    chosen = list(EXAMPLES) if demo or not names else names
    for name in chosen:
        if name not in EXAMPLES:
            print(
                f"There is no example '{name}'. The examples are {', '.join(EXAMPLES)}.",
                file=out,
            )
            return 2
    for name in chosen:
        title, show = EXAMPLES[name]
        print(f"== {name}: {title}", file=out)
        for text in show():
            print(f"   {text}".rstrip(), file=out)
        print(file=out)
    if not demo:
        return 0
    results = checks()
    for text, ok in results:
        print(f"{'checked' if ok else 'FAILED'}: {text}", file=out)
    return 0 if all(ok for _, ok in results) else 1
