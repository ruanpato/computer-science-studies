"""The terminal interface: python -m bpe show | explain | sizes | units | reference | time | train | encode |
decode | demo."""

import argparse
import os
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import TextIO

from bpe.corpus import (
    FETCH,
    CorpusMissing,
    Parts,
    load_sample,
    load_treebank,
    read_texts,
)
from bpe.evaluate import by_size, by_unit, timings
from bpe.pieces import count_pieces
from bpe.render import (
    Style,
    explain_lines,
    reference_table,
    show_lines,
    size_table,
    time_table,
    unit_table,
)
from bpe.storage import load, save
from bpe.tokenizer import Tokenizer
from bpe.train import BYTES, train

SIZE = 4096
SIZES = [257, 512, 1024, 2048, 4096, 8192]
SAMPLE_SIZES = [257, 300, 350, 400, 500, 600]


def learn(texts: Sequence[str], size: int) -> Tokenizer:
    """A tokenizer of `size` ids, or fewer when no pair is left that occurs twice."""
    merges = size - BYTES - 1
    if merges < 0:
        raise ValueError(
            f"the vocabulary needs at least {BYTES + 1} ids: the bytes and the end of text"
        )
    return Tokenizer(train(count_pieces(texts), merges))


def corpus(args: argparse.Namespace) -> Parts:
    return load_sample() if args.sample else load_treebank()


def tokenizer_of(args: argparse.Namespace) -> Tokenizer:
    if args.model:
        return load(Path(args.model))
    return learn(corpus(args).train, args.size)


def read_input(words: Sequence[str]) -> str:
    """The arguments as one text, or the standard input as it is, with its line ends."""
    if words:
        return " ".join(words)
    stream = getattr(sys.stdin, "buffer", None)
    return stream.read().decode("utf-8") if stream else sys.stdin.read()


def cmd_show(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    tokenizer = tokenizer_of(args)
    if args.text:
        print("\n".join(show_lines(tokenizer, " ".join(args.text), style)), file=out)
        return 0
    interactive = sys.stdin.isatty()
    if interactive:
        print(
            style.dim(
                f"A vocabulary of {tokenizer.size:,} ids. Type a sentence; an empty line ends."
            ),
            file=out,
        )
    while True:
        if interactive:
            print(style.bold("> "), end="", file=out, flush=True)
        line = sys.stdin.readline().rstrip("\r\n")
        if not line.strip():
            return 0
        print("\n".join(show_lines(tokenizer, line, style)), file=out)


def cmd_explain(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    lines, _ = explain_lines(" ".join(args.text), args.merges, style)
    print("\n".join(lines), file=out)
    return 0


def heading(parts: Parts, out: TextIO) -> None:
    print(f"Text: {parts.name}", file=out)
    for name, texts in (("training", parts.train), ("test", parts.test)):
        words = sum(len(text.split()) for text in texts)
        size = sum(len(text.encode("utf-8")) for text in texts)
        print(
            f"  {name:<9}{len(texts):>7,} sentences{words:>10,} words{size:>12,} bytes",
            file=out,
        )
    print(file=out)


def cmd_sizes(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    parts = corpus(args)
    sizes = args.sizes or (SAMPLE_SIZES if args.sample else SIZES)
    tokenizer = learn(parts.train, max(sizes))
    heading(parts, out)
    rows = by_size(tokenizer, [*sizes, tokenizer.size], parts.test)
    print("\n".join(size_table(rows, style)), file=out)
    if tokenizer.size < max(sizes):
        print(
            style.dim(
                f"At {tokenizer.size:,} ids no pair of the training text occurs twice: the larger sizes do not exist."
            ),
            file=out,
        )
    return 0


def cmd_units(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    parts = corpus(args)
    heading(parts, out)
    rows = by_unit(learn(parts.train, args.size), parts.train, parts.test)
    print("\n".join(unit_table(rows, style)), file=out)
    return 0


def cmd_reference(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    from bpe.reference import compare_all, load_reference

    library = load_reference()["library"]
    rows = compare_all()
    print(f"{library['name']} {library['version']}, results saved once", file=out)
    print("\n".join(reference_table(rows, style)), file=out)
    if len(rows) == 1:
        print(style.dim(f"The treebank is not fetched: {FETCH}"), file=out)
    return 0 if all(row.same_order for row in rows) else 1


def cmd_time(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    parts = corpus(args)
    rows = timings(parts.train, args.size, args.few)
    print("\n".join(time_table(rows, args.size, args.few, style)), file=out)
    return 0


def cmd_train(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    if args.corpus:
        texts = [text for name in args.corpus for text in read_texts(Path(name))]
    else:
        texts = corpus(args).train
    tokenizer = learn(texts, args.size)
    save(tokenizer, Path(args.out))
    print(
        f"{args.out}: {len(tokenizer.merges):,} merges, {tokenizer.size:,} ids",
        file=out,
    )
    return 0


def cmd_encode(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    ids = tokenizer_of(args).encode(read_input(args.text), special=args.special)
    print(" ".join(map(str, ids)), file=out)
    return 0


def cmd_decode(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    words = args.ids or read_input([]).split()
    try:
        ids = [int(word) for word in words]
    except ValueError:
        raise ValueError(
            "decode takes ids: whole numbers separated by spaces"
        ) from None
    out.write(tokenizer_of(args).decode(ids))
    if out.isatty():
        out.write("\n")
    return 0


def cmd_demo(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    from bpe.demo import play

    return play(out, style, args.sample)


COMMANDS = {
    "show": cmd_show,
    "explain": cmd_explain,
    "sizes": cmd_sizes,
    "units": cmd_units,
    "reference": cmd_reference,
    "time": cmd_time,
    "train": cmd_train,
    "encode": cmd_encode,
    "decode": cmd_decode,
    "demo": cmd_demo,
}


def parse(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python -m bpe",
        description="A byte-pair encoding tokenizer: learn the merges, encode, decode and look at the tokens.",
        epilog=f"The corpus is fetched once, from the root of the repository, with: {FETCH}",
    )
    parser.add_argument("--no-color", action="store_true", help="print without colours")
    commands = parser.add_subparsers(dest="command", metavar="command")

    def add(name: str, text: str, size: bool = False, model: bool = False):
        command = commands.add_parser(name, help=text, description=text)
        source = command.add_mutually_exclusive_group()
        source.add_argument(
            "--sample", action="store_true", help="learn from the sample text"
        )
        if model:
            source.add_argument("--model", help="a file written by train")
        if size:
            command.add_argument(
                "--size", type=int, default=SIZE, help="ids of the vocabulary"
            )
        return command, source

    command, _ = add("show", "colour the tokens of a text", size=True, model=True)
    command.add_argument("text", nargs="*", help="a text; without it, a prompt")

    command = commands.add_parser(
        "explain", help="learn from one short text, step by step"
    )
    command.add_argument("--merges", type=int, default=10)
    command.add_argument("text", nargs="+")

    command, _ = add("sizes", "tokens per word of held-out text, by vocabulary size")
    command.add_argument("--sizes", type=int, nargs="+")

    add("units", "the tokens beside bytes, characters and words", size=True)

    commands.add_parser(
        "reference", help="the merges beside those of the library tokenizers"
    )

    command, _ = add("time", "training and encoding as the corpus grows", size=True)
    command.add_argument(
        "--few", type=int, default=50, help="merges of the two trainings compared"
    )

    command, source = add("train", "learn the merges and save them", size=True)
    source.add_argument("--corpus", nargs="+", help=".conllu or plain text files")
    command.add_argument("--out", default="build/tokenizer.bpe")

    command, _ = add("encode", "print the ids of a text", size=True, model=True)
    command.add_argument(
        "--special", action="store_true", help="read special tokens in the text"
    )
    command.add_argument("text", nargs="*", help="a text; without it, the input")

    command, _ = add("decode", "print the text of some ids", size=True, model=True)
    command.add_argument("ids", nargs="*", help="the ids; without them, the input")

    add("demo", "a scripted session that checks each step")

    # Without a command, the arguments belong to show: python -m bpe --sample o pato.
    names = [arg for arg in argv if arg != "--no-color"]
    if not names or (names[0] not in COMMANDS and names[0] not in ("-h", "--help")):
        argv = ["--no-color"] * ("--no-color" in argv) + ["show", *names]
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None, out: TextIO = sys.stdout) -> int:
    args = parse(sys.argv[1:] if argv is None else argv)
    style = Style(not args.no_color and not os.environ.get("NO_COLOR") and out.isatty())
    try:
        return COMMANDS[args.command](args, out, style)
    except CorpusMissing as missing:
        message = (
            f"the corpus is not at {missing}."
            f"\n  Fetch it from the root of the repository with: {FETCH}"
            "\n  or add --sample to use the sample text of this work."
        )
    except OSError as error:
        message = f"{error.filename}: {error.strerror}"
    except ValueError as error:
        message = str(error)
    print(style.red("error:"), message, file=sys.stderr)
    return 2
