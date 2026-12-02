"""The command line of the retrieval models."""

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import TextIO

import ptindex.cli
from ptindex import storage
from ptindex.analysis import Analyzer
from ptindex.collection import CollectionError, read_documents, read_rows
from ptindex.index import Index
from ptindex.paths import (
    DATA,
    RULES,
    SAMPLE_COLLECTION,
    SAMPLE_RULES,
    SAMPLE_STOPWORDS,
    STOPWORDS,
    DatasetChanged,
    DatasetMissing,
    checked,
    shown,
)
from ptindex.query import EmptyQuery
from ptindex.rslp import RuleError, Stemmer, read_rules
from ptindex.stopwords import read_stopwords
from ptindex.terminal import Style, table

from retrieval import charts, paths
from retrieval.boolean import QueryError
from retrieval.experiment import (
    Result,
    ranked,
    run,
    sweep,
    systems,
    with_relevant,
)
from retrieval.metrics import RECALL_LEVELS, randomization_test
from retrieval.models import Bm25, Statistics
from retrieval.search import Session, Texts, prompt, read_lines
from retrieval.topics import Topic, TopicError, read_topics

EXAMPLES = """examples:
  python -m retrieval index
  python -m retrieval search                     (a prompt; :help lists what it takes)
  python -m retrieval search "fiscalizacao de contratos"
  python -m retrieval search --model boolean 'licitação AND NOT (obra OR "registro de preços")'
  python -m retrieval compare
  python -m retrieval sweep
  python -m retrieval compare --sample
"""
ERRORS = (
    DatasetMissing, DatasetChanged, storage.StorageError, CollectionError, TopicError,
    EmptyQuery, QueryError, RuleError, OSError,
)  # fmt: skip
FOLDERS = {"statement": DATA / "juristcu-index-statement", "both": paths.INDEX}
METRICS = (
    ("P@10", "p10"), ("R@10", "r10"), ("MRR@10", "mrr10"), ("nDCG@10", "ndcg10"), ("MAP", "ap"),
    ("bpref", "bpref"), ("judged@10", "judged10"),
)  # fmt: skip


def open_index(args: argparse.Namespace) -> Index:
    if args.sample:
        return ptindex.cli.sample_index()
    folder = FOLDERS[args.field]
    if not (folder / storage.MANIFEST).is_file():
        raise storage.StorageError(
            f"there is no index in {shown(folder)}; make it with: python -m retrieval index"
        )
    return storage.load(folder)


def open_topics(args: argparse.Namespace) -> list[Topic]:
    topics = (
        read_topics(paths.SAMPLE_QUERIES, paths.SAMPLE_JUDGEMENTS)
        if args.sample
        else read_topics(checked(paths.QUERIES), checked(paths.JUDGEMENTS))
    )
    return with_relevant(topics, args.relevant)


def cmd_index(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    for field, folder in FOLDERS.items():
        status = ptindex.cli.main(
            ["--no-color", "build", "--field", field, "--out", str(folder)], out
        )
        if status:
            return status
        print(file=out)
    return 0


def cmd_search(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    index = open_index(args)
    path = SAMPLE_COLLECTION if args.sample else checked(paths.COLLECTION)
    session = Session(
        index, Texts(lambda: read_rows(path)), out, style, args.model, args.show
    )
    if args.query:
        session.search(" ".join(args.query))
        return 0
    print(f"{len(index):,} documents. :help lists the commands.", file=out)
    if sys.stdin.isatty():
        prompt(session, read_lines(input), echo=False)
    else:
        prompt(session, sys.stdin, echo=True)
    return 0


def cmd_compare(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    index = open_index(args)
    topics = open_topics(args)
    results = [run(system, topics, args.relevant) for system in systems(index)]
    print(
        f"{len(topics)} queries on {len(index):,} documents, field: {index.field}; "
        f"relevant: degree {args.relevant} or more",
        file=out,
    )
    sources = list(dict.fromkeys(topic.source for topic in topics))
    for source in [None, *sources]:
        print(file=out)
        count = sum(source in (None, topic.source) for topic in topics)
        name = "all the queries" if source is None else f"queries from: {source}"
        print(style.bold(f"{name} ({count})"), file=out)
        rows = [
            (
                result.name,
                *(f"{getattr(result.mean(source), m):.3f}" for _, m in METRICS),
            )
            for result in results
        ]
        header = ("model", *(name for name, _ in METRICS))
        print("\n".join(table(header, rows, range(1, len(header)))), file=out)
    print(file=out)
    print(
        style.bold("The answers as sets, up to 1,000 documents when ranked"), file=out
    )
    rows = []
    for result in results:
        mean = result.mean()
        rows.append(
            (
                result.name,
                f"{mean.retrieved:,.1f}",
                f"{mean.precision:.3f}",
                f"{mean.recall:.3f}",
            )
        )
    header = ("model", "documents", "precision", "recall")
    print("\n".join(table(header, rows, (1, 2, 3))), file=out)
    print(file=out)
    show_differences(results, out, style)
    return 0


def show_differences(results: Sequence[Result], out: TextIO, style: Style) -> None:
    print(style.bold("Differences of nDCG@10, with a randomisation test"), file=out)
    rows = []
    for better, worse in ((2, 1), (2, 0), (1, 0)):
        a, b = results[better].values("ndcg10"), results[worse].values("ndcg10")
        wins = sum(x > y for x, y in zip(a, b, strict=True))
        losses = sum(x < y for x, y in zip(a, b, strict=True))
        rows.append(
            (
                f"{results[better].name} - {results[worse].name}",
                f"{(sum(a) - sum(b)) / len(a):+.3f}",
                wins,
                losses,
                len(a) - wins - losses,
                f"{randomization_test(a, b):.4f}",
            )
        )
    header = ("models", "difference", "better", "worse", "equal", "p")
    print("\n".join(table(header, rows, (1, 2, 3, 4, 5))), file=out)


def cmd_curves(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    index = open_index(args)
    topics = open_topics(args)
    curves = {
        system.name: run(system, topics, args.relevant).curve(args.relevant)
        for system in systems(index)
    }
    print(style.bold("Interpolated precision at each level of recall"), file=out)
    rows = [
        (f"{level:.1f}", *(f"{curve[place]:.3f}" for curve in curves.values()))
        for place, level in enumerate(RECALL_LEVELS)
    ]
    print("\n".join(table(("recall", *curves), rows, (1, 2, 3))), file=out)
    title = f"Precision and recall, {len(topics)} queries, field: {index.field}"
    write(
        args.out / "precision-recall.svg", charts.precision_recall(curves, title), out
    )
    return 0


def cmd_sweep(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    index = open_index(args)
    topics = open_topics(args)
    result = sweep(index, topics)
    k1_values = sorted({k1 for k1, _ in result.values})
    b_values = sorted({b for _, b in result.values})
    print(style.bold(f"nDCG@10 of BM25 on {len(topics)} queries"), file=out)
    rows = [
        (f"b = {b:g}", *(f"{result.mean((k1, b)):.3f}" for k1 in k1_values))
        for b in reversed(b_values)
    ]
    header = ("", *(f"k1 = {k1:g}" for k1 in k1_values))
    print("\n".join(table(header, rows, range(1, len(header)))), file=out)
    print(file=out)
    best = result.best()
    print(
        f"best: k1 = {best[0]:g}, b = {best[1]:g}, with {result.mean(best):.3f}; "
        f"usual values, k1 = 1.2, b = 0.75: {result.mean((1.2, 0.75)):.3f}",
        file=out,
    )
    chosen, value = result.held_out()
    pairs = " and ".join(f"k1 = {k1:g}, b = {b:g}" for k1, b in chosen)
    print(
        f"chosen on half of the queries and measured on the other half: {pairs}, with {value:.3f}",
        file=out,
    )
    means = {pair: result.mean(pair) for pair in result.values}
    title = f"nDCG@10 of BM25 by k1 and b, {len(topics)} queries, field: {index.field}"
    write(args.out / "bm25-sweep.svg", charts.heatmap(means, best, title), out)
    return 0


def write(path: Path, text: str, out: TextIO) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    print(f"chart: {shown(path)}", file=out)


def cmd_analysis(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    """BM25 on indexes that skip a step of the analysis."""
    topics = open_topics(args)
    sample = args.sample
    collection = SAMPLE_COLLECTION if sample else checked(paths.COLLECTION)
    stopwords = read_stopwords(SAMPLE_STOPWORDS if sample else checked(STOPWORDS))
    stemmer = Stemmer(read_rules(SAMPLE_RULES if sample else checked(RULES)))
    documents = list(read_documents(collection))
    rows = []
    for name, analyzer, accents in (
        ("stopwords, RSLP, accents restored", Analyzer(stopwords, stemmer), True),
        ("without restoring the accents", Analyzer(stopwords, stemmer), False),
        ("without the stemmer", Analyzer(stopwords), True),
        ("without the stopword list", Analyzer(frozenset(), stemmer), True),
        ("only lower case, without accents", Analyzer(), True),
    ):
        index = ptindex.cli.build_index(analyzer, documents, args.field)
        if not accents:
            index.accents = {}
        mean = run(ranked(index, Bm25(Statistics(index))), topics, args.relevant).mean()
        postings = sum(info.df for info in index.terms.values())
        values = (f"{value:.3f}" for value in (mean.p10, mean.ndcg10, mean.ap))
        rows.append((name, len(index.terms), postings, *values))
    print(style.bold(f"BM25 on {len(topics)} queries, field: {args.field}"), file=out)
    header = ("analysis", "terms", "postings", "P@10", "nDCG@10", "MAP")
    print("\n".join(table(header, rows, (1, 2, 3, 4, 5))), file=out)
    return 0


def cmd_demo(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    from retrieval import demo

    return demo.play(out, style)


def positive(text: str) -> int:
    number = int(text)
    if number < 1:
        raise ValueError
    return number


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(
        prog="python -m retrieval",
        description="Boolean retrieval, TF-IDF and BM25 on the index of ptindex, and how well each one does.",
        epilog=EXAMPLES,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    root.add_argument("--no-color", action="store_true", help="no colours")
    commands = root.add_subparsers(dest="command", required=True, metavar="command")

    def add(name: str, function, text: str) -> argparse.ArgumentParser:
        command = commands.add_parser(name, help=text, description=text)
        command.set_defaults(run=function)
        if name not in ("index", "demo"):
            command.add_argument(
                "--sample",
                action="store_true",
                help="use the invented gazette of ptindex, with invented queries and judgements",
            )
            command.add_argument(
                "--field",
                choices=tuple(FOLDERS),
                default="statement",
                help="the index: the statements alone, or with the excerpts (default: statement)",
            )
        if name in ("compare", "curves", "sweep", "analysis"):
            command.add_argument(
                "--relevant",
                type=int,
                choices=(1, 2, 3),
                default=1,
                help="the lowest degree that counts as relevant (default: 1)",
            )
        if name in ("curves", "sweep"):
            command.add_argument(
                "--out",
                type=Path,
                default=paths.BUILD,
                metavar="DIR",
                help="the folder of the chart (default: build)",
            )
        return command

    add("index", cmd_index, "build both indexes of the collection, with ptindex")
    command = add("search", cmd_search, "a search prompt, or one query")
    command.add_argument("query", nargs="*", help="the query; without it, a prompt")
    command.add_argument(
        "--model", choices=("bm25", "tf-idf", "boolean"), default="bm25"
    )
    command.add_argument("--show", type=positive, default=5, help="results to show")
    add("compare", cmd_compare, "the three models on the judged queries")
    add("curves", cmd_curves, "precision at each level of recall, with a chart")
    add("sweep", cmd_sweep, "BM25 with other values of k1 and b, with a chart")
    add("analysis", cmd_analysis, "BM25 without some steps of the text analysis")
    add("demo", cmd_demo, "a scripted session, without input")
    return root


def main(argv: Sequence[str] | None = None, out: TextIO | None = None) -> int:
    out = out or sys.stdout
    args = parser().parse_args(argv)
    style = Style.for_stream(out, args.no_color)
    try:
        return args.run(args, out, style)
    except ERRORS as error:
        print(f"retrieval: {error}", file=sys.stderr)
        return 2
