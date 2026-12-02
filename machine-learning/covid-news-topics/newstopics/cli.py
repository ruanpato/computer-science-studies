"""The terminal interface: python -m newstopics phrases | dictionary | choose | fit | topics | topic | ..."""

import argparse
import sys
import time
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import TextIO

import numpy as np

from newstopics import gibbs
from newstopics.choice import GRID, SEEDS, best, highest, standard_error, try_numbers
from newstopics.coherence import npmi_coherence, window_counts
from newstopics.documents import Collection, read_collection
from newstopics.labels import Label, labels_for, read_labels
from newstopics.model import (
    Corpus,
    Limits,
    Model,
    build,
    load,
    prepare,
    save,
    sizes,
    top_words,
    weeks,
)
from newstopics.others import match, nmf, variational_lda
from newstopics.paths import MODEL, PROCESSED, SAMPLE_MODEL, CollectionMissing
from newstopics.synthetic import (
    SAMPLE_GRID,
    SAMPLE_LIMITS,
    SAMPLE_SETTINGS,
    two_subjects,
)
from newstopics.terminal import Style, bar, table, wrap
from newstopics.topicmap import write_map

TOPICS = 60
SEED = SEEDS[0]
SAMPLE_TOPICS = 2
LABELLED = 10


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

    def progress(self, text: str) -> None:
        """A line that replaces itself, only where someone is looking at a terminal."""
        if self.style.enabled:
            print(f"\r{text}\033[K", end="", file=self.out, flush=True)

    def progress_done(self) -> None:
        if self.style.enabled:
            print("\r\033[K", end="", file=self.out, flush=True)


def collection_from(args: argparse.Namespace) -> Collection:
    if args.sample:
        return two_subjects()[0]
    return read_collection(Path(args.processed) if args.processed else PROCESSED)


def corpus_from(args: argparse.Namespace) -> Corpus:
    return prepare(collection_from(args), SAMPLE_LIMITS if args.sample else Limits())


def settings_from(
    args: argparse.Namespace, topics: int | None = None
) -> gibbs.Settings:
    chosen = topics or args.topics or (SAMPLE_TOPICS if args.sample else TOPICS)
    return gibbs.Settings(chosen, args.seed, **(SAMPLE_SETTINGS if args.sample else {}))


def folder_from(args: argparse.Namespace) -> Path:
    if args.model:
        return Path(args.model)
    return SAMPLE_MODEL if args.sample else MODEL


def model_from(args: argparse.Namespace) -> Model:
    """The model on disk. The one of the sample takes a second, so it is fitted when it is missing or old."""
    folder = folder_from(args)
    if args.sample and not args.model:
        digest = two_subjects()[0].digest
        if not (folder / "model.json").is_file() or load(folder).digest != digest:
            settings = gibbs.Settings(SAMPLE_TOPICS, SEED, **SAMPLE_SETTINGS)
            save(build(corpus_from(args), settings), folder)
    return load(folder)


def labels_of(model: Model) -> list[Label | None]:
    return labels_for(model.top(), read_labels())


def check_topic(model: Model, number: int) -> int:
    if not 1 <= number <= model.topics:
        raise LookupError(
            f"no topic {number}: the model has topics 1 to {model.topics}"
        )
    return number - 1


# phrases and dictionary -----------------------------------------------------------------------------


def cmd_phrases(args: argparse.Namespace, ctx: Context) -> int:
    corpus = corpus_from(args)
    joined = sum(len(p) for d in corpus.documents for p in d.parts)
    limits = corpus.limits
    ctx.title(f"Bigrams of {corpus.collection.name}")
    ctx.say(
        f"  {len(corpus.phrases):,} pairs occur at least {limits.phrase_count} times with an NPMI of at "
        f"least {limits.phrase_npmi:g}"
    )
    ctx.say(
        f"  joined, they take the collection from {corpus.collection.tokens:,} to {joined:,} tokens"
    )
    frequent = sorted(corpus.phrases, key=lambda p: (-p.count, p.token))[: args.top]
    ctx.lines(
        "  " + line
        for line in table(
            ("bigram", "occurrences", "NPMI"),
            [(p.token, p.count, f"{p.npmi:.3f}") for p in frequent],
            numeric=(1, 2),
        )
    )
    return 0


def cmd_dictionary(args: argparse.Namespace, ctx: Context) -> int:
    corpus = corpus_from(args)
    dictionary, matrix, limits = corpus.dictionary, corpus.matrix, corpus.limits
    lengths = matrix.sum(axis=1)
    ctx.title(f"Dictionary and document-word matrix of {corpus.collection.name}")
    ctx.lines(
        "  " + line
        for line in table(
            ("what", "count"),
            [
                ("documents", matrix.shape[0]),
                (
                    f"words in fewer than {limits.min_documents} documents",
                    dictionary.rare,
                ),
                (
                    f"words in more than {limits.max_share:.0%} of the documents",
                    len(dictionary.common),
                ),
                ("words of the dictionary", matrix.shape[1]),
                ("tokens counted", int(matrix.sum())),
                ("cells that are not zero", matrix.nnz),
                ("tokens of the shortest document", int(lengths.min())),
                ("tokens of the median document", int(np.median(lengths))),
                ("tokens of the longest document", int(lengths.max())),
            ],
            numeric=(1,),
        )
    )
    share = matrix.nnz / (matrix.shape[0] * matrix.shape[1])
    ctx.say(f"  {share:.1%} of the cells are not zero")
    if dictionary.common:
        ctx.say("  too common to tell topics apart:")
        ctx.lines(wrap(", ".join(w for w, _ in dictionary.common), indent="    "))
    return 0


# choose and fit -------------------------------------------------------------------------------------


def numbers(text: str) -> tuple[int, ...]:
    try:
        values = tuple(int(part) for part in text.split(","))
    except ValueError:
        raise argparse.ArgumentTypeError(
            f"{text!r} is not a list of numbers such as 10,20,30"
        ) from None
    if len(set(values)) != len(values):
        raise argparse.ArgumentTypeError(f"{text!r} repeats a number")
    return values


def cmd_choose(args: argparse.Namespace, ctx: Context) -> int:
    corpus = corpus_from(args)
    grid = args.grid or (SAMPLE_GRID if args.sample else GRID)
    started = time.perf_counter()
    candidates = try_numbers(
        corpus,
        grid,
        args.seeds,
        args.jobs,
        lambda done, all_: ctx.progress(f"{done} of {all_} models fitted"),
        **(SAMPLE_SETTINGS if args.sample else {}),
    )
    ctx.progress_done()
    chosen = best(candidates)
    ctx.title(f"Number of topics for {corpus.collection.name}")
    ctx.say(
        f"  coherence of the 10 words of each topic, mean over the topics and over the seeds "
        f"{', '.join(map(str, args.seeds))}"
    )
    low = min(c.mean for c in candidates)
    span = max(c.mean for c in candidates) - low
    rows = [
        (
            c.topics,
            f"{c.mean:.4f}",
            f"{c.spread:.4f}",
            f"{np.mean(c.umass):.3f}",
            c.smallest,
            c.largest,
            bar(round(1000 * (c.mean - low)), round(1000 * span), 24)
            + (" <- chosen" if c is chosen else ""),
        )
        for c in candidates
    ]
    ctx.lines(
        "  " + line
        for line in table(
            (
                "topics",
                "NPMI",
                "sd",
                "UMass",
                "smallest",
                "largest",
                "NPMI above the lowest",
            ),
            rows,
            numeric=(0, 1, 2, 3, 4, 5),
        )
    )
    ctx.say("  smallest and largest: documents of a topic, over the seeds")
    top = highest(candidates)
    ctx.say(
        f"  the highest NPMI is {top.mean:.4f}, at {top.topics} topics, with a standard error of "
        f"{standard_error(candidates):.4f}"
    )
    ctx.say(
        f"  chosen: {chosen.topics} topics, the fewest within one standard error of it"
    )
    ctx.say(
        f"  {len(grid) * len(args.seeds)} models in {time.perf_counter() - started:.0f} s"
    )
    return 0


def cmd_fit(args: argparse.Namespace, ctx: Context) -> int:
    corpus = corpus_from(args)
    settings = settings_from(args)
    started = time.perf_counter()
    model = build(
        corpus,
        settings,
        lambda s, value: ctx.progress(
            f"sweep {s} of {settings.sweeps}, log P = {value:,.0f}"
        ),
    )
    ctx.progress_done()
    folder = folder_from(args)
    save(model, folder)
    ctx.title(f"{settings.topics} topics of {corpus.collection.name}")
    ctx.say(
        f"  seed {settings.seed}, alpha {settings.alpha:g}, beta {settings.beta:g}, {settings.sweeps} sweeps, "
        f"the first {settings.burn_in} of them left as burn-in"
    )
    ctx.say(
        f"  {len(model.keys):,} documents, {len(model.words):,} words, "
        f"{int(corpus.matrix.sum()):,} tokens, {time.perf_counter() - started:.0f} s"
    )
    ctx.say("  log P(words, topics) along the chain, in thousands:")
    trace = model.trace
    picked = sorted({round(i * (len(trace) - 1) / 7) for i in range(8)})
    ctx.lines(
        "  " + line
        for line in table(
            ("sweep", "log P"),
            [(trace[i][0], f"{trace[i][1] / 1000:,.1f}") for i in picked],
            numeric=(0, 1),
        )
    )
    ctx.say(f"  written to {folder}")
    ctx.say()
    return topics_table(model, ctx, LABELLED)


# topics, topic, document and weeks ------------------------------------------------------------------


def topics_table(model: Model, ctx: Context, shown: int | None) -> int:
    labels = labels_of(model)
    count = min(shown or model.topics, model.topics)
    ctx.title(f"The {count} topics with most documents, of {model.topics}")
    largest = max(model.sizes)
    for t, words in enumerate(model.top()[:count]):
        n = model.sizes[t]
        label = labels[t]
        name = ctx.style.green(label.label) if label else ctx.style.dim("no label")
        ctx.say(
            f"  {ctx.style.bold(f'{t + 1:2}')}  {n:5,} documents  {ctx.style.cyan(bar(n, largest, 20).ljust(20))}"
            f"  NPMI {model.npmi[t]:6.3f}  {name}"
        )
        ctx.lines(wrap(", ".join(words), indent="      "))
    rest = sum(model.sizes[count:])
    if rest:
        ctx.say(f"  the other {model.topics - count} topics: {rest:,} documents")
    total = sum(model.sizes)
    ctx.say(
        f"  {total:,} documents in the topics, {len(model.keys):,} in the collection"
    )
    return 0 if total == len(model.keys) else 1


def cmd_topics(args: argparse.Namespace, ctx: Context) -> int:
    return topics_table(model_from(args), ctx, None if args.all else LABELLED)


def cmd_topic(args: argparse.Namespace, ctx: Context) -> int:
    model = model_from(args)
    t = check_topic(model, args.number)
    label = labels_of(model)[t]
    ctx.title(f"Topic {t + 1}: {label.label if label else 'no label'}")
    if label:
        ctx.lines(wrap(f"why this label: {label.why}"))
    n = model.sizes[t]
    ctx.say(
        f"  {n:,} documents ({n / len(model.keys):.1%}), NPMI {model.npmi[t]:.3f}, UMass {model.umass[t]:.3f}"
    )
    weight = dict(zip(model.words, model.topic_word[t], strict=True))
    frequent = model.top(args.words)[t]
    distinctive = model.relevant(t, 0.6, args.words)
    ctx.lines(
        "  " + line
        for line in table(
            ("most frequent", "weight", "most relevant (0.6)", "weight"),
            [
                (a, f"{weight[a]:.4f}", b, f"{weight[b]:.4f}")
                for a, b in zip(frequent, distinctive, strict=True)
            ],
            numeric=(1, 3),
        )
    )
    ctx.say("  documents with the largest share of the topic:")
    ctx.lines(
        "  " + line
        for line in table(
            ("id", "date", "share"),
            [
                (str(key), date[:10], f"{share:.1%}")
                for key, date, share in model.examples(t, args.documents)
            ],
            numeric=(0, 2),
        )
    )
    if not args.sample:
        ctx.say(
            "  to read one: ./run machine-learning/covid-news-preprocessing run show ID --field title"
        )
    return 0


def cmd_document(args: argparse.Namespace, ctx: Context) -> int:
    model = model_from(args)
    if args.id not in model.keys:
        raise LookupError(f"no document with the id {args.id} in the model")
    d = model.keys.index(args.id)
    shares = model.document_topic[d]
    labels = labels_of(model)
    tops = model.top(5)
    ctx.title(f"Document {args.id}, {model.dates[d][:10]}")
    for t in np.argsort(-shares, kind="stable"):
        if shares[t] < 0.02:
            break
        label = labels[t]
        ctx.say(
            f"  {shares[t]:6.1%}  {ctx.style.cyan(bar(round(1000 * shares[t]), 1000, 30).ljust(30))}  "
            f"topic {t + 1:2}  {label.label if label else ', '.join(tops[t])}"
        )
    ctx.say("  topics under 2% are not shown")
    return 0


def cmd_weeks(args: argparse.Namespace, ctx: Context) -> int:
    model = model_from(args)
    count = min(args.top, model.topics)
    labels = labels_of(model)
    rows = weeks(model.dates, model.document_topic)
    ctx.title("Mean share of each topic per week, in percent")
    ctx.lines(
        "  " + line
        for line in table(
            ("week of", "documents", *[f"T{t + 1}" for t in range(count)]),
            [
                (monday, n, *[f"{100 * share:.1f}" for share in shares[:count]])
                for monday, n, shares in rows
            ],
            numeric=range(1, count + 2),
        )
    )
    for t in range(count):
        peak = max(rows, key=lambda row: row[2][t])
        label = labels[t]
        name = label.label if label else ", ".join(model.top(4)[t])
        ctx.say(f"  T{t + 1:<2} highest in the week of {peak[0]}: {name}")
    counted = sum(n for _, n, _ in rows)
    if counted < len(model.keys):
        ctx.say(
            f"  {len(model.keys) - counted} documents of other years are not in the weeks"
        )
    return 0


# compare and map ------------------------------------------------------------------------------------


def cmd_compare(args: argparse.Namespace, ctx: Context) -> int:
    model = model_from(args)
    corpus = corpus_from(args)
    if corpus.collection.digest != model.digest:
        raise ValueError(
            "the model was fitted on another collection; fit it again with: python -m newstopics fit"
        )
    settings = gibbs.Settings(
        **{k: model.settings[k] for k in gibbs.Settings.__annotations__}
    )
    ours = (model.topic_word, model.document_topic)
    again = gibbs.Settings(**{**settings.__dict__, "seed": settings.seed + 1})
    second = gibbs.fit(corpus.matrix, again)
    runs = {
        "LDA, Gibbs (the model)": ours,
        f"LDA, Gibbs, seed {again.seed}": (second.topic_word, second.document_topic),
        "LDA, variational": variational_lda(
            corpus.matrix, settings.topics, settings.seed, settings.alpha, settings.beta
        ),
        "NMF of TF-IDF": nmf(corpus.matrix, settings.topics, settings.seed),
    }
    tops = {name: top_words(run[0], model.words) for name, run in runs.items()}
    counts = window_counts(
        corpus.documents, {w for t in tops.values() for words in t for w in words}
    )
    ctx.title(f"The same {settings.topics} topics by other ways")
    rows = []
    matches = {name: match(ours, run) for name, run in runs.items()}
    for name, run in runs.items():
        m = matches[name]
        n = sizes(run[1])
        rows.append(
            (
                name,
                f"{np.mean([npmi_coherence(t, counts) for t in tops[name]]):.4f}",
                int(n.min()),
                int(n.max()),
                f"{m.shared_words.mean():.1f}",
                f"{m.same_documents:.1%}",
                f"{m.adjusted_rand:.3f}",
            )
        )
    ctx.lines(
        "  " + line
        for line in table(
            ("fitted by", "NPMI", "smallest", "largest", "words", "documents", "ARI"),
            rows,
            numeric=(1, 2, 3, 4, 5, 6),
        )
    )
    ctx.lines(
        wrap(
            "Each topic of the model is paired with one topic of the other. words: of its 10, how many the pair "
            "shares, on average; documents: the share whose dominant topics are a pair; ARI: the adjusted Rand "
            "index of the two groupings of the documents."
        )
    )
    name = "NMF of TF-IDF"
    labels = labels_of(model)
    ctx.say()
    ctx.title("Each topic beside its pair in the NMF")
    for t in range(min(LABELLED, model.topics)):
        pair = tops[name][matches[name].pair[t]]
        label = labels[t]
        ctx.say(
            f"  {t + 1:2}  {matches[name].shared_words[t]:2} words in common"
            + (f"  {label.label}" if label else "")
        )
        ctx.lines(
            wrap(
                "LDA  " + ", ".join(tops["LDA, Gibbs (the model)"][t]), indent="      "
            )
        )
        ctx.lines(wrap("NMF  " + ", ".join(pair), indent="      "))
    return 0


def cmd_map(args: argparse.Namespace, ctx: Context) -> int:
    model = model_from(args)
    path = Path(args.out) if args.out else folder_from(args) / "topic-map.html"
    data = write_map(model, labels_of(model), path)
    ctx.title(f"Map of {len(data['topics'])} topics")
    ctx.say(
        f"  written to {path} ({path.stat().st_size:,} bytes); open it in a browser"
    )
    ctx.say(
        f"  the two directions keep {data['kept']:.0%} of the spread of the distances between topics"
    )
    ctx.say("  it holds words, numbers, weeks and labels, and no text of a document")
    return 0


def cmd_demo(args: argparse.Namespace, ctx: Context) -> int:
    from newstopics.demo import run

    return run(ctx.out, ctx.style)


# the parser -----------------------------------------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="newstopics",
        description="Find the topics of the CBC news collection about COVID-19, processed by newsprep.",
        epilog="--sample uses the Valley Courier, invented articles about a hot spring and a cheese rolling.",
    )
    parser.add_argument(
        "--no-color", action="store_true", help="no colours (also with NO_COLOR set)"
    )
    commands = parser.add_subparsers(dest="command", required=True, metavar="command")

    def add(name: str, handler, text: str, reads: bool = True, model: bool = False):
        c = commands.add_parser(name, help=text)
        c.set_defaults(handler=handler)
        c.add_argument("--sample", action="store_true", help="the invented articles")
        if reads:
            c.add_argument(
                "--processed", metavar="DIR", help="another folder written by newsprep"
            )
        if model:
            c.add_argument(
                "--model",
                metavar="DIR",
                help="the folder of the model, instead of data/",
            )
        return c

    c = add("phrases", cmd_phrases, "the bigrams that become one token")
    c.add_argument("--top", type=int, default=15, help="how many to list")

    add("dictionary", cmd_dictionary, "the dictionary and the document-word matrix")

    c = add(
        "choose", cmd_choose, "the number of topics, by the coherence of their words"
    )
    c.add_argument(
        "--grid", type=numbers, help=f"numbers of topics, {','.join(map(str, GRID))}"
    )
    c.add_argument("--seeds", type=numbers, default=SEEDS, help="seeds, 102,103,104")
    c.add_argument("--jobs", type=int, default=1, help="models fitted at a time")

    c = add("fit", cmd_fit, "fit the topics and write the model", model=True)
    c.add_argument("-k", "--topics", type=int, help=f"how many topics, {TOPICS}")
    c.add_argument("--seed", type=int, default=SEED)

    c = add(
        "topics", cmd_topics, "the largest topics, their words and labels", False, True
    )
    c.add_argument("--all", action="store_true", help="every topic, not only ten")

    c = add("topic", cmd_topic, "one topic: words, documents, label", False, True)
    c.add_argument("number", type=int)
    c.add_argument("--words", type=int, default=20)
    c.add_argument("--documents", type=int, default=10)

    c = add("document", cmd_document, "the topics of one document", False, True)
    c.add_argument("id", type=int)

    c = add("weeks", cmd_weeks, "the share of the topics per week", False, True)
    c.add_argument("--top", type=int, default=LABELLED, help="how many topics")

    add(
        "compare", cmd_compare, "the same topics by NMF and by scikit-learn", model=True
    )

    c = add("map", cmd_map, "write the interactive map, an HTML file", False, True)
    c.add_argument("--out", metavar="FILE")

    c = commands.add_parser("demo", help="a scripted tour, without input")
    c.set_defaults(handler=cmd_demo)
    return parser


def main(argv: Sequence[str] | None = None, out: TextIO | None = None) -> int:
    out = out or sys.stdout
    args = build_parser().parse_args(argv)
    ctx = Context(out, Style.for_stream(out, args.no_color))
    try:
        return args.handler(args, ctx)
    except (CollectionMissing, LookupError, ValueError, OSError) as error:
        print(f"newstopics: {error}", file=sys.stderr)
        if isinstance(error, (CollectionMissing, FileNotFoundError)):
            print("  or try the invented articles with --sample", file=sys.stderr)
        return 2
