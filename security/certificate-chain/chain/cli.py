"""The terminal interface: python -m chain."""

import argparse
import os
import subprocess
import sys
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import TextIO

from chain import cases, report
from chain.certificate import blocks, certificates, revocation_lists
from chain.der import Malformed
from chain.report import Style
from chain.verify import Question, verify

EXAMPLES = """examples, after "python -m chain make":
  python -m chain show build/pki/party.crt
  python -m chain der build/pki/party.crt
  python -m chain signature build/pki/party.crt build/pki/kitchen.crt
  python -m chain verify build/pki/party-chain.crt --root build/pki/root.crt --host party.test
  python -m chain verify build/pki/expired.crt --root build/pki/root.crt --untrusted build/pki/kitchen.crt
  python -m chain cases
"""


def date(text: str) -> datetime:
    try:
        return datetime.strptime(text, "%Y-%m-%d").replace(tzinfo=UTC)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{text!r} is not a date such as 2026-06-01") from None


def parse(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python -m chain",
        description="Makes test certificates with OpenSSL, shows them and verifies a chain of them. For study only.",
        epilog=EXAMPLES,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--no-color", action="store_true", help="print without colours")
    commands = parser.add_subparsers(dest="command", required=True)

    def command(name: str, text: str) -> argparse.ArgumentParser:
        return commands.add_parser(name, help=text, description=text)

    made = command("make", "makes the test authority and the cases in build/pki, unless they are there")
    made.add_argument("--again", action="store_true", help="make new ones")

    show = command("show", "the fields of the certificates and of the lists of a file")
    show.add_argument("file", type=Path)

    der = command("der", "every element of the first certificate of a file, byte by byte")
    der.add_argument("file", type=Path)

    signed = command("signature", "the signature of a certificate, checked by hand with the key of its issuer")
    signed.add_argument("file", type=Path)
    signed.add_argument("issuer", type=Path)

    check = command(
        "verify", "verifies the first certificate of a file; exits with 0 when it is accepted, and 1 if not"
    )
    check.add_argument("file", type=Path, help="the other certificates of the file may help to find a way")
    check.add_argument("--root", type=Path, action="append", required=True, help="certificates that you trust")
    check.add_argument("--untrusted", type=Path, action="append", default=[], help="certificates that may help")
    check.add_argument("--host", help="the name or the address that has to be in the certificate")
    check.add_argument("--purpose", choices=cases.PURPOSES, help="what it is used for")
    check.add_argument("--list", type=Path, action="append", help="lists of revoked certificates, one for each issuer")
    check.add_argument("--at", type=date, help="a date such as 2026-06-01 in the place of today")

    command("cases", "good and bad certificates, with what openssl verify says of each one")
    command("https", "a server with the test certificate, and three clients")
    command("demo", "a scripted session, without input")
    return parser.parse_args(argv)


def make(again: bool) -> list[str]:
    if cases.is_made() and not again:
        return []
    cases.make()
    return [f"The test authority and the cases are in {cases.FOLDER.relative_to(Path.cwd(), walk_up=True)}."]


def show(path: Path, style: Style) -> list[str]:
    data = path.read_bytes()
    lines = []
    if b"-----BEGIN X509 CRL-----" in data:
        for revoked in revocation_lists(path):
            lines += [*report.list_report(revoked, style), ""]
    else:
        for certificate in certificates(path):
            lines += [*report.certificate_report(certificate, style), ""]
    return lines[:-1]


def answer(args: argparse.Namespace, style: Style) -> tuple[list[str], bool]:
    """The lines of a command, and if it went well."""
    match args.command:
        case "make":
            return make(args.again), True
        case "show":
            return show(args.file, style), True
        case "der":
            found = blocks(args.file.read_bytes(), "CERTIFICATE")
            if not found:
                raise Malformed(f"{args.file}: there is no certificate in this file")
            return report.der_report(found[0]), True
        case "signature":
            return report.signature_report(certificates(args.file)[0], certificates(args.issuer)[0], style)
        case "cases":
            make(again=False)
            return report.cases_report(cases.FOLDER, style)
        case "https":
            make(again=False)
            question = Question(certificates(cases.FOLDER / "root.crt"), datetime.now(UTC), host="party.test")
            return report.https_report(cases.FOLDER, question, style)
    first, *others = certificates(args.file)
    question = Question(
        roots=[certificate for path in args.root for certificate in certificates(path)],
        at=args.at or datetime.now(UTC),
        others=others + [certificate for path in args.untrusted for certificate in certificates(path)],
        host=args.host,
        purpose=args.purpose,
        lists=None if args.list is None else [revoked for path in args.list for revoked in revocation_lists(path)],
    )
    verdict = verify(first, question)
    return report.verdict_report(verdict, style), verdict.accepted


def main(argv: Sequence[str] | None = None, out: TextIO = sys.stdout) -> int:
    args = parse(sys.argv[1:] if argv is None else argv)
    style = Style(not args.no_color and not os.environ.get("NO_COLOR") and out.isatty())
    if args.command == "demo":
        from chain.demo import play

        return play(out, style)
    try:
        lines, well = answer(args, style)
    except Malformed as error:
        print(f"{error}.", file=out)
        return 2
    except subprocess.CalledProcessError as error:
        print(f"{' '.join(error.cmd)} failed: OpenSSL 3.4 or newer is needed.\n{error.stderr or ''}", file=out)
        return 2
    except OSError as error:
        print(
            f"{error.filename}: {error.strerror}. The command make writes the test certificates in build/pki.", file=out
        )
        return 2
    for line in lines:
        print(line, file=out)
    return 0 if well else 1
