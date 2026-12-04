"""The command line of the headline search."""

import argparse
import csv
import itertools
import sys
from collections import Counter
from collections.abc import Sequence
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import TextIO

from ptindex import storage
from ptindex.analysis import Analyzer, read_analyzer
from ptindex.cli import build_index
from ptindex.collection import CollectionError
from ptindex.paths import (
    RULES,
    SAMPLE_RULES,
    SAMPLE_STOPWORDS,
    STOPWORDS,
    DatasetChanged,
    DatasetMissing,
    available,
    checked,
    sha256_of,
    shown,
)
from ptindex.query import EmptyQuery
from ptindex.rslp import RuleError, Stemmer, read_rules
from ptindex.stopwords import read_stopwords
from ptindex.terminal import Style, bar, table
from retrieval.experiment import K1_VALUES, boolean_all, sweep
from retrieval.metrics import randomization_test
from retrieval.topics import Topic, TopicError, read_topics

from headline_search import capture, collection, measure, paths, similar
from headline_search.engine import MODELS, Engine
from headline_search.live import Live

EXAMPLES = """examples:
  python -m headline_search search --sample                     (searches while you type)
  python -m headline_search search --sample "greve dos pasteleiros"
  python -m headline_search timeline --sample capivara
  python -m headline_search measure
  python -m headline_search collect                             (needs the network: not in the container)
  python -m headline_search convert
  python -m headline_search build
  python -m headline_search search "a query"
"""
ERRORS = (
    capture.CaptureError, CollectionError, DatasetChanged, DatasetMissing, EmptyQuery, RuleError,
    storage.StorageError, TopicError, OSError,
)  # fmt: skip
THRESHOLDS = (0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9)
B_VALUES = (1.0, 0.75, 0.5, 0.25, 0.0)


class NotReady(Exception):
    """A step that comes before this one was not done."""


def analysis_files(fetched: bool) -> tuple[Path, Path]:
    """The rules of the stemmer and the stopwords: the fetched ones, or the small invented ones of ptindex."""
    if fetched:
        return checked(RULES), checked(STOPWORDS)
    return SAMPLE_RULES, SAMPLE_STOPWORDS


def sample_engine(fetched: bool = False) -> Engine:
    return Engine.of(
        collection.read(paths.SAMPLE_COLLECTION),
        read_analyzer(*analysis_files(fetched)),
    )


def open_engine(args: argparse.Namespace) -> Engine:
    if args.sample:
        return sample_engine(args.rslp)
    if not paths.COLLECTION.is_file():
        raise NotReady(
            f"there is no {shown(paths.COLLECTION)}; make it with the commands collect and convert, or add "
            "--sample to use the invented headlines"
        )
    if not (paths.INDEX / storage.MANIFEST).is_file():
        raise NotReady(
            f"there is no index in {shown(paths.INDEX)}; run the command build"
        )
    made_from = storage.read_manifest(paths.INDEX)["collection"]["sha256"]
    if made_from != sha256_of(paths.COLLECTION):
        raise NotReady(
            f"{shown(paths.COLLECTION)} changed after the index was made; run the command build again"
        )
    return Engine(collection.read(paths.COLLECTION), storage.load(paths.INDEX))


def sample_topics() -> list[Topic]:
    return read_topics(paths.SAMPLE_QUERIES, paths.SAMPLE_JUDGEMENTS)


def count_of(count: int, noun: str) -> str:
    return f"{count:,} {noun}{'' if count == 1 else 's'}"


# ------------------------------------------------------------------ the collection


def cmd_collect(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    name = args.name or datetime.now().strftime("%Y-%m-%d-%H%M")
    capture.date_of(name)
    folder = args.out or (paths.BUILD / "recorded" if args.recorded else paths.CAPTURES)
    text = capture.run_scraper(args.recorded)
    found = capture.parse(text, name)
    path = capture.save(text, folder, name)
    print(style.bold(f"Capture written to {shown(path)}"), file=out)
    counts = Counter(item.site for item in found.items)
    rows = [(site, counts[site]) for site in found.sites]
    print("\n".join(table(("site", "headlines"), rows, (1,))), file=out)
    for site in found.sites:
        if not counts[site]:
            print(
                f"{site} gave nothing: its page probably no longer has the tag and the class that the scraper "
                "looks for",
                file=out,
            )
    return 0


def cmd_convert(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    files = args.captures or capture.captures_in(paths.CAPTURES)
    files = [
        file
        for given in files
        for file in (capture.captures_in(given) if given.is_dir() else [given])
    ]
    if not files:
        raise NotReady(
            f"there are no captures in {shown(paths.CAPTURES)}; make one with the command collect"
        )
    captures = [capture.read(file) for file in files]
    merged = collection.merge(captures)
    if not merged.headlines:
        raise CollectionError("the captures have no headlines")
    path = args.out or paths.COLLECTION
    collection.write(merged.headlines, path)
    print(style.bold(f"Collection written to {shown(path)}"), file=out)
    rows = [
        ("captures", len(captures)),
        ("lines with a headline", sum(len(c.items) for c in captures)),
        ("empty headlines, dropped", sum(c.blank for c in captures)),
        ("repeated headlines, counted once", merged.repeated),
        ("headlines in the collection", len(merged.headlines)),
    ]
    print("\n".join(table(("what", "count"), rows, (1,))), file=out)
    for c in captures:
        if c.unknown:
            lines = ", ".join(map(str, c.unknown[:5]))
            print(f"{c.name}: not understood, lines {lines}", file=out)
        if not c.complete:
            print(
                f"{c.name}: the last site has no closing line; the capture may be cut",
                file=out,
            )
    return 0


def cmd_build(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    if not paths.COLLECTION.is_file():
        raise NotReady(
            f"there is no {shown(paths.COLLECTION)}; make it with the commands collect and convert"
        )
    headlines = collection.read(paths.COLLECTION)
    rules, stopwords = analysis_files(fetched=True)
    index = build_index(
        read_analyzer(rules, stopwords), [h.document for h in headlines], "statement"
    )
    manifest = storage.save(
        index, paths.INDEX, rules, stopwords,
        {"file": paths.COLLECTION.name, "sha256": sha256_of(paths.COLLECTION)},
    )  # fmt: skip
    print(style.bold(f"Index written to {shown(paths.INDEX)}"), file=out)
    counts = manifest["counts"]
    print(
        f"{counts['documents']:,} headlines, {counts['terms']:,} terms, {counts['postings']:,} postings",
        file=out,
    )
    return 0


# ------------------------------------------------------------------ questions


def answer(engine: Engine, text: str, show: int, out: TextIO, style: Style) -> None:
    found = engine.search(text, show)
    for typed, word in found.restored:
        print(style.dim(f'"{typed}" read as "{word}"'), file=out)
    print(style.bold(f"{count_of(found.count, 'headline')}, {engine.model}"), file=out)
    for place, result in enumerate(found.results, 1):
        headline = engine.headlines[result.doc]
        shown_text = engine.marked(result.doc, found.terms, style)
        print(
            f"{place:>3}. {result.score:6.3f}  {style.cyan(headline.key)}  {shown_text}",
            file=out,
        )
        print(style.dim(f"{'':13}{headline.date}, {headline.site}"), file=out)
        for doc in result.similar:
            other = engine.headlines[doc]
            print(
                f"{'similar:':>22}  {other.key}  {engine.marked(doc, found.terms, style)}",
                file=out,
            )


def cmd_search(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    engine = open_engine(args)
    engine.model, engine.folding = args.model, not args.all
    if args.query:
        answer(engine, " ".join(args.query), args.show, out, style)
        return 0
    if sys.stdin.isatty() and sys.stdout.isatty():
        if args.model != "bm25":
            raise NotReady(
                "the search while typing ranks with bm25; give a query to use another model"
            )
        from headline_search import keyboard

        keyboard.play(Live(engine, style))
        return 0
    for line in sys.stdin:
        if line.strip():
            print(style.bold(f"> {line.strip()}"), file=out)
            try:
                answer(engine, line, args.show, out, style)
            except EmptyQuery as error:
                print(error, file=out)
            print(file=out)
    return 0


def days_between(first: str, last: str) -> list[str]:
    start, end = date.fromisoformat(first), date.fromisoformat(last)
    return [
        (start + timedelta(days=n)).isoformat() for n in range((end - start).days + 1)
    ]


def cmd_timeline(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    engine = open_engine(args)
    text = " ".join(args.query)
    if not engine.index.analyzer.query(text, engine.index.accents).terms:
        raise EmptyQuery(text)
    dates = {headline.key: headline.date for headline in engine.headlines}
    everything = Counter(dates.values())
    matching = Counter(dates[key] for key in boolean_all(engine.index).search(text))
    print(
        style.bold(
            f"{count_of(matching.total(), 'headline')} with every word of the query, by the day of the first capture"
        ),
        file=out,
    )
    rows = []
    largest = max(matching.values(), default=0)
    for day in days_between(min(everything), max(everything)):
        if everything[day]:
            found = matching[day]
            rows.append(
                (day, found, everything[day], bar(found, largest, 4 * min(largest, 10)))
            )
        else:
            rows.append((day, "-", 0, "no new headlines"))
    print("\n".join(table(("day", "matches", "of", ""), rows, (1, 2))), file=out)
    return 0


def read_marked(engine: Engine) -> set[similar.Pair]:
    """The pairs of samples/same-news.csv, as numbers of documents."""
    number = {headline.key: doc for doc, headline in enumerate(engine.headlines)}
    stories: dict[str, list[int]] = {}
    with open(paths.SAMPLE_SAME_NEWS, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            stories.setdefault(row["STORY"], []).append(number[row["KEY"]])
    return {
        pair
        for docs in stories.values()
        for pair in itertools.combinations(sorted(docs), 2)
    }


def cmd_similar(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    engine = open_engine(args)
    found = similar.pairs(engine.index)
    marked = read_marked(engine) if args.sample else set()
    taken = sorted(
        ((value, pair) for pair, value in found.items() if value >= args.threshold),
        key=lambda item: (-item[0], item[1]),
    )
    print(
        style.bold(
            f"{count_of(len(taken), 'pair')} with a Jaccard index of {args.threshold:g} or more"
        ),
        file=out,
    )
    for value, pair in taken[: args.show]:
        right = ""
        if args.sample:
            right = "  same news" if pair in marked else "  other news"
        for doc, front in zip(pair, (f"{value:.2f}", "    "), strict=True):
            headline = engine.headlines[doc]
            print(
                f"{front}  {style.cyan(headline.key)}  {headline.text}{right}", file=out
            )
            right = ""
    if len(taken) > args.show:
        print(
            f"... {len(taken) - args.show:,} more; --show N shows more of them",
            file=out,
        )
    if not args.sample:
        return 0
    print(file=out)
    print(style.bold(f"Against the {len(marked)} pairs marked by hand"), file=out)
    rows = [
        (
            f"{r.threshold:.1f}",
            r.pairs,
            r.right,
            f"{r.precision:.3f}",
            f"{r.recall:.3f}",
        )
        for r in similar.compare(found, marked, THRESHOLDS)
    ]
    header = ("threshold", "pairs", "right", "precision", "recall")
    print("\n".join(table(header, rows, range(5))), file=out)
    missed = sorted(marked - {pair for _, pair in taken})
    for pair in missed:
        keys = " and ".join(engine.headlines[doc].key for doc in pair)
        print(
            f"missed at {args.threshold:g}: {keys}, {found.get(pair, 0):.2f}", file=out
        )
    return 0


# ------------------------------------------------------------------ measures


def cmd_measure(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    engine, topics = sample_engine(args.rslp), sample_topics()
    measured = measure.measure(engine.index, topics)
    best = measured[-1]
    print(
        style.bold(
            f"{len(topics)} queries on {len(engine.index)} invented headlines, all of them judged; {best.name}"
        ),
        file=out,
    )
    rows = []
    for topic, query, values in zip(
        topics, best.precisions, best.result.measured, strict=True
    ):
        rows.append(
            (
                topic.text,
                sum(degree > 0 for degree in topic.judgements.values()),
                *(
                    f"{query[k].value:.2f} / {query[k].ceiling:.2f}"
                    for k in measure.PLACES
                ),
                f"{values.ap:.3f}",
            )
        )
    header = ("query", "relevant", *(f"P@{k}" for k in measure.PLACES), "AP")
    print("\n".join(table(header, rows, range(1, len(header)))), file=out)
    print(
        "Each precision has next to it the highest value it can have for that query.",
        file=out,
    )
    print(file=out)
    print(style.bold("The means of the three models"), file=out)
    rows = [
        (
            model.name,
            *(f"{model.mean(k).value:.3f}" for k in measure.PLACES),
            *(f"{model.reached(k):.3f}" for k in (5, 10)),
            f"{model.result.mean().ap:.3f}",
            f"{model.result.mean().ndcg10:.3f}",
        )
        for model in measured
    ]
    rows.append(
        (
            "highest possible",
            *(f"{best.mean(k).ceiling:.3f}" for k in measure.PLACES),
            *("1.000",) * 4,
        )
    )
    header = (
        "model", *(f"P@{k}" for k in measure.PLACES), "found@5", "found@10", "MAP", "nDCG@10",
    )  # fmt: skip
    print("\n".join(table(header, rows, range(1, len(header)))), file=out)
    print(
        "found@k: the relevant headlines among the first k, divided by the most that fit there.",
        file=out,
    )
    values = [model.result.values("ndcg10") for model in measured]
    print(
        f"nDCG@10 of bm25 and of tf-idf, randomisation test: p = {randomization_test(values[2], values[1]):.4f}",
        file=out,
    )
    return 0


def cmd_parameters(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    """What k1 and b do when the documents are this short."""
    engine, topics = sample_engine(args.rslp), sample_topics()
    index = engine.index
    shape = measure.shape(index)
    postings = shape.frequencies.total()
    print(style.bold(f"The shape of {len(index)} headlines"), file=out)
    print(
        f"{shape.mean_length:.2f} indexed words on average, from {min(shape.lengths)} to {max(shape.lengths)}",
        file=out,
    )
    print(
        f"{shape.frequencies[1]:,} of {postings:,} postings ({100 * shape.once:.1f}%) have a term frequency of 1",
        file=out,
    )
    print(file=out)
    print(
        style.bold("What BM25 multiplies the idf of a term by, with k1 = 1.2"), file=out
    )
    lengths = (min(shape.lengths), round(shape.mean_length), max(shape.lengths))
    rows = [
        (
            f"{n} words, tf = {tf}",
            *(
                f"{measure.weight(tf, n, shape.mean_length, 1.2, b):.3f}"
                for b in (0.0, 0.75, 1.0)
            ),
        )
        for tf in (1, 2)
        for n in lengths
    ]
    print(
        "\n".join(table(("headline", "b = 0", "b = 0.75", "b = 1"), rows, (1, 2, 3))),
        file=out,
    )
    print(file=out)
    result = sweep(index, topics)
    print(style.bold(f"nDCG@10 of BM25 on {len(topics)} queries"), file=out)
    rows = [
        (f"b = {b:g}", *(f"{result.mean((k1, b)):.3f}" for k1 in K1_VALUES))
        for b in B_VALUES
    ]
    header = ("", *(f"k1 = {k1:g}" for k1 in K1_VALUES))
    print("\n".join(table(header, rows, range(1, len(header)))), file=out)
    best = result.best()
    chosen, value = result.held_out()
    pairs = " and ".join(f"k1 = {k1:g}, b = {b:g}" for k1, b in chosen)
    print(
        f"best: k1 = {best[0]:g}, b = {best[1]:g}, with {result.mean(best):.3f}",
        file=out,
    )
    print(
        f"chosen on half of the queries and measured on the other half: {pairs}, with {value:.3f}",
        file=out,
    )
    print(file=out)
    print(style.bold("nDCG@10 with equal scores in another order"), file=out)
    rows = [
        (
            f"k1 = {k1:g}, b = {b:g}",
            f"{100 * found.tied:.0f}%",
            f"{found.collection:.3f}",
            f"{found.reverse:.3f}",
            f"{found.shuffled:.3f}",
        )
        for k1, b in ((0.0, 0.0), (1.2, 0.0), (1.2, 0.25), (1.2, 0.75))
        for found in (measure.ties(index, topics, k1, b),)
    ]
    header = ("parameters", "tied", "oldest first", "newest first", "at random")
    print("\n".join(table(header, rows, (1, 2, 3, 4))), file=out)
    print(
        "tied: the part of the first ten results whose score another headline has too.",
        file=out,
    )
    return 0


def cmd_analysis(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    """BM25 on the same headlines with other analyses of the text."""
    headlines, topics = collection.read(paths.SAMPLE_COLLECTION), sample_topics()
    small = read_stopwords(SAMPLE_STOPWORDS)
    analyses = [
        ("only lower case, without accents", Analyzer()),
        ("a few stopwords", Analyzer(small)),
        (
            "a few stopwords and rules",
            Analyzer(small, Stemmer(read_rules(SAMPLE_RULES))),
        ),
    ]
    if available(RULES, STOPWORDS):
        full = read_stopwords(checked(STOPWORDS))
        stemmer = Stemmer(read_rules(checked(RULES)))
        analyses += [
            ("the Snowball stopwords", Analyzer(full)),
            ("the Snowball stopwords and RSLP", Analyzer(full, stemmer)),
        ]
    rows = []
    for name, analyzer in analyses:
        index = Engine.of(headlines, analyzer).index
        bm25 = measure.measure(index, topics)[-1]
        mean = bm25.result.mean()
        rows.append(
            (
                name, len(index.terms), f"{bm25.mean(5).value:.3f}", f"{bm25.reached(10):.3f}",
                f"{mean.ap:.3f}", f"{mean.ndcg10:.3f}",
            )
        )  # fmt: skip
    print(
        style.bold(
            f"BM25 on {len(topics)} queries and {len(headlines)} invented headlines"
        ),
        file=out,
    )
    header = ("analysis", "terms", "P@5", "found@10", "MAP", "nDCG@10")
    print("\n".join(table(header, rows, range(1, 6))), file=out)
    if not available(RULES, STOPWORDS):
        print(
            f"Two more rows need files that were not fetched: {paths.FETCH}", file=out
        )
    return 0


def cmd_demo(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    from headline_search import demo

    return demo.play(out, style)


# ------------------------------------------------------------------ the arguments


def positive(text: str) -> int:
    number = int(text)
    if number < 1:
        raise ValueError
    return number


def fraction(text: str) -> float:
    number = float(text)
    if not 0 < number <= 1:
        raise ValueError
    return number


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(
        prog="python -m headline_search",
        description="Search over the headlines that self-study/news-scraper prints.",
        epilog=EXAMPLES,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    root.add_argument("--no-color", action="store_true", help="no colours")
    commands = root.add_subparsers(dest="command", required=True, metavar="command")

    def add(name: str, function, text: str, *options: str) -> argparse.ArgumentParser:
        command = commands.add_parser(name, help=text, description=text)
        command.set_defaults(run=function)
        if "sample" in options:
            command.add_argument(
                "--sample",
                action="store_true",
                help="use the invented headlines of samples/",
            )
        if "rslp" in options:
            command.add_argument(
                "--rslp",
                action="store_true",
                help="analyse the invented headlines with the fetched RSLP rules and stopwords, not with the few "
                "invented ones of ptindex",
            )
        return command

    command = add(
        "collect",
        cmd_collect,
        "run the scraper and keep what it prints (needs the network)",
    )
    command.add_argument(
        "--recorded",
        action="store_true",
        help="read the invented pages of the tests of the scraper",
    )
    command.add_argument(
        "--name",
        help="the name of the capture, which starts with a date (default: now)",
    )
    command.add_argument(
        "--out",
        type=Path,
        metavar="DIR",
        help="the folder (default: data/headlines/captures)",
    )
    command = add("convert", cmd_convert, "turn captures into a collection")
    command.add_argument(
        "captures",
        type=Path,
        nargs="*",
        help="files or folders (default: data/headlines/captures)",
    )
    command.add_argument(
        "--out",
        type=Path,
        metavar="FILE",
        help="the file (default: data/headlines/headlines.csv)",
    )
    add("build", cmd_build, "index the collection")
    command = add(
        "search",
        cmd_search,
        "answer a query, or search while you type",
        "sample",
        "rslp",
    )
    command.add_argument(
        "query",
        nargs="*",
        help="the query; without it, a search that answers while you type",
    )
    command.add_argument("--model", choices=MODELS, default="bm25")
    command.add_argument(
        "--show", type=positive, default=10, help="results to show (default: 10)"
    )
    command.add_argument(
        "--all",
        action="store_true",
        help="do not put together headlines that tell the same news",
    )
    command = add(
        "timeline",
        cmd_timeline,
        "count the headlines of a query by day",
        "sample",
        "rslp",
    )
    command.add_argument("query", nargs="+")
    command = add(
        "similar",
        cmd_similar,
        "pairs of headlines that tell the same news",
        "sample",
        "rslp",
    )
    command.add_argument(
        "--threshold",
        type=fraction,
        default=similar.THRESHOLD,
        help="lowest Jaccard index (default: 0.5)",
    )
    command.add_argument(
        "--show", type=positive, default=20, help="pairs to show (default: 20)"
    )
    add(
        "measure",
        cmd_measure,
        "precision at k on the judged queries of samples/",
        "rslp",
    )
    add("parameters", cmd_parameters, "what k1 and b of BM25 do on short texts", "rslp")
    add("analysis", cmd_analysis, "BM25 with other analyses of the text")
    add("demo", cmd_demo, "a scripted session, without input")
    return root


def main(argv: Sequence[str] | None = None, out: TextIO | None = None) -> int:
    out = out or sys.stdout
    args = parser().parse_args(argv)
    style = Style.for_stream(out, args.no_color)
    try:
        return args.run(args, out, style)
    except (NotReady, *ERRORS) as error:
        print(f"headline_search: {error}", file=sys.stderr)
        return 2
