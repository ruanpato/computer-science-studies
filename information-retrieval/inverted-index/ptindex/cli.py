"""The command line of the index."""

import argparse
import sys
import time
from collections.abc import Sequence
from contextlib import suppress
from pathlib import Path
from typing import TextIO

from ptindex import paths, stats, storage
from ptindex.analysis import Analyzer, Query, read_analyzer
from ptindex.check import check
from ptindex.codes import CODECS
from ptindex.collection import CollectionError, Document, read_documents
from ptindex.compare import NltkMissing, compare
from ptindex.index import FIELD_GAP, Index, IndexBuilder
from ptindex.query import EmptyQuery, Match, analysed_texts, lookup
from ptindex.rslp import RuleError, Stemmer, read_rules
from ptindex.terminal import Style, table
from ptindex.text import fold_accents, normalize, tokenize

EXAMPLES = """examples:
  python -m ptindex analyse "Comprá-los-ão sem licitação?"
  python -m ptindex stem licitações municipalmente
  python -m ptindex build
  python -m ptindex lookup licitacao
  python -m ptindex lookup "restos a pagar" --show 2
  python -m ptindex lookup capivaras --sample
"""

ERRORS = (
    paths.DatasetMissing,
    paths.DatasetChanged,
    storage.StorageError,
    CollectionError,
    EmptyQuery,
    NltkMissing,
    RuleError,
    OSError,
)


def source(sample: bool, dataset: paths.Dataset, sample_path: Path) -> Path:
    return sample_path if sample else paths.checked(dataset)


def rules_path(sample: bool) -> Path:
    return source(sample, paths.RULES, paths.SAMPLE_RULES)


def stopwords_path(sample: bool) -> Path:
    return source(sample, paths.STOPWORDS, paths.SAMPLE_STOPWORDS)


def collection_path(sample: bool) -> Path:
    return source(sample, paths.COLLECTION, paths.SAMPLE_COLLECTION)


def analyzer_of(sample: bool) -> Analyzer:
    return read_analyzer(rules_path(sample), stopwords_path(sample))


def build_index(
    analyzer: Analyzer, documents: Sequence[Document], field: str, codec: str = "vbyte"
) -> Index:
    builder = IndexBuilder(analyzer, field)
    for document in documents:
        builder.add(document.key, document.texts(field))
    return builder.finish(codec)


def sample_index() -> Index:
    """The index of the invented gazette, made in memory."""
    return build_index(
        analyzer_of(True), list(read_documents(paths.SAMPLE_COLLECTION)), "both"
    )


def open_index(args: argparse.Namespace) -> Index:
    return sample_index() if args.sample else storage.load(args.index)


def plural(count: int, noun: str) -> str:
    return f"{count:,} {noun}" + ("" if count == 1 else "s")


def cmd_describe(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    path = collection_path(args.sample)
    documents = list(read_documents(path))
    print(style.bold(f"{path.name}: {plural(len(documents), 'document')}"), file=out)
    rows = []
    for field in ("statement", "excerpt"):
        texts = [getattr(document, field) for document in documents]
        lengths = sorted(map(len, texts))
        rows.append(
            (
                field,
                len(set(texts)),
                sum(lengths),
                lengths[len(lengths) // 2],
                lengths[-1],
            )
        )
    header = ("field", "distinct", "characters", "median", "longest")
    print("\n".join(table(header, rows, (1, 2, 3, 4))), file=out)
    print(file=out)
    written = stats.written_pieces(
        text for document in documents for text in document.texts(args.field)
    )
    steps, words = stats.vocabulary_steps(written, analyzer_of(args.sample))
    print(style.bold(f"The vocabulary after each step, field: {args.field}"), file=out)
    print("\n".join(table(("step", "tokens", "distinct"), steps, (1, 2))), file=out)
    print(file=out)
    frequencies = sorted(words.values(), reverse=True)
    line = stats.fit_zipf(frequencies)
    print(style.bold("Zipf's law, on the tokens in lower case"), file=out)
    print(
        f"frequency against rank, logarithmic axes; * the collection, . the line "
        f"{line.scale:,.0f} / rank^{line.exponent:.2f}",
        file=out,
    )
    print("\n".join(stats.zipf_plot(frequencies, line)), file=out)
    return 0


def cmd_analyse(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    text = " ".join(args.text)
    analyzer = analyzer_of(args.sample)
    normal = normalize(text)
    rows = []
    for position, (token, term, reason) in enumerate(analyzer.analyse(text)):
        rows.append(
            (position, normal[token.start : token.end], token.text, term or "", reason)
        )
    header = ("position", "written", "token", "term", "not indexed")
    print("\n".join(table(header, rows, (0,))), file=out)
    return 0


def cmd_stem(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    stemmer = Stemmer(read_rules(rules_path(args.sample)))
    for written in args.words:
        for token in tokenize(normalize(written)):
            print(style.bold(token.text), file=out)
            rows = []
            for step, rule, after in stemmer.trace(token.text):
                if rule:
                    what = f'-{rule.suffix} -> "{rule.replacement}", stem of {rule.min_stem} or more'
                else:
                    what = "" if step == "Accents" else "no rule fits"
                rows.append((step, what, after))
            lines = table(("step", "rule", "word after it"), rows)
            print("\n".join(f"  {line}" for line in lines), file=out)
    return 0


def cmd_build(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    collection = collection_path(args.sample)
    rules, stopwords = rules_path(args.sample), stopwords_path(args.sample)
    folder = args.out or (
        paths.WORK / "build" / "sample-index" if args.sample else paths.INDEX
    )
    started = time.perf_counter()
    builder = IndexBuilder(read_analyzer(rules, stopwords), args.field)
    for document in read_documents(collection):
        builder.add(document.key, document.texts(args.field))
    index = builder.finish(args.codec)
    manifest = storage.save(
        index,
        folder,
        rules,
        stopwords,
        {"file": collection.name, "sha256": paths.sha256_of(collection)},
    )
    seconds = time.perf_counter() - started
    print(
        style.bold(f"Index written to {paths.shown(folder)} in {seconds:.1f} s"),
        file=out,
    )
    counts = manifest["counts"]
    print(
        f"{counts['documents']:,} documents, {counts['terms']:,} terms, {counts['postings']:,} postings, "
        f"{counts['positions']:,} positions",
        file=out,
    )
    rows = [(name, entry["bytes"]) for name, entry in manifest["files"].items()]
    print("\n".join(table(("file", "bytes"), rows, (1,))), file=out)
    return 0


def describe_query(query: Query) -> str:
    words = " ".join(
        f"+{offset}:{term}" if offset else term for offset, term in query.terms
    )
    kind = "phrase" if len(query.terms) > 1 else "word"
    parts = [f"{kind}: {words}"]
    parts += [f'"{typed}" read as "{word}"' for typed, word in query.restored]
    if query.ignored:
        parts.append("not indexed: " + ", ".join(query.ignored))
    return "; ".join(parts)


def snippets(
    index: Index,
    document: Document,
    match: Match,
    query: Query,
    style: Style,
    limit: int = 2,
    around: int = 50,
) -> list[str]:
    """The passages of a document where the query matches, with the words of the query marked."""
    lines = []
    base = 0
    offsets = [offset for offset, _ in query.terms]
    for text in map(normalize, document.texts(index.field)):
        tokens = tokenize(text)
        for start in match.positions:
            if not base <= start < base + len(tokens) or len(lines) == limit:
                continue
            marked = [tokens[start - base + offset] for offset in offsets]
            first, last = marked[0].start, marked[-1].end
            left, right = max(0, first - around), min(len(text), last + around)
            passage, at = "", left
            for token in marked:
                passage += text[at : token.start]
                found = text[token.start : token.end]
                passage += style.yellow(found) if style.enabled else f"[{found}]"
                at = token.end
            passage += text[at:right]
            lines.append(
                ("..." if left else "") + passage + ("..." if right < len(text) else "")
            )
        base += len(tokens) + FIELD_GAP
    return lines


def cmd_lookup(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    index = open_index(args)
    started = time.perf_counter()
    query, matches = lookup(index, " ".join(args.query))
    milliseconds = 1000 * (time.perf_counter() - started)
    print(describe_query(query), file=out)
    occurrences = sum(len(match.positions) for match in matches)
    if not matches:
        print(
            "no document has it; try fewer words, or python -m ptindex analyse to see the terms",
            file=out,
        )
        return 0
    timing = "" if args.sample else f", in {milliseconds:.1f} ms"
    print(
        style.bold(
            f"{plural(len(matches), 'document')}, {plural(occurrences, 'occurrence')}{timing}"
        ),
        file=out,
    )
    rows = []
    for match in matches[: args.limit]:
        places = ", ".join(map(str, match.positions[:8]))
        if len(match.positions) > 8:
            places += ", ..."
        rows.append((index.keys[match.doc], len(match.positions), places))
    print("\n".join(table(("document", "times", "positions"), rows, (1,))), file=out)
    if len(matches) > args.limit:
        print(
            f"... {len(matches) - args.limit:,} more; --limit N shows more of them",
            file=out,
        )
    if args.show:
        wanted = {index.keys[match.doc]: match for match in matches[: args.show]}
        for document in read_documents(collection_path(args.sample)):
            if document.key in wanted:
                print(file=out)
                print(style.cyan(document.key), file=out)
                match = wanted.pop(document.key)
                for line in snippets(index, document, match, query, style):
                    print(f"  {line}", file=out)
            if not wanted:
                break
    return 0


def cmd_postings(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    index = open_index(args)
    query = index.analyzer.query(args.word, index.accents)
    if not query.terms:
        raise EmptyQuery(args.word)
    term = query.terms[0].term
    info = index.terms.get(term)
    if info is None:
        print(f"{describe_query(query)}; the index has no such term", file=out)
        return 0
    print(
        style.bold(f"{term}: in {plural(info.df, 'document')}, {info.cf:,} times"),
        file=out,
    )
    rows = []
    previous = -1
    for number, (doc, positions) in enumerate(index.positional(term)):
        if number == args.limit:
            break
        gaps = [b - a for a, b in zip([-1, *positions], positions, strict=False)]
        encoded = index.codec.encode([doc - previous, len(positions)])
        rows.append(
            (
                index.keys[doc],
                doc,
                doc - previous,
                len(positions),
                encoded.hex(" "),
                " ".join(map(str, positions[:6]))
                + (" ..." if len(positions) > 6 else ""),
                " ".join(map(str, gaps[:6])) + (" ..." if len(positions) > 6 else ""),
            )
        )
        previous = doc
    header = (
        "document",
        "number",
        "gap",
        "tf",
        index.codec_name,
        "positions",
        "their gaps",
    )
    print("\n".join(table(header, rows, (1, 2, 3))), file=out)
    return 0


def cmd_stats(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    index = open_index(args)
    print(
        f"{len(index):,} documents, {len(index.terms):,} terms, {index.occurrences:,} indexed tokens, "
        f"{index.occurrences / len(index):.1f} per document",
        file=out,
    )
    print(file=out)
    print(style.bold("Posting lists by their length in documents"), file=out)
    rows = stats.list_lengths(index)
    print("\n".join(table(("documents", "terms", "postings"), rows, (1, 2))), file=out)
    print(file=out)
    print(style.bold(f"The {args.top} terms in most documents"), file=out)
    top = sorted(index.terms.items(), key=lambda item: (-item[1].df, item[0]))
    rows = [
        (term, info.df, f"{100 * info.df / len(index):.1f}%", info.cf)
        for term, info in top[: args.top]
    ]
    print(
        "\n".join(table(("term", "documents", "", "times"), rows, (1, 2, 3))), file=out
    )
    print(file=out)
    print(style.bold("The lists in each code, in bytes"), file=out)
    sizes = stats.sizes(index)
    rows = [
        (
            size.codec,
            size.postings,
            size.positions,
            size.total,
            f"{100 * size.total / sizes[0].total:.1f}%",
        )
        for size in sizes
    ]
    header = ("code", "postings", "positions", "both", "of raw")
    print("\n".join(table(header, rows, (1, 2, 3, 4))), file=out)
    return 0


def cmd_compare(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    steps = read_rules(rules_path(args.sample))
    texts = (
        text
        for document in read_documents(collection_path(args.sample))
        for text in document.texts(args.field)
    )
    _, words = stats.vocabulary_steps(stats.written_pieces(texts), Analyzer())
    vocabulary = sorted(word for word in words if word.isalpha())
    result = compare(steps, vocabulary)
    print(
        f"{result.words:,} distinct words of the collection, the same rules in both programs",
        file=out,
    )
    print(
        f"rules read as NLTK reads them: {plural(len(result.same_reading), 'difference')}",
        file=out,
    )
    print(
        f"rules read as their file says: {plural(len(result.file_reading), 'difference')}, accents aside",
        file=out,
    )
    common = sorted(result.file_reading, key=lambda d: (-words[d[0]], d[0]))
    if common:
        print(file=out)
        rows = [
            (word, words[word], ours, fold_accents(theirs))
            for word, ours, theirs in common[: args.top]
        ]
        header = ("word", "times", "this work", "NLTK")
        print("\n".join(table(header, rows, (1,))), file=out)
    return 1 if result.same_reading else 0


def cmd_check(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    index = open_index(args)
    documents = read_documents(collection_path(args.sample))
    texts = analysed_texts(
        index.analyzer, (document.texts(index.field) for document in documents)
    )
    result = check(index, texts, args.queries, args.seed)
    print(
        f"{result.words} words and {result.phrases} phrases against a linear scan of {len(texts):,} documents: "
        f"{result.with_matches} with matches, {plural(result.matches, 'occurrence')}",
        file=out,
    )
    for terms in result.differences[:10]:
        print(style.red(f"DIFFERENT: {terms}"), file=out)
    if not result.differences:
        print(style.green("the same documents and positions in every query"), file=out)
    return 1 if result.differences else 0


def cmd_demo(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    from ptindex import demo

    return demo.run(out, style)


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(
        prog="python -m ptindex",
        description="Text analysis for Portuguese and a positional inverted index.",
        epilog=EXAMPLES,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    root.add_argument("--no-color", action="store_true", help="no colours")
    commands = root.add_subparsers(dest="command", required=True, metavar="command")

    def add(name: str, run, text: str, index: bool = False) -> argparse.ArgumentParser:
        command = commands.add_parser(name, help=text, description=text)
        command.set_defaults(run=run)
        command.add_argument(
            "--sample",
            action="store_true",
            help="use the invented gazette, the few rules and the stopwords of samples/",
        )
        if index:
            command.add_argument(
                "--index",
                type=Path,
                default=paths.INDEX,
                metavar="DIR",
                help="the folder of the index (default: data/juristcu-index)",
            )
        return command

    def add_field(command: argparse.ArgumentParser) -> None:
        command.add_argument(
            "--field",
            choices=("statement", "excerpt", "both"),
            default="both",
            help="the text of each document to read (default: both)",
        )

    command = add(
        "describe",
        cmd_describe,
        "the collection, its vocabulary after each step and Zipf's law",
    )
    add_field(command)
    command = add("analyse", cmd_analyse, "the tokens and terms of a text")
    command.add_argument("text", nargs="+")
    command = add("stem", cmd_stem, "the rules RSLP applies to a word")
    command.add_argument("words", nargs="+", metavar="word")
    command = add(
        "build", cmd_build, "index the collection and write the index to disk"
    )
    add_field(command)
    command.add_argument("--codec", choices=sorted(CODECS), default="vbyte")
    command.add_argument("--out", type=Path, metavar="DIR", help="the folder to write")
    command = add(
        "lookup", cmd_lookup, "the documents with a word or a phrase", index=True
    )
    command.add_argument("query", nargs="+", help="one word, or several for a phrase")
    command.add_argument("--limit", type=int, default=10, help="documents to list")
    command.add_argument(
        "--show", type=int, default=0, metavar="N", help="show passages of the first N"
    )
    command = add(
        "postings",
        cmd_postings,
        "the posting list of a word, with its gaps",
        index=True,
    )
    command.add_argument("word")
    command.add_argument("--limit", type=int, default=10, help="documents to list")
    command = add(
        "stats",
        cmd_stats,
        "lengths of the lists, commonest terms and codes",
        index=True,
    )
    command.add_argument("--top", type=int, default=10, help="terms to list")
    command = add("compare", cmd_compare, "the stemmer against NLTK's on every word")
    add_field(command)
    command.add_argument("--top", type=int, default=10, help="differences to list")
    command = add(
        "check", cmd_check, "random queries against a linear scan", index=True
    )
    command.add_argument("--queries", type=int, default=100)
    command.add_argument("--seed", type=int, default=105)
    command = commands.add_parser("demo", help="a scripted session, without input")
    command.set_defaults(run=cmd_demo)
    return root


def main(argv: Sequence[str] | None = None, out: TextIO | None = None) -> int:
    out = out or sys.stdout
    args = parser().parse_args(argv)
    style = Style.for_stream(out, args.no_color)
    try:
        return args.run(args, out, style)
    except BrokenPipeError:
        with suppress(OSError):
            sys.stdout.close()
        return 0
    except ERRORS as error:
        print(f"ptindex: {error}", file=sys.stderr)
        return 2
