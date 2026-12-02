"""The terminal interface: python -m titanic describe | plots | features | compare | ablation | tune | curve |
explain | predict | validate | notebook | log | demo.

Every command reads the competition files from data/titanic/titanic.zip by default (--data for another zip
or a folder with train.csv and test.csv), or the invented passengers of the Gravy Boat with --synthetic.
The competition files are checked against their SHA-256 before they are read.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import TextIO

import numpy as np

from titanic import eda, evaluate, log, submission, synthetic
from titanic.data import (
    BUILD,
    SAMPLE_PASSENGERS,
    BadRow,
    DataChanged,
    DataMissing,
    Voyage,
    load_competition,
    load_sample,
    outcomes,
    sha256_file,
)
from titanic.features import FEATURE_SETS, FeatureBuilder, as_matrix
from titanic.models import MODELS, SEED, build
from titanic.terminal import Style, table

DAILY_LIMIT = 10


@dataclass
class Context:
    out: TextIO
    style: Style

    def say(self, line: str = "") -> None:
        print(line, file=self.out)

    def lines(self, lines: Sequence[str]) -> None:
        for line in lines:
            self.say(line)

    def title(self, text: str) -> None:
        self.say(self.style.bold(text))


def voyage_from(args: argparse.Namespace) -> Voyage:
    if getattr(args, "synthetic", False):
        return synthetic.voyage(args.train_size, args.test_size, args.synthetic_seed)
    return load_competition(Path(args.data) if args.data else None)


def pct(value: float) -> str:
    return f"{100 * value:.1f}%"


def acc(value: float) -> str:
    return f"{value:.4f}"


# describe and plots ---------------------------------------------------------------------------------------


def cmd_describe(args: argparse.Namespace, ctx: Context) -> int:
    if args.sample:
        train, test, source = (
            load_sample(),
            [],
            f"the hand-written passengers of {SAMPLE_PASSENGERS.name}",
        )
    else:
        voyage = voyage_from(args)
        train, test, source = voyage.train, voyage.test, voyage.source
    ctx.title(f"Source: {source}")
    survivors = sum(outcomes(train))
    ctx.say(
        f"training list: {len(train):,} passengers, {survivors:,} survived ({pct(survivors / len(train))}); "
        f"test list: {len(test):,} passengers, without outcomes"
    )
    ctx.say()
    ctx.title("Empty fields")
    empty_train, empty_test = eda.empty_fields(train), eda.empty_fields(test)
    ctx.lines(
        table(
            ("field", "training", "test"),
            [(f, empty_train[f], empty_test[f]) for f in eda.FIELDS],
            numeric=(1, 2),
        )
    )
    ctx.say()
    s = eda.summary(train)
    ctx.say(
        f"age of the training list: median {s['age median']:g}, from {s['age min']:g} to {s['age max']:g}; "
        f"fare median {s['fare median']:g}; family size median {s['family median']:g}"
    )
    variables = [eda.BY_NAME[args.by]] if args.by else eda.VARIABLES
    for variable in variables:
        ctx.say()
        ctx.title(f"Survival by {variable.what}")
        groups = eda.survival_by(train, variable)
        ctx.lines(
            table(
                (variable.name, "passengers", "survived", "rate", ""),
                [
                    (
                        g.value,
                        g.passengers,
                        g.survivors,
                        pct(g.rate),
                        ctx.style.cyan("#" * round(30 * g.rate)),
                    )
                    for g in groups
                ],
                numeric=(1, 2, 3),
            )
        )
    return 0


def cmd_plots(args: argparse.Namespace, ctx: Context) -> int:
    voyage = voyage_from(args)
    folder = Path(args.out) if args.out else BUILD / "plots"
    name = "Competition" if voyage.competition else "Gravy Boat (invented)"
    for path in eda.plot_all(voyage.train, folder, name):
        ctx.say(f"wrote {path}")
    return 0


# features -------------------------------------------------------------------------------------------------


def cmd_features(args: argparse.Namespace, ctx: Context) -> int:
    if args.synthetic:
        passengers = synthetic.voyage(
            args.train_size, args.test_size, args.synthetic_seed
        ).train[: args.first]
        source = "the first invented passengers of the Gravy Boat"
    else:
        passengers = load_sample()[: args.first]
        source = f"the hand-written passengers of {SAMPLE_PASSENGERS.name}"
    columns = FEATURE_SETS[args.features]
    builder = FeatureBuilder(columns).fit(as_matrix(passengers))
    ctx.title(f"Features of {source} ({args.features} set)")
    ctx.say(
        "learned in fit: median age by title "
        + ", ".join(f"{t} {a:g}" for t, a in builder.age_by_title_.items())
        + f" (everybody {builder.age_median_:g}); median fare by class "
        + ", ".join(f"{c} {f:g}" for c, f in builder.fare_by_class_.items())
        + f"; most common port {builder.embarked_mode_}"
    )
    ctx.say()
    rows = builder.transform(as_matrix(passengers))

    def cell(value: object) -> str:
        return (
            f"{value:.2f}".rstrip("0").rstrip(".")
            if isinstance(value, float)
            else str(value)
        )

    ctx.lines(
        table(
            ("id", "name", *columns),
            [
                (p.passenger_id, p.name[:28], *(cell(v) for v in row))
                for p, row in zip(passengers, rows, strict=True)
            ],
        )
    )
    ctx.say()
    ctx.say(
        ctx.style.dim("fare is log(1 + fare); age_missing and cabin_known are 0 or 1")
    )
    return 0


# cross-validation -----------------------------------------------------------------------------------------


def _xy(voyage: Voyage) -> tuple[np.ndarray, np.ndarray]:
    return as_matrix(voyage.train), np.asarray(outcomes(voyage.train))


def _cv_line(args: argparse.Namespace) -> str:
    repeats = f", repeated {args.repeats} times" if args.repeats > 1 else ""
    return f"stratified {args.folds}-fold cross-validation{repeats}, seed {args.seed}"


def cmd_compare(args: argparse.Namespace, ctx: Context) -> int:
    voyage = voyage_from(args)
    X, y = _xy(voyage)
    names = args.models or list(MODELS)
    unknown = [n for n in names if n not in MODELS]
    if unknown:
        raise ValueError(
            f"unknown models: {', '.join(unknown)}; the models are: {', '.join(MODELS)}"
        )
    ctx.title(f"Models on {voyage.source}")
    ctx.say(
        f"{_cv_line(args)}; {args.features} features; accuracy on each validation fold"
    )
    ctx.say()
    scores = evaluate.compare(
        X,
        y,
        names,
        args.folds,
        args.repeats,
        args.seed,
        FEATURE_SETS[args.features],
        args.jobs,
    )
    best = scores[0].mean
    ctx.lines(
        table(
            (
                "model",
                "mean",
                "std",
                "min",
                "max",
                "training",
                "gap",
                "seconds",
                "what",
            ),
            [
                (
                    ctx.style.green(s.name) if s.mean == best else s.name,
                    acc(s.mean),
                    acc(s.std),
                    acc(float(s.test.min())),
                    acc(float(s.test.max())),
                    acc(float(s.train.mean())),
                    f"{s.gap:+.4f}",
                    f"{s.seconds:.1f}",
                    MODELS[s.name].what,
                )
                for s in scores
            ],
            numeric=(1, 2, 3, 4, 5, 6, 7),
        )
    )
    ctx.say()
    ctx.say(
        ctx.style.dim(
            "gap: mean training accuracy minus mean validation accuracy; the folds share passengers, so "
            "the std is not the error of the mean"
        )
    )
    return 0


def cmd_ablation(args: argparse.Namespace, ctx: Context) -> int:
    voyage = voyage_from(args)
    X, y = _xy(voyage)
    ctx.title(f"Feature sets for {args.model} on {voyage.source}")
    ctx.say(_cv_line(args))
    ctx.say()
    results = evaluate.ablation(
        X, y, args.model, args.folds, args.repeats, args.seed, args.jobs
    )
    engineered = next(r.mean for r in results if r.name == "engineered")
    ctx.lines(
        table(
            ("features", "mean", "std", "against engineered"),
            [
                (r.name, acc(r.mean), acc(r.std), f"{r.mean - engineered:+.4f}")
                for r in results
            ],
            numeric=(1, 2, 3),
        )
    )
    return 0


def cmd_tune(args: argparse.Namespace, ctx: Context) -> int:
    voyage = voyage_from(args)
    X, y = _xy(voyage)
    ctx.title(f"Random search for {args.model} on {voyage.source}")
    ctx.say(
        f"budget {args.budget} settings, each scored by stratified {args.folds}-fold cross-validation, seed {args.seed}"
        + (
            "; nested: the search repeated in each outer fold"
            if not args.no_nested
            else ""
        )
    )
    ctx.say()
    result = evaluate.search(
        X,
        y,
        args.model,
        args.budget,
        args.folds,
        args.seed,
        not args.no_nested,
        args.jobs,
    )
    ctx.lines(
        table(
            ("", "accuracy", ""),
            [
                (
                    "default setting",
                    acc(result.default.mean),
                    f"std {acc(result.default.std)}",
                ),
                (
                    "best setting, inner score",
                    acc(result.best_inner),
                    "optimistic: the folds chose it",
                ),
            ]
            + (
                [
                    (
                        "nested estimate",
                        acc(float(result.nested.mean())),
                        f"std {acc(float(result.nested.std(ddof=1)))} over {len(result.nested)} outer folds",
                    )
                ]
                if len(result.nested)
                else []
            ),
            numeric=(1,),
        )
    )
    ctx.say()
    ctx.say(
        "best setting: "
        + ", ".join(f"{k} = {_fmt(v)}" for k, v in result.best_params.items())
    )
    ctx.say(ctx.style.dim(f"{result.seconds:.1f} seconds"))
    return 0


def _fmt(value: object) -> str:
    return f"{value:.4g}" if isinstance(value, float) else str(value)


def cmd_curve(args: argparse.Namespace, ctx: Context) -> int:
    voyage = voyage_from(args)
    X, y = _xy(voyage)
    ctx.title(f"Learning curve of {args.model} on {voyage.source}")
    ctx.say(f"stratified {args.folds}-fold cross-validation, seed {args.seed}")
    ctx.say()
    c = evaluate.curve(X, y, args.model, args.folds, args.seed, jobs=args.jobs)
    ctx.lines(
        table(
            ("training rows", "training", "validation", "gap"),
            [
                (int(n), acc(tr), f"{acc(te)} ± {acc(sd)}", f"{tr - te:+.4f}")
                for n, tr, te, sd in zip(
                    c.sizes, c.train_mean, c.test_mean, c.test_std, strict=True
                )
            ],
            numeric=(0, 1, 3),
        )
    )
    path = (
        Path(args.out)
        if args.out
        else BUILD / "plots" / f"learning-curve-{args.model}.svg"
    )
    eda.plot_curve(
        c.sizes, c.train_mean, c.test_mean, path, f"Learning curve of {args.model}"
    )
    ctx.say()
    ctx.say(f"wrote {path}")
    return 0


def cmd_explain(args: argparse.Namespace, ctx: Context) -> int:
    voyage = voyage_from(args)
    X, y = _xy(voyage)
    ctx.title(f"What {args.model} uses, on {voyage.source}")
    ctx.say(
        f"each raw column shuffled {args.shuffles} times inside each validation fold of a stratified "
        f"{args.folds}-fold split, seed {args.seed}"
    )
    ctx.say()
    rows = evaluate.importance(X, y, args.model, args.folds, args.seed, args.shuffles)
    ctx.lines(
        table(
            ("column", "accuracy drop", "std"),
            [(c, f"{m:+.4f}", f"{s:.4f}") for c, m, s in rows],
            numeric=(1, 2),
        )
    )
    path = BUILD / "plots" / f"importance-{args.model}.svg"
    eda.plot_importance(rows, path, f"Permutation importance, {args.model}")
    ctx.say()
    ctx.say(f"wrote {path}")
    ctx.say()
    errors = evaluate.errors(X, y, args.model, args.folds, args.seed)
    ctx.title(f"Out-of-fold predictions: accuracy {acc(errors.accuracy)}")
    m = errors.confusion
    ctx.lines(
        table(
            ("", "predicted: did not", "predicted: survived"),
            [
                ("did not survive", int(m[0, 0]), int(m[0, 1])),
                ("survived", int(m[1, 0]), int(m[1, 1])),
            ],
            numeric=(1, 2),
        )
    )
    for label, groups in errors.groups.items():
        ctx.say()
        ctx.title(f"Accuracy by {label}")
        ctx.lines(
            table(
                (label, "passengers", "survival rate", "accuracy"),
                [
                    (
                        g,
                        n,
                        pct(rate),
                        ctx.style.red(pct(a)) if a < errors.accuracy - 0.1 else pct(a),
                    )
                    for g, n, rate, a in groups
                ],
                numeric=(1, 2, 3),
            )
        )
    return 0


# submissions ----------------------------------------------------------------------------------------------


def cmd_predict(args: argparse.Namespace, ctx: Context) -> int:
    voyage = voyage_from(args)
    X, y = _xy(voyage)
    columns = FEATURE_SETS[args.features]
    s = evaluate.score(
        X, y, args.model, args.folds, args.repeats, args.seed, columns, args.jobs
    )
    model = build(args.model, args.seed, columns).fit(X, y)
    predictions = model.predict(as_matrix(voyage.test))
    ids = [p.passenger_id for p in voyage.test]
    path = Path(args.out) if args.out else BUILD / f"submission-{args.model}.csv"
    digest = submission.write(path, ids, [int(v) for v in predictions])
    problems = submission.validate_file(path, ids)
    ctx.title(
        f"Submission of {args.model}, fitted on all {len(X):,} passengers of {voyage.source}"
    )
    ctx.say(f"file      {path}")
    ctx.say(f"SHA-256   {digest}")
    ctx.say(
        f"rows      {len(ids):,}, of which {int(np.sum(predictions)):,} predicted to survive"
    )
    ctx.say(
        f"CV        {acc(s.mean)} (std {acc(s.std)}), {_cv_line(args)}, {args.features} features"
    )
    if problems:
        for problem in problems:
            ctx.say(ctx.style.red(f"format    {problem}"))
        return 1
    ctx.say(
        ctx.style.green(
            "format    valid: header PassengerId,Survived, one row per test passenger, 0 or 1"
        )
    )
    if voyage.competition:
        ctx.say()
        number = len(log.read()) + 1 if log.LOG.is_file() else 1
        ctx.say("For submissions.md, once the public score is known:")
        ctx.say(
            f"| {number} | {date.today().isoformat()} | {args.model} | <commit subject> | `{digest}` "
            f"| {acc(s.mean)} | <public score> |"
        )
    return 0


def cmd_validate(args: argparse.Namespace, ctx: Context) -> int:
    voyage = voyage_from(args)
    ids = [p.passenger_id for p in voyage.test]
    path = Path(args.file)
    problems = submission.validate_file(path, ids)
    if problems:
        ctx.say(ctx.style.red(f"{path}: {len(problems)} problems"))
        for problem in problems:
            ctx.say(f"  - {problem}")
        return 1
    ctx.say(
        ctx.style.green(
            f"{path}: valid for the {len(ids):,} passengers of the test list"
        )
    )
    ctx.say(f"SHA-256 {sha256_file(path)}")
    return 0


def cmd_notebook(args: argparse.Namespace, ctx: Context) -> int:
    from titanic import notebook

    path = (
        Path(args.out) if args.out else BUILD / "kaggle" / "titanic-competition.ipynb"
    )
    cells = notebook.write(path, args.model)
    ctx.say(
        f"wrote {path}: {cells} cells, the package and the commands of this work with --model {args.model}"
    )
    return 0


def cmd_log(args: argparse.Namespace, ctx: Context) -> int:
    path = Path(args.file) if args.file else log.LOG
    entries = log.read(path)
    ctx.title(f"Submissions in {path.name}: {len(entries)}")
    if entries:
        ctx.lines(
            table(
                ("#", "date", "model", "SHA-256", "CV", "public"),
                [
                    (
                        e.number,
                        e.date,
                        e.model,
                        e.sha256[:12],
                        acc(e.cv),
                        f"{e.public:.5f}",
                    )
                    for e in entries
                ],
                numeric=(0, 4, 5),
            )
        )
    today = args.today or date.today().isoformat()
    used = sum(1 for e in entries if e.date == today)
    ctx.say()
    ctx.say(
        f"logged on {today}: {used}; the rules allow {DAILY_LIMIT} a day, so {max(0, DAILY_LIMIT - used)} more fit"
    )
    ctx.say(
        ctx.style.dim(
            "today is the date of this clock (UTC in the container; --today YYYY-MM-DD for another day); "
            "the Submit form of Kaggle shows how many are left"
        )
    )
    return 0


def cmd_demo(args: argparse.Namespace, ctx: Context) -> int:
    from titanic import demo

    return demo.run(ctx.out, ctx.style, quick=not args.full)


# the parser -----------------------------------------------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m titanic",
        description="Survival on the Titanic competition of Kaggle: analysis, features, cross-validation and submissions.",
        epilog="Without --synthetic or --data, the competition files are read from data/titanic/titanic.zip at the root of the repository.",
    )
    parser.add_argument(
        "--no-color",
        action="store_true",
        help="no colours (also with the NO_COLOR variable)",
    )
    sub = parser.add_subparsers(dest="command", required=True, metavar="command")

    def data_options(p: argparse.ArgumentParser) -> None:
        p.add_argument(
            "--data",
            metavar="PATH",
            help="titanic.zip or a folder with train.csv and test.csv",
        )
        p.add_argument(
            "--synthetic",
            action="store_true",
            help="the invented passengers of the Gravy Boat",
        )
        p.add_argument(
            "--train-size",
            type=int,
            default=600,
            help="invented passengers with outcomes (600)",
        )
        p.add_argument(
            "--test-size",
            type=int,
            default=300,
            help="invented passengers without (300)",
        )
        p.add_argument(
            "--synthetic-seed",
            type=int,
            default=1912,
            help="seed of the invented passengers (1912)",
        )

    def cv_options(p: argparse.ArgumentParser, repeats: bool = True) -> None:
        p.add_argument(
            "--folds", type=int, default=5, help="folds of the cross-validation (5)"
        )
        if repeats:
            p.add_argument(
                "--repeats",
                type=int,
                default=5,
                help="repetitions with other shuffles (5)",
            )
        p.add_argument(
            "--seed",
            type=int,
            default=SEED,
            help=f"seed of the splits and the models ({SEED})",
        )
        p.add_argument("--jobs", type=int, default=1, help="processes for the fits (1)")

    def model_option(p: argparse.ArgumentParser, default: str = "forest") -> None:
        p.add_argument(
            "--model",
            default=default,
            choices=list(MODELS),
            help=f"the model ({default})",
        )

    def features_option(p: argparse.ArgumentParser) -> None:
        p.add_argument(
            "--features",
            default="engineered",
            choices=list(FEATURE_SETS),
            help="the feature set (engineered)",
        )

    p = sub.add_parser(
        "describe", help="the lists, their empty fields and survival by each variable"
    )
    data_options(p)
    p.add_argument(
        "--sample", action="store_true", help="the hand-written passengers of samples/"
    )
    p.add_argument("--by", choices=list(eda.BY_NAME), help="only one variable")
    p.set_defaults(handler=cmd_describe)

    p = sub.add_parser(
        "plots", help="SVG charts of survival by each variable, in build/plots/"
    )
    data_options(p)
    p.add_argument("--out", metavar="FOLDER", help="where to write the charts")
    p.set_defaults(handler=cmd_plots)

    p = sub.add_parser(
        "features", help="the features of invented passengers, with what fit learned"
    )
    p.add_argument(
        "--synthetic",
        action="store_true",
        help="the Gravy Boat instead of the hand-written rows",
    )
    p.add_argument("--train-size", type=int, default=600, help=argparse.SUPPRESS)
    p.add_argument("--test-size", type=int, default=300, help=argparse.SUPPRESS)
    p.add_argument("--synthetic-seed", type=int, default=1912, help=argparse.SUPPRESS)
    p.add_argument("--first", type=int, default=16, help="how many passengers (16)")
    features_option(p)
    p.set_defaults(handler=cmd_features)

    p = sub.add_parser("compare", help="every model by stratified cross-validation")
    data_options(p)
    cv_options(p)
    features_option(p)
    p.add_argument(
        "--models", nargs="+", metavar="MODEL", help=f"some of: {', '.join(MODELS)}"
    )
    p.set_defaults(handler=cmd_compare)

    p = sub.add_parser(
        "ablation",
        help="one model on the basic features, the engineered ones, and without each",
    )
    data_options(p)
    cv_options(p)
    model_option(p)
    p.set_defaults(handler=cmd_ablation)

    p = sub.add_parser(
        "tune", help="a random search with a fixed budget, and its nested estimate"
    )
    data_options(p)
    cv_options(p, repeats=False)
    model_option(p, "boosting")
    p.add_argument("--budget", type=int, default=20, help="settings tried (20)")
    p.add_argument("--no-nested", action="store_true", help="skip the nested estimate")
    p.set_defaults(handler=cmd_tune)

    p = sub.add_parser(
        "curve", help="the learning curve of a model, as a table and an SVG chart"
    )
    data_options(p)
    cv_options(p, repeats=False)
    model_option(p)
    p.add_argument("--out", metavar="FILE", help="where to write the chart")
    p.set_defaults(handler=cmd_curve)

    p = sub.add_parser(
        "explain", help="permutation importance and the errors of a model, by group"
    )
    data_options(p)
    cv_options(p, repeats=False)
    model_option(p)
    p.add_argument(
        "--shuffles",
        type=int,
        default=10,
        help="shuffles of each column in each fold (10)",
    )
    p.set_defaults(handler=cmd_explain)

    p = sub.add_parser(
        "predict", help="fit on the whole training list and write the submission file"
    )
    data_options(p)
    cv_options(p)
    model_option(p)
    features_option(p)
    p.add_argument(
        "--out", metavar="FILE", help="where to write it (build/submission-MODEL.csv)"
    )
    p.set_defaults(handler=cmd_predict)

    p = sub.add_parser(
        "validate", help="check a submission file against the format and the test list"
    )
    data_options(p)
    p.add_argument("file", help="the CSV file")
    p.set_defaults(handler=cmd_validate)

    p = sub.add_parser(
        "notebook", help="the notebook for Kaggle, with this package inside"
    )
    model_option(p)
    p.add_argument(
        "--out",
        metavar="FILE",
        help="where to write it (build/kaggle/titanic-competition.ipynb)",
    )
    p.set_defaults(handler=cmd_notebook)

    p = sub.add_parser(
        "log", help="the submissions recorded in submissions.md, and how many fit today"
    )
    p.add_argument("--file", help=argparse.SUPPRESS)
    p.add_argument(
        "--today",
        metavar="YYYY-MM-DD",
        help="the day to count (the date of this clock)",
    )
    p.set_defaults(handler=cmd_log)

    p = sub.add_parser("demo", help="a scripted session, without input")
    p.add_argument(
        "--full",
        action="store_true",
        help="the default cross-validation instead of a quick one",
    )
    p.set_defaults(handler=cmd_demo)
    return parser


def main(argv: Sequence[str] | None = None, out: TextIO | None = None) -> int:
    out = out or sys.stdout
    args = build_parser().parse_args(argv)
    ctx = Context(out, Style.for_stream(out, args.no_color))
    try:
        return args.handler(args, ctx)
    except (
        DataMissing,
        DataChanged,
        BadRow,
        KeyError,
        ValueError,
        FileNotFoundError,
    ) as error:
        message = error.args[0] if isinstance(error, KeyError) and error.args else error
        print(f"titanic: {message}", file=sys.stderr)
        if isinstance(error, DataMissing):
            print(
                "  or try the invented passengers of the Gravy Boat with --synthetic",
                file=sys.stderr,
            )
        return 2
