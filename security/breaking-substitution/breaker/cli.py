"""The terminal interface: python -m breaker tables | attack | measure | demo."""

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from breaker import corpus, demo
from breaker.attack import Result, attack
from breaker.letters import letter_count, looks_grouped
from breaker.measure import READ, Row, letters_right, measure
from breaker.model import Model, train, unicity_distance
from coding.substitution import LATIN, Key
from coding.terminal import Style, bar

LENGTHS = (50, 100, 200, 400, 800, 1600)


class UserError(Exception):
    """Something to say to the user, without a traceback."""


def chosen_source(args: argparse.Namespace) -> corpus.Source:
    """The corpus when it was fetched, the pocket text when not; --model asks for one of them."""
    if args.model != "pocket" and corpus.CORPUS.is_file():
        return corpus.bosque()
    if args.model == "corpus":
        raise UserError(f"the corpus was not fetched: run {corpus.FETCH} at the root")
    if args.model is None:
        print(
            f"The corpus was not fetched ({corpus.FETCH}); using the pocket text of the work.",
            file=sys.stderr,
        )
    return corpus.pocket()


def describe(source: corpus.Source, model: Model) -> str:
    return f"{source.name}, {model.size:,} letters"


def letter_table(model: Model, style: Style) -> list[str]:
    lines = []
    for i in model.by_frequency():
        share = float(model.letters[i])
        drawn = style.cyan(bar(share, 200)) if round(share * 200) else ""
        lines.append(f"{LATIN[i]} {100 * share:>6.2f}%  {drawn}".rstrip())
    return lines


def pair_table(model: Model, top: int) -> list[str]:
    """The most frequent pairs, with _ for what separates words."""
    symbols = LATIN + "_"
    counts = model.pair_counts
    order = (-counts).ravel().argsort(kind="stable")[:top]
    total = counts.sum()
    cells = [
        f"{symbols[i // len(counts)]}{symbols[i % len(counts)]} {100 * counts.flat[i] / total:>5.2f}%"
        for i in order
    ]
    return ["   ".join(cells[i : i + 6]) for i in range(0, len(cells), 6)]


def cmd_tables(args: argparse.Namespace, style: Style) -> None:
    source = chosen_source(args)
    model, telegram = train(source.training, True), train(source.training, False)
    print(f"Frequencies of {describe(source, model)}, without accents")
    print()
    print("\n".join(letter_table(model, style)))
    print()
    print(style.bold(f"The {args.top} most frequent pairs (_ separates words)"))
    print("\n".join(pair_table(model, args.top)))
    print()
    print(
        f"A pair model without spaces spends {-telegram.typical['pair']:.2f} bits per letter, so a ciphertext"
        f" needs\nabout {unicity_distance(telegram):.0f} letters to have a single likely solution."
    )


def trace(result: Result, cipher: str, style: Style, width: int = 56) -> list[str]:
    """One line per step of the winning climb: what was exchanged, the score and the beginning of the text."""
    sample = " ".join(cipher.split())[:width]
    lines = [style.bold(f"{'step':>4}  {'exchange':<9}{'per':<8}{'score':>7}  text")]
    before = None
    for number, step in enumerate(result.climb):
        text = step.key.decrypt(sample)
        shown = "".join(
            style.green(a) if before and a != b else a
            for a, b in zip(text, before or text, strict=True)
        )
        exchange = " <> ".join(step.exchanged) or ("(same)" if before else "start")
        lines.append(
            f"{number:>4}  {exchange:<9}{step.unit:<8}{step.score:>7.3f}  {shown}"
        )
        before = text
    return lines


def cmd_attack(args: argparse.Namespace, style: Style) -> None:
    if args.text is not None:
        cipher = args.text
    else:
        data = (
            sys.stdin.buffer.read()
            if args.file in (None, "-")
            else Path(args.file).read_bytes()
        )
        try:
            cipher = data.decode("utf-8")
        except UnicodeDecodeError as error:
            raise UserError(
                f"the text is not UTF-8: byte {error.start} cannot be read"
            ) from error
    spaces = (
        not looks_grouped(cipher) if args.spaces == "auto" else args.spaces == "yes"
    )
    source = chosen_source(args)
    model = train(source.training, spaces)
    result = attack(
        cipher,
        model,
        restarts=args.restarts,
        seed=args.seed,
        triples=not args.pairs_only,
    )
    text = result.key.decrypt(cipher).rstrip("\n")
    if args.trace:
        print("\n".join(trace(result, cipher, style)))
        print()
    best = max(result.pair_scores)
    same = sum(best - score < 1e-6 for score in result.pair_scores)
    where = "with the spaces of the words" if spaces else "without the spaces"
    rows = [
        ("model", f"{describe(source, model)}"),
        ("ciphertext", f"{letter_count(cipher):,} letters, read {where}"),
        ("key", style.green(result.key.letters)),
        ("not seen", f"{' '.join(result.unseen)} (their places are a guess)"),
        ("score", f"{result.score:.3f} bits per {result.unit}"),
        (
            "in clear",
            f"{model.typical[result.unit]:.3f}, the score of the text of the model",
        ),
        ("climbs", f"{same} of {len(result.pair_scores)} ended at the best pair score"),
    ]
    if args.check_key:
        share = letters_right(text, Key(args.check_key).decrypt(cipher).rstrip("\n"))
        rows.append(
            ("right", f"{100 * share:.1f}% of the letters, against the key given")
        )
    for name, value in rows:
        if name != "not seen" or result.unseen:
            print(f"{style.bold(f'{name:<11}')} {value}")
    print()
    print(text)


def measure_header(style: Style) -> str:
    return style.bold(
        f"{'letters':>7}  {'frequencies':>11}  {'pairs':>7} {'read':>6}  {'triples':>7} {'read':>6}"
    )


def measure_line(row: Row) -> str:
    return (
        f"{row.letters:>7,}  {100 * row.first:>10.1f}%  {100 * row.pairs:>6.1f}% {100 * row.pairs_read:>5.0f}%"
        f"  {100 * row.triples:>6.1f}% {100 * row.triples_read:>5.0f}%"
    )


def cmd_measure(args: argparse.Namespace, style: Style) -> None:
    source = chosen_source(args)
    print(
        f"{args.trials} passages per length, each with its own random key, {args.restarts} restarts, seed {args.seed}"
    )
    for spaces in (True, False):
        model = train(source.training, spaces)
        print()
        print(
            f"Model: {describe(source, model)}; ciphertexts {'with' if spaces else 'without'} spaces"
        )
        print(measure_header(style))
        for row in measure(
            model,
            source.held_out,
            args.lengths,
            trials=args.trials,
            restarts=args.restarts,
            seed=args.seed,
        ):
            print(measure_line(row), flush=True)
    print()
    print(
        style.dim(
            f"Each first number is the mean share of letters right; read: passages with at least {READ:.0%}."
        )
    )


def cmd_demo(args: argparse.Namespace, style: Style) -> int:
    return demo.play(chosen_source(args), style)


def positive(text: str) -> int:
    value = int(text)
    if value < 1:
        raise argparse.ArgumentTypeError("must be 1 or more")
    return value


def natural(text: str) -> int:
    value = int(text)
    if value < 0:
        raise argparse.ArgumentTypeError("must be 0 or more")
    return value


def parser() -> argparse.ArgumentParser:
    main = argparse.ArgumentParser(
        prog="breaker",
        description="Breaks the substitution cipher without the key, by the frequencies of Portuguese.",
        epilog="'breaker COMMAND --help' shows the options of a command.",
    )
    main.add_argument("--no-color", action="store_true", help="print without colours")
    commands = main.add_subparsers(dest="command", required=True, metavar="COMMAND")

    def add(name: str, function, text: str) -> argparse.ArgumentParser:
        command = commands.add_parser(name, help=text, description=text)
        command.set_defaults(function=function)
        command.add_argument(
            "--model",
            choices=("corpus", "pocket"),
            help="count the Bosque corpus or the invented text of the work (default: the corpus, if fetched)",
        )
        return command

    def search(command: argparse.ArgumentParser) -> None:
        command.add_argument(
            "--restarts",
            type=natural,
            default=30,
            help="climbs from random keys (default: 30)",
        )
        command.add_argument(
            "--seed",
            type=natural,
            default=92,
            help="seed of the random keys (default: 92)",
        )

    command = add("tables", cmd_tables, "show the frequencies of letters and pairs")
    command.add_argument(
        "--top", type=positive, default=30, help="pairs to show (default: 30)"
    )

    command = add("attack", cmd_attack, "find the key of a ciphertext, and the text")
    either = command.add_mutually_exclusive_group()
    either.add_argument("file", nargs="?", help="the file; standard input by default")
    either.add_argument("--text", help="the ciphertext itself, instead of a file")
    search(command)
    command.add_argument(
        "--pairs-only", action="store_true", help="do not climb again on the triples"
    )
    command.add_argument(
        "--spaces",
        choices=("auto", "yes", "no"),
        default="auto",
        help="whether the spaces separate words; auto sees groups of one size (default: auto)",
    )
    command.add_argument(
        "--trace",
        action="store_true",
        help="show the key and the text improving at each step",
    )
    command.add_argument(
        "--check-key", metavar="KEY", help="the real key, to count the letters right"
    )

    command = add(
        "measure",
        cmd_measure,
        "measure the success against the length of the ciphertext",
    )
    search(command)
    command.add_argument(
        "--lengths",
        type=positive,
        nargs="+",
        default=LENGTHS,
        help="letters of each ciphertext",
    )
    command.add_argument(
        "--trials", type=positive, default=50, help="passages per length (default: 50)"
    )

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
