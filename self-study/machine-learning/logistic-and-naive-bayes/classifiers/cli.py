"""The terminal interface: python -m classifiers datasets | compare | report | calibrate | plot | demo."""

import argparse
import os
import sys
from collections.abc import Sequence
from typing import TextIO

import numpy as np

from classifiers.data import DATASETS, Dataset, load
from classifiers.experiments import (
    MODELS,
    calibrate,
    compare,
    inputs,
    make,
    model_names,
    score,
    split,
)
from classifiers.metrics import class_scores, reliability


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


def dataset_list(style: Style) -> list[str]:
    lines = [style.bold(f"{'Dataset':<15}{'Models':<40}About")]
    for name in DATASETS:
        if name in ("breast-cancer", "digits"):
            about = {
                "breast-cancer": "Breast Cancer Wisconsin (Diagnostic): 569 samples, 30 features, 2 classes",
                "digits": "Optical Recognition of Handwritten Digits: 1797 samples, 64 counts, 10 classes",
            }[name]
            models = "logistic, gaussian-nb" + (
                ", multinomial-nb" if name == "digits" else ""
            )
        else:
            dataset = load(name)
            about, models = dataset.about, ", ".join(model_names(dataset))
        lines.append(f"{name:<15}{models:<40}{about}")
    lines += [
        "",
        "breast-cancer and digits come with scikit-learn (UCI Machine Learning Repository, CC BY 4.0);",
        "the other three are invented and made from a seed.",
    ]
    return lines


def comparison_table(
    dataset: Dataset, seed: int, C: float, alpha: float, style: Style
) -> list[str]:
    rows = compare(dataset, seed, C, alpha)
    lines = [
        style.bold(
            f"{dataset.name}: ours against scikit-learn on the same split (seed {seed}, 75% train, 25% test)"
        ),
        style.bold(
            f"{'model':<16}{'accuracy':>18}{'macro F1':>18}{'ROC AUC':>18}"
            f"{'max |dp|':>11}{'max |dparam|':>14}{'iterations':>12}"
        ),
        style.dim(f"{'':<16}" + f"{'ours':>9}{'sklearn':>9}" * 3),
    ]
    for row in rows:
        cells = "".join(
            f"{getattr(row.ours, key):>9.4f}{getattr(row.reference, key):>9.4f}"
            for key in ("accuracy", "macro_f1", "auc")
        )
        iterations = "-" if row.iterations is None else str(row.iterations)
        gap = f"{row.max_probability_gap:>11.1e}"
        gap = style.green(gap) if row.max_probability_gap < 1e-4 else style.red(gap)
        lines.append(
            f"{row.model:<16}{cells}{gap}{row.max_parameter_gap:>14.1e}{iterations:>12}"
        )
    lines += [
        "",
        "max |dp|: the largest difference between the two models' probabilities on the test part;",
        "max |dparam|: between their coefficients (logistic), means and variances (Gaussian) or log",
        "probabilities of the features (multinomial). Green: below 1e-4.",
    ]
    return lines


def matrix_lines(matrix: np.ndarray, labels: list[str], style: Style) -> list[str]:
    width = max(6, *(len(label) + 1 for label in labels), len(str(matrix.max())) + 2)
    first = max(len("true \\ predicted"), *(len(label) for label in labels)) + 2
    lines = [
        style.bold(
            f"{'true \\ predicted':<{first}}"
            + "".join(f"{label:>{width}}" for label in labels)
        )
    ]
    for i, label in enumerate(labels):
        cells = "".join(
            style.green(f"{value:>{width}}")
            if i == j and value
            else f"{value:>{width}}"
            for j, value in enumerate(matrix[i])
        )
        lines.append(f"{label:<{first}}{cells}")
    return lines


def report_lines(
    dataset: Dataset, model_name: str, seed: int, C: float, alpha: float, style: Style
) -> list[str]:
    parts = split(dataset, seed)
    X_train, y_train = inputs(model_name, dataset, parts, "train")
    X_test, y_test = inputs(model_name, dataset, parts, "test")
    model = make(model_name, C, alpha).fit(X_train, y_train)
    result = score(model, X_test, y_test)
    labels = [dataset.label(c) for c in result.labels]
    scores = class_scores(result.matrix, result.labels)
    first = max(len("weighted average"), *(len(label) for label in labels)) + 2
    lines = [
        style.bold(
            f"{model_name} on {dataset.name}: {len(y_test)} test samples (seed {seed})"
        ),
        "",
        *matrix_lines(result.matrix, labels, style),
        "",
        style.bold(
            f"{'class':<{first}}{'precision':>10}{'recall':>10}{'F1':>10}{'support':>9}"
        ),
    ]
    for i, label in enumerate(labels):
        lines.append(
            f"{label:<{first}}{scores.precision[i]:>10.4f}{scores.recall[i]:>10.4f}"
            f"{scores.f1[i]:>10.4f}{scores.support[i]:>9}"
        )
    for kind in ("macro", "weighted"):
        p, r, f = scores.average(kind)
        lines.append(
            f"{kind + ' average':<{first}}{p:>10.4f}{r:>10.4f}{f:>10.4f}{len(y_test):>9}"
        )
    binary = len(labels) == 2
    lines += [
        "",
        f"accuracy {result.accuracy:.4f}   log loss {result.log_loss:.4f}   "
        + (
            f"ROC AUC {result.auc:.4f} (positive: {labels[1]})   Brier {result.brier:.4f}"
            if binary
            else f"mean one-vs-rest ROC AUC {result.auc:.4f}"
        ),
    ]
    return lines


def bar(value: float, width: int = 20) -> str:
    return "#" * round(value * width)


def calibration_lines(
    dataset: Dataset, seed: int, bins: int, style: Style
) -> list[str]:
    rows = calibrate(dataset, seed, bins)
    lines = [
        style.bold(
            f"{dataset.name}: probabilities on the test part (seed {seed}; 60% train, 20% calibrate, 20% test)"
        ),
        style.bold(
            f"{'model':<14}{'calibration':<13}{'log loss':>10}{'Brier':>9}{'ECE':>9}{'accuracy':>10}"
        ),
    ]
    for row in rows:
        lines.append(
            f"{row.model:<14}{row.method:<13}{row.log_loss:>10.4f}{row.brier:>9.4f}{row.ece:>9.4f}{row.accuracy:>10.4f}"
        )
    lines += [
        "",
        f"ECE: expected calibration error over {bins} bins of equal width. Lower is better in the three scores.",
    ]
    for row in rows:
        diagram = reliability(row.y_test, row.p_test, bins)
        lines += [
            "",
            style.bold(f"Reliability of {row.model}, calibration {row.method}"),
            style.dim(
                f"{'bin':<12}{'n':>4}{'predicted':>11}{'observed':>10}  observed frequency"
            ),
        ]
        for lo, hi, n, predicted, observed in zip(
            diagram.lower,
            diagram.upper,
            diagram.count,
            diagram.mean_predicted,
            diagram.observed,
            strict=True,
        ):
            text = f"{f'{lo:.1f}-{hi:.1f}':<12}{n:>4}{predicted:>11.3f}{observed:>10.3f}  {bar(observed)}".rstrip()
            lines.append(style.red(text) if abs(observed - predicted) > 0.15 else text)
    return lines


def parse(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python -m classifiers",
        description="Logistic regression and Naive Bayes from scratch, measured and compared with scikit-learn.",
    )
    parser.add_argument("--no-color", action="store_true", help="print without colours")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("datasets", help="the datasets and the models each one takes")

    def common(command: argparse.ArgumentParser, default: str) -> None:
        command.add_argument(
            "--dataset",
            default=default,
            choices=list(DATASETS),
            help=f"default {default}",
        )
        command.add_argument(
            "--seed", type=int, default=2026, help="seed of the split, default 2026"
        )

    def penalties(command: argparse.ArgumentParser) -> None:
        command.add_argument(
            "--C",
            type=float,
            default=1.0,
            help="inverse strength of the L2 penalty, default 1",
        )
        command.add_argument(
            "--alpha",
            type=float,
            default=1.0,
            help="pseudo-count of the multinomial model, default 1",
        )

    compare_command = commands.add_parser(
        "compare", help="each model against scikit-learn's"
    )
    common(compare_command, "breast-cancer")
    penalties(compare_command)

    report_command = commands.add_parser(
        "report",
        help="the confusion matrix, precision, recall, F1 and ROC AUC of one model",
    )
    common(report_command, "breast-cancer")
    report_command.add_argument(
        "--model", default="logistic", choices=list(MODELS), help="default logistic"
    )
    penalties(report_command)

    calibrate_command = commands.add_parser(
        "calibrate",
        help="Platt scaling and isotonic regression, with reliability tables",
    )
    common(calibrate_command, "breast-cancer")
    calibrate_command.add_argument(
        "--bins", type=int, default=10, help="bins of the reliability table"
    )

    plot_command = commands.add_parser(
        "plot", help="write the SVG charts, with matplotlib"
    )
    plot_command.add_argument(
        "--seed", type=int, default=2026, help="seed of the splits, default 2026"
    )
    plot_command.add_argument(
        "--out", default="build/plots", help="folder of the charts, default build/plots"
    )

    commands.add_parser("demo", help="a scripted session that checks each step")
    return parser.parse_args(argv)


def needs_scikit_learn(out: TextIO) -> int:
    print(
        "This command needs scikit-learn, for the reference models and the two public datasets. "
        "Install it with 'pip install scikit-learn', or run the command in the container.",
        file=out,
    )
    return 3


def main(argv: Sequence[str] | None = None, out: TextIO = sys.stdout) -> int:
    args = parse(sys.argv[1:] if argv is None else argv)
    style = Style(not args.no_color and not os.environ.get("NO_COLOR") and out.isatty())
    try:
        return dispatch(args, out, style)
    except ImportError as error:
        if error.name and error.name.split(".")[0] == "sklearn":
            return needs_scikit_learn(out)
        if error.name and error.name.split(".")[0] == "matplotlib":
            print(
                "The charts need matplotlib. Install it with 'pip install matplotlib', "
                "or run the command in the container.",
                file=out,
            )
            return 3
        raise


def dispatch(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    if args.command == "demo":
        from classifiers.demo import play

        return play(out, style)
    if args.command == "datasets":
        print("\n".join(dataset_list(style)), file=out)
        return 0
    if args.command == "plot":
        from classifiers.plots import write_plots

        for path in write_plots(args.out, args.seed):
            print(f"wrote {path}", file=out)
        return 0
    if args.command in ("compare", "report") and (args.C <= 0 or args.alpha < 0):
        print(
            f"--C must be above 0 and --alpha 0 or more, not {args.C} and {args.alpha}.",
            file=out,
        )
        return 2
    dataset = load(args.dataset)
    if args.command == "compare":
        lines = comparison_table(dataset, args.seed, args.C, args.alpha, style)
    elif args.command == "report":
        if args.model not in model_names(dataset):
            print(
                f"{args.model} needs features that are counts; {args.dataset} has real numbers. "
                "Try --dataset digits or --dataset village-mail.",
                file=out,
            )
            return 2
        lines = report_lines(dataset, args.model, args.seed, args.C, args.alpha, style)
    else:
        if len(dataset.class_names) != 2:
            print(
                f"calibrate works on two classes; {args.dataset} has {len(dataset.class_names)}. "
                "Try --dataset breast-cancer or --dataset sourdough.",
                file=out,
            )
            return 2
        if args.bins < 1:
            print(f"--bins must be at least 1, not {args.bins}.", file=out)
            return 2
        lines = calibration_lines(dataset, args.seed, args.bins, style)
    print("\n".join(lines), file=out)
    return 0
