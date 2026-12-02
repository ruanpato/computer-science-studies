"""The terminal interface: python -m clusters <command>, with --help for the list."""

import argparse
import os
import sys
import time
from collections.abc import Sequence
from itertools import permutations
from typing import TextIO

import numpy as np

from clusters import experiments
from clusters.data import DATASETS, SOCKS, Groups, load
from clusters.draw import digit, scatter, side_by_side
from clusters.kmeans import STARTS, KMeans, assign, lloyd
from clusters.markov import forward_backward
from clusters.mixture import (
    SHAPES,
    GaussianMixture,
    Mixture,
    em,
    expectation,
    maximisation,
)
from clusters.pca import PCA
from clusters.reference import Row, compare
from clusters.selection import agreement, silhouette

from classifiers.cli import Style, bar  # isort: skip

PLANE = ("bees", "socks", "fog")
DEFAULT_K = {"bees": 5, "socks": 3, "fog": 4, "digits": 10}


class RequestError(ValueError):
    """Options that make no sense together, with a message that says what would."""


def letter(k: int) -> str:
    return chr(ord("A") + k)


def dataset_list(style: Style) -> list[str]:
    lines = [style.bold(f"{'Dataset':<10}About")]
    lines += [f"{name:<10}{load(name).about}" for name in DATASETS]
    return [
        *lines,
        "",
        "digits comes with scikit-learn (UCI Machine Learning Repository, CC BY 4.0); the others are invented and",
        "made from a seed. The groups are known for all of them, and no model reads them.",
    ]


def kmeans_lines(data: Groups, model: KMeans, style: Style) -> list[str]:
    best = model.best_
    lines = [
        style.bold(
            f"{data.name}: {model.k} groups by k-means, the best of {model.restarts} starts by {model.start}"
        )
    ]
    if data.X.shape[1] == 2:
        lines += scatter(data.X, best.labels, best.centres)
        lines.append("small letters: samples; capitals: the centres")
    sizes = np.bincount(best.labels, minlength=model.k)
    lines += ["", style.bold(f"{'group':<7}{'samples':>8}  centre")]
    for k in range(model.k):
        centre = ", ".join(f"{v:.2f}" for v in best.centres[k][:6])
        lines.append(
            f"{letter(k):<7}{sizes[k]:>8}  {centre}{', ...' if data.X.shape[1] > 6 else ''}"
        )
    found = agreement(data.y, best.labels)
    lines += [
        "",
        "inertia after each assignment: "
        + " ".join(f"{value:.1f}" for value in best.history[:12])
        + (" ..." if len(best.history) > 12 else ""),
    ]
    scores = f"adjusted Rand index beside the true groups {found.rand:.3f}"
    if model.k > 1:
        scores = f"silhouette {silhouette(data.X, best.labels):.3f}, {scores}"
    return [*lines, scores]


def starts_lines(
    name: str, k: int, descents: int, rows: list[experiments.StartsRow], style: Style
) -> list[str]:
    lines = [
        style.bold(
            f"{name}: {descents} single descents to {k} groups from each kind of start"
        ),
        style.bold(
            f"{'start':<12}{'reached the best':>17}{'mean ratio':>12}{'worst':>9}{'iterations':>12}"
        ),
    ]
    for row in rows:
        lines.append(
            f"{row.start:<12}{row.best:>17.1%}{row.mean_ratio:>12.4f}{row.worst_ratio:>9.3f}{row.iterations:>12.1f}"
        )
    return [
        *lines,
        "",
        "ratio: the inertia divided by the smallest one that any of these descents found.",
    ]


def choice_lines(name: str, found: experiments.Choice, style: Style) -> list[str]:
    lines = [
        style.bold(f"{name}: how many groups?"),
        style.bold(
            f"{'k':>2}{'inertia':>10}  {'':<20}{'silhouette':>11}"
            + "".join(f"{'BIC ' + shape:>15}" for shape in SHAPES)
        ),
    ]
    best_k, best_shape = found.by_bic
    for i, k in enumerate(found.ks):
        silhouette_text = "-" if k == 1 else f"{found.silhouettes[i]:.3f}"
        cells = ""
        for shape in SHAPES:
            text = f"{found.bics[shape][i]:>15.1f}"
            cells += style.green(text) if (k, shape) == (best_k, best_shape) else text
        lines.append(
            f"{k:>2}{found.inertias[i]:>10.1f}  {bar(found.inertias[i] / found.inertias[0]):<20}"
            f"{silhouette_text:>11}{cells}"
        )
    return [
        *lines,
        "",
        (
            f"The elbow says {found.by_elbow}, the silhouette {found.by_silhouette}, and the BIC {best_k} with "
            f"{best_shape} covariances."
        ),
        "Each of them always names a number, also where there are no groups at all (--dataset fog).",
    ]


def pca_lines(data: Groups, q: int, style: Style) -> list[str]:
    by_svd, by_covariance = PCA(q).fit(data.X), PCA(q, "covariance").fit(data.X)
    distance = np.max(np.abs(by_svd.components_ - by_covariance.components_), axis=1)
    lines = [
        style.bold(
            f"{data.name}: the first {q} of {min(data.X.shape)} principal components"
        ),
        style.bold(
            f"{'':>3}{'variance':>11}{'explained':>11}{'together':>10}{'SVD - covariance':>18}"
        ),
    ]
    together = np.cumsum(by_svd.ratio_)
    for j in range(q):
        lines.append(
            f"{j + 1:>3}{by_svd.variance_[j]:>11.4f}{by_svd.ratio_[j]:>11.4f}{together[j]:>10.4f}"
            f"{distance[j]:>18.1e}  {bar(by_svd.ratio_[j] / by_svd.ratio_[0])}"
        )
    lines += [
        "",
        "SVD - covariance: the largest difference between the component found by Jacobi rotations on the data and",
        "the one found by the power method on the covariance matrix. Bars: the explained share.",
    ]
    if data.name == "digits":
        which = 3
        original = data.X[which : which + 1]
        pictures, titles = [], []
        for size in (2, 10, 30):
            pca = PCA(size).fit(data.X)
            pictures.append(digit(pca.inverse_transform(pca.transform(original))[0]))
            titles.append(f"{size} components")
        pictures.append(digit(original[0]))
        titles.append("all 64 pixels")
        lines += [
            "",
            style.bold(f"Sample {which}, a {data.y[which]}, drawn from few numbers"),
            *side_by_side(pictures, titles),
        ]
    return lines


def matched(found: Mixture, truth: Mixture) -> Mixture:
    """The learned components in the order that brings the means closest to the known ones. The names of the
    components mean nothing to the likelihood."""
    best = list(
        min(
            permutations(range(truth.k)),
            key=lambda order: np.sum((found.means[list(order)] - truth.means) ** 2),
        )
    )
    return Mixture(found.weights[best], found.means[best], found.covariances[best])


def mixture_table(mixture: Mixture, style: Style) -> list[str]:
    lines = [
        style.bold(
            f"{'component':<11}{'weight':>7}{'mean':>16}{'deviations':>14}{'correlation':>13}"
        )
    ]
    for k in range(mixture.k):
        s = mixture.covariances[k]
        sx, sy = np.sqrt(np.diag(s))
        mean = f"({mixture.means[k][0]:.2f}, {mixture.means[k][1]:.2f})"
        lines.append(
            f"{letter(k):<11}{mixture.weights[k]:>7.3f}{mean:>16}{f'{sx:.2f}, {sy:.2f}':>14}{s[0, 1] / (sx * sy):>13.2f}"
        )
    return lines


def em_lines(data: Groups, model: GaussianMixture, style: Style) -> list[str]:
    fit = model.best_
    history = np.array(fit.history)
    lines = [
        style.bold(
            f"{data.name}: a mixture of {model.k} Gaussians with {model.shape} covariances, the best of "
            f"{model.restarts} starts"
        ),
        style.bold(f"{'iteration':>9}{'ln p(X)':>13}{'gain':>12}"),
    ]
    last = len(history) - 1
    for i in sorted({0, 1, 2, 3, 5, 10, 20, 50, 100, 200, last}):
        if i <= last:
            gain = f"{history[i] - history[i - 1]:.6f}" if i else "start"
            lines.append(f"{i:>9}{history[i]:>13.4f}{gain:>12}")
    smallest = float(np.diff(history).min()) if last else 0.0
    lines += [
        f"smallest gain of the {last} iterations: {smallest:.1e}",
        "",
        *scatter(data.X, model.predict(data.X), fit.mixture.means),
        "each sample with its most likely component; capitals: the means",
        "",
    ]
    if data.name == "socks" and model.k == SOCKS.k and model.shape == "full":
        lines += [
            style.bold("learned"),
            *mixture_table(matched(fit.mixture, SOCKS), style),
            style.bold("true"),
            *mixture_table(SOCKS, style),
            "",
        ]
        truth = expectation(SOCKS, data.X)[1]
        lines.append(
            f"ln p(X) of the true mixture: {truth:.4f}. The learned one is above it, since it also fits the chance"
            " in the sample."
        )
    else:
        lines += [*mixture_table(fit.mixture, style), ""]
    found = agreement(data.y, model.predict(data.X))
    return [
        *lines,
        f"BIC {model.bic_:.1f}; adjusted Rand index beside the true groups {found.rand:.3f}",
    ]


def frames(data: Groups, model: str, k: int, seed: int) -> list[tuple[str, list[str]]]:
    """A title and a picture for each iteration, from a random start, which is slower and shows more."""
    rng = np.random.default_rng(seed)
    centres = STARTS["random"](data.X, k, rng)
    if model == "kmeans":
        run = lloyd(data.X, centres)
        return [
            (
                f"k-means, iteration {i}: inertia {inertia:.1f}",
                scatter(data.X, assign(data.X, path)[0], path),
            )
            for i, (inertia, path) in enumerate(zip(run.history, run.path, strict=True))
        ]
    labels = assign(data.X, centres)[0]
    start = maximisation(data.X, np.eye(k)[labels], "full", 1e-6)
    fit = em(data.X, start, "full", 1e-6)
    return [
        (
            f"EM, iteration {i}: ln p(X) = {value:.2f}",
            scatter(
                data.X,
                np.argmax(expectation(mixture, data.X)[0], axis=1),
                mixture.means,
            ),
        )
        for i, (value, mixture) in enumerate(zip(fit.history, fit.path, strict=True))
    ]


def watch(
    data: Groups, model: str, k: int, seed: int, delay: float, out: TextIO, style: Style
) -> None:
    """Print the frames. On a terminal with colours each one is drawn over the one before, like a film; otherwise
    only the first ones, some in the middle and the last one are printed, one below the other."""
    film = frames(data, model, k, seed)
    last = len(film) - 1
    moving = style.enabled
    shown = range(last + 1) if moving else sorted({0, 1, 2, last // 2, last})
    for i in shown:
        title, picture = film[i]
        if moving and i:
            print(f"\033[{len(picture) + 1}A", end="", file=out)
        print(style.bold(f"{title:<60}" if moving else title), file=out)
        print("\n".join(picture), file=out)
        if moving and i < last:
            out.flush()
            time.sleep(delay)
    print(f"{last} iterations.", file=out)


def hmm_lines(data: Groups, model: GaussianMixture, style: Style) -> list[str]:
    mixture = model.mixture_
    responsibilities, log_likelihood = expectation(mixture, data.X)
    read = forward_backward(mixture, data.X)
    lines = [
        style.bold(
            f"{data.name}: the same {model.k} components, read by EM and by a hidden Markov model"
        ),
        "Every row of the transition matrix is the weights: the next state does not depend on this one.",
        "",
        style.bold(
            f"{'sample':>6}  {'responsibilities of EM':<28}posteriors of forward-backward"
        ),
    ]
    doubtful = np.argsort(responsibilities.max(axis=1), kind="stable")[:5]
    for i in sorted(doubtful):
        ours = " ".join(f"{v:.6f}" for v in responsibilities[i])
        theirs = " ".join(f"{v:.6f}" for v in read.responsibilities[i])
        lines.append(f"{i:>6}  {ours:<28}{theirs}")
    gap = np.max(np.abs(responsibilities - read.responsibilities))
    return [
        *lines,
        "",
        f"largest difference over the {len(data.X)} samples: {gap:.1e}",
        f"ln p(X): {log_likelihood:.6f} by the sum over the samples, {read.log_likelihood:.6f} by the forward pass",
    ]


def digits_lines(
    data: Groups, rows: list[experiments.DigitsRow], style: Style
) -> list[str]:
    lines = [
        style.bold(
            f"digits: ten groups of {len(data.X)} digits, made without reading which digit each one is"
        ),
        style.bold(f"{'':<12}{'explained':>10}{'k-means':>18}{'mixture, full':>20}"),
        style.dim(
            f"{'components':<12}{'variance':>10}" + f"{'Rand':>10}{'purity':>9}" * 2
        ),
    ]
    best = max((row for row in rows if row.mixture), key=lambda row: row.mixture.rand)
    for row in rows:
        mixture = (
            f"{row.mixture.rand:>10.3f}{row.mixture.purity:>9.3f}"
            if row.mixture
            else f"{'-':>10}{'-':>9}"
        )
        name = str(row.components) if row.mixture else f"{row.components} pixels"
        text = f"{name:<12}{row.explained:>10.3f}{row.kmeans.rand:>10.3f}{row.kmeans.purity:>9.3f}{mixture}"
        lines.append(style.green(text) if row is best else text)
    table = best.mixture.table
    lines += [
        "",
        style.bold(
            f"The mixture on {best.components} components: the digits (rows) in each group"
        ),
        "    " + "".join(f"{letter(k):>5}" for k in range(table.shape[1])),
    ]
    for d, counts in enumerate(table):
        cells = "".join(
            style.green(f"{c:>5}") if c == counts.max() else f"{c if c else '.':>5}"
            for c in counts
        )
        lines.append(f"{d:>4}{cells}")
    return [
        *lines,
        "",
        "Rand: the adjusted Rand index, 1 for the digits themselves and 0 for chance. purity: the share of samples",
        "in the majority digit of their group.",
    ]


def comparison_lines(rows: list[Row], style: Style) -> list[str]:
    lines = [
        style.bold(
            f"{'compared, from the same starting point':<52}{'data':<9}{'scikit-learn':<22}{'difference':>10}"
        )
    ]
    for row in rows:
        size = f"{row.gap:>10.1e}"
        size = style.green(size) if row.gap < 1e-6 else style.red(size)
        lines.append(f"{row.what:<52}{row.dataset:<9}{row.reference:<22}{size}")
    return [
        *lines,
        "",
        "difference: the largest one, divided by the largest number compared; for the groups of k-means, the share of",
        "samples in another group. Green: below 1e-6.",
    ]


def parse(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python -m clusters",
        description="k-means, principal components and mixtures of Gaussians from scratch.",
    )
    parser.add_argument("--no-color", action="store_true", help="print without colours")
    commands = parser.add_subparsers(dest="command", required=True, metavar="command")

    def add(
        name: str,
        about: str,
        dataset: str | None = None,
        choices: Sequence[str] = tuple(DATASETS),
        k: bool = False,
        seed: bool = True,
    ) -> argparse.ArgumentParser:
        command = commands.add_parser(name, help=about, description=about)
        if dataset:
            command.add_argument(
                "--dataset", default=dataset, choices=choices, help=f"default {dataset}"
            )
        if k:
            command.add_argument(
                "--k", type=int, help="groups, default the true number (4 in the fog)"
            )
        if seed:
            command.add_argument("--seed", type=int, default=0, help="default 0")
        return command

    add("datasets", "the datasets", seed=False)

    kmeans = add("kmeans", "the groups of k-means", "bees", k=True)
    kmeans.add_argument("--start", default="k-means++", choices=list(STARTS))
    kmeans.add_argument("--restarts", type=int, default=10, help="default 10")

    start = add("starts", "k-means++ beside random starts", "bees", k=True)
    start.add_argument("--descents", type=int, default=200, help="default 200")

    number = add("choose", "elbow, silhouette and BIC", "bees", PLANE)
    number.add_argument("--max-k", type=int, default=8, help="default 8")

    pca = add("pca", "principal components by two roads", "digits", seed=False)
    pca.add_argument("--components", type=int, help="default 10, or all of fewer")

    mixture = add("em", "a mixture of Gaussians by EM", "socks", PLANE, k=True)
    mixture.add_argument("--shape", default="full", choices=SHAPES)
    mixture.add_argument("--restarts", type=int, default=5, help="default 5")

    film = add("watch", "the iterations as a film of letters", "socks", PLANE, k=True)
    film.add_argument("--model", default="em", choices=["kmeans", "em"])
    film.add_argument(
        "--delay", type=float, default=0.25, help="seconds per picture, default 0.25"
    )

    add("hmm", "the mixture as a hidden Markov model", "socks", PLANE, k=True)
    add("digits", "the digits without their labels")
    add("compare", "each algorithm against scikit-learn's", seed=False)

    plot = add("plot", "write the charts and the animations, with matplotlib")
    plot.add_argument("--out", default="build/plots", help="default build/plots")

    add("demo", "a scripted session that checks each step", seed=False)
    return parser.parse_args(argv)


LEAST = {
    "seed": 0,
    "k": 1,
    "restarts": 1,
    "descents": 1,
    "max_k": 3,
    "components": 1,
    "delay": 0,
}
# The letters of the alphabet, which name the groups.
MOST_K = 26


def check(args: argparse.Namespace) -> None:
    for name, least in LEAST.items():
        value = getattr(args, name, None)
        if value is not None and value < least:
            option = "--" + name.replace("_", "-")
            raise RequestError(f"{option} must be at least {least}, not {value}.")
    for name in ("k", "max_k"):
        if (getattr(args, name, None) or 1) > MOST_K:
            option = "--" + name.replace("_", "-")
            raise RequestError(
                f"{option} must be at most {MOST_K}, since the groups are named by letters."
            )


def answer(args: argparse.Namespace, style: Style) -> list[str]:
    """The lines of a command; RequestError when its options make no sense."""
    if args.command == "datasets":
        return dataset_list(style)
    if args.command == "compare":
        return comparison_lines(compare(), style)
    if args.command == "digits":
        data = load("digits")
        return digits_lines(data, experiments.digits_study(data, seed=args.seed), style)
    data = load(args.dataset)
    k = getattr(args, "k", None) or DEFAULT_K[args.dataset]
    if args.command == "kmeans":
        model = KMeans(k, args.start, args.restarts, seed=args.seed).fit(data.X)
        return kmeans_lines(data, model, style)
    if args.command == "starts":
        rows = experiments.starts(data.X, k, args.descents, args.seed)
        return starts_lines(data.name, k, args.descents, rows, style)
    if args.command == "choose":
        found = experiments.choose(data.X, args.max_k, args.seed)
        return choice_lines(data.name, found, style)
    if args.command == "pca":
        largest = data.X.shape[1]
        q = args.components or min(10, largest)
        if q > largest:
            raise RequestError(
                f"--components must be at most {largest}, the features of {data.name}."
            )
        return pca_lines(data, q, style)
    if args.command == "em":
        model = GaussianMixture(k, args.shape, args.restarts, seed=args.seed)
        return em_lines(data, model.fit(data.X), style)
    return hmm_lines(data, GaussianMixture(k, seed=args.seed).fit(data.X), style)


def main(argv: Sequence[str] | None = None, out: TextIO = sys.stdout) -> int:
    args = parse(sys.argv[1:] if argv is None else argv)
    style = Style(not args.no_color and not os.environ.get("NO_COLOR") and out.isatty())
    try:
        check(args)
        if args.command == "demo":
            from clusters.demo import play

            return play(out, style)
        if args.command == "plot":
            from clusters.plots import write_plots

            for path in write_plots(args.out, args.seed):
                print(f"wrote {path}", file=out)
            return 0
        if args.command == "watch":
            k = args.k or DEFAULT_K[args.dataset]
            watch(load(args.dataset), args.model, k, args.seed, args.delay, out, style)
            return 0
        print("\n".join(answer(args, style)), file=out)
    except RequestError as error:
        print(error, file=out)
        return 2
    except ImportError as error:
        missing = (error.name or "").split(".")[0]
        if missing not in ("sklearn", "matplotlib"):
            raise
        package = {"sklearn": "scikit-learn"}.get(missing, missing)
        print(
            f"This command needs {package}. Install it with 'pip install {package}', or run the command in "
            "the container.",
            file=out,
        )
        return 3
    return 0
