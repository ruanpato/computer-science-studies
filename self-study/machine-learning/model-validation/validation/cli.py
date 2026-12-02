"""The terminal interface: python -m validation folds | compare | tradeoff | learning-curve | validation-curve | leakage
| intervals | budget | case-study | plot | demo."""

import argparse
import os
import sys
from collections.abc import Sequence
from typing import TextIO

import numpy as np

from validation import budget as budgets
from validation import case_study, curves, intervals, leakage, tradeoff
from validation.data import ROOSTER_NOISE, rooster_truth
from validation.folds import KFold, StratifiedKFold, is_partition
from validation.models import LogisticRegression, Polynomial


class Style:
    """ANSI colours, or none with --no-color, the NO_COLOR variable or an output that is not a terminal."""

    def __init__(self, enabled: bool) -> None:
        self.enabled = enabled

    def _paint(self, code: str, text: str) -> str:
        return f"\033[{code}m{text}\033[0m" if self.enabled else text

    def bold(self, text: str) -> str:
        return self._paint("1", text)

    def green(self, text: str) -> str:
        return self._paint("32", text)

    def red(self, text: str) -> str:
        return self._paint("31", text)

    def dim(self, text: str) -> str:
        return self._paint("2", text)


class RequestError(ValueError):
    """A request the program refuses; the message says what to try."""


def fold_lines(y: np.ndarray, k: int, seed: int | None, style: Style) -> list[str]:
    """The plain and the stratified folds of the labels y, with the samples of each class in each fold."""
    labels = np.unique(y)
    how = "in their order" if seed is None else f"shuffled with seed {seed}"
    lines = [
        style.bold(
            f"{len(y)} samples, {k} folds, {how}: samples per fold, and of class {labels[-1]}"
        )
    ]
    for name, splitter in (
        ("k-fold", KFold(k, seed)),
        ("stratified", StratifiedKFold(k, seed)),
    ):
        splits = list(splitter.split(np.empty((len(y), 1)), y))
        sizes = [len(validation) for _, validation in splits]
        last = [int(np.sum(y[validation] == labels[-1])) for _, validation in splits]
        cells = "".join(f"{f'{a}/{b}':>8}" for a, b in zip(last, sizes, strict=True))
        verdict = (
            style.green("disjoint, cover all")
            if is_partition(splits, len(y))
            else style.red("not a partition")
        )
        lines.append(f"{name:<12}{cells}   {verdict}")
    return lines


def comparison_lines(style: Style) -> list[str]:
    from validation.reference import compare

    lines = [
        style.bold(
            f"{'compared on the same data':<42}{'with scikit-learn':<34}{'numbers':>8}{'max gap':>10}"
        )
    ]
    for row in compare():
        gap = f"{row.gap:>10.1e}"
        gap = style.green(gap) if row.gap < 1e-6 else style.red(gap)
        lines.append(f"{row.name:<42}{row.reference:<34}{row.numbers:>8}{gap}")
    return lines


def stacked(parts: Sequence[tuple[str, float]], scale: float) -> str:
    """A bar whose length is the sum of the parts, each drawn with its letter."""
    ends = np.round(np.cumsum([value for _, value in parts]) / scale).astype(int)
    starts = [0, *ends[:-1]]
    return "".join(
        letter * (end - start)
        for (letter, _), start, end in zip(parts, starts, ends, strict=True)
    )


def tradeoff_lines(
    degrees: Sequence[int],
    alpha: float,
    n: int,
    sigma: float,
    repeats: int,
    seed: int,
    style: Style,
) -> list[str]:
    x = np.linspace(-1.0, 1.0, n)
    f = rooster_truth(x)
    penalty = f" with Ridge alpha={alpha:g}" if alpha else ""
    lines = [
        style.bold(
            f"Polynomials{penalty} on {n} crows from 4:00 to 8:00, noise of {sigma:g} dB, {repeats} training sets"
        ),
        style.bold(
            f"{'':>6}{'bias squared':>18}{'variance':>18}{'noise':>8}{'sum':>9}{'measured':>10}"
        ),
        style.dim(
            f"{'degree':>6}{'simulated':>11}{'exact':>7}{'simulated':>11}{'exact':>7}{'':>8}{'':>9}{'error':>10}"
        ),
    ]
    rows = []
    for degree in degrees:

        def make(degree: int = degree) -> Polynomial:
            return Polynomial(degree, alpha if degree else 0.0)

        rows.append(
            (
                degree,
                tradeoff.simulate(make, x, f, sigma, repeats, seed),
                tradeoff.exact(make, x, f, sigma),
            )
        )
    best = min(rows, key=lambda row: sum(row[2]))[0]
    for degree, parts, (bias2, variance) in rows:
        bar = stacked(
            [("b", parts.bias2), ("v", parts.variance), (".", parts.noise)], 1.0
        )
        if len(bar) > 40:
            bar = bar[:37] + ">>>"
        text = (
            f"{degree:>6}{parts.bias2:>11.2f}{bias2:>7.2f}{parts.variance:>11.2f}{variance:>7.2f}"
            f"{parts.noise:>8.2f}{parts.total:>9.2f}{parts.error:>10.2f}  {bar}"
        )
        lines.append(style.green(text) if degree == best else text)
    lines += [
        "",
        f"Degree {best} has the smallest exact error. b is bias squared, v variance and . noise, one letter per",
        "dB^2; the measured error comes from new noisy crows, not from the sum.",
    ]
    return lines


def text_chart(series: dict[str, np.ndarray], height: int = 9) -> list[str]:
    """Each series as its letter, one column per value; * where two meet. The scale runs from the smallest to
    the largest value shown."""
    values = np.array(list(series.values()))
    low, high = float(values.min()), float(values.max())
    span = high - low or 1.0
    grid = [[" "] * values.shape[1] for _ in range(height)]
    for letter, line in series.items():
        for column, value in enumerate(line):
            row = height - 1 - round((value - low) / span * (height - 1))
            grid[row][column] = "*" if grid[row][column] != " " else letter
    labels = {0: f"{high:.3g}", height - 1: f"{low:.3g}"}
    return [
        f"{labels.get(i, ''):>8} |" + "".join(f"{cell:^6}" for cell in row).rstrip()
        for i, row in enumerate(grid)
    ]


def number(value: float, digits: int) -> str:
    """The value with that many decimals, or in scientific notation when it is too long for a column."""
    return f"{value:.{digits}f}" if abs(value) < 1e5 else f"{value:.1e}"


def curve_lines(shown: curves.Shown, style: Style) -> list[str]:
    """The table of a curve, and a chart of the means. Large squared errors are charted on a log scale."""
    curve = shown.curve
    train, validation = curve.train.mean(axis=1), curve.validation.mean(axis=1)
    spread = curve.validation.std(axis=1, ddof=1)
    best = shown.metric.best(validation)
    digits = 4 if shown.metric.greater_is_better else 2
    lines = [
        style.bold(f"{shown.title}: {shown.metric.name}, 5 folds"),
        style.bold(
            f"{shown.setting:>8}{'training':>11}{'validation':>12}{'spread':>10}{'gap':>10}"
            + (f"{'truth':>9}" if shown.truth is not None else "")
        ),
    ]
    for i, value in enumerate(curve.values):
        cells = (train[i], validation[i], spread[i], abs(validation[i] - train[i]))
        text = f"{value:>8g}" + "".join(
            f"{number(cell, digits):>{width}}"
            for cell, width in zip(cells, (11, 12, 10, 10), strict=True)
        )
        if shown.truth is not None:
            text += f"{number(shown.truth[i], digits):>9}"
        lines.append(style.green(text) if i == best else text)
    logarithmic = not shown.metric.greater_is_better
    series = {"t": train, "v": validation}
    if logarithmic:
        series = {letter: np.log10(values) for letter, values in series.items()}
    lines += [
        "",
        *text_chart(series),
        " " * 8 + " +" + "-" * (6 * len(curve.values)),
        " " * 10 + "".join(f"{value:^6g}" for value in curve.values).rstrip(),
        f"t training, v validation, * both{'; the scale is log10 of the error' if logarithmic else ''}.",
    ]
    return lines


def bar(value: float, width: int = 30) -> str:
    return "#" * round(value * width)


def leakage_lines(contests: int, seed: int, style: Style) -> list[str]:
    leak = leakage.selection_leak(contests=contests, seed=seed)
    flattery = leakage.winners_flattery(contests=contests, seed=seed)
    X, y = curves.development()
    outside, inside = leakage.scaling_leak(
        lambda: LogisticRegression(tol=1e-5),
        X,
        y,
        StratifiedKFold(5, seed),
    )

    def row(name: str, values: np.ndarray, wrong: bool) -> str:
        text = f"{name:<46}{values.mean():>9.3f}{values.min():>8.3f}{values.max():>8.3f}  {bar(values.mean())}"
        return style.red(text) if wrong else style.green(text)

    head = style.bold(f"{'':<46}{'accuracy':>9}{'min':>8}{'max':>8}")
    return [
        style.bold(
            f"1. Choosing features outside the folds: 60 bakers, 2000 omens, coin-flip ribbons, {contests} contests"
        ),
        head,
        row("20 omens chosen on all bakers, then 5 folds", leak.outside, True),
        row("20 omens chosen inside each fold (pipeline)", leak.inside, False),
        row("the same model on 1000 new bakers", leak.new, False),
        "",
        style.bold(
            f"2. Reporting the winner's own score: 50 models that read one omen each, {contests} contests"
        ),
        head,
        row("cross-validation score of the best of 50", flattery.best, True),
        row("nested cross-validation of the same search", flattery.nested, False),
        "",
        style.bold(
            f"3. Standardising outside the folds: logistic regression on breast-cancer, {len(y)} samples"
        ),
        f"{'standardised on all samples, then 5 folds':<46}{outside:>9.4f}",
        f"{'standardised inside each fold (pipeline)':<46}{inside:>9.4f}",
        "",
        "The truth of 1 and 2 is 0.5. A step that reads the labels leaks the most; the mean and the deviation",
        f"of a feature hardly move when a fold joins in, and here the difference is {abs(outside - inside):.4f}. The pipeline costs",
        "nothing and is right in the three cases.",
    ]


def interval_lines(simulations: int, n: int, seed: int, style: Style) -> list[str]:
    result = intervals.coverage(simulations=simulations, n=n, seed=seed)
    lines = [
        style.bold(
            f"{simulations} batches of {n} invented loaves, Gaussian Naive Bayes, 10 stratified folds"
        ),
        f"mean true accuracy {result.truth.mean():.4f}   mean cross-validation score {result.estimate.mean():.4f}",
        "",
        style.bold(f"{'95% interval':<44}{'holds the truth':>16}{'mean width':>12}"),
    ]
    for name, rows in (
        ("bootstrap of the out-of-fold results", result.bootstrap),
        ("mean +- t s / sqrt(k) over the folds", result.folds),
    ):
        lines.append(
            f"{name:<44}{result.covered(rows):>16.3f}{result.width(rows):>12.3f}"
        )
    error = float(np.sqrt(0.95 * 0.05 / simulations))
    lines += [
        "",
        f"An interval that kept its promise would hold the truth in 0.950 of the batches, give or take {2 * error:.3f}",
        "for this number of simulations.",
    ]
    return lines


def budget_lines(datasets: int, seed: int, style: Style) -> list[str]:
    rows = budgets.compare(datasets=datasets, seed=seed)
    lines = [
        style.bold(
            f"Degree and Ridge penalty chosen by 5 folds on 40 crows, {datasets} datasets: the true risk of the choice"
        ),
        style.bold(
            f"{'settings':>8}{'grid median':>13}{'mean':>8}{'random median':>15}{'mean':>8}{'grid wins':>11}{'ties':>6}"
        ),
    ]
    for row in rows:
        wins = int(np.sum(row.grid < row.random))
        ties = int(np.sum(row.grid == row.random))
        lines.append(
            f"{row.budget:>8}{np.median(row.grid):>13.2f}{row.grid.mean():>8.2f}"
            f"{np.median(row.random):>15.2f}{row.random.mean():>8.2f}{f'{wins}/{datasets}':>11}{ties:>6}"
        )
    lines += [
        "",
        f"The noise alone is {ROOSTER_NOISE**2:.0f} dB^2, the least any setting can reach.",
    ]
    return lines


def study_lines(study: case_study.Study, style: Style) -> list[str]:
    dataset = study.dataset
    y = dataset.y
    parts = [
        f"{len(part)} samples ("
        + ", ".join(
            f"{np.sum(y[part] == code)} {label}"
            for code, label in enumerate(dataset.class_names)
        )
        + ")"
        for part in (study.development, study.held_out)
    ]
    lines = [
        style.bold(f"Step 1. The split of {dataset.name}, by class, seed {study.seed}"),
        f"development  {parts[0]}",
        f"held out     {parts[1]}, read once, in step 5",
        "",
        style.bold(
            "Steps 2 and 3. Baselines and candidates: accuracy on 5 folds of the development part"
        ),
        style.dim(f"{'family':<20}{'setting':<26}{'mean':>8}{'spread':>9}"),
    ]
    previous = ""
    for c, option in enumerate(study.candidates):
        scores = study.search.validation[c]
        family = option.family if option.family != previous else ""
        previous = option.family
        text = f"{family:<20}{option.name:<26}{scores.mean():>8.4f}{scores.std(ddof=1):>9.4f}"
        lines.append(
            style.green(text + "  <- chosen") if c == study.search.chosen else text
        )
    lines += [
        "",
        style.bold("Step 4. Nested cross-validation: 5 outer folds, 5 inner folds"),
        style.dim(
            f"{'search over':<20}{'inner score':>12}{'outer score':>12}{'spread':>9}  settings chosen"
        ),
    ]
    for family in [*case_study.families(study.candidates), None]:
        estimate = study.nested.estimate(family)
        names = [option.name for option in estimate.chosen]
        if family is None:
            names = [f"{option.family} {option.name}" for option in estimate.chosen]
        counted = [
            f"{name} ({names.count(name)})" if names.count(name) > 1 else name
            for name in dict.fromkeys(names)
        ]
        text = (
            f"{family or 'everything':<20}{estimate.inner.mean():>12.4f}{estimate.outer.mean():>12.4f}"
            f"{estimate.outer.std(ddof=1):>9.4f}  {'; '.join(counted)}"
        )
        lines.append(style.green(text) if family is None else text)
    watched = dataset.class_names[case_study.WATCHED[dataset.name]]
    lines += [
        "",
        style.bold(
            f"Step 5. One measurement on the {len(study.held_out)} samples held out, with 95% Wilson intervals"
        ),
        style.dim(
            f"{'model':<42}{'accuracy':>9}{'interval':>17}{f'{watched} found':>18}{'interval':>17}"
        ),
    ]
    for m in study.measurements:
        a, r = m.accuracy_interval, m.recall_interval
        code = case_study.WATCHED[dataset.name]
        found = f"{m.matrix[code, code]}/{m.matrix[code].sum()}"
        text = (
            f"{m.name:<42}{m.accuracy:>9.4f}{f'{a.lower:.3f} to {a.upper:.3f}':>17}"
            f"{found:>18}{f'{r.lower:.3f} to {r.upper:.3f}':>17}"
        )
        lines.append(style.green(text) if m is study.measurements[-1] else text)
    final, estimate = study.measurements[-1], study.procedure.outer.mean()
    inside = final.accuracy_interval.contains(estimate)
    lines += [
        "",
        f"The nested estimate, {estimate:.4f}, is {'inside' if inside else 'outside'} the interval of the final measurement.",
    ]
    return lines


def parse(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python -m validation",
        description="Cross-validation, the bias-variance trade-off, curves, leakage and a complete case study.",
    )
    parser.add_argument("--no-color", action="store_true", help="print without colours")
    commands = parser.add_subparsers(dest="command", required=True, metavar="command")

    def add(name: str, about: str, seed: int) -> argparse.ArgumentParser:
        command = commands.add_parser(name, help=about, description=about)
        command.add_argument("--seed", type=int, default=seed, help=f"default {seed}")
        return command

    folds = add("folds", "plain and stratified folds of the same labels", 1)
    folds.add_argument("--samples", type=int, default=23, help="default 23")
    folds.add_argument("--positives", type=int, default=6, help="default 6")
    folds.add_argument("--k", type=int, default=5, help="number of folds, default 5")
    folds.add_argument(
        "--ordered", action="store_true", help="keep the order, without shuffling"
    )

    commands.add_parser("compare", help="each tool against scikit-learn's")

    trade = add("tradeoff", "bias, variance and noise as the model grows", 0)
    trade.add_argument("--max-degree", type=int, default=12, help="default 12")
    trade.add_argument(
        "--alpha", type=float, default=0.0, help="Ridge penalty, default 0"
    )
    trade.add_argument("--samples", type=int, default=25, help="crows, default 25")
    trade.add_argument(
        "--sigma", type=float, default=ROOSTER_NOISE, help="noise in dB, default 3"
    )
    trade.add_argument(
        "--repeats", type=int, default=500, help="training sets, default 500"
    )

    learning = add("learning-curve", "scores as the training part grows", 2026)
    learning.add_argument("--dataset", default="rooster", choices=curves.DATASETS)
    learning.add_argument(
        "--degree", type=int, default=5, help="for the rooster, default 5"
    )
    learning.add_argument(
        "--C", type=float, default=1.0, help="for breast-cancer, default 1"
    )

    validation = add("validation-curve", "scores as one setting changes", 2026)
    validation.add_argument("--dataset", default="rooster", choices=curves.DATASETS)

    leak = add("leakage", "what is fitted outside the folds, and its correction", 13)
    leak.add_argument(
        "--contests", type=int, default=20, help="simulated contests, default 20"
    )

    coverage = add("intervals", "how often an interval holds the true accuracy", 1000)
    coverage.add_argument("--simulations", type=int, default=300, help="default 300")
    coverage.add_argument("--samples", type=int, default=120, help="default 120")

    budget = add("budget", "grid and random search with the same budget", 300)
    budget.add_argument("--datasets", type=int, default=40, help="default 40")

    study = add("case-study", "the complete study of one dataset", case_study.SEED)
    study.add_argument(
        "--dataset", default="breast-cancer", choices=list(case_study.DATASETS)
    )

    plot = add("plot", "write the SVG charts, with matplotlib", 2026)
    plot.add_argument("--out", default="build/plots", help="default build/plots")

    commands.add_parser("demo", help="a scripted session that checks each step")
    return parser.parse_args(argv)


def at_least(name: str, value: float, least: float) -> None:
    if value < least:
        raise RequestError(f"--{name} must be at least {least:g}, not {value:g}.")


def answer(args: argparse.Namespace, style: Style) -> list[str]:
    """The lines of a command; RequestError when its options make no sense."""
    if args.command == "compare":
        return comparison_lines(style)
    at_least("seed", args.seed, 0)
    if args.command == "folds":
        if not 0 < args.positives < args.samples:
            raise RequestError(
                f"--positives must be between 1 and {args.samples - 1}, not {args.positives}."
            )
        y = np.zeros(args.samples, dtype=int)
        y[: args.positives] = 1
        try:
            return fold_lines(y, args.k, None if args.ordered else args.seed, style)
        except ValueError as error:
            raise RequestError(
                f"{error}. Try a smaller --k, or more --samples and --positives."
            ) from error
    if args.command == "tradeoff":
        at_least("repeats", args.repeats, 2)
        at_least("max-degree", args.max_degree, 0)
        at_least("alpha", args.alpha, 0)
        at_least("sigma", args.sigma, 0)
        if args.samples <= args.max_degree:
            raise RequestError(
                f"degree {args.max_degree} needs at least {args.max_degree + 1} crows. "
                "Raise --samples or lower --max-degree."
            )
        return tradeoff_lines(
            range(args.max_degree + 1),
            args.alpha,
            args.samples,
            args.sigma,
            args.repeats,
            args.seed,
            style,
        )
    if args.command == "learning-curve":
        if args.dataset == "rooster":
            smallest = curves.SIZES["rooster"][0]
            if not 0 <= args.degree < smallest:
                raise RequestError(
                    f"--degree must be from 0 to {smallest - 1}: the curve starts with {smallest} crows."
                )
            setting: float = args.degree
        else:
            if args.C <= 0:
                raise RequestError(f"--C must be above 0, not {args.C:g}.")
            setting = args.C
        return curve_lines(curves.learning(args.dataset, setting, args.seed), style)
    if args.command == "validation-curve":
        return curve_lines(curves.validation(args.dataset, args.seed), style)
    if args.command == "leakage":
        at_least("contests", args.contests, 1)
        return leakage_lines(args.contests, args.seed, style)
    if args.command == "intervals":
        at_least("simulations", args.simulations, 1)
        at_least("samples", args.samples, 60)
        at_least("seed", args.seed, 1)
        return interval_lines(args.simulations, args.samples, args.seed, style)
    if args.command == "budget":
        at_least("datasets", args.datasets, 1)
        return budget_lines(args.datasets, args.seed, style)
    return study_lines(case_study.run(args.dataset, args.seed), style)


def main(argv: Sequence[str] | None = None, out: TextIO = sys.stdout) -> int:
    args = parse(sys.argv[1:] if argv is None else argv)
    style = Style(not args.no_color and not os.environ.get("NO_COLOR") and out.isatty())
    try:
        if args.command == "demo":
            from validation.demo import play

            return play(out, style)
        if args.command == "plot":
            from validation.plots import write_plots

            at_least("seed", args.seed, 0)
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
