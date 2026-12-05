"""The terminal interface: python -m dense [ask | search | compare | cases | approximate | costs | questions | check | demo]."""

import argparse
import os
import sys
import textwrap
from collections.abc import Sequence
from typing import TextIO

from ptindex.paths import DatasetChanged, DatasetMissing, checked
from ptindex.terminal import Style, table
from retrieval.experiment import Result, run, with_relevant
from retrieval.metrics import randomization_test
from retrieval.paths import JUDGEMENTS, QUERIES
from retrieval.topics import Topic, read_topics

from dense.answers import ClosestSentence, LanguageModel, Reader, Reply, ask
from dense.experiment import Engine, sweep
from dense.passages import COLLECTIONS, Passage
from dense.paths import FETCH_ALL, LANGUAGE, SENTENCE
from dense.questions import Outcome, Summary, answer_all, questions_of
from dense.store import VectorsMissing, missing, open_engine

WAYS = {
    "terms": "BM25",
    "words": "mean of word vectors",
    "idf": "mean of word vectors, idf",
    "sentences": "sentence model",
    "both": "BM25 and vectors",
}
VECTORS = ("words", "idf", "sentences")
READERS = {"model": "the language model", "sentence": "the closest sentence"}
METRICS = (
    ("P@10", "p10"), ("R@10", "r10"), ("MRR@10", "mrr10"), ("nDCG@10", "ndcg10"), ("MAP", "ap"),
    ("bpref", "bpref"), ("judged@10", "judged10"),
)  # fmt: skip


def say(out: TextIO, style: Style):
    return lambda text: print(style.dim(text), file=out, flush=True)


def way_of(args: argparse.Namespace) -> str:
    return args.by or "both"


def vectors_of(way: str, collection: str) -> tuple[str, ...]:
    """The vectors that a way of searching needs. The village has no sentence model, which would need a file."""
    if way == "both":
        return ("idf",) if collection == "village" else ("sentences",)
    return (way,) if way in VECTORS else ()


def finder(engine: Engine, way: str):
    """From a text and a number to the passages found, with the place of each one in the collection."""

    def find(text: str, count: int) -> list[int]:
        if way == "terms":
            return engine.by_terms(text, count)
        if way == "both":
            return engine.by_ranks(next(iter(engine.embedders)), text, count)
        return engine.by_vectors(way, text, count)

    return find


def passages(engine: Engine, way: str, count: int):
    find = finder(engine, way)
    return lambda text: [engine.collection.passages[i] for i in find(text, count)]


def open_reader(args: argparse.Namespace, engine: Engine, out: TextIO, style: Style) -> Reader:  # fmt: skip
    import torch

    kind = args.reader or ("sentence" if args.collection == "village" else "model")
    if kind == "sentence":
        way = next(iter(engine.embedders), None)
        if way is None:
            raise ValueError(
                "the closest sentence needs vectors: use --by words, idf, sentences or both"
            )
        return ClosestSentence(engine.embedders[way])
    if gone := missing(LANGUAGE):
        raise DatasetMissing(gone, gone.path)
    torch.set_num_threads(args.threads)
    for dataset in LANGUAGE:
        checked(dataset)
    say(out, style)("Reading the language model, 494 million numbers.")
    return LanguageModel()


def wrapped(text: str, indent: str = "      ") -> str:
    return textwrap.fill(
        text,
        110,
        initial_indent=indent,
        subsequent_indent=indent,
        break_long_words=False,
    )


def show_passages(found: Sequence[Passage], out: TextIO, style: Style) -> None:
    for place, passage in enumerate(found, 1):
        print(f"  [{place}] {style.cyan(passage.key)}", file=out)
        print(wrapped(passage.text), file=out)


def show_reply(reply: Reply, out: TextIO, style: Style) -> None:
    print(style.bold(reply.text or "(nothing)"), file=out)
    if reply.passages:
        print(style.dim(f"Passages used, {reply.seconds:.1f} s:"), file=out)
        show_passages(reply.passages, out, style)
    else:
        print(style.dim(f"No passage was used, {reply.seconds:.1f} s."), file=out)
    out.flush()


def cmd_ask(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    way = way_of(args)
    engine = open_engine(args.collection, vectors_of(way, args.collection), args.threads, say(out, style))  # fmt: skip
    reader = open_reader(args, engine, out, style)
    find = passages(engine, way, args.passages) if args.passages else lambda _: []
    if args.question:
        show_reply(ask(" ".join(args.question), find(" ".join(args.question)), reader), out, style)  # fmt: skip
        return 0
    print(
        style.dim(
            f"{len(engine.collection):,} passages of '{args.collection}', found by {WAYS[way]} and read by"
            f" {READERS['sentence' if isinstance(reader, ClosestSentence) else 'model']}. Ask in Portuguese; an empty line ends."
        ),
        file=out,
    )
    while True:
        print("> ", end="", file=out, flush=True)
        line = sys.stdin.readline().strip()
        if not line:
            print(file=out)
            return 0
        show_reply(ask(line, find(line), reader), out, style)


def cmd_search(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    way, text = way_of(args), " ".join(args.query)
    engine = open_engine(args.collection, vectors_of(way, args.collection), args.threads, say(out, style))  # fmt: skip
    found = passages(engine, way, args.count)(text)
    print(style.bold(f"{WAYS[way]}: {text}"), file=out)
    if not found:
        print("No passage has anything of this query.", file=out)
    show_passages(found, out, style)
    return 0


def topics_of() -> list[Topic]:
    return with_relevant(read_topics(checked(QUERIES), checked(JUDGEMENTS)), 1)


def every_result(engine: Engine, topics: list[Topic]) -> list[Result]:
    """Every way of searching, on every query."""
    systems = [engine.system(WAYS["terms"], engine.by_terms)]
    for way in engine.embedders:
        systems.append(
            engine.system(WAYS[way], lambda text, k, way=way: engine.by_vectors(way, text, k))
        )  # fmt: skip
    systems.append(
        engine.system(
            "both, by the places", lambda text, k: engine.by_ranks("sentences", text, k)
        )
    )
    return [run(system, topics) for system in systems]


def cmd_compare(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    engine = open_engine("juristcu", VECTORS, args.threads, say(out, style))
    topics = topics_of()
    results = every_result(engine, topics)
    weights = sweep(engine, "sentences", topics)
    half = engine.system(
        "both, by the scores", lambda text, k: engine.by_weight("sentences", text, k, 0.5)
    )  # fmt: skip
    results.append(run(half, topics))

    def lines(source: str | None) -> list[str]:
        rows = [
            [r.name, *(f"{getattr(r.mean(source), name):.3f}" for _, name in METRICS)]
            for r in results
        ]
        return table(["", *(n for n, _ in METRICS)], rows, range(1, len(METRICS) + 1))

    print(
        style.bold(f"{len(engine.collection):,} passages, {len(topics)} queries\n"),
        file=out,
    )
    print("\n".join(lines(None)), file=out)
    sources = list(dict.fromkeys(topic.source for topic in topics))
    print(style.bold("\nnDCG@10 by the kind of query\n"), file=out)
    rows = [[r.name, *(f"{r.mean(s).ndcg10:.3f}" for s in sources)] for r in results]
    print("\n".join(table(["", *sources], rows, range(1, len(sources) + 1))), file=out)
    print(style.bold("\nDifferences in nDCG@10, query by query\n"), file=out)
    by_name = {r.name: r.values("ndcg10") for r in results}
    for a, b in (
        (WAYS["sentences"], WAYS["terms"]),
        (WAYS["idf"], WAYS["terms"]),
        ("both, by the places", WAYS["terms"]),
        ("both, by the scores", WAYS["terms"]),
        ("both, by the scores", "both, by the places"),
    ):
        x, y = by_name[a], by_name[b]
        better, worse = sum(i > j for i, j in zip(x, y, strict=True)), sum(i < j for i, j in zip(x, y, strict=True))  # fmt: skip
        print(
            f"  {a} - {b}: {sum(x) / len(x) - sum(y) / len(y):+.3f}, better in {better}, worse in {worse},"
            f" p = {randomization_test(x, y):.4f}",
            file=out,
        )
    print(style.bold("\nThe weight of the cosines beside BM25, nDCG@10\n"), file=out)
    print(
        "  weight   " + "".join(f"{w:>7}" for w in weights.values)
        + "\n  nDCG@10  " + "".join(f"{weights.mean(w):>7.3f}" for w in weights.values)
        + f"\n\n  Each half of the queries with the best weight of the other half ({weights.chosen(1)} and"
        f" {weights.chosen(0)}): {weights.held_out():.3f}",
        file=out,
    )  # fmt: skip
    return 0


def cmd_cases(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    """The queries where the two searches differ the most. The documents name people, so only numbers about them are shown."""
    engine = open_engine("juristcu", ("sentences",), args.threads, say(out, style))
    topics = topics_of()
    terms, vectors = every_result(engine, topics)[:2]
    rows = []
    for topic, a, b, one, other in zip(
        topics, terms.measured, vectors.measured, terms.rankings, vectors.rankings, strict=True
    ):  # fmt: skip
        common = len(set(one[:10]) & set(other[:10]))
        rows.append(
            (b.ndcg10 - a.ndcg10, a.ndcg10, b.ndcg10, common, b.judged10, topic)
        )
    rows.sort(key=lambda row: row[0])
    for title, some in (
        ("The sentence model is better", rows[::-1][: args.count]),
        ("BM25 is better", rows[: args.count]),
    ):
        print(style.bold(title) + "\n", file=out)
        cells = [
            [f"{a:.2f}", f"{b:.2f}", common, f"{judged:.1f}", topic.id, topic.text]
            for _, a, b, common, judged, topic in some
        ]
        head = ["BM25", "vectors", "common", "judged", "id", "query"]
        print("\n".join(table(head, cells, range(5))) + "\n", file=out)
    print(
        "BM25 and vectors: nDCG@10. common: passages that are in both lists of ten. judged: the share of the ten passages of the"
        "\nsentence model that somebody judged; the others count as irrelevant.",
        file=out,
    )
    return 0


def cmd_approximate(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    import numpy as np

    from dense.costs import approximate_curve

    engine = open_engine("juristcu", ("sentences",), args.threads, say(out, style))
    queries = np.stack([engine.query("sentences", topic.text) for topic in topics_of()])
    probes = [p for p in (1, 2, 4, 8, 16, 32, 64) if p <= args.groups]
    points, seconds = approximate_curve(
        engine.rows["sentences"], queries, args.groups, probes
    )
    print(
        style.bold(f"{args.groups} groups of {len(engine.collection):,} passages, made in {seconds:.0f} s; {len(queries)} queries\n"),
        file=out,
    )  # fmt: skip
    rows = [
        [
            "exact" if p.probes == 0 else f"{p.probes} group{'s' * (p.probes > 1)}",
            f"{p.looked:.1%}",
            f"{p.recall:.1%}",
            f"{p.ms:.2f}",
        ]
        for p in points
    ]
    head = ["search", "passages compared", "of the 10 closest", "ms per query"]
    print("\n".join(table(head, rows, (1, 2, 3))), file=out)
    return 0


def cmd_costs(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    from retrieval.models import query_terms

    from dense.costs import median_ms

    engine = open_engine("juristcu", VECTORS, args.threads, say(out, style))
    texts = [topic.text for topic in topics_of()]
    index, rows = engine.collection.index, []
    for name, size, making, searching in (
        (
            WAYS["terms"],
            len(index.postings_data),
            lambda i: query_terms(index, texts[i]),
            lambda i: engine.by_terms(texts[i], 10),
        ),
        *(
            (
                WAYS[way],
                engine.rows[way].nbytes,
                lambda i, way=way: engine.embedders[way].embed([texts[i]]),
                lambda i, way=way: engine.by_vectors(way, texts[i], 10),
            )
            for way in VECTORS
        ),
    ):
        for text in texts:
            if name != WAYS["terms"]:
                engine.query(next(w for w in VECTORS if WAYS[w] == name), text)
        made = median_ms(making, len(texts), 3)
        found = median_ms(searching, len(texts), 3)
        rows.append([name, f"{size / 1e6:.1f}", f"{made:.2f}", f"{found:.2f}"])
    head = ["", "index, MB", "reading the query, ms", "searching, ms"]
    print("\n".join(table(head, rows, (1, 2, 3))), file=out)
    return 0


def cmd_questions(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    """The questions with known answers: without passages, and with those that each search finds."""
    questions = questions_of(args.collection)
    vectors = vectors_of("both", args.collection)
    engine = open_engine(args.collection, vectors, args.threads, say(out, style))
    reader = open_reader(args, engine, out, style)
    ways = ["terms", *vectors, "both"]
    summaries = []

    def show(outcome: Outcome) -> None:
        mark = style.green("right") if outcome.right else style.red("wrong")
        where = "" if outcome.found or not outcome.question.keys else ", passage not found"  # fmt: skip
        print(
            f"  {outcome.question.text}\n    {outcome.reply.text!r}  {mark}{where}",
            file=out,
            flush=True,
        )

    for name, find in (
        *([("no passages", lambda _: [])] if isinstance(reader, LanguageModel) else []),
        *((WAYS[way], passages(engine, way, args.passages)) for way in ways),
    ):
        print(style.bold(f"\n{name}"), file=out, flush=True)
        summaries.append(Summary.of(name, answer_all(questions, find, reader, show)))
    print(file=out)
    print("\n".join(summary_table(summaries)), file=out)
    return 0


def summary_table(summaries: Sequence[Summary]) -> list[str]:
    one = summaries[0]
    outside = one.asked - one.answerable
    head = [
        f"{one.answerable} questions" + (f", and {outside} without answer" if outside else ""),
        "passage found",
        "right",
        "gave up",
        "s each",
        *(["refused"] if outside else []),
    ]  # fmt: skip
    rows = [
        [
            s.name,
            str(s.found),
            str(s.right),
            str(s.gave_up),
            f"{s.seconds:.1f}",
            *([f"{s.refused} of {outside}"] if outside else []),
        ]
        for s in summaries
    ]
    return table(head, rows, range(1, len(head)))


def cmd_check(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    import torch

    from dense.reference import differences

    torch.set_num_threads(args.threads)
    for group in (SENTENCE, LANGUAGE):
        if gone := missing(group):
            raise DatasetMissing(gone, gone.path)
    wrong = 0
    for name, ours in differences():
        wrong += not ours.right
        mark = style.green("equal") if ours.right else style.red("DIFFERENT")
        print(f"{mark:<10} {name}: {ours.text}", file=out, flush=True)
    return int(wrong > 0)


def cmd_demo(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    from dense.demo import play

    return play(out, style)


COMMANDS = {
    "ask": cmd_ask,
    "search": cmd_search,
    "compare": cmd_compare,
    "cases": cmd_cases,
    "approximate": cmd_approximate,
    "costs": cmd_costs,
    "questions": cmd_questions,
    "check": cmd_check,
    "demo": cmd_demo,
}


def parse(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python -m dense",
        description="Search by meaning beside the search by words, and answers from what was found. Without a command, a prompt asks for questions.",
        epilog=f"Everything is fetched once, from the root of the repository, with: {FETCH_ALL}",
    )
    parser.add_argument("--no-color", action="store_true", help="print without colours")
    commands = parser.add_subparsers(dest="command", metavar="command")

    def number(text: str) -> int:
        value = int(text)
        if value < 1:
            raise argparse.ArgumentTypeError("must be 1 or more")
        return value

    def command(name: str, text: str) -> argparse.ArgumentParser:
        added = commands.add_parser(name, help=text, description=text)
        added.add_argument("--threads", type=number, default=4, help="default 4")
        return added

    def collection(added: argparse.ArgumentParser) -> None:
        added.add_argument(
            "--collection",
            choices=COLLECTIONS,
            default="gazette",
            help="default gazette; 'village' needs no file, and 'juristcu' is the one of the measures",
        )

    def by(added: argparse.ArgumentParser) -> None:
        added.add_argument(
            "--by", choices=WAYS, help="how to search, default both"
        )  # fmt: skip

    def reading(added: argparse.ArgumentParser) -> None:
        added.add_argument("--reader", choices=READERS, help="who answers: the language model, or the closest sentence as it is")  # fmt: skip
        added.add_argument("--passages", type=int, default=3, help="how many passages are read, default 3")  # fmt: skip

    added = command("ask", "answer a question and show the passages that were used")
    collection(added), by(added), reading(added)
    added.add_argument("question", nargs="*")
    added = command("search", "the passages of a query")
    collection(added), by(added)
    added.add_argument("--count", type=number, default=5)
    added.add_argument("query", nargs="+")
    command("compare", "every search on the 150 queries of JurisTCU")
    added = command("cases", "the queries where BM25 and the vectors differ the most")
    added.add_argument("--count", type=number, default=8)
    added = command("approximate", "the search in groups: what it misses and how fast it is")  # fmt: skip
    added.add_argument("--groups", type=number, default=128)
    command("costs", "the size of each index and the time of each search")
    added = command("questions", "questions with known answers, with and without passages")  # fmt: skip
    collection(added), reading(added)
    command("check", "the tokens and the language model beside the published libraries")
    commands.add_parser("demo", help="a scripted session that checks each step")

    argv = list(argv)
    if not [item for item in argv if item != "--no-color"]:
        argv.append("ask")
    args = parser.parse_args(argv)
    if args.command is None:
        parser.error("give a command, or nothing at all for the prompt")
    return args


def main(argv: Sequence[str] | None = None, out: TextIO | None = None) -> int:
    for stream in (sys.stdin, sys.stdout):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    out = out or sys.stdout
    args = parse(sys.argv[1:] if argv is None else argv)
    style = Style(not args.no_color and not os.environ.get("NO_COLOR") and out.isatty())
    try:
        return COMMANDS[args.command](args, out, style)
    except DatasetMissing as error:
        print(
            f"{error.dataset.what} is not in data/."
            f"\n  Fetch everything from the root of the repository with: {FETCH_ALL}"
            "\n  Or try the collection that needs no file: --collection village",
            file=out,
        )
        return 2
    except (DatasetChanged, VectorsMissing) as error:
        print(error, file=out)
        return 2
    except ValueError as error:
        print(f"{error}.", file=out)
        return 2
    except KeyboardInterrupt:
        print(file=out)
        return 130
