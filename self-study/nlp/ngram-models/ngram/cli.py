"""The terminal interface: python -m ngram compare | generate | suggest | counts | demo."""

import argparse
import math
import os
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import TextIO

from ngram.counts import NgramCounts, Vocabulary
from ngram.evaluate import Row, Split, compare, split, token_count
from ngram.generate import detokenize, generate, suggest
from ngram.models import METHODS, build
from ngram.text import letters, read_sentences, tokenize

WORK = Path(__file__).resolve().parent.parent
ROOT = WORK.parent.parent.parent
CORPUS = ROOT / "data" / "ud-portuguese-bosque" / "pt_bosque-ud-train.conllu"
SAMPLE = WORK / "samples" / "vila-marreca.txt"
FETCH = "uv run tools/fetch_dataset.py ud-portuguese-bosque"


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


class CorpusMissing(Exception):
    pass


def load(args: argparse.Namespace) -> tuple[str, list[list[str]]]:
    """The name and the tokenised sentences of the text chosen by --sample or --corpus."""
    path = (
        SAMPLE
        if args.sample
        else Path(args.corpus or os.environ.get("NGRAM_CORPUS") or CORPUS)
    )
    if not path.is_file():
        raise CorpusMissing(str(path))
    sentences = read_sentences(path)
    if args.unit == "letters":
        sentences = [letters(sentence) for sentence in sentences]
    name = (
        "the sample text of Vila Marreca" if args.sample else f"the corpus {path.name}"
    )
    return name, sentences


def format_perplexity(value: float) -> str:
    return "inf" if math.isinf(value) else f"{value:,.1f}"


def split_report(name: str, data: Split, vocab: Vocabulary) -> list[str]:
    lines = [f"Text: {name}"]
    for part, sentences in (
        ("training", data.train),
        ("validation", data.validation),
        ("test", data.test),
    ):
        lines.append(
            f"  {part:<11}{len(sentences):>8,} sentences{token_count(sentences):>10,} tokens"
        )
    lines.append(f"  vocabulary {len(vocab):>8,} targets (with </s> and <unk>)")
    return lines


def table(rows: list[Row], style: Style) -> list[str]:
    lines = [
        style.bold(
            f"{'order':>5}  {'method':<16}{'chosen':<11}{'validation':>12}{'test':>12}"
        )
    ]
    for order in sorted({row.order for row in rows}):
        group = [row for row in rows if row.order == order]
        best = min(row.test for row in group)
        for row in group:
            test = f"{format_perplexity(row.test):>12}"
            if row.test == best:
                test = style.green(test)
            lines.append(
                f"{row.order:>5}  {row.method:<16}{row.parameter:<11}"
                f"{format_perplexity(row.validation):>12}{test}"
            )
    return lines


def model_from(args: argparse.Namespace, sentences: list[list[str]]):
    data = split(sentences, args.seed)
    vocab = Vocabulary.from_sentences(data.train, args.min_count)
    counts = NgramCounts(data.train, args.order, vocab)
    return build(args.method, counts, args.parameter)


def cmd_compare(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    name, sentences = load(args)
    data = split(sentences, args.seed)
    vocab, rows = compare(data, args.orders, args.min_count)
    print("\n".join(split_report(name, data, vocab)), file=out)
    print(file=out)
    print("\n".join(table(rows, style)), file=out)
    print(file=out)
    print(
        style.dim(
            "Perplexity per token; k and d were chosen on the validation part. Lower is better."
        ),
        file=out,
    )
    return 0


def cmd_generate(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    _, sentences = load(args)
    model = model_from(args, sentences)
    joiner = "" if args.unit == "letters" else None
    for i, words in enumerate(
        generate(model, args.seed, args.count, args.max_words), 1
    ):
        text = "".join(words).replace("_", " ") if joiner == "" else detokenize(words)
        print(f"{style.dim(f'{i:>2}.')} {text}", file=out)
    return 0


def suggestion_line(model, words: list[str], top: int) -> str:
    pairs = suggest(model, words, top)
    return "   ".join(
        f"{word if word != '</s>' else '(end)'} {p:.3f}" for word, p in pairs
    )


def cmd_suggest(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    _, sentences = load(args)
    model = model_from(args, sentences)
    if args.words:
        print(
            suggestion_line(model, tokenize(" ".join(args.words)), args.top), file=out
        )
        return 0
    interactive = sys.stdin.isatty()
    if interactive:
        print(
            style.dim(
                f"{model.name}, order {model.order}. Type the start of a sentence; an empty line ends."
            ),
            file=out,
        )
    while True:
        if interactive:
            print(style.bold("> "), end="", file=out, flush=True)
        line = sys.stdin.readline()
        if not line or not line.strip():
            return 0
        words = tokenize(line)
        if not interactive:
            print(f"> {line.strip()}", file=out)
        print(f"  {suggestion_line(model, words, args.top)}", file=out)


def cmd_counts(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    _, sentences = load(args)
    data = split(sentences, args.seed)
    vocab = Vocabulary.from_sentences(data.train, args.min_count)
    counts = NgramCounts(data.train, args.order, vocab)
    grams = counts.ngrams[args.order]
    total = sum(grams.values())
    print(
        style.bold(
            f"The {args.top} most frequent {args.order}-grams of the training part"
        ),
        file=out,
    )
    for gram, count in grams.most_common(args.top):
        print(f"  {' '.join(gram):<40}{count:>9,}{count / total:>10.4%}", file=out)
    return 0


def cmd_demo(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    from ngram.demo import play

    return play(out, style, sample=args.sample)


def parse(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python -m ngram",
        description="N-gram language models with Laplace and Kneser-Ney smoothing.",
        epilog=f"The corpus is fetched once, from the root of the repository, with: {FETCH}",
    )
    parser.add_argument("--no-color", action="store_true", help="print without colours")
    commands = parser.add_subparsers(dest="command")

    def text_options(command: argparse.ArgumentParser) -> None:
        source = command.add_mutually_exclusive_group()
        source.add_argument(
            "--sample", action="store_true", help="use the sample text of the work"
        )
        source.add_argument("--corpus", help="a .conllu file or a plain text file")
        command.add_argument("--unit", choices=("words", "letters"), default="words")
        command.add_argument(
            "--seed", type=int, default=73, help="the seed of the split"
        )
        command.add_argument(
            "--min-count", type=int, default=2, help="rarer words are read as <unk>"
        )

    def model_options(command: argparse.ArgumentParser) -> None:
        command.add_argument("--order", type=int, default=3)
        command.add_argument("--method", choices=METHODS, default="kn")
        command.add_argument(
            "--parameter", type=float, help="k of add-k or d of Kneser-Ney"
        )

    compare_command = commands.add_parser(
        "compare", help="perplexity per order and method on held-out text"
    )
    text_options(compare_command)
    compare_command.add_argument("--orders", type=int, nargs="+", default=[1, 2, 3])

    generate_command = commands.add_parser(
        "generate", help="sentences sampled with a seed"
    )
    text_options(generate_command)
    model_options(generate_command)
    generate_command.add_argument("--count", type=int, default=3)
    generate_command.add_argument("--max-words", type=int, default=40)

    suggest_command = commands.add_parser("suggest", help="the most likely next words")
    text_options(suggest_command)
    model_options(suggest_command)
    suggest_command.add_argument("--top", type=int, default=5)
    suggest_command.add_argument("words", nargs="*", help="the start of a sentence")

    counts_command = commands.add_parser("counts", help="the most frequent n-grams")
    text_options(counts_command)
    counts_command.add_argument("--order", type=int, default=2)
    counts_command.add_argument("--top", type=int, default=10)

    demo_command = commands.add_parser(
        "demo", help="a scripted session that checks each step"
    )
    demo_command.add_argument(
        "--sample", action="store_true", help="use the sample text only"
    )

    # Without a command, the arguments belong to suggest: python -m ngram --sample o pato.
    if not any(arg in commands.choices for arg in argv) and not {"-h", "--help"} & set(
        argv
    ):
        globals_ = [arg for arg in argv if arg == "--no-color"]
        argv = [*globals_, "suggest", *(arg for arg in argv if arg != "--no-color")]
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None, out: TextIO = sys.stdout) -> int:
    args = parse(sys.argv[1:] if argv is None else argv)
    style = Style(not args.no_color and not os.environ.get("NO_COLOR") and out.isatty())
    command = {
        "compare": cmd_compare,
        "generate": cmd_generate,
        "suggest": cmd_suggest,
        "counts": cmd_counts,
        "demo": cmd_demo,
    }[args.command]
    try:
        return command(args, out, style)
    except CorpusMissing as missing:
        print(
            style.red(f"error: the corpus is not at {missing}.")
            + f"\n  Fetch it from the root of the repository with: {FETCH}"
            + "\n  or add --sample to use the sample text of this work.",
            file=sys.stderr,
        )
        return 2
    except ValueError as error:
        print(style.red(f"error: {error}"), file=sys.stderr)
        return 2
