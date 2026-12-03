"""Finds a way from a certificate to a trusted root, and checks everything on it (RFC 5280, section 6).

What is checked, and the order, is the one of the function check(). Nothing is accepted because it was not understood.
"""

from collections.abc import Iterator, Sequence
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from ipaddress import ip_address
from typing import NamedTuple

from chain import signature
from chain.certificate import Certificate, RevocationList, Signed

LONGEST_PATH = 10  # certificates, with the root
MOST_SIGNATURES = 100  # a pile of certificates with the same name could ask for many ways


class Problem(Enum):
    """Why a certificate is refused, and the numbers that "openssl verify" has for the same."""

    NO_ISSUER = "no way to a trusted root", (2, 18, 19, 20, 21)
    SIGNATURE = "the signature is wrong", (7,)
    ALGORITHM = "the key or the algorithm is not accepted", (66, 67, 68)
    NOT_YET = "not valid yet", (9,)
    EXPIRED = "expired", (10,)
    NOT_AN_AUTHORITY = "the issuer is not an authority", (24, 79)
    KEY_USAGE = "the issuer may not sign certificates", (32, 79)
    PATH_LENGTH = "too many authorities under one", (25,)
    CRITICAL = "a critical extension is not known", (34,)
    PURPOSE = "made for another purpose", (26,)
    HOST = "another name", (62, 64)
    NO_LIST = "no list of revoked certificates", (3,)
    OLD_LIST = "the list of revoked certificates is out of date", (11, 12)
    BAD_LIST = "the list of revoked certificates cannot be used", (8, 35, 36)
    REVOKED = "revoked", (23,)

    def __init__(self, text: str, numbers: tuple[int, ...]) -> None:
        self.text, self.numbers = text, numbers


class Finding(NamedTuple):
    """One check of one certificate of the path, where 0 is the certificate that was asked about."""

    depth: int
    what: str
    problem: Problem | None = None


class Question(NamedTuple):
    """What the reader wants to know, and whom the reader trusts."""

    roots: Sequence[Certificate]
    at: datetime
    others: Sequence[Certificate] = ()  # nobody trusts them: they only help to find a way
    host: str | None = None
    purpose: str | None = None  # serverAuth or clientAuth
    lists: Sequence[RevocationList] | None = None  # None: revocation is not checked


@dataclass
class Verdict:
    path: list[Certificate]
    findings: list[Finding] = field(default_factory=list)

    @property
    def problems(self) -> list[Finding]:
        return [finding for finding in self.findings if finding.problem]

    @property
    def accepted(self) -> bool:
        return not self.problems


class TooMany(Exception):
    """The certificates offer more ways than this program is willing to try."""


def verify(certificate: Certificate, question: Question) -> Verdict:
    """The first way on which everything is right, or the one with the least problems."""
    best: Verdict | None = None
    checks = SignatureChecks()
    try:
        for path in paths([certificate], question, checks):
            verdict = Verdict(path, list(check(path, question, checks)))
            if verdict.accepted:
                return verdict
            if best is None or len(verdict.problems) < len(best.problems):
                best = verdict
        return best or no_way(certificate, question, checks)
    except TooMany:
        text = f"more than {MOST_SIGNATURES} signatures would have to be checked to find a way"
        return best or Verdict([certificate], [Finding(0, text, Problem.NO_ISSUER)])


def no_way(certificate: Certificate, question: Question, checks: "SignatureChecks") -> Verdict:
    """No way arrives at a root. This says how far the first one goes, and what is in the way there."""
    path = [certificate]
    while True:
        last, depth = path[-1], len(path) - 1
        named = issuers(last, question)
        others = [other for other in named if other not in path]
        signed = [other for other in others if checks.problem(last, other) is None]
        if not signed:
            break
        if len(path) == LONGEST_PATH:
            text = f"the way goes on, and one with more than {LONGEST_PATH} certificates is not tried"
            return Verdict(path, [Finding(depth, text, Problem.NO_ISSUER)])
        path.append(signed[0])
    if last.signs_itself:
        text = f"{last.subject} has its own name as the issuer, and is not one of the trusted roots"
        return Verdict(path, [Finding(depth, text, Problem.NO_ISSUER)])
    if others and (wrong := checks.problem(last, others[0])):
        return Verdict(path, [Finding(depth, wrong[1], wrong[0])])
    text = (
        "every way goes in circles" if named else f"no certificate of {last.issuer}, which signed this one, was given"
    )
    return Verdict(path, [Finding(depth, text, Problem.NO_ISSUER)])


class SignatureChecks:
    """Checks each signature once, and only so many of them."""

    def __init__(self) -> None:
        self.known: dict[tuple[bytes, bytes], tuple[Problem, str] | None] = {}

    def problem(self, signed: Signed, issuer: Certificate) -> tuple[Problem, str] | None:
        pair = signed.data, issuer.data
        if pair not in self.known:
            if len(self.known) >= MOST_SIGNATURES:
                raise TooMany
            self.known[pair] = check_signature(signed, issuer)
        return self.known[pair]


def check_signature(signed: Signed, issuer: Certificate) -> tuple[Problem, str] | None:
    if why := signature.unsuitable(signed.algorithm, issuer.key):
        return Problem.ALGORITHM, why
    if signature.is_valid(signed.signed.data, signed.signature, signed.algorithm, issuer.key):
        return None
    return Problem.SIGNATURE, f"it was not signed with the key of {issuer.subject}, or was changed afterwards"


def issuers(certificate: Certificate, question: Question) -> list[Certificate]:
    """Who may have signed it, by the name, with the trusted ones first. When both say which key it was, it has to be it."""
    wanted = certificate.issuer_key_identifier
    return [
        other
        for other in dict.fromkeys([*question.roots, *question.others])
        if other.subject.data == certificate.issuer.data
        and (wanted is None or other.key_identifier is None or wanted == other.key_identifier)
    ]


def paths(path: list[Certificate], question: Question, checks: SignatureChecks) -> Iterator[list[Certificate]]:
    """Every way from the certificate up to a root in which each signature is right."""
    if path[-1] in question.roots:
        yield path
        return
    if len(path) == LONGEST_PATH:
        return
    for issuer in issuers(path[-1], question):
        if issuer not in path and checks.problem(path[-1], issuer) is None:
            yield from paths([*path, issuer], question, checks)


def check(path: list[Certificate], question: Question, checks: SignatureChecks) -> Iterator[Finding]:
    """Everything that has to be true for a path whose signatures are right. It goes on after a problem."""
    for depth, certificate in enumerate(path):
        if depth < len(path) - 1:
            yield Finding(depth, f"signed by {certificate.issuer}")
        else:
            yield Finding(depth, "one of the trusted roots")
        yield from check_dates(depth, certificate, question.at)
        # The key that signs the next certificate below was checked with that signature.
        if depth == 0 and certificate.key.is_rsa and (why := signature.weak(certificate.key)):
            yield Finding(depth, why, Problem.ALGORITHM)
        for name in certificate.unknown_critical:
            yield Finding(depth, f"{name} is critical, and is not known here", Problem.CRITICAL)
        if depth > 0:
            yield from check_authority(depth, certificate, path)
        if question.purpose:
            yield from check_purpose(depth, certificate, question.purpose)
        if depth == 0 and question.host:
            yield check_host(certificate, question.host)
        if question.lists is not None and depth < len(path) - 1:
            yield check_revocation(depth, certificate, path[depth + 1], question, checks)


def check_dates(depth: int, certificate: Certificate, at: datetime) -> Iterator[Finding]:
    first, last = certificate.valid_from, certificate.valid_until
    if at < first:
        yield Finding(depth, f"valid only from {day(first)} on, and the date is {day(at)}", Problem.NOT_YET)
    elif at > last:
        yield Finding(depth, f"valid until {day(last)}, and the date is {day(at)}", Problem.EXPIRED)
    else:
        yield Finding(depth, f"valid from {day(first)} to {day(last)}")


def day(moment: datetime) -> str:
    return moment.strftime("%Y-%m-%d")


def check_authority(depth: int, certificate: Certificate, path: list[Certificate]) -> Iterator[Finding]:
    """Whoever signed another certificate has to be an authority that may do it, with so many others under it."""
    constraints = certificate.constraints
    if constraints is None or not constraints.authority:
        yield Finding(
            depth, "signed a certificate, and is not an authority (basicConstraints)", Problem.NOT_AN_AUTHORITY
        )
    if certificate.key_usage is not None and "keyCertSign" not in certificate.key_usage:
        yield Finding(depth, "signed a certificate, and keyUsage has no keyCertSign", Problem.KEY_USAGE)
    under = sum(not other.signs_itself for other in path[1:depth])
    limit = constraints.path_length if constraints else None
    if limit is not None and under > limit:
        text = f"allows {limit} authorities under it (pathlen), and has {under}"
        yield Finding(depth, text, Problem.PATH_LENGTH)
    elif constraints and constraints.authority:
        yield Finding(depth, "an authority" if limit is None else f"an authority, with at most {limit} under it")


def check_purpose(depth: int, certificate: Certificate, purpose: str) -> Iterator[Finding]:
    """The purposes of an authority, when it has them, limit those of the certificates under it."""
    if certificate.purposes is not None and purpose not in certificate.purposes:
        text = f"made for {', '.join(certificate.purposes)} (extendedKeyUsage), and not for {purpose}"
        yield Finding(depth, text, Problem.PURPOSE)
    elif depth == 0 and certificate.key_usage is not None and "digitalSignature" not in certificate.key_usage:
        yield Finding(depth, "keyUsage has no digitalSignature, which TLS 1.3 needs", Problem.PURPOSE)
    elif certificate.purposes is not None:
        yield Finding(depth, f"made for {', '.join(certificate.purposes)}")


def check_host(certificate: Certificate, host: str) -> Finding:
    """The name has to be in subjectAltName. CN is a name for people, and is not looked at (RFC 9525, section 6)."""
    names = certificate.names
    if names is None or not (names.hosts or names.addresses):
        return Finding(0, f"has no name of a host in subjectAltName, and the host is {host}", Problem.HOST)
    try:
        address = ip_address(host)
    except ValueError:
        match = any(same_host(name, host) for name in names.hosts)
    else:
        match = address in names.addresses
    listed = ", ".join([*names.hosts, *map(str, names.addresses)])
    return Finding(
        0, f"made for {listed}" + ("" if match else f", and not for {host}"), None if match else Problem.HOST
    )


def same_host(name: str, host: str) -> bool:
    """*.party.test is any one name before .party.test. The star is the whole first part, with two parts after it."""
    name, host = name.lower(), host.lower().removesuffix(".")
    if not name.startswith("*."):
        return name == host and "*" not in name
    first, _, rest = host.partition(".")
    return bool(first) and rest == name[2:] and "." in rest and "*" not in rest


def check_revocation(
    depth: int, certificate: Certificate, issuer: Certificate, question: Question, checks: SignatureChecks
) -> Finding:
    """Every list that the issuer signed counts against the certificate, and only one that is in date counts for it."""
    assert question.lists is not None
    good, bad = None, Finding(depth, f"no list of revoked certificates of {issuer.subject} was given", Problem.NO_LIST)
    for revoked in question.lists:
        if revoked.issuer.data != issuer.subject.data:
            continue
        if issuer.key_usage is not None and "cRLSign" not in issuer.key_usage:
            bad = Finding(depth, f"{issuer.subject} may not sign lists: keyUsage has no cRLSign", Problem.BAD_LIST)
        elif wrong := checks.problem(revoked, issuer):
            bad = Finding(depth, f"the list of {issuer.subject}: {wrong[1]}", Problem.BAD_LIST)
        elif revoked.unknown_critical:
            names = ", ".join(revoked.unknown_critical)
            bad = Finding(depth, f"the list has {names}, critical and not known here", Problem.BAD_LIST)
        elif certificate.serial in revoked.serials:
            return Finding(depth, f"{issuer.subject} took it back: it is in the list", Problem.REVOKED)
        elif revoked.next is None or not revoked.made <= question.at <= revoked.next:
            until = day(revoked.next) if revoked.next else "a date that it does not say"
            bad = Finding(depth, f"the list is from {day(revoked.made)} to {until}", Problem.OLD_LIST)
        else:
            good = Finding(depth, f"not in the list of revoked certificates of {issuer.subject}")
    return good or bad
