"""A scripted session: eight scenes, each checked. It stops with exit status 1 at the first check that fails."""

from typing import TextIO

import numpy as np

from clusters import experiments
from clusters.cli import (
    Style,
    choice_lines,
    comparison_lines,
    digits_lines,
    em_lines,
    hmm_lines,
    kmeans_lines,
    pca_lines,
    starts_lines,
)
from clusters.data import load
from clusters.kmeans import KMeans, lloyd
from clusters.markov import forward_backward
from clusters.mixture import GaussianMixture
from clusters.pca import PCA
from clusters.reference import compare
from clusters.selection import agreement


def play(out: TextIO, style: Style) -> int:
    scene = 0

    def title(text: str, *story: str) -> None:
        nonlocal scene
        scene += 1
        print(style.bold(f"== Scene {scene}. {text}"), file=out)
        for line in story:
            print(f"   {line}", file=out)
        print(file=out)

    def show(lines: list[str]) -> None:
        for line in lines:
            print(f"   {line}".rstrip(), file=out)
        print(file=out)

    def check(ok: bool, text: str) -> bool:
        print(
            style.green(f"   checked: {text}")
            if ok
            else style.red(f"   FAILED: {text}"),
            file=out,
        )
        print(file=out)
        return bool(ok)

    title(
        "Two steps, by hand",
        "Six snails on a wall, at 1, 2, 3, 10, 11 and 12 cm, and two centres that start at 1 and 2. Each snail goes",
        "to the closest centre, and each centre to the mean of its snails, until nobody moves.",
    )
    snails = np.array([[1.0], [2.0], [3.0], [10.0], [11.0], [12.0]])
    run = lloyd(snails, np.array([[1.0], [2.0]]))
    show(
        [
            f"centres {a[0, 0]:5.2f} and {a[1, 0]:5.2f}   inertia {v:7.2f}"
            for a, v in zip(run.path, run.history, strict=True)
        ]
    )
    if not check(
        np.allclose(run.centres.ravel(), [2, 11])
        and np.isclose(run.inertia, 4)
        and all(np.diff(run.history) <= 0),
        "the centres end at 2 and 11, with an inertia of 1 + 0 + 1 + 1 + 0 + 1 = 4, and it never rose",
    ):
        return 1

    title(
        "The bees of five hives",
        "300 bees, and nobody wrote down which hive each one came from.",
    )
    bees = load("bees")
    model = KMeans(5).fit(bees.X)
    show(kmeans_lines(bees, model, style))
    if not check(
        agreement(bees.y, model.labels_).rand == 1.0,
        "the five groups are the five hives, without one mistake",
    ):
        return 1

    title(
        "Where to start",
        "k-means goes down to the closest valley, not to the deepest one. k-means++ draws the first centres far from",
        "each other.",
    )
    rows = experiments.starts(bees.X, 5)
    show(starts_lines("bees", 5, 200, rows, style))
    if not check(
        rows[0].best > rows[1].best and rows[0].mean_ratio < rows[1].mean_ratio,
        "k-means++ reaches the best grouping more often, and its mean inertia is lower",
    ):
        return 1

    title(
        "How many groups? Ask three times, and once too many",
        "The elbow, the silhouette and the BIC on the bees, and then on a fog where there is nothing to find.",
    )
    hives, nothing = (
        experiments.choose(bees.X),
        experiments.choose(load("fog").X),
    )
    show(choice_lines("bees", hives, style))
    show(choice_lines("fog", nothing, style))
    if not check(
        hives.by_silhouette == 5
        and hives.by_bic == (5, "spherical")
        and nothing.by_silhouette > 1
        and nothing.by_bic[0] > 1
        and np.nanmax(nothing.silhouettes) < 0.5 < np.nanmax(hives.silhouettes),
        "the silhouette and the BIC count five hives, and both see groups in the fog, with a silhouette below 0.5",
    ):
        return 1

    title(
        "The lost socks, by EM",
        "400 socks fell from three clothes lines, and the wind stretched each cloud. k-means only knows round groups.",
    )
    socks = load("socks")
    mixture = GaussianMixture(3).fit(socks.X)
    show(em_lines(socks, mixture, style))
    by_kmeans = agreement(socks.y, KMeans(3).fit(socks.X).labels_).rand
    by_em = agreement(socks.y, mixture.predict(socks.X)).rand
    if not check(
        np.diff(mixture.best_.history).min() > -1e-6
        and by_em > 0.9
        and by_kmeans < 0.5,
        f"the likelihood never fell; the mixture finds the lines (Rand {by_em:.2f}) and k-means does not ({by_kmeans:.2f})",
    ):
        return 1

    title(
        "A mixture is a hidden Markov model without memory",
        "Let the socks fall one after the other, from a line chosen by the weights each time. Forward and backward,",
        "from the work on hidden Markov models, give the same posteriors as the E step.",
    )
    show(hmm_lines(socks, mixture, style))
    read = forward_backward(mixture.mixture_, socks.X)
    if not check(
        np.allclose(
            read.responsibilities, mixture.predict_proba(socks.X), atol=1e-9, rtol=0
        )
        and np.isclose(read.log_likelihood, mixture.best_.log_likelihood),
        "the posteriors and ln p(X) of the two algorithms agree",
    ):
        return 1

    title(
        "Handwritten digits in a few numbers",
        "1797 digits of 64 pixels, a public dataset that comes with scikit-learn, along the directions where they",
        "vary the most.",
    )
    digits = load("digits")
    show(pca_lines(digits, 10, style))
    pca = PCA(64).fit(digits.X)
    if not check(
        np.isclose(pca.ratio_.sum(), 1.0)
        and np.allclose(pca.components_ @ pca.components_.T, np.eye(64), atol=1e-9)
        and np.allclose(pca.inverse_transform(pca.transform(digits.X)), digits.X),
        "the 64 components are orthonormal, explain everything together, and give the digits back",
    ):
        return 1

    title(
        "Ten groups of digits, and the same answers as scikit-learn",
        "The labels are hidden from the models, and only used to see what the groups are.",
    )
    study = experiments.digits_study(digits)
    show(digits_lines(digits, study, style))
    comparison = compare()
    show(comparison_lines(comparison, style))
    if not check(
        all(row.gap < 1e-6 for row in comparison)
        and max(row.mixture.rand for row in study if row.mixture) > 0.7,
        "every difference is below 1e-6, and the groups of a mixture are mostly digits (Rand above 0.7)",
    ):
        return 1

    print(style.bold(f"All {scene} scenes passed."), file=out)
    return 0
