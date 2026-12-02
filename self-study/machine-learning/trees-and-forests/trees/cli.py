"""The terminal interface: python -m trees <command>, with --help for the list."""

import argparse
import os
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import TextIO

import numpy as np

from trees import experiments
from trees.data import BAYES, DATASETS, Dataset, load, ten_hats
from trees.impurity import entropy, gini
from trees.reference import Row, compare, split
from trees.render import FORMATS, text_lines
from trees.tree import DecisionTree, cuts

from classifiers.cli import Style, bar  # isort: skip


class RequestError(ValueError):
    """Options that make no sense together, with a message that says what would."""


def dataset_list(style: Style) -> list[str]:
    lines = [style.bold(f"{'Dataset':<15}About")]
    lines += [f"{name:<15}{load(name).about}" for name in DATASETS]
    return [
        *lines,
        "",
        "breast-cancer and digits come with scikit-learn (UCI Machine Learning Repository, CC BY 4.0);",
        "the others are invented and made from a seed.",
    ]


def split_lines(dataset: Dataset, criterion: str, top: int, style: Style) -> list[str]:
    """The best cuts of the first node, with the counts, the impurities and the gains a hand would compute."""
    X, onehot = dataset.X, np.eye(len(dataset.class_names))[dataset.y]
    values, children = cuts(X, onehot, criterion)
    total = onehot.sum(axis=0)

    def counts(c: np.ndarray) -> str:
        return "[" + " ".join(str(int(v)) for v in c) + "]"

    lines = [
        (
            f"{dataset.name}: {counts(total)} samples of {', '.join(dataset.class_names)}. "
            f"Entropy {entropy(total):.4f} bits, Gini {gini(total):.4f}."
        ),
        "",
        style.bold(
            f"{'cut':<34}{'yes':>10}{'no':>10}{'entropy':>10}{'gain':>8}{'Gini':>10}{'gain':>8}"
        ),
    ]
    flat = children.T.ravel()
    order = np.argsort(flat, kind="stable")
    for place in order[: min(top, np.count_nonzero(np.isfinite(flat)))]:
        feature, row = divmod(int(place), len(children))
        threshold = (values[row, feature] + values[row + 1, feature]) / 2
        goes_left = X[:, feature] <= threshold
        left, right = onehot[goes_left].sum(axis=0), onehot[~goes_left].sum(axis=0)
        cells = ""
        for impurity in (entropy, gini):
            after = (
                left.sum() * impurity(left) + right.sum() * impurity(right)
            ) / total.sum()
            cells += f"{after:>10.4f}{impurity(total) - after:>8.4f}"
        name = f"{dataset.feature_names[feature]} <= {threshold:.4g}?"
        text = f"{name:<34}{counts(left):>10}{counts(right):>10}{cells}"
        lines.append(style.green(text) if place == order[0] else text)
    return [
        *lines,
        "",
        f"Sorted by {criterion}. The impurity after a cut is the mean of its two sides, weighted by their sizes.",
    ]


def tree_lines(args: argparse.Namespace, style: Style) -> list[str]:
    dataset = load(args.dataset)
    if args.dataset == "ten-hats":
        X, y, X_test, y_test = dataset.X, dataset.y, None, None
    else:
        parts = split(dataset, args.seed)
        X, y, X_test, y_test = parts.X, parts.y, parts.X_test, parts.y_test
    tree = DecisionTree(
        args.criterion, args.max_depth, min_samples_leaf=args.min_leaf
    ).fit(X, y)
    drawing = FORMATS[args.format](tree, dataset.feature_names, dataset.class_names)
    if args.out:
        path = Path(args.out)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("\n".join(drawing) + "\n", encoding="utf-8", newline="\n")
        return [f"wrote {path}"]
    if args.format != "text":
        return drawing
    if tree.n_leaves > args.max_leaves:
        drawing = [
            (
                f"The tree has {tree.n_leaves} leaves, too many to read. Lower --max-depth, raise --min-leaf or "
                "--max-leaves, or write it with --out."
            )
        ]
    scores = (
        f"accuracy {np.mean(tree.predict(X) == y):.4f} on {len(y)} training samples"
    )
    if X_test is not None:
        scores += f", {np.mean(tree.predict(X_test) == y_test):.4f} on {len(y_test)} test samples"
    return [
        *drawing,
        "",
        f"depth {tree.depth}, {tree.n_leaves} leaves; {scores}",
    ]


def neighbours_lines(dataset: Dataset, seed: int, style: Style) -> list[str]:
    rows = experiments.neighbours_table(dataset, seed=seed)
    best = max(rows, key=lambda row: row.euclidean)
    lines = [
        style.bold(
            f"{dataset.name}: accuracy of k-NN, 5 folds of the training part (seed {seed})"
        ),
        style.bold(
            f"{'k':>4}{'training':>11}{'euclidean':>11}{'manhattan':>11}{'unscaled':>11}"
        ),
    ]
    for row in rows:
        text = f"{row.k:>4}{row.train:>11.4f}{row.euclidean:>11.4f}{row.manhattan:>11.4f}{row.unscaled:>11.4f}"
        lines.append(style.green(text) if row is best else text)
    return [
        *lines,
        "",
        "training: on the samples the model keeps, where k = 1 finds each sample itself. The next two: on the",
        "folds held out, with standardised features. unscaled: euclidean, with the features as they come.",
    ]


def forest_lines(
    dataset: Dataset,
    rows: list[experiments.ForestRow],
    n_trees: int,
    seed: int,
    style: Style,
) -> list[str]:
    d = dataset.X.shape[1]
    lines = [
        style.bold(
            f"{dataset.name}: forests of {n_trees} trees, test part (seed {seed}, 75% train, 25% test)"
        ),
        style.bold(
            f"{'features per node':<20}{'one tree':>10}{'two trees agree':>17}{'forest':>9}{'OOB error':>11}"
        ),
    ]
    for row in rows:
        name = f"{row.features} of {d}" + (" (bagging)" if row.features == d else "")
        if row.features == int(np.sqrt(d)):
            name += " (sqrt)"
        lines.append(
            f"{name:<20}{row.tree:>10.4f}{row.likeness:>17.4f}{row.forest:>9.4f}{row.oob:>11.4f}"
        )
    return [
        *lines,
        "",
        "one tree: the mean accuracy of the trees. two trees agree: the share of test samples on which a pair",
        "says the same. A forest gains from trees that are right and unlike each other, and fewer features per node",
        "make them less alike, but also weaker.",
    ]


def oob_lines(
    dataset: Dataset, found: experiments.OutOfBag, seed: int, style: Style
) -> list[str]:
    n_trees = len(found.oob)
    stages = sorted({s for s in experiments.STAGES if s < n_trees} | {n_trees})
    lines = [
        style.bold(f"{dataset.name}: the error of a forest as it grows (seed {seed})"),
        style.bold(
            f"{'trees':>6}{'out of bag':>12}{'5 folds':>10}{'test':>10}{'voted on':>10}"
        ),
    ]
    for t in stages:
        lines.append(
            f"{t:>6}{found.oob[t - 1]:>12.4f}{found.folds[t - 1]:>10.4f}{found.test[t - 1]:>10.4f}"
            f"{found.voted[t - 1]:>10.3f}"
        )
    return [
        *lines,
        "",
        "out of bag: each training sample judged by the trees that did not see it, for free. 5 folds: the same",
        "samples by cross-validation, with five forests more. voted on: the share of samples with such a tree.",
    ]


def importance_lines(
    dataset: Dataset,
    found: experiments.Importances,
    top: int,
    seed: int,
    style: Style,
) -> list[str]:
    order = np.argsort(-found.impurity, kind="stable")[:top]
    width = max(len(str(found.names[j])) for j in order) + 2
    largest = found.impurity.max()
    lines = [
        style.bold(
            f"{dataset.name}: a forest of {found.n_trees} trees, {found.test.drops.shape[1]} shuffles per feature (seed {seed})"
        ),
        style.bold(
            f"{'feature':<{width}}{'impurity':>9}{'shuffled: training':>20}{'test':>9}{'+-':>8}"
        ),
    ]
    for j in order:
        lines.append(
            f"{found.names[j]:<{width}}{found.impurity[j]:>9.4f}{found.train.mean[j]:>20.4f}"
            f"{found.test.mean[j]:>9.4f}{found.test.spread[j]:>8.4f}  {bar(found.impurity[j] / largest)}"
        )
    hidden = len(found.names) - len(order)
    if hidden:
        lines.append(style.dim(f"and {hidden} more; --top shows them"))
    return [
        *lines,
        "",
        "impurity: the share of the decrease that the feature brought while the trees grew. shuffled: the points",
        f"of accuracy lost when its column is shuffled, from {found.train.score:.4f} on the training part and",
        f"{found.test.score:.4f} on the test part. Bars: impurity.",
    ]


def map_lines(name: str, found: experiments.Map, style: Style) -> list[str]:
    lines = [
        style.bold(
            f"The pasture as {name} sees it, after 300 hats (# eaten, . ignored)"
        )
    ]
    for row in found.cells:
        lines.append(
            "".join(style.green("#") if cell else style.dim(".") for cell in row)
        )
    return [
        *lines,
        "",
        (
            f"right on {found.training:.1%} of its training hats; agrees with the rope on {found.agreement:.1%} of the "
            f"area. Knowing the\nrope, one is right on {BAYES:.0%} of new hats on average, since 8% of the fates are turned around."
        ),
    ]


def comparison_lines(
    dataset: Dataset, rows: list[Row], seed: int, style: Style
) -> list[str]:
    lines = [
        style.bold(
            f"{dataset.name}: ours against scikit-learn on the same split (seed {seed}, 75% train, 25% test)"
        ),
        style.bold(
            f"{'model':<25}{'ours':>8}{'sklearn':>9}{'same answer':>13}  detail"
        ),
    ]
    for row in rows:
        detail = row.detail
        if row.model.startswith("tree"):
            paint = style.green if detail.endswith(" 0 different") else style.red
            detail = paint(detail)
        lines.append(
            f"{row.model:<25}{row.ours:>8.4f}{row.reference:>9.4f}{row.agreement:>13.4f}  {detail}"
        )
    return [
        *lines,
        "",
        "A tie: two cuts were equally good, and the two programs may choose different ones. The trees are compared",
        "down to the first tie of each path, so a tree with ties may answer otherwise. Forests draw other samples.",
    ]


def validation_lines(families: list[experiments.Family], style: Style) -> list[str]:
    best = max(families, key=lambda f: f.estimate)
    lines = [
        style.bold(
            "breast-cancer, the 427 samples of the development part: nested cross-validation, 5 outer folds"
        ),
        style.bold(
            f"{'family':<15}{'settings':>9}{'estimate':>10}{'spread':>8}{'inner':>8}  chosen in each outer fold"
        ),
    ]
    for family in families:
        text = (
            f"{family.name:<15}{family.settings:>9}{family.estimate:>10.4f}{family.spread:>8.4f}{family.inner:>8.4f}  "
            f"{family.chosen[0]}"
        )
        lines.append(style.green(text) if family is best else text)
        lines += [f"{'':<52}{name}" for name in family.chosen[1:]]
    return [
        *lines,
        "",
        "estimate and spread: over the outer folds, after a search inside each one. inner: the scores that chose.",
        "The folds are those of the case study of model-validation, where the logistic regression comes from.",
    ]


def parse(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python -m trees",
        description="k-nearest neighbours, decision trees and random forests from scratch.",
    )
    parser.add_argument("--no-color", action="store_true", help="print without colours")
    commands = parser.add_subparsers(dest="command", required=True, metavar="command")

    def add(
        name: str, about: str, dataset: str | None = None, seed: int | None = 2026
    ) -> argparse.ArgumentParser:
        command = commands.add_parser(name, help=about, description=about)
        if dataset:
            command.add_argument(
                "--dataset",
                default=dataset,
                choices=list(DATASETS),
                help=f"default {dataset}",
            )
        if seed is not None:
            command.add_argument(
                "--seed", type=int, default=seed, help=f"default {seed}"
            )
        return command

    add("datasets", "the datasets", seed=None)

    splits = add("splits", "the best first questions of a tree", "ten-hats", None)
    splits.add_argument("--criterion", default="entropy", choices=["gini", "entropy"])
    splits.add_argument("--top", type=int, default=8, help="cuts to show, default 8")

    tree = add("tree", "grow a tree and draw it", "breast-cancer")
    tree.add_argument("--criterion", default="gini", choices=["gini", "entropy"])
    tree.add_argument("--max-depth", type=int, default=3, help="default 3")
    tree.add_argument(
        "--min-leaf", type=int, default=1, help="samples per leaf, default 1"
    )
    tree.add_argument("--format", default="text", choices=list(FORMATS))
    tree.add_argument("--out", help="write the drawing to this file")
    tree.add_argument(
        "--max-leaves", type=int, default=40, help="the most to draw, default 40"
    )

    add("neighbours", "k-NN for several k, distances and scales", "breast-cancer")

    forest = add(
        "forest", "what a forest gains by looking at few features", "breast-cancer"
    )
    forest.add_argument("--trees", type=int, default=100, help="default 100")

    oob = add("oob", "the out-of-bag error beside cross-validation", "breast-cancer")
    oob.add_argument("--trees", type=int, default=200, help="default 200")

    importance = add("importance", "two importances of each feature", "wardrobe")
    importance.add_argument("--trees", type=int, default=100, help="default 100")
    importance.add_argument("--repeats", type=int, default=20, help="default 20")
    importance.add_argument(
        "--top", type=int, default=10, help="features to show, default 10"
    )

    pasture = add("map", "a model of the pasture, drawn with letters", seed=111)
    pasture.add_argument(
        "--model", default="forest", choices=list(experiments.MAP_MODELS)
    )

    reference = add("compare", "each model against scikit-learn's", "breast-cancer")
    reference.add_argument("--k", type=int, default=5, help="default 5")
    reference.add_argument("--trees", type=int, default=100, help="default 100")

    validate = add(
        "validate", "nested cross-validation of the three families", seed=None
    )
    validate.add_argument(
        "--trees", type=int, default=50, help="trees of each forest, default 50"
    )

    plot = add("plot", "write the SVG charts, with matplotlib")
    plot.add_argument("--out", default="build/plots", help="default build/plots")

    add("demo", "a scripted session that checks each step", seed=None)
    return parser.parse_args(argv)


LEAST = {
    "seed": 0,
    "top": 1,
    "max_depth": 1,
    "min_leaf": 1,
    "max_leaves": 1,
    "trees": 1,
    "repeats": 1,
    "k": 1,
}


def check(args: argparse.Namespace) -> None:
    for name, least in LEAST.items():
        value = getattr(args, name, None)
        if value is not None and value < least:
            option = "--" + name.replace("_", "-")
            raise RequestError(f"{option} must be at least {least}, not {value}.")
    if args.command not in ("splits", "tree", "datasets") and (
        getattr(args, "dataset", "") == "ten-hats"
    ):
        raise RequestError(
            f"ten-hats is too small for {args.command}. Try --dataset pasture, or the commands splits and tree."
        )


def answer(args: argparse.Namespace, style: Style) -> list[str]:
    """The lines of a command; RequestError when its options make no sense."""
    check(args)
    if args.command == "datasets":
        return dataset_list(style)
    if args.command == "splits":
        return split_lines(load(args.dataset), args.criterion, args.top, style)
    if args.command == "tree":
        return tree_lines(args, style)
    if args.command == "map":
        found = experiments.pasture_map(args.model, args.seed)
        return map_lines(args.model, found, style)
    if args.command == "validate":
        return validation_lines(experiments.validate(n_trees=args.trees), style)
    dataset, seed = load(args.dataset), args.seed
    if args.command == "neighbours":
        return neighbours_lines(dataset, seed, style)
    if args.command == "forest":
        rows = experiments.forest_table(dataset, args.trees, seed)
        return forest_lines(dataset, rows, args.trees, seed, style)
    if args.command == "oob":
        found = experiments.out_of_bag(dataset, args.trees, seed)
        return oob_lines(dataset, found, seed, style)
    if args.command == "importance":
        found = experiments.importances(dataset, args.trees, args.repeats, seed)
        return importance_lines(dataset, found, args.top, seed, style)
    samples = len(split(dataset, seed).y)
    if args.k > samples:
        raise RequestError(
            f"--k must be at most {samples}, the training samples of {args.dataset}."
        )
    rows = compare(dataset, seed, args.k, args.trees)
    return comparison_lines(dataset, rows, seed, style)


def small_tree(criterion: str = "entropy") -> list[str]:
    """The tree of the ten hats as text, which the demo checks."""
    hats = ten_hats()
    tree = DecisionTree(criterion).fit(hats.X, hats.y)
    return text_lines(tree, hats.feature_names, hats.class_names)


def main(argv: Sequence[str] | None = None, out: TextIO = sys.stdout) -> int:
    args = parse(sys.argv[1:] if argv is None else argv)
    style = Style(not args.no_color and not os.environ.get("NO_COLOR") and out.isatty())
    try:
        if args.command == "demo":
            from trees.demo import play

            return play(out, style)
        if args.command == "plot":
            from trees.plots import write_plots

            check(args)
            for path in write_plots(args.out, args.seed):
                print(f"wrote {path}", file=out)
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
