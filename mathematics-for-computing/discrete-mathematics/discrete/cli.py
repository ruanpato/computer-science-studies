"""The terminal interface: python -m discrete."""

import argparse
import os
import sys
from collections.abc import Sequence
from random import Random, SystemRandom
from typing import TextIO

from discrete import induction, recurrences, report, rsa
from discrete.report import Style

EXAMPLES = """examples:
  python -m discrete count pastel coxinha pamonha --take 2
  python -m discrete stirling second --rows 8
  python -m discrete recurrence hanoi
  python -m discrete check cassini --up-to 20
  python -m discrete gcd 240 46
  python -m discrete inverse 17 3120
  python -m discrete rsa --p 61 --q 53 --e 17 --message 65
"""
MENU = ("coxinha", "esfiha", "pamonha", "pastel")
# The key of security/rsa/tests/cases/textbook.in, and its message.
TEXTBOOK = (61, 53, 17, 65)


def parse(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python -m discrete",
        description="Counting, recurrences, induction and modular arithmetic, up to a small RSA.",
        epilog=EXAMPLES,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--no-color", action="store_true", help="print without colours")
    commands = parser.add_subparsers(dest="command", required=True)

    def command(name: str, text: str) -> argparse.ArgumentParser:
        return commands.add_parser(name, help=text, description=text)

    def whole(
        added: argparse.ArgumentParser, flag: str, value: int, what: str = ""
    ) -> None:
        text = f"{what}, default {value}" if what else f"default {value}"
        added.add_argument(flag, type=int, default=value, help=text)

    count = command(
        "count", "lists the ways to take some of the items, and counts them"
    )
    count.add_argument("items", nargs="*", default=list(MENU), metavar="ITEM")
    whole(count, "--take", 2, "how many to take")
    count.add_argument(
        "--way",
        choices=report.WAYS,
        default="combinations",
        help="default combinations",
    )

    whole(command("pascal", "the triangle of the binomial coefficients"), "--rows", 10)

    stirling = command("stirling", "a triangle of Stirling numbers")
    stirling.add_argument("kind", nargs="?", choices=report.KINDS, default="second")
    whole(stirling, "--rows", 10)

    rule = command("recurrence", "a recurrence beside its closed form")
    rule.add_argument(
        "name", nargs="?", choices=recurrences.RECURRENCES, default="hanoi"
    )
    whole(rule, "--terms", 12)

    check = command(
        "check", "both sides of an identity for small n, which proves nothing"
    )
    check.add_argument(
        "name", nargs="?", choices=induction.IDENTITIES, default="hockey-stick"
    )
    whole(check, "--up-to", 8)

    gcd = command("gcd", "Euclid's algorithm, with the combination of the two numbers")
    gcd.add_argument("a", type=int, nargs="?", default=240)
    gcd.add_argument("b", type=int, nargs="?", default=46)

    power = command("power", "a modular power, bit by bit")
    power.add_argument("base", type=int, nargs="?", default=65)
    power.add_argument("exponent", type=int, nargs="?", default=17)
    power.add_argument("modulus", type=int, nargs="?", default=3233)

    inverse = command("inverse", "the number that undoes a product modulo n")
    inverse.add_argument("a", type=int, nargs="?", default=17)
    inverse.add_argument("modulus", type=int, nargs="?", default=3120)

    key = command(
        "rsa", "a small RSA key, a message and its way back, number by number"
    )
    for flag, value in zip(("--p", "--q", "--e", "--message"), TEXTBOOK, strict=True):
        key.add_argument(flag, type=int, help=f"default {value}")
    key.add_argument(
        "--random",
        action="store_true",
        help="draw two primes of --bits bits with the Miller-Rabin test",
    )
    whole(key, "--bits", 12, "of each random prime, from 4 to 24")
    key.add_argument("--seed", type=int, help="without it, every random key is another")

    command("demo", "a scripted session, without input")
    return parser.parse_args(argv)


def check_numbers(args: argparse.Namespace) -> None:
    """The limits that keep a listing on the screen and a command short."""
    limits = {"rows": (1, 30), "terms": (1, 100), "up_to": (1, 40), "bits": (4, 24)}
    for name, (low, high) in limits.items():
        value = getattr(args, name, None)
        if value is not None and not low <= value <= high:
            flag = name.replace("_", "-")
            raise ValueError(f"--{flag} goes from {low} to {high}, not {value:,}")
    if args.command == "count":
        _, number, _ = report.WAYS[args.way]
        if args.take < 0:
            raise ValueError(f"--take goes from 0 up, not {args.take}")
        if number(len(args.items), args.take) > 1000:
            raise ValueError(
                f"there are {number(len(args.items), args.take):,} ways, and the listing stops at 1,000"
            )
    if args.command == "power" and args.exponent.bit_length() > 64:
        raise ValueError("the exponent goes up to 64 bits here, one line for each")


def key_of(args: argparse.Namespace) -> tuple[rsa.Key, int]:
    """The key and the message of the options."""
    chosen = (args.p, args.q, args.e, args.message)
    if args.random:
        if chosen != (None,) * 4:
            raise ValueError(
                "--random draws the key and the message, so it takes no --p, --q, --e or --message"
            )
        rng = SystemRandom() if args.seed is None else Random(args.seed)
        key = rsa.random_key(2 ** (args.bits - 1), 2**args.bits - 1, rng)
        return key, rng.randrange(2, key.n)
    if args.p is None and args.q is None:
        p, q, e = TEXTBOOK[0], TEXTBOOK[1], args.e or TEXTBOOK[2]
    elif args.p is None or args.q is None:
        raise ValueError("--p and --q come together")
    else:
        if max(args.p, args.q) >= 2**40:
            raise ValueError(
                "the primes go up to 40 bits here, because trial division checks them"
            )
        p, q, e = args.p, args.q, args.e
    return rsa.make_key(p, q, e), TEXTBOOK[3] if args.message is None else args.message


def lines_of(args: argparse.Namespace, style: Style) -> list[str]:
    match args.command:
        case "count":
            return report.count_report(args.items, args.take, args.way, style)
        case "pascal":
            return report.pascal_report(args.rows, style)
        case "stirling":
            return report.stirling_report(args.kind, args.rows, style)
        case "recurrence":
            return report.recurrence_report(args.name, args.terms, style)
        case "check":
            return report.check_report(args.name, args.up_to, style)
        case "gcd":
            return report.gcd_report(args.a, args.b, style)
        case "power":
            return report.power_report(args.base, args.exponent, args.modulus, style)
        case "inverse":
            return report.inverse_report(args.a, args.modulus, style)
        case _:
            key, message = key_of(args)
            return report.rsa_report(key, message, style)


def main(argv: Sequence[str] | None = None, out: TextIO = sys.stdout) -> int:
    args = parse(sys.argv[1:] if argv is None else argv)
    style = Style(not args.no_color and not os.environ.get("NO_COLOR") and out.isatty())
    if args.command == "demo":
        from discrete.demo import play

        return play(out, style)
    try:
        check_numbers(args)
        print("\n".join(lines_of(args, style)), file=out)
    except ValueError as error:
        print(f"{error}.", file=out)
        return 2
    return 0
