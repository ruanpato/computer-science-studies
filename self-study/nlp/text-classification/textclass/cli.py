"""The terminal interface: python -m textclass evaluate | compare | features | errors | domains | classify | demo."""

import argparse
import os
import sys
from collections.abc import Sequence
from dataclasses import replace
from pathlib import Path
from typing import TextIO

from textclass.data import FETCH, DatasetChanged, DatasetMissing, Document, load
from textclass.errors import CAUSES, analyse, group_counts
from textclass.evaluate import (
    Agreement,
    Row,
    Scores,
    Transfer,
    compare_implementations,
    domain_transfer,
    evaluation_table,
    holdout_indices,
    run_holdout,
    texts_and_labels,
)
from textclass.explain import Explanation, explain, top_features
from textclass.features import FEATURES
from textclass.models import MODELS, Settings, TextClassifier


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


def settings_from(args: argparse.Namespace) -> Settings:
    return Settings(
        features=args.features,
        model=args.model,
        high=args.max_n,
        negation=args.negation,
        min_df=args.min_df,
        C=args.C,
    )


def documents_from(args: argparse.Namespace) -> tuple[str, list[Document]]:
    path = args.data or os.environ.get("TEXTCLASS_DATA")
    return load(Path(path) if path else None, sample=args.sample)


def percent(value: float) -> str:
    return f"{100 * value:5.1f}"


def summary(name: str, documents: list[Document]) -> list[str]:
    labels = [d.label for d in documents]
    sources = sorted({d.source for d in documents})
    counts = "   ".join(
        f"{label} {labels.count(label):,}" for label in sorted(set(labels))
    )
    return [
        f"Texts: {name}, {len(documents):,} in all",
        f"  classes  {counts}",
        f"  sources  {', '.join(sources)}",
    ]


def evaluation_lines(rows: list[Row], k: int, style: Style) -> list[str]:
    header = (
        f"{'':<32}{'held-out test':^28}  {f'{k}-fold cross-validation':^26}",
        f"{'model':<32}{'acc':>7}{'P':>7}{'R':>7}{'F1':>7}  {'acc':>13}{'F1':>13}",
    )
    lines = [style.bold(h) for h in header]
    best = max(row.holdout.f1 for row in rows)
    for row in rows:
        h = row.holdout
        f1 = f"{percent(h.f1):>7}"
        if h.f1 == best:
            f1 = style.green(f1)
        cv_acc = (
            f"{percent(row.cv_accuracy[0])} ± {percent(row.cv_accuracy[1]).strip():>4}"
        )
        cv_f1 = f"{percent(row.cv_f1[0])} ± {percent(row.cv_f1[1]).strip():>4}"
        name = row.name if len(row.name) <= 31 else row.name[:30] + "…"
        lines.append(
            f"{name:<32}{percent(h.accuracy):>7}{percent(h.precision):>7}{percent(h.recall):>7}{f1}"
            f"  {cv_acc:>13}{cv_f1:>13}"
        )
    return lines


def matrix_lines(scores: Scores, style: Style) -> list[str]:
    labels = [str(label) for label in scores.labels]
    width = max(10, *(len(label) + 2 for label in labels))
    lines = [
        style.dim(
            f"{'true \\ predicted':<18}" + "".join(f"{lb:>{width}}" for lb in labels)
        )
    ]
    for i, label in enumerate(labels):
        cells = []
        for j in range(len(labels)):
            cell = f"{scores.matrix[i, j]:>{width}}"
            cells.append(style.green(cell) if i == j else cell)
        lines.append(f"{label:<18}" + "".join(cells))
    return lines


def cmd_evaluate(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    name, documents = documents_from(args)
    base = settings_from(args)
    print("\n".join(summary(name, documents)), file=out)
    print(
        f"  split    seed {args.seed}, {100 * args.test_fraction:.0f}% held out; "
        f"{args.folds} folds; {base.grams()}",
        file=out,
    )
    print(file=out)
    rows = evaluation_table(documents, base, args.seed, args.folds, args.test_fraction)
    print("\n".join(evaluation_lines(rows, args.folds, style)), file=out)
    print(file=out)
    print(
        style.dim(
            "Percentages; P, R and F1 are averaged over the classes. The features are fitted on the "
            "training part of each split."
        ),
        file=out,
    )
    if args.matrices:
        for features in ("counts", "tfidf"):
            for model in MODELS:
                held = run_holdout(
                    documents,
                    replace(base, features=features, model=model),
                    args.seed,
                    args.test_fraction,
                )
                print(file=out)
                print(
                    style.bold(f"Confusion matrix: {held.settings.label()}"), file=out
                )
                print("\n".join(matrix_lines(held.scores, style)), file=out)
    return 0


def agreement_lines(rows: list[Agreement], style: Style) -> list[str]:
    lines = [
        style.bold(
            f"{'model':<32}{'acc here':>10}{'sklearn':>10}{'same label':>12}{'largest |Δp|':>15}"
        )
    ]
    for row in rows:
        same = f"{percent(row.same_predictions)}%"
        lines.append(
            f"{row.name:<32}{percent(row.scratch.accuracy):>10}{percent(row.sklearn.accuracy):>10}"
            f"{same:>12}{row.largest_probability_gap:>15.1e}"
        )
    return lines


def cmd_compare(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    name, documents = documents_from(args)
    rows = compare_implementations(
        documents, settings_from(args), args.seed, args.test_fraction
    )
    print(
        f"Texts: {name}; the same held-out split and the same sparse features for both.",
        file=out,
    )
    print(file=out)
    print("\n".join(agreement_lines(rows, style)), file=out)
    print(file=out)
    print(
        style.dim(
            "Here: the models of self-study/machine-learning/logistic-and-naive-bayes. "
            "Δp: difference of predicted probabilities."
        ),
        file=out,
    )
    return 0


def train_all(
    args: argparse.Namespace, settings: Settings
) -> tuple[str, TextClassifier]:
    name, documents = documents_from(args)
    texts, labels = texts_and_labels(documents)
    return name, TextClassifier(settings).fit(texts, labels)


def cmd_features(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    name, documents = documents_from(args)
    texts, labels = texts_and_labels(documents)
    train, _ = holdout_indices(labels, args.seed, args.test_fraction)
    print(f"Texts: {name}; models trained on the training part of the split.", file=out)
    for model in MODELS:
        settings = replace(settings_from(args), model=model)
        classifier = TextClassifier(settings).fit(
            [texts[i] for i in train], labels[train]
        )
        print(file=out)
        print(style.bold(f"{settings.label()}: the terms that weigh most"), file=out)
        top = top_features(classifier, args.top)
        columns = list(top)
        print(style.dim("".join(f"{f'toward {c}':<36}" for c in columns)), file=out)
        for i in range(args.top):
            cells = []
            for c in columns:
                term, weight = top[c][i]
                cells.append(f"{term[:26]:<27}{weight:>6.2f}   ")
            print("".join(cells), file=out)
    print(file=out)
    print(
        style.dim(
            "Weight: how much one unit of the feature adds to the log-odds of that class. For Naive "
            "Bayes it is log P(term | class) - log P(term | other class)."
        ),
        file=out,
    )
    return 0


def contribution_bar(value: float, scale: float, width: int = 16) -> str:
    filled = min(width, max(1, round(width * abs(value) / scale))) if scale > 0 else 1
    return "█" * filled


def explanation_lines(why: Explanation, classes, style: Style, top: int) -> list[str]:
    first, second = (str(c) for c in classes)
    verdict = why.predicted
    painted = style.green(verdict) if verdict == second else style.red(verdict)
    lines = [
        f"  {painted} with probability {why.probability:.2f}  (log-odds of {second}: {why.score:+.2f})"
    ]
    shown = why.contributions[:top]
    scale = max((abs(c) for _, c in shown), default=0.0)
    for term, value in shown:
        toward = second if value > 0 else first
        bar = contribution_bar(value, scale)
        bar = style.green(bar) if value > 0 else style.red(bar)
        lines.append(f"    {term[:28]:<29}{value:+7.2f}  {bar}  {style.dim(toward)}")
    hidden = len(why.contributions) - len(shown)
    rest = f", {hidden} more terms" if hidden > 0 else ""
    unknown = f"; unseen: {', '.join(why.unknown[:6])}" if why.unknown else ""
    lines.append(style.dim(f"    bias {why.bias:+.2f}{rest}{unknown}"))
    return lines


def cmd_classify(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    name, classifier = train_all(args, settings_from(args))
    if args.text:
        print(f"> {' '.join(args.text)}", file=out)
        why = explain(classifier, " ".join(args.text))
        print(
            "\n".join(explanation_lines(why, classifier.classes_, style, args.top)),
            file=out,
        )
        return 0
    interactive = sys.stdin.isatty()
    if interactive:
        print(
            style.dim(
                f"{classifier.settings.label()}, trained on {name}. "
                "Type a sentence; an empty line ends."
            ),
            file=out,
        )
    while True:
        if interactive:
            print(style.bold("> "), end="", file=out, flush=True)
        line = sys.stdin.readline()
        if not line or not line.strip():
            return 0
        if not interactive:
            print(f"> {line.strip()}", file=out)
        why = explain(classifier, line.strip())
        print(
            "\n".join(explanation_lines(why, classifier.classes_, style, args.top)),
            file=out,
        )


def cmd_errors(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    name, documents = documents_from(args)
    settings = settings_from(args)
    held = run_holdout(documents, settings, args.seed, args.test_fraction)
    tested = [documents[i] for i in held.test]
    texts, labels = texts_and_labels(tested)
    mistakes = analyse(held.classifier, texts, labels, [d.source for d in tested])
    print(
        f"Texts: {name}. {settings.label()}: {len(mistakes)} of {len(tested)} held-out texts "
        "misclassified.",
        file=out,
    )
    print(file=out)
    counts = group_counts(mistakes)
    print(style.bold(f"{'group':<16}{'texts':>6}{'share':>8}"), file=out)
    for cause in CAUSES:
        share = counts[cause] / len(mistakes) if mistakes else 0.0
        print(f"{cause:<16}{counts[cause]:>6}{percent(share):>7}%", file=out)
    for cause in CAUSES:
        group = [m for m in mistakes if m.cause == cause][: args.show]
        if not group:
            continue
        print(file=out)
        print(style.bold(f"== {cause}"), file=out)
        for mistake in group:
            where = f" [{mistake.source}]" if mistake.source else ""
            print(
                f"  {style.dim(f'true {mistake.true}{where}:')} {mistake.explanation.text}",
                file=out,
            )
            for line in explanation_lines(
                mistake.explanation, held.classifier.classes_, style, 3
            ):
                print("  " + line, file=out)
    return 0


def transfer_lines(rows: list[Transfer], k: int, style: Style) -> list[str]:
    lines = [
        style.bold(
            f"{'tested on':<16}{'texts':>7}{'trained on the others':>24}{f'{k}-fold within':>17}"
        )
    ]
    for row in rows:
        lines.append(
            f"{row.source:<16}{row.size:>7}{percent(row.across.accuracy):>24}{percent(row.within):>17}"
        )
    return lines


def cmd_domains(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    name, documents = documents_from(args)
    settings = settings_from(args)
    rows = domain_transfer(documents, settings, args.seed, args.folds)
    print(f"Texts: {name}. {settings.label()}; accuracy in percent.", file=out)
    print(file=out)
    print("\n".join(transfer_lines(rows, args.folds, style)), file=out)
    print(file=out)
    print(
        style.dim(
            "Trained on the others: the model never saw a text of the source it is tested on. "
            "Within: cross-validation inside that source alone."
        ),
        file=out,
    )
    return 0


def cmd_demo(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    from textclass.demo import play

    return play(out, style)


def parse(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python -m textclass",
        description="Text classification with Naive Bayes and logistic regression on bag-of-words "
        "and TF-IDF features.",
        epilog=f"The dataset is fetched once, from the root of the repository, with: {FETCH}",
    )
    parser.add_argument("--no-color", action="store_true", help="print without colours")
    commands = parser.add_subparsers(dest="command")

    def options(command: argparse.ArgumentParser, model: bool = True) -> None:
        source = command.add_mutually_exclusive_group()
        source.add_argument(
            "--sample", action="store_true", help="use the sample reviews of the work"
        )
        source.add_argument(
            "--data", help="the UCI zip archive, or a .tsv of label, source and text"
        )
        command.add_argument(
            "--seed", type=int, default=74, help="the seed of every split"
        )
        command.add_argument(
            "--test-fraction",
            type=float,
            default=0.2,
            help="the share of texts held out",
        )
        command.add_argument(
            "--folds", type=int, default=5, help="k of the cross-validation"
        )
        command.add_argument("--features", choices=FEATURES, default="tfidf")
        if model:
            command.add_argument(
                "--model", choices=MODELS, default="lr", help="nb or lr"
            )
        command.add_argument(
            "--max-n", type=int, default=2, help="the longest n-gram (1 or 2)"
        )
        command.add_argument(
            "--negation",
            action="store_true",
            help="mark the words after a negation with not_",
        )
        command.add_argument(
            "--min-df",
            type=int,
            default=1,
            help="keep terms found in at least this many texts",
        )
        command.add_argument(
            "--C",
            type=float,
            default=10.0,
            help="inverse penalty of the logistic regression",
        )

    evaluate = commands.add_parser(
        "evaluate", help="both models on counts and TF-IDF, with the baseline"
    )
    options(evaluate, model=False)
    evaluate.add_argument(
        "--matrices", action="store_true", help="print the confusion matrices"
    )
    evaluate.set_defaults(model="lr")
    compare = commands.add_parser(
        "compare", help="the models of this repository against scikit-learn"
    )
    options(compare, model=False)
    compare.set_defaults(model="lr")
    features = commands.add_parser(
        "features", help="the terms that weigh most for each class"
    )
    options(features, model=False)
    features.set_defaults(model="lr")
    features.add_argument("--top", type=int, default=12)
    errors = commands.add_parser(
        "errors", help="the misclassified held-out texts, grouped by cause"
    )
    options(errors)
    errors.add_argument("--show", type=int, default=4, help="texts shown per group")
    domains = commands.add_parser(
        "domains", help="train on some sources and test on another"
    )
    options(domains)
    classify = commands.add_parser(
        "classify", help="classify text and show the terms that weighed most"
    )
    options(classify)
    classify.add_argument("--top", type=int, default=6, help="terms shown per text")
    classify.add_argument(
        "text", nargs="*", help="the text; without it, a prompt reads lines"
    )
    commands.add_parser(
        "demo", help="a scripted session on the sample reviews that checks each step"
    )

    # Without a command, the arguments belong to classify: python -m textclass --sample que pão ótimo.
    if not any(arg in commands.choices for arg in argv) and not {"-h", "--help"} & set(
        argv
    ):
        globals_ = [arg for arg in argv if arg == "--no-color"]
        argv = [*globals_, "classify", *(arg for arg in argv if arg != "--no-color")]
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None, out: TextIO = sys.stdout) -> int:
    args = parse(sys.argv[1:] if argv is None else argv)
    style = Style(not args.no_color and not os.environ.get("NO_COLOR") and out.isatty())
    command = {
        "evaluate": cmd_evaluate,
        "compare": cmd_compare,
        "features": cmd_features,
        "errors": cmd_errors,
        "domains": cmd_domains,
        "classify": cmd_classify,
        "demo": cmd_demo,
    }[args.command]
    try:
        return command(args, out, style)
    except DatasetMissing as missing:
        print(
            style.red(f"error: the dataset is not at {missing}.")
            + f"\n  Fetch it from the root of the repository with: {FETCH}"
            + "\n  or add --sample to use the sample reviews of this work.",
            file=sys.stderr,
        )
        return 2
    except DatasetChanged as changed:
        print(
            style.red(f"error: {changed}.")
            + f"\n  Fetch it again with: {FETCH} --force",
            file=sys.stderr,
        )
        return 2
    except ValueError as error:
        print(style.red(f"error: {error}"), file=sys.stderr)
        return 2
