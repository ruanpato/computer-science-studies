"""The terminal interface: python -m coding compress | decompress | report | tree | keygen | encrypt | ..."""

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from coding import container, demo, report, substitution
from coding.huffman import build_tree, count_symbols
from coding.substitution import ALPHABETS, Key
from coding.terminal import Style, percent

WORK = Path(__file__).resolve().parent.parent
SAMPLE = WORK / "samples" / "pamonha-affair.txt"
SUFFIX = ".huf"


class UserError(Exception):
    """Something to say to the user, without a traceback."""


def read_bytes(path: str | None) -> bytes:
    if path is None or path == "-":
        return sys.stdin.buffer.read()
    return Path(path).read_bytes()


def read_text(args: argparse.Namespace) -> str:
    if args.text is not None:
        return args.text + "\n"
    try:
        return read_bytes(args.file).decode("utf-8")
    except UnicodeDecodeError as error:
        raise UserError(
            f"the text is not UTF-8: byte {error.start} cannot be read; convert the file first"
        ) from error


def write_bytes(path: Path, data: bytes, force: bool) -> None:
    if path.exists() and not force:
        raise UserError(
            f"{path} already exists: choose another name with -o, or use --force"
        )
    path.write_bytes(data)


def write_text(args: argparse.Namespace, text: str) -> None:
    data = text.encode("utf-8")
    if args.output is None:
        sys.stdout.flush()
        sys.stdout.buffer.write(data)
        sys.stdout.buffer.flush()
    else:
        write_bytes(Path(args.output), data, args.force)


def cmd_compress(args: argparse.Namespace, style: Style) -> None:
    data = Path(args.file).read_bytes()
    blob = container.compress(data)
    target = Path(args.output or args.file + SUFFIX)
    write_bytes(target, blob, args.force)
    print(
        f"{args.file}: {len(data):,} bytes -> {target}: {len(blob):,} bytes"
        f" ({percent(len(blob), len(data))} of the original)"
    )
    if len(blob) >= len(data):
        print(
            style.dim(
                "The file did not shrink: the header costs more than the codes save."
            )
        )


def cmd_decompress(args: argparse.Namespace, style: Style) -> None:
    if args.output:
        target = Path(args.output)
    elif args.file.endswith(SUFFIX):
        target = Path(args.file.removesuffix(SUFFIX))
    else:
        raise UserError(
            f"{args.file} does not end in {SUFFIX}: say where to write with -o"
        )
    data = container.decompress(Path(args.file).read_bytes())
    write_bytes(target, data, args.force)
    print(f"{args.file} -> {target}: {len(data):,} bytes, checksum ok")


def cmd_report(args: argparse.Namespace, style: Style) -> None:
    data = read_bytes(args.file)
    result = report.analyse(data)
    print("\n".join(report.code_table(result, style, args.top)))
    print()
    print("\n".join(report.size_table(result, style)))


def cmd_tree(args: argparse.Namespace, style: Style) -> None:
    data = args.text.encode() if args.text is not None else read_bytes(args.file)
    print("\n".join(report.tree_view(build_tree(count_symbols(data)), style)))


def chosen_alphabet(args: argparse.Namespace) -> str:
    alphabet = ALPHABETS.get(args.alphabet, args.alphabet)
    substitution.check_alphabet(alphabet)
    return alphabet


def chosen_key(args: argparse.Namespace) -> Key:
    letters = args.key
    if letters is None:
        letters = Path(args.key_file).read_text(encoding="utf-8").strip()
    return Key(letters, chosen_alphabet(args))


def cmd_keygen(args: argparse.Namespace, style: Style) -> None:
    alphabet = chosen_alphabet(args)
    if args.keyword is not None:
        key = Key.from_keyword(args.keyword, alphabet)
    else:
        key = Key.generate(args.seed, alphabet)
    if args.table:
        print(f"plain   {' '.join(key.alphabet)}")
        print(f"cipher  {style.green(' '.join(key.letters))}")
    else:
        print(key.letters)


def cmd_encrypt(args: argparse.Namespace, style: Style) -> None:
    key = chosen_key(args)
    others = "drop" if args.groups else args.others
    text = substitution.prepare(
        read_text(args), key.alphabet, accents=args.accents, others=others
    )
    cipher = key.encrypt(text)
    if args.groups:
        cipher = substitution.in_groups(cipher, args.groups)
        cipher += "\n" if cipher else ""
    write_text(args, cipher)


def cmd_decrypt(args: argparse.Namespace, style: Style) -> None:
    write_text(args, chosen_key(args).decrypt(read_text(args)))


def cmd_demo(args: argparse.Namespace, style: Style) -> int:
    return demo.play(SAMPLE.read_bytes(), style)


def positive(text: str) -> int:
    value = int(text)
    if value < 1:
        raise argparse.ArgumentTypeError("must be 1 or more")
    return value


def parser() -> argparse.ArgumentParser:
    main = argparse.ArgumentParser(
        prog="coding",
        description="Huffman coding and a monoalphabetic substitution cipher.",
        epilog="'coding COMMAND --help' shows the options of a command.",
    )
    main.add_argument("--no-color", action="store_true", help="print without colours")
    commands = main.add_subparsers(dest="command", required=True, metavar="COMMAND")

    def add(name: str, function, text: str) -> argparse.ArgumentParser:
        command = commands.add_parser(name, help=text, description=text)
        command.set_defaults(function=function)
        return command

    def output(command: argparse.ArgumentParser, default: str) -> None:
        command.add_argument("-o", "--output", metavar="OUT", help=default)
        command.add_argument(
            "--force", action="store_true", help="replace OUT if it exists"
        )

    def source(command: argparse.ArgumentParser) -> None:
        either = command.add_mutually_exclusive_group()
        either.add_argument(
            "file", nargs="?", help="the file; standard input by default"
        )
        either.add_argument("--text", help="the text itself, instead of a file")

    def alphabet(command: argparse.ArgumentParser) -> None:
        command.add_argument(
            "--alphabet",
            default="latin",
            help="latin (a to z, the default), portuguese (with the 12 accented letters) or the letters",
        )

    def key(command: argparse.ArgumentParser) -> None:
        either = command.add_mutually_exclusive_group(required=True)
        either.add_argument("--key", help="the alphabet in the order of the key")
        either.add_argument("--key-file", metavar="FILE", help="a file with the key")
        alphabet(command)

    command = add("compress", cmd_compress, "compress a file with Huffman coding")
    command.add_argument("file")
    output(command, "where to write; FILE.huf by default")

    command = add("decompress", cmd_decompress, "restore the original of a .huf file")
    command.add_argument("file")
    output(command, "where to write; FILE without .huf by default")

    command = add(
        "report", cmd_report, "show the code table, the ratio, and gzip beside it"
    )
    command.add_argument("file", nargs="?", help="the file; standard input by default")
    command.add_argument(
        "--top", type=int, default=20, help="symbols to show, 0 for all (default: 20)"
    )

    command = add("tree", cmd_tree, "draw the Huffman tree of a file or a text")
    source(command)

    command = add("keygen", cmd_keygen, "generate a key of the substitution cipher")
    either = command.add_mutually_exclusive_group()
    either.add_argument(
        "--seed", type=int, help="always give the same key for this number"
    )
    either.add_argument("--keyword", help="start the key with the letters of this word")
    command.add_argument(
        "--table", action="store_true", help="show the key under the alphabet"
    )
    alphabet(command)

    command = add(
        "encrypt", cmd_encrypt, "encrypt a UTF-8 text with the substitution cipher"
    )
    source(command)
    key(command)
    command.add_argument(
        "--accents",
        choices=("keep", "strip"),
        default="keep",
        help="strip turns 'ã' into 'a' first (default: keep)",
    )
    command.add_argument(
        "--others",
        choices=("keep", "drop", "reject"),
        default="keep",
        help="what to do with characters outside the alphabet (default: keep)",
    )
    command.add_argument(
        "--groups",
        type=positive,
        nargs="?",
        const=5,
        metavar="N",
        help="write only letters, in capitals, in groups of N (default: 5)",
    )
    output(command, "where to write; standard output by default")

    command = add(
        "decrypt", cmd_decrypt, "decrypt a text with the key that encrypted it"
    )
    source(command)
    key(command)
    output(command, "where to write; standard output by default")

    add("demo", cmd_demo, "play a scripted session, each scene with its check")
    return main


def main(argv: Sequence[str] | None = None) -> int:
    args = parser().parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", newline="\n")
    style = Style.choose(args.no_color)
    try:
        return args.function(args, style) or 0
    except OSError as error:
        message = (
            f"{error.filename}: {error.strerror}" if error.filename else str(error)
        )
    except (UserError, ValueError) as error:
        message = str(error)
    print(f"error: {message}", file=sys.stderr)
    return 1
