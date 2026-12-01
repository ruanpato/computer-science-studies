"""The terminal interface: python -m newsprep describe | process | show | check | text | lemma | stats | demo."""

import argparse
import random
import sys
import time
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import TextIO

from newsprep.collection import FIELDS, Article, describe, read, select
from newsprep.lexicon import POS_NAMES, Lemmatizer, Lexicon, read_sample, read_wordnet
from newsprep.output import Source, process_collection
from newsprep.paths import (
    COLLECTION,
    PROCESSED,
    SAMPLE_COLLECTION,
    SAMPLE_LEXICON,
    WORDNET,
    WORK,
    DatasetChanged,
    DatasetMissing,
    available,
    checked,
    sha256_of,
)
from newsprep.pipeline import Pipeline, Trace, Vocabulary
from newsprep.stopwords import is_stopword
from newsprep.terminal import Style, bar, table, wrap

SAMPLE_OUT = WORK / "build" / "sample-processed"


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


@dataclass(frozen=True)
class Collection:
    name: str
    path: Path
    sample: bool


def collection_from(args: argparse.Namespace) -> Collection:
    if args.sample:
        return Collection(
            "the sample collection of the Capybara Courier", SAMPLE_COLLECTION, True
        )
    if args.csv:
        return Collection(f"the file {Path(args.csv).name}", Path(args.csv), False)
    return Collection(COLLECTION.what, checked(COLLECTION), False)


def lexicon_from(args: argparse.Namespace, sample_allowed: bool) -> Lexicon:
    choice = args.lexicon
    if choice == "auto":
        if args.wordnet or available(WORDNET) or not sample_allowed:
            choice = "wordnet"
        else:
            choice = "sample"
    if choice == "sample":
        return read_sample(SAMPLE_LEXICON)
    return read_wordnet(Path(args.wordnet) if args.wordnet else None)


def lexicon_line(ctx: Context, lexicon: Lexicon) -> None:
    sizes = lexicon.size()
    counts = ", ".join(f"{sizes[pos]:,} {POS_NAMES[pos]}s" for pos in sizes)
    ctx.say(f"Lexicon: {lexicon.name} ({counts})")
    if lexicon.name != WORDNET.what:
        ctx.say(
            ctx.style.dim(
                f"  WordNet 3.0 is not used; to fetch it, from the root of the repository: {WORDNET.fetch}"
            )
        )


def kept_articles(collection: Collection) -> list[Article]:
    return select(read(collection.path)).kept


def find(articles: list[Article], key: int) -> Article:
    for article in articles:
        if article.key == str(key):
            return article
    raise LookupError(
        f"no article with the id {key}; ids are the first column of the CSV file"
    )


def clip(text: str, chars: int) -> str:
    """The start of text, cut at a space before chars characters."""
    if len(text) <= chars:
        return text
    cut = text.rfind(" ", 0, chars)
    return text[: cut if cut > 0 else chars] + " ..."


# describe -------------------------------------------------------------------------------------------


def cmd_describe(args: argparse.Namespace, ctx: Context) -> int:
    collection = collection_from(args)
    d = describe(collection.path)
    ctx.title(f"Collection: {collection.name}")
    ctx.say(
        f"  file {collection.path.name}, {d.file_bytes:,} bytes, header and 7 columns"
    )
    ctx.lines(
        "  " + line
        for line in table(
            ("rows", "count", "what"),
            [
                ("data rows", d.rows, "articles in the file"),
                (
                    "malformed",
                    d.malformed,
                    "the row number or the date is not one; dropped",
                ),
                (
                    "duplicates",
                    d.duplicates,
                    "every field but the row number repeats a row; dropped",
                ),
                ("kept", d.kept, "the articles the pipeline processes"),
                ("same text", d.same_text, "kept, but the text repeats a kept article"),
                (
                    "no authors",
                    d.without_authors,
                    "kept, with an empty list of authors",
                ),
                ("no url", d.without_url, "kept, with an empty url"),
            ],
            numeric=(1,),
        )
    )
    ctx.say()
    ctx.say("Words per field, split at spaces, over the articles kept:")
    ctx.lines(
        "  " + line
        for line in table(
            ("field", "empty", "distinct", "min", "median", "max", "total"),
            [
                (
                    f.name,
                    f.empty,
                    f.distinct,
                    f.words_min,
                    f"{f.words_median:g}",
                    f.words_max,
                    f.words_total,
                )
                for f in d.fields
            ],
            numeric=(1, 2, 3, 4, 5, 6),
        )
    )
    ctx.say()
    ctx.say(
        f"Published from {d.first_date[:10]} to {d.last_date[:10]}; articles per month:"
    )
    shown = [(m, n) for m, n in d.months if n * 100 >= d.kept]
    others = [(m, n) for m, n in d.months if n * 100 < d.kept]
    largest = max((n for _, n in d.months), default=0)
    for month, count in shown:
        ctx.say(f"  {month}  {count:6,}  {ctx.style.cyan(bar(count, largest))}")
    if others:
        ctx.say(
            f"  {len(others)} other months, each under 1% of the articles: {sum(n for _, n in others):,} in all"
        )
    return 0


# process and stats ----------------------------------------------------------------------------------


def vocabulary_lines(ctx: Context, vocabulary: Vocabulary) -> None:
    rows = []
    previous = None
    for step, tokens, types in vocabulary.rows():
        change = (
            "" if previous is None else f"{100 * (types - previous) / previous:+.1f}%"
        )
        rows.append((step, tokens, types, change))
        previous = types
    ctx.lines(
        "  " + line
        for line in table(
            ("step", "tokens", "types", "types vs before"), rows, numeric=(1, 2, 3)
        )
    )


def cmd_process(args: argparse.Namespace, ctx: Context) -> int:
    collection = collection_from(args)
    lexicon = lexicon_from(args, collection.sample)
    out = (
        Path(args.out) if args.out else (SAMPLE_OUT if collection.sample else PROCESSED)
    )
    ctx.title(f"Processing {collection.name}")
    lexicon_line(ctx, lexicon)
    started = time.perf_counter()
    lexicon_sha = (
        WORDNET.sha256 if lexicon.name == WORDNET.what else sha256_of(SAMPLE_LEXICON)
    )
    source = Source(
        COLLECTION.name
        if not collection.sample and not args.csv
        else collection.path.stem,
        collection.path.name,
        sha256_of(collection.path),
        lexicon.name if lexicon.name == WORDNET.what else SAMPLE_LEXICON.name,
        lexicon_sha,
    )
    report = process_collection(
        read(collection.path),
        Pipeline(Lemmatizer(lexicon)),
        out,
        source,
        args.keep_duplicates,
    )
    elapsed = time.perf_counter() - started
    dropped = ", ".join(str(r) for r in report.malformed) or "none"
    ctx.say(
        f"Articles: {report.rows:,} rows, {report.kept:,} kept, {report.duplicates:,} duplicates dropped, "
        f"malformed rows dropped: {dropped}"
    )
    ctx.say(
        "Tokens and distinct types after each step, title, description and text together:"
    )
    vocabulary_lines(ctx, report.vocabulary)
    ctx.say(f"Written in {elapsed:.1f} s to {out}:")
    for name in ("documents.jsonl", "vocabulary.tsv", "manifest.json"):
        ctx.say(f"  {name:16} {(out / name).stat().st_size:>12,} bytes")
    return 0


def cmd_stats(args: argparse.Namespace, ctx: Context) -> int:
    collection = collection_from(args)
    lexicon = lexicon_from(args, collection.sample)
    pipeline = Pipeline(Lemmatizer(lexicon))
    vocabulary = Vocabulary()
    for article in kept_articles(collection):
        for name in FIELDS:
            vocabulary.add(pipeline.trace(article.field(name)))
    ctx.title(f"Vocabulary of {collection.name}, after each step")
    lexicon_line(ctx, lexicon)
    vocabulary_lines(ctx, vocabulary)
    ctx.say()
    before = vocabulary.top("words", args.top)
    after = vocabulary.top("lemmas", args.top)
    ctx.say(
        f"The {args.top} most frequent words before the stopwords go, and lemmas at the end:"
    )
    rows = [(w, n, lemma, m) for (w, n), (lemma, m) in zip(before, after, strict=False)]
    ctx.lines(
        "  " + line
        for line in table(("word", "count", "lemma", "count"), rows, numeric=(1, 3))
    )
    return 0


# show, check and text -------------------------------------------------------------------------------


def trace_lines(ctx: Context, trace: Trace) -> None:
    s = ctx.style
    ctx.say(f"  {s.dim('original')}")
    ctx.lines(wrap(trace.original, indent="      "))
    for step, tokens in trace.steps().items():
        ctx.say(f"  {s.dim(step)} ({len(tokens)})")
        ctx.lines(wrap(" ".join(tokens) if tokens else "-", indent="      "))


def cmd_show(args: argparse.Namespace, ctx: Context) -> int:
    collection = collection_from(args)
    lexicon = lexicon_from(args, collection.sample)
    article = find(kept_articles(collection), args.id)
    pipeline = Pipeline(Lemmatizer(lexicon))
    ctx.title(f"Article {article.key} of {collection.name}, {article.date}")
    lexicon_line(ctx, lexicon)
    fields = FIELDS if args.field == "all" else (args.field,)
    for name in fields:
        text = article.field(name)
        if name == "text":
            text = clip(text, args.chars)
        ctx.say()
        ctx.say(
            ctx.style.bold(name)
            + (f" (the first {args.chars} characters)" if name == "text" else "")
        )
        trace_lines(ctx, pipeline.trace(text))
    return 0


def changes(
    pipeline: Pipeline, traces: Sequence[Trace]
) -> tuple[Counter, Counter, Counter]:
    """Words changed by the lemmatiser, words the lexicon does not know, and tokens dropped by kind."""
    changed: Counter = Counter()
    unknown: Counter = Counter()
    dropped: Counter = Counter()
    lexicon = pipeline.lemmatizer.lexicon
    for trace in traces:
        for token in trace.lowered:
            if token.kind not in ("word", "acronym", "clitic"):
                dropped[token.kind] += 1
        for token in trace.words:
            if token.kind != "acronym" and is_stopword(token.text, pipeline.stopwords):
                dropped["stopword"] += 1
        for token in trace.content:
            if token.kind == "acronym":
                continue
            lemma = pipeline.lemmatizer.lemma(token.text)
            if lemma != token.text:
                changed[(token.text, lemma)] += 1
            elif not lexicon.candidates(token.text):
                unknown[token.text] += 1
    return changed, unknown, dropped


def cmd_check(args: argparse.Namespace, ctx: Context) -> int:
    collection = collection_from(args)
    lexicon = lexicon_from(args, collection.sample)
    articles = kept_articles(collection)
    pipeline = Pipeline(Lemmatizer(lexicon))
    chosen = sorted(
        random.Random(args.seed).sample(articles, min(args.n, len(articles))),
        key=lambda a: a.row,
    )
    s = ctx.style
    ctx.title(
        f"Manual check: {len(chosen)} articles of {collection.name}, seed {args.seed}"
    )
    lexicon_line(ctx, lexicon)
    for article in chosen:
        ctx.say()
        ctx.say(s.bold(f"Article {article.key}, {article.date}"))
        traces = [pipeline.trace(article.field(name)) for name in FIELDS]
        for name, trace in zip(FIELDS, traces, strict=True):
            raw = (
                clip(trace.normalized, args.chars)
                if name == "text"
                else trace.normalized
            )
            shown = trace.lemmas
            if name == "text":
                shown = pipeline.trace(raw.removesuffix(" ...")).lemmas
            ctx.say(f"  {s.dim(name + ', raw')}")
            ctx.lines(wrap(raw, indent="      "))
            ctx.say(
                f"  {s.dim(name + ', processed')} ({len(trace.lemmas)} lemmas in all)"
            )
            ctx.lines(wrap(" ".join(shown) or "-", indent="      "))
        changed, unknown, dropped = changes(pipeline, traces)
        ctx.say(
            f"  {s.dim('dropped')}  "
            + ", ".join(f"{kind} {n}" for kind, n in dropped.most_common())
        )
        pairs = [f"{w}->{lemma}" for (w, lemma), _ in changed.most_common(args.list)]
        ctx.say(f"  {s.dim('lemmatised')} ({len(changed)} distinct)")
        ctx.lines(wrap(" ".join(pairs) or "-", indent="      "))
        ctx.say(
            f"  {s.dim('not in the lexicon, kept as they are')} ({len(unknown)} distinct)"
        )
        ctx.lines(
            wrap(
                " ".join(w for w, _ in unknown.most_common(args.list)) or "-",
                indent="      ",
            )
        )
    return 0


def cmd_text(args: argparse.Namespace, ctx: Context) -> int:
    lexicon = lexicon_from(args, True)
    lemmatizer = Lemmatizer(lexicon)
    pipeline = Pipeline(lemmatizer)
    trace = pipeline.trace(" ".join(args.words))
    ctx.title("The pipeline, step by step")
    lexicon_line(ctx, lexicon)
    trace_lines(ctx, trace)
    decided = {t.text for t in trace.content if t.kind != "acronym"}
    if decided:
        ctx.say(f"  {ctx.style.dim('lemmas')}")
        for word in sorted(decided):
            decision = lemmatizer.decide(word)
            ctx.say(
                f"      {word} -> {ctx.style.green(decision.lemma)}: {decision.reason}"
            )
    return 0


def cmd_lemma(args: argparse.Namespace, ctx: Context) -> int:
    lexicon = lexicon_from(args, True)
    lemmatizer = Lemmatizer(lexicon)
    lexicon_line(ctx, lexicon)
    for word in args.words:
        decision = lemmatizer.decide(word.lower())
        ctx.say()
        ctx.say(
            f"{ctx.style.bold(word)} -> {ctx.style.green(decision.lemma)}: {decision.reason}"
        )
        if decision.candidates:
            rows = [
                (
                    POS_NAMES[c.pos],
                    c.lemma,
                    c.via,
                    c.tagged,
                    "<- chosen" if c == decision.chosen else "",
                )
                for c in decision.candidates
            ]
            ctx.lines(
                "  " + line
                for line in table(
                    ("part of speech", "lemma", "found as", "tagged senses", ""),
                    rows,
                    numeric=(3,),
                )
            )
    return 0


def cmd_demo(args: argparse.Namespace, ctx: Context) -> int:
    from newsprep.demo import run

    return run(ctx.out, ctx.style)


# the parser -----------------------------------------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="newsprep",
        description="Tokenise, remove stopwords from and lemmatise the CBC news collection about COVID-19.",
        epilog=(
            "The collection and WordNet are fetched from the root of the repository with "
            f"'{COLLECTION.fetch}' and '{WORDNET.fetch}'. --sample uses the invented articles of the work."
        ),
    )
    parser.add_argument(
        "--no-color", action="store_true", help="no colours (also with NO_COLOR set)"
    )
    commands = parser.add_subparsers(dest="command", required=True, metavar="command")

    def source(command: argparse.ArgumentParser) -> None:
        group = command.add_mutually_exclusive_group()
        group.add_argument(
            "--sample", action="store_true", help="the invented articles of samples/"
        )
        group.add_argument(
            "--csv", metavar="PATH", help="another CSV file with the same columns"
        )

    def lexicon(command: argparse.ArgumentParser) -> None:
        command.add_argument(
            "--lexicon",
            choices=("auto", "wordnet", "sample"),
            default="auto",
            help="WordNet 3.0, or the sample lexicon of samples/; auto takes WordNet when it has been fetched",
        )
        command.add_argument(
            "--wordnet", metavar="PATH", help="the WordNet-3.0.tar.gz to read"
        )

    c = commands.add_parser(
        "describe", help="the fields and the size of the collection"
    )
    source(c)
    c.set_defaults(handler=cmd_describe)

    c = commands.add_parser(
        "process",
        help="process the collection and write documents, vocabulary and manifest",
    )
    source(c)
    lexicon(c)
    c.add_argument(
        "--out", metavar="DIR", help=f"where to write; {PROCESSED} by default"
    )
    c.add_argument(
        "--keep-duplicates", action="store_true", help="process repeated articles too"
    )
    c.set_defaults(handler=cmd_process)

    c = commands.add_parser(
        "stats", help="tokens and types after each step, and the most frequent words"
    )
    source(c)
    lexicon(c)
    c.add_argument(
        "--top", type=int, default=15, help="how many frequent words to list"
    )
    c.set_defaults(handler=cmd_stats)

    c = commands.add_parser("show", help="one article through every step")
    source(c)
    lexicon(c)
    c.add_argument(
        "id", type=int, help="the id of the article, the first column of the CSV file"
    )
    c.add_argument("--field", choices=(*FIELDS, "all"), default="all")
    c.add_argument(
        "--chars", type=int, default=400, help="how much of the text to show"
    )
    c.set_defaults(handler=cmd_show)

    c = commands.add_parser(
        "check", help="a random sample, raw beside processed, for a check by hand"
    )
    source(c)
    lexicon(c)
    c.add_argument("-n", type=int, default=5, help="how many articles")
    c.add_argument("--seed", type=int, default=66)
    c.add_argument(
        "--chars", type=int, default=300, help="how much of the text to show"
    )
    c.add_argument(
        "--list",
        type=int,
        default=25,
        help="how many changed and unknown words to list",
    )
    c.set_defaults(handler=cmd_check)

    c = commands.add_parser("text", help="a text of your own through every step")
    lexicon(c)
    c.add_argument("words", nargs="+", help="the text, in one or more arguments")
    c.set_defaults(handler=cmd_text)

    c = commands.add_parser(
        "lemma", help="the lemma of each word, with every candidate morphy found"
    )
    lexicon(c)
    c.add_argument("words", nargs="+")
    c.set_defaults(handler=cmd_lemma)

    c = commands.add_parser(
        "demo", help="a scripted tour on the invented articles, without input"
    )
    c.set_defaults(handler=cmd_demo)
    return parser


def main(argv: Sequence[str] | None = None, out: TextIO | None = None) -> int:
    out = out or sys.stdout
    args = build_parser().parse_args(argv)
    ctx = Context(out, Style.for_stream(out, args.no_color))
    try:
        return args.handler(args, ctx)
    except (
        DatasetMissing,
        DatasetChanged,
        LookupError,
        ValueError,
        FileNotFoundError,
    ) as error:
        print(f"newsprep: {error}", file=sys.stderr)
        if isinstance(error, DatasetMissing):
            print(
                "  or try the invented articles of the work with --sample",
                file=sys.stderr,
            )
        return 2
