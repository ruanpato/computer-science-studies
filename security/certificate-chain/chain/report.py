"""The text of every command, as lists of lines."""

import hashlib
import re
from collections.abc import Iterable
from pathlib import Path

from discrete.modular import power

from chain import cases, der, https, signature
from chain.certificate import Certificate, RevocationList, called
from chain.der import Element
from chain.verify import Question, Verdict, verify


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


def columns(rows: Iterable[tuple[str, ...]]) -> list[str]:
    """Aligned columns of text."""
    rows = list(rows)
    widths = [max(map(len, column)) for column in zip(*rows, strict=True)]
    return ["  ".join(f"{cell:{width}}" for cell, width in zip(row, widths, strict=True)).rstrip() for row in rows]


def short(data: bytes) -> str:
    """Enough of some bytes to know them again."""
    return f"{data[:8].hex(' ')} ... ({len(data)} bytes)" if len(data) > 20 else data.hex(" ")


def moment(when: object) -> str:
    return f"{when:%Y-%m-%d %H:%M:%S} UTC"


# ---------------------------------------------------------------- show


def certificate_report(certificate: Certificate, style: Style) -> list[str]:
    key = certificate.key
    rows = [
        ("version", str(certificate.version)),
        ("serialNumber", f"{certificate.serial:x}"),
        ("signature", called(certificate.algorithm.identifier)),
        ("issuer", str(certificate.issuer)),
        ("validity", f"{moment(certificate.valid_from)} to {moment(certificate.valid_until)}"),
        ("subject", str(certificate.subject)),
        ("subjectPublicKeyInfo", f"{key.algorithm}" + (f", {key.n.bit_length()} bits" if key.is_rsa else "")),
    ]
    if key.is_rsa:
        rows += [("", f"n = {str(key.n)[:20]}... ({len(str(key.n))} digits)"), ("", f"e = {key.e}")]
    lines = [style.bold(f"Certificate of {certificate.subject}"), *columns(rows)]
    if certificate.extensions:
        lines += ["", style.bold("Extensions")]
        lines += columns(
            (name, "critical" if extension.critical else "", extension_text(certificate, name))
            for name, extension in certificate.extensions.items()
        )
    return [*lines, "", style.bold("Signature of the issuer"), short(certificate.signature)]


def extension_text(certificate: Certificate, name: str) -> str:
    match name:
        case "basicConstraints":
            assert certificate.constraints
            authority, limit = certificate.constraints
            return f"CA {str(authority).lower()}" + (f", pathlen {limit}" if limit is not None else "")
        case "keyUsage":
            return ", ".join(sorted(certificate.key_usage or ()))
        case "extendedKeyUsage":
            return ", ".join(certificate.purposes or ())
        case "subjectAltName":
            assert certificate.names
            others = [f"{certificate.names.others} of other kinds"] if certificate.names.others else []
            return ", ".join([*certificate.names.hosts, *map(str, certificate.names.addresses), *others])
        case "subjectKeyIdentifier":
            return short(certificate.key_identifier or b"")
        case "authorityKeyIdentifier":
            return short(certificate.issuer_key_identifier or b"")
    return f"not known here: {short(certificate.extensions[name].value.content)}"


def list_report(revoked: RevocationList, style: Style) -> list[str]:
    rows = [
        ("signature", called(revoked.algorithm.identifier)),
        ("issuer", str(revoked.issuer)),
        ("thisUpdate", moment(revoked.made)),
        ("nextUpdate", moment(revoked.next) if revoked.next else "not said"),
        ("extensions", ", ".join(revoked.extensions) or "none"),
        ("revoked", ", ".join(f"{serial:x}" for serial in sorted(revoked.serials)) or "none"),
    ]
    return [style.bold(f"List of revoked certificates of {revoked.issuer}"), *columns(rows)]


# ---------------------------------------------------------------- signature


def signature_report(certificate: Certificate, issuer: Certificate, style: Style) -> tuple[list[str], bool]:
    """The signature raised to the exponent of the issuer, beside the block that the certificate should give."""
    lines = [style.bold(f"The signature of {certificate.subject}, with the key of {issuer.subject}")]
    if why := signature.unsuitable(certificate.algorithm, issuer.key):
        return [*lines, style.red(f"not checked: {why}")], False
    size = (issuer.key.n.bit_length() + 7) // 8
    found = power(int.from_bytes(certificate.signature), issuer.key.e, issuer.key.n).to_bytes(size)
    expected = signature.padded(certificate.signed.data, certificate.algorithm, size)
    _, digest = signature.DIGESTS[called(certificate.algorithm.identifier)]
    lines += columns(
        [
            (f"signature^{issuer.key.e} mod n", block(found)),
            ("should be", block(expected)),
            (f"{digest} of the signed part", hashlib.new(digest, certificate.signed.data).hexdigest()),
        ]
    )
    right = signature.is_valid(certificate.signed.data, certificate.signature, certificate.algorithm, issuer.key)
    return [*lines, style.green("The same.") if right else style.red("Not the same: the signature is wrong.")], right


def block(data: bytes) -> str:
    """A block in hexadecimal, with the long run of ff in the middle counted."""
    filling = re.match(rb"\x00\x01(\xff{8,})\x00", data)
    if filling is None:
        return f"{data[:20].hex()}..."
    return f"0001 ff ({len(filling[1])} times) 00 {data[filling.end() :].hex()}"


# ---------------------------------------------------------------- der


def der_report(data: bytes) -> list[str]:
    """Where each element starts, its header and its content, in bytes, and what it is."""
    rows = [("at", "header", "content", "element", "value")]
    for depth, element in der.elements(data):
        sizes = str(element.start), str(element.header), str(len(element.content))
        rows.append((*sizes, "  " * depth + der.name_of(element.tag), value(element)))
    return columns(rows)


def value(element: Element) -> str:
    if element.tag & 0x20:
        return ""
    if element.tag == der.OBJECT:
        return called(der.oid(element))
    if element.tag == der.INTEGER and len(element.content) <= 4:
        return str(der.integer(element))
    if element.tag in (der.UTC_TIME, der.GENERALIZED_TIME):
        return element.content.decode("ascii", "replace")
    return der.text(element) if element.tag in der.TEXTS else short(element.content)


# ---------------------------------------------------------------- verify


def verdict_report(verdict: Verdict, style: Style) -> list[str]:
    lines = []
    for depth, certificate in enumerate(verdict.path):
        lines.append(style.bold(f"{depth}  {certificate.subject}"))
        for finding in verdict.findings:
            if finding.depth == depth:
                mark = style.red("no ") if finding.problem else style.green("ok ")
                lines.append(f"   {mark} {finding.what}")
    if verdict.accepted:
        return [*lines, "", style.green("Accepted.")]
    return [*lines, "", style.red(f"Refused: {reasons_of(verdict)}.")]


def reasons_of(verdict: Verdict) -> str:
    return "; ".join(dict.fromkeys(finding.problem.text for finding in verdict.problems if finding.problem))


# ---------------------------------------------------------------- cases


def cases_report(folder: Path, style: Style) -> tuple[list[str], bool]:
    """Every case, and if each one went as it should."""
    rows, right, reasons = [("case", "the certificate", "openssl verify", "chain")], [], []
    for case in cases.CASES:
        verdict = cases.ask_chain(case, folder)
        accepts, found = cases.ask_openssl(cases.command(case, folder))
        here = "accepts"
        if problems := verdict.problems:
            more = f", and {len(problems) - 1} more" if len(problems) > 1 else ""
            here = f"refuses: {problems[0].problem.text if problems[0].problem else ''}{more}"
        there = "accepts" if accepts else "refuses: error " + ", ".join(map(str, sorted(found)))
        same = accepts == verdict.accepted
        expected = not case.problems if case.openssl is None else case.openssl
        right.append({finding.problem for finding in verdict.problems} == set(case.problems) and accepts == expected)
        rows.append((case.name, case.what, there + ("" if same else " (*)"), here))
        if not same:
            reasons.append((f"  {case.name}", f"openssl {'accepts' if accepts else 'refuses'}: {case.why}"))
    head, *body = columns(rows)
    lines = [style.bold(head), *(line if ok else style.red(line) for line, ok in zip(body, right, strict=True))]
    lines += [
        "",
        f"(*) The two do not agree in {len(reasons)} of the {len(body)} cases, and are not expected to:",
        *columns(reasons),
    ]
    if not all(right):
        lines += ["", style.red(f"{right.count(False)} cases did not go as they should.")]
    return lines, all(right)


# ---------------------------------------------------------------- https

VISITS = (
    ("A client that trusts the test root", "root", "party.test"),
    ("The same, asking for another host", "root", "snail.test"),
    ("A client that trusts another root", "stranger", "party.test"),
)


def visits_report(answers: list[https.Answer], style: Style) -> list[str]:
    lines = []
    for (who, _, _), answer in zip(VISITS, answers, strict=True):
        lines.append(style.bold(who))
        if answer.page is None:
            lines.append("   " + style.red(f"leaves: {answer.refusal}"))
        else:
            lines.append("   " + style.green(f"reads: {answer.page.strip()}"))
            lines += [f"   the server sent the certificate of {certificate.subject}" for certificate in answer.sent]
    return lines


def https_report(folder: Path, question: Question, style: Style) -> tuple[list[str], bool]:
    """Three clients of the same server, and what chain says of the certificates that it sent."""
    with https.serving(folder) as port:
        answers = [https.visit(port, folder / f"{root}.crt", host) for _, root, host in VISITS]
    lines = visits_report(answers, style)
    first = answers[0].sent
    if not first:
        return lines, False
    verdict = verify(first[0], question._replace(others=first[1:]))
    lines += [
        "",
        style.bold("What chain says of them"),
        *(f"   {line}".rstrip() for line in verdict_report(verdict, style)),
    ]
    return lines, verdict.accepted and [answer.page is not None for answer in answers] == [True, False, False]
