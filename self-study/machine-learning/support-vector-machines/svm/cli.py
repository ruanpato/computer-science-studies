"""The terminal interface: python -m svm <command>, with --help for the list."""

import argparse
import os
import sys
from collections.abc import Sequence
from fractions import Fraction
from pathlib import Path
from typing import TextIO

import numpy as np

from svm import experiments, reference
from svm.data import DATASETS, PLANE, Dataset, load
from svm.draw import LEGEND, paint, picture
from svm.kernels import polynomial_features
from svm.linear import LinearSVM
from svm.machine import KernelSVM

from classifiers.cli import Style  # isort: skip

BY_HAND = ("six-stakes", "four-corners")
DAYS = [name for name in PLANE if name not in BY_HAND]
NO_ROAD = 1e4  # a half width above this, in metres, is a w that should be 0


class RequestError(ValueError):
    """Options that make no sense together, with a message that says what would."""


def metres(half_width: float) -> str:
    return f"{half_width:.4f}" if half_width < NO_ROAD else "no road"


def dataset_list(style: Style) -> list[str]:
    lines = [style.bold(f"{'Dataset':<16}About")]
    lines += [f"{name:<16}{load(name).about}" for name in DATASETS]
    return [
        *lines,
        "",
        "breast-cancer and three-or-eight come with scikit-learn (UCI Machine Learning Repository, CC BY 4.0);",
        "the others are invented, by hand or from a seed.",
    ]


def fraction(value: float) -> str:
    """A number as a small fraction, when it is one to the ninth decimal place."""
    near = Fraction(value).limit_denominator(64)
    return str(near) if abs(value - near) < 1e-9 else f"{value:.4f}"


def by_hand(name: str) -> KernelSVM:
    """The machine of the two examples that can be solved with paper and pencil."""
    options = (
        {"kernel": "linear"}
        if name == "six-stakes"
        else {"kernel": "poly", "degree": 2, "gamma": 1.0}
    )
    data = load(name)
    return KernelSVM(C=1.0, tol=1e-12, **options).fit(data.X, data.y)


def hand_lines(name: str, style: Style) -> list[str]:
    data, model = load(name), by_hand(name)
    alpha = np.zeros(len(data.y))
    alpha[model.support_] = np.abs(model.beta_)
    f = model.decision_function(data.X)
    lines = [
        style.bold(f"{name}: {data.about.removeprefix('invented: ')}. C = 1"),
        f"kernel: {model.kernel_}",
        "",
        style.bold(f"{'sample':>6}{'x':>6}{'y':>6}  {'class':<8}{'alpha':>7}{'f':>7}"),
    ]
    for i, (x, code) in enumerate(zip(data.X, data.y, strict=True)):
        text = (
            f"{i + 1:>6}{x[0]:>6g}{x[1]:>6g}  {data.label(code):<8}"
            f"{fraction(alpha[i]):>7}{fraction(f[i]):>7}"
        )
        lines.append(style.green(text + "  support vector") if alpha[i] else text)
    found = model.certificate_
    lines += [
        "",
        f"primal {fraction(found.primal)}, dual {fraction(found.dual)}: equal, so no other line does better",
        f"|w|^2 = {fraction(model.norm_**2)}, the sum of the alphas",
    ]
    if name == "six-stakes":
        w = model.beta_ @ model.support_vectors_
        return [
            *lines,
            (
                f"w = ({fraction(w[0])}, {fraction(w[1])}), b = {fraction(model.b_)}; "
                f"from the middle of the road to its edge, 1 / |w| = {model.half_width_:.4f}"
            ),
        ]
    features = polynomial_features(data.X, 2, 1.0, 1.0)
    w = model.beta_ @ features[model.support_]
    names = ["1", "sqrt(2) x", "sqrt(2) y", "x^2", "sqrt(2) x y", "y^2"]
    kept = [
        f"{value:.4f} on {n}"
        for n, value in zip(names, w, strict=True)
        if abs(value) > 1e-9
    ]
    return [
        *lines,
        f"w in the space of the kernel, with the features {', '.join(names)}: {'; '.join(kept)}",
        "so f(x, y) = x y: the sign of the product, which no line in the plane can give",
    ]


def kernel_options(args: argparse.Namespace) -> dict:
    options = {"kernel": args.kernel, "degree": args.degree}
    if args.gamma is not None:
        options["gamma"] = args.gamma
    return options


def road_lines(args: argparse.Namespace, style: Style) -> list[str]:
    data = load(args.dataset)
    if args.solver == "descent":
        if args.kernel != "linear":
            raise RequestError(
                "--solver descent has no kernels. Use --kernel linear, or --solver smo."
            )
        model = LinearSVM(args.C, steps=50_000, tol=1e-4).fit(data.X, data.y)
        margins = (2 * data.y - 1) * model.decision_function(data.X)
        support = np.flatnonzero(margins <= 1 + 1e-2)
        how = (
            f"subgradient descent, {len(model.history_)} steps, "
            f"{len(support)} samples on the road or at its edge"
        )
        proof = f"primal {model.primal_:.6f}, dual {model.dual_:.6f}"
        settled = model.converged_
    else:
        model = KernelSVM(args.C, **kernel_options(args)).fit(data.X, data.y)
        support = model.support_
        how = (
            f"{model.kernel_}; SMO, {model.steps_} pair steps, {len(support)} support vectors, "
            f"{int(model.bounded_.sum())} of them with alpha = C"
        )
        found = model.certificate_
        proof = f"primal {found.primal:.6f}, dual {found.dual:.6f}, largest violation {found.kkt:.1e}"
        settled = model.converged_
    lines = [
        style.bold(f"{args.dataset}, C = {args.C:g}: {data.about}"),
        *paint(picture(model.decision_function, data.X, data.y, support), style),
        LEGEND,
        "",
        how,
        proof,
        f"right on {np.mean(model.predict(data.X) == data.y):.4f} of its samples",
    ]
    if args.kernel == "linear":
        width = model.half_width_
        lines.append(
            f"the road is {2 * width:.4f} m wide"
            if width < NO_ROAD
            else "there is no road: the best w is 0, and everybody gets the same answer"
        )
    if not settled:
        lines.append(
            style.red(
                "The solver stopped at its limit of steps. Try a smaller C, or another kernel."
            )
        )
    return lines


def machine_lines(
    title: str, rows: list[experiments.Row], linear: bool, style: Style
) -> list[str]:
    best = max(rows, key=lambda row: row.new)
    last = "1/|w|" if linear else "steps"
    lines = [
        style.bold(title),
        style.bold(
            f"{'machine':<16}{'support vectors':>16}{'alpha = C':>11}{'training':>10}{'new':>8}{last:>10}"
        ),
    ]
    for row in rows:
        end = metres(row.half_width) if linear else str(row.steps)
        text = (
            f"{row.name:<16}{row.support:>16}{row.bounded:>11}{row.train:>10.4f}{row.new:>8.4f}{end:>10}"
            + ("" if row.converged else "  stopped early")
        )
        lines.append(style.green(text) if row is best else text)
    return lines


def knob_lines(dataset: Dataset, seed: int, style: Style) -> list[str]:
    data = experiments.parts(dataset, seed)
    lines = machine_lines(
        f"{dataset.name}, linear kernel: {data.about}",
        experiments.knob_table(data, kernel="linear"),
        True,
        style,
    )
    cells = experiments.grid(data)
    best = max(row.new for line in cells for row in line)
    for title, width, show in (
        (
            "rbf: the share of new samples it gets right",
            8,
            lambda row: f"{row.new:.4f}",
        ),
        ("rbf: support vectors", 8, lambda row: str(row.support)),
    ):
        lines += [
            "",
            style.bold(title),
            style.bold(
                f"{'gamma':>8}"
                + "".join(f"{f'C={C:g}':>{width}}" for C in experiments.CS)
            ),
        ]
        for gamma, line in zip(experiments.GAMMAS, cells, strict=True):
            shown = [f"{show(row):>{width}}" for row in line]
            if title.startswith("rbf: the share"):
                shown = [
                    style.green(text) if row.new == best else text
                    for text, row in zip(shown, line, strict=True)
                ]
            lines.append(f"{gamma:>8g}" + "".join(shown))
    return [
        *lines,
        "",
        "Small C: the road is wide and full of samples. Large C: every sample on it is expensive, and the road narrows.",
        "Small gamma: each sample is heard far away, and f is smooth. Large gamma: each one only speaks for itself.",
    ]


def kernel_lines(dataset: Dataset, C: float, seed: int, style: Style) -> list[str]:
    data = experiments.parts(dataset, seed)
    rows = experiments.kernel_table(data, C)
    title = f"{dataset.name}, C = {C:g}: {data.about}"
    return [
        *machine_lines(title, rows, False, style),
        "",
        "gamma is 1 / (d Var(X)) and coef0 is 1. steps: pair steps of SMO.",
    ]


def race_lines(dataset: Dataset, C: float, seed: int, style: Style) -> list[str]:
    data = experiments.parts(dataset, seed)
    found = experiments.race(data, C)
    lines = [
        style.bold(f"{dataset.name}, linear machine, C = {C:g}: {data.about}"),
        style.bold(f"{'descent steps':>13}{'gap / value':>14}"),
    ]
    lines += [f"{steps:>13,}{gap:>14.2e}" for steps, gap in found.stages]
    return [
        *lines,
        "",
        f"The value of the problem is {found.best:.4f}. The gap is the best primal value seen minus the best dual value",
        "seen: the answer of the descent is at most that far from the best one.",
        (
            f"SMO gets to a violation of 1e-4 in {found.gain_steps:,} pair steps when it chooses the pair by its gain, "
            f"and in {found.slope_steps:,} by its slope."
        ),
    ]


def comparison_lines(
    dataset: Dataset, C: float, rows: list[reference.Row], style: Style
) -> list[str]:
    lines = [
        style.bold(f"{dataset.name}, C = {C:g}: the dual solver beside SVC"),
        style.bold(
            f"{'model':<27}{'value, ours':>13}{'SVC':>12}{'f apart':>10}{'vectors':>10}{'same answer':>13}{'new':>8}"
        ),
    ]
    for row in rows:
        ours, theirs = row.support
        lines.append(
            f"{row.model:<27}{row.ours:>13.5f}{row.reference:>12.5f}{row.apart:>10.1e}"
            f"{f'{ours} {theirs}':>10}{row.agreement:>13.4f}{row.accuracy[0]:>8.4f}"
        )
    return [
        *lines,
        "",
        "value: |w|^2 / 2 + C sum of the hinge losses, at each solution. f apart: the largest difference of f on the new",
        "samples. vectors: the support vectors of each; with repeated samples they may differ and f may not.",
    ]


def problem_lines(
    dataset: Dataset, C: float, rows: list[reference.Line], style: Style
) -> list[str]:
    best = np.min([row.values for row in rows], axis=0)
    lines = [
        style.bold(
            f"{dataset.name}, C = {C:g}: five lines, and the value of three problems at each one"
        ),
        style.bold(
            f"{'model':<34}{'|w|':>8}{'b':>9}{'hinge':>13}{'hinge + b^2/2':>15}{'hinge^2 + b^2/2':>17}"
        ),
    ]
    for row in rows:
        cells = ""
        for value, least, width in zip(row.values, best, (13, 15, 17), strict=True):
            text = f"{value:>{width}.4f}"
            cells += style.green(text) if value <= least * (1 + 1e-3) else text
        lines.append(
            f"{row.model:<34}{np.linalg.norm(row.w):>8.4f}{row.b:>9.4f}{cells}"
        )
    return [
        *lines,
        "",
        "Every column also has |w|^2 / 2. A model is the best one of the problem it solves, and only of that one:",
        "LinearSVC charges for the intercept, and squares the losses unless it is told not to.",
    ]


def validation_lines(families: list[experiments.Family], style: Style) -> list[str]:
    best = max(families, key=lambda f: f.estimate)
    lines = [
        style.bold(
            "breast-cancer, the 427 samples of the development part: nested cross-validation, 5 outer folds"
        ),
        style.bold(
            f"{'family':<13}{'settings':>9}{'estimate':>10}{'spread':>8}  chosen in each outer fold"
        ),
    ]
    for family in families:
        text = (
            f"{family.name:<13}{family.settings:>9}{family.estimate:>10.4f}{family.spread:>8.4f}  "
            f"{family.chosen[0]}"
        )
        lines.append(style.green(text) if family is best else text)
        lines += [f"{'':<42}{name}" for name in family.chosen[1:]]
    return [
        *lines,
        "",
        "estimate and spread: over the outer folds, after a search inside each one. The folds are those of the case",
        "study of model-validation, where the logistic regression comes from; d is 30, the number of features.",
    ]


def parse(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python -m svm",
        description="Support vector machines from scratch, by the primal and by the dual.",
    )
    parser.add_argument("--no-color", action="store_true", help="print without colours")
    commands = parser.add_subparsers(dest="command", required=True, metavar="command")

    def add(
        name: str,
        about: str,
        dataset: str | None = None,
        choices: Sequence[str] = (),
        C: float | None = None,
        seed: bool = False,
    ) -> argparse.ArgumentParser:
        command = commands.add_parser(name, help=about, description=about)
        if dataset:
            command.add_argument(
                "--dataset", default=dataset, choices=choices, help=f"default {dataset}"
            )
        if C is not None:
            command.add_argument("--C", type=float, default=C, help=f"default {C:g}")
        if seed:
            command.add_argument(
                "--seed",
                type=int,
                default=2026,
                help="of the split of a dataset that is not in the plane, default 2026",
            )
        return command

    tables = [name for name in DATASETS if name not in BY_HAND]
    add("datasets", "the datasets")
    add("hand", "two machines small enough for paper and pencil", BY_HAND[0], BY_HAND)
    road = add(
        "road", "fit a machine in the plane and draw it", "village", list(PLANE), 1.0
    )
    road.add_argument("--kernel", default="linear", choices=["linear", "poly", "rbf"])
    road.add_argument("--gamma", type=float, help="default 1 / (d Var(X))")
    road.add_argument("--degree", type=int, default=3, help="of poly, default 3")
    road.add_argument(
        "--solver", default="smo", choices=["smo", "descent"], help="default smo"
    )
    add("knobs", "what C and gamma do", "windy", tables, seed=True)
    add("kernels", "four kernels on the same samples", "pond", tables, 1.0, True)
    add("race", "the descent and SMO, step by step", "windy", tables, 1.0, True)
    add("compare", "the dual solver beside SVC", "breast-cancer", tables, 1.0, True)
    add(
        "problems",
        "which problem each linear machine solves",
        "windy",
        tables,
        1.0,
        True,
    )
    add("validate", "nested cross-validation beside the logistic regression")
    page = add("page", "write the page with sliders")
    page.add_argument(
        "--out", default="build/road.html", help="default build/road.html"
    )
    plot = add("plot", "write the SVG charts, with matplotlib")
    plot.add_argument("--out", default="build/plots", help="default build/plots")
    add("demo", "a scripted session that checks each step")
    return parser.parse_args(argv)


def check(args: argparse.Namespace) -> None:
    for name in ("C", "gamma"):
        value = getattr(args, name, None)
        if value is not None and not 0 < value < np.inf:
            raise RequestError(f"--{name} must be a positive number, not {value:g}.")
    if getattr(args, "degree", 1) < 1:
        raise RequestError(f"--degree must be at least 1, not {args.degree}.")
    if getattr(args, "seed", 0) < 0:
        raise RequestError(f"--seed must be at least 0, not {args.seed}.")


def answer(args: argparse.Namespace, style: Style) -> list[str]:
    """The lines of a command; RequestError when its options make no sense."""
    check(args)
    if args.command == "datasets":
        return dataset_list(style)
    if args.command == "hand":
        return hand_lines(args.dataset, style)
    if args.command == "road":
        return road_lines(args, style)
    if args.command == "validate":
        return validation_lines(experiments.validate(), style)
    dataset = load(args.dataset)
    if args.command == "knobs":
        return knob_lines(dataset, args.seed, style)
    if args.command == "kernels":
        return kernel_lines(dataset, args.C, args.seed, style)
    if args.command == "race":
        return race_lines(dataset, args.C, args.seed, style)
    data = experiments.parts(dataset, args.seed)
    if args.command == "compare":
        rows = reference.compare_kernels(data, args.C)
        return comparison_lines(dataset, args.C, rows, style)
    return problem_lines(dataset, args.C, reference.linear_models(data, args.C), style)


def main(argv: Sequence[str] | None = None, out: TextIO = sys.stdout) -> int:
    args = parse(sys.argv[1:] if argv is None else argv)
    style = Style(not args.no_color and not os.environ.get("NO_COLOR") and out.isatty())
    try:
        if args.command == "demo":
            from svm.demo import play

            return play(out, style)
        if args.command == "page":
            from svm.page import write_page

            print(
                "Fitting every machine of the sliders, about 20 seconds...",
                file=out,
                flush=True,
            )
            path = write_page(Path(args.out))
            print(f"wrote {path}. Open it in a browser.", file=out)
            return 0
        if args.command == "plot":
            from svm.plots import write_plots

            for path in write_plots(args.out):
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
