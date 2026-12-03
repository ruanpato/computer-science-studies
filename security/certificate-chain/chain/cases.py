"""Certificates to refuse and to accept, made by the scripts of openssl/, and what "openssl verify" says of each one."""

import base64
import hashlib
import re
import subprocess
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from chain import WORK
from chain.certificate import blocks, certificates, revocation_lists
from chain.verify import Problem, Question, Verdict, verify

FOLDER = WORK / "build" / "pki"
DATE = datetime(2026, 6, 1, tzinfo=UTC)
PURPOSES = {"serverAuth": "sslserver", "clientAuth": "sslclient"}


@dataclass(frozen=True)
class Case:
    name: str
    what: str
    file: str = "party"
    others: tuple[str, ...] = ("kitchen",)
    root: str = "root"
    lists: tuple[str, ...] | None = None
    host: str | None = None
    purpose: str | None = None
    problems: tuple[Problem, ...] = ()  # what chain finds: nothing when it accepts
    openssl: bool | None = None  # what openssl does, when it is not the same
    why: str = ""  # why it is not


CASES = (
    Case("good", "a root, an intermediate and a server"),
    Case("host", "the same, for the server party.test", host="party.test", purpose="serverAuth"),
    Case("star", "the same, for cake.party.test, which is under *.party.test", host="cake.party.test"),
    Case("not-critical", "an extension that nobody knows, and that is not critical", "unknown"),
    Case("expired", "a certificate after its last day", "expired", problems=(Problem.EXPIRED,)),
    Case("not-yet", "a certificate before its first day", "future", problems=(Problem.NOT_YET,)),
    Case(
        "old-issuer", "a good certificate from an expired issuer", others=("old-kitchen",), problems=(Problem.EXPIRED,)
    ),
    Case("no-issuer", "the intermediate is missing", others=(), problems=(Problem.NO_ISSUER,)),
    Case(
        "stranger", "signed by a root that is not trusted", "by-stranger", ("stranger",), problems=(Problem.NO_ISSUER,)
    ),
    Case(
        "impostor",
        "signed by another key, of a root with the name of the trusted one",
        "by-impostor",
        ("impostor",),
        problems=(Problem.NO_ISSUER,),
    ),
    Case("tampered", "one letter of the name was changed", "tampered", problems=(Problem.SIGNATURE,)),
    Case(
        "by-server",
        "signed with the key of the server, which is no authority",
        "by-server",
        ("party", "kitchen"),
        problems=(Problem.NOT_AN_AUTHORITY, Problem.KEY_USAGE, Problem.PATH_LENGTH),
    ),
    Case(
        "too-long",
        "an intermediate under one that allows none (pathlen:0)",
        "by-pantry",
        ("pantry", "kitchen"),
        problems=(Problem.PATH_LENGTH,),
    ),
    Case(
        "no-signing",
        "the issuer is an authority, and its keyUsage does not let it sign certificates",
        "by-no-signing",
        ("no-signing",),
        problems=(Problem.KEY_USAGE,),
    ),
    Case(
        "unsaid",
        "the issuer may sign certificates (keyUsage), and does not say that it is an authority",
        "by-unsaid",
        ("unsaid",),
        problems=(Problem.NOT_AN_AUTHORITY,),
    ),
    Case(
        "critical",
        "an extension that nobody knows, and that is critical",
        "unknown-critical",
        problems=(Problem.CRITICAL,),
    ),
    Case("other-host", "asked for snail.test", host="snail.test", problems=(Problem.HOST,)),
    Case(
        "client", "a certificate for clients, in a server", "client", purpose="serverAuth", problems=(Problem.PURPOSE,)
    ),
    Case("not-revoked", "with the lists of revoked certificates", lists=("kitchen", "root")),
    Case("revoked", "in the list of its issuer", "revoked", lists=("kitchen", "root"), problems=(Problem.REVOKED,)),
    Case(
        "revoked-issuer",
        "its issuer is in the list of the root",
        lists=("kitchen", "root-without-kitchen"),
        problems=(Problem.REVOKED,),
    ),
    Case("old-list", "the list is out of date", lists=("old-list", "root"), problems=(Problem.OLD_LIST,)),
    Case("no-list", "the list of the root is missing", lists=("kitchen",), problems=(Problem.NO_LIST,)),
    Case(
        "sha1",
        "signed with SHA-1",
        "sha1",
        problems=(Problem.ALGORITHM,),
        openssl=True,
        why="it looks at the strength of keys and digests only with -auth_level",
    ),
    Case(
        "short-key",
        "a key of 1024 bits",
        "short-key",
        problems=(Problem.ALGORITHM,),
        openssl=True,
        why="the same",
    ),
    Case(
        "common-name",
        "the name of the host only in CN",
        "common-name",
        host="party.test",
        problems=(Problem.HOST,),
        openssl=True,
        why="it looks at CN when there is no name in subjectAltName, and RFC 9525 does not",
    ),
    Case(
        "unsaid-root",
        "the same as unsaid, and the issuer is the trusted root",
        "by-old-root",
        (),
        "old-root",
        problems=(Problem.NOT_AN_AUTHORITY,),
        openssl=True,
        why="from a root that the reader trusts, keyCertSign is enough for it",
    ),
    Case(
        "constrained",
        "the issuer may sign only for party.test (nameConstraints, critical)",
        "by-constrained",
        ("constrained",),
        problems=(Problem.CRITICAL,),
        openssl=True,
        why="it knows nameConstraints, and chain refuses what it does not know",
    ),
    Case(
        "other-letters",
        "the issuer has the same name in capitals",
        others=("shouting",),
        problems=(Problem.NO_ISSUER,),
        openssl=True,
        why="it ignores the case of letters in names, as RFC 5280 asks, and chain compares the bytes",
    ),
    Case(
        "trusted-intermediate",
        "the reader trusts the intermediate, and does not have the root",
        others=(),
        root="kitchen",
        openssl=False,
        why="it wants a root that signs itself, unless it gets -partial_chain",
    ),
)


def recipe() -> str:
    """Changes when a script or the configuration does, and the certificates have to be made again."""
    return hashlib.sha256(b"".join(path.read_bytes() for path in sorted((WORK / "openssl").iterdir()))).hexdigest()


def is_made(folder: Path = FOLDER) -> bool:
    return (folder / "recipe").exists() and (folder / "recipe").read_text() == recipe()


def make(folder: Path = FOLDER) -> None:
    """Runs the two scripts of openssl/, and changes one letter of a certificate."""
    (folder / "recipe").unlink(missing_ok=True)
    for script in ("make-chain.sh", "make-cases.sh"):
        subprocess.run(["sh", str(WORK / "openssl" / script), str(folder)], check=True, capture_output=True, text=True)
    party = blocks((folder / "party.crt").read_bytes(), "CERTIFICATE")[0]
    write_certificate(folder / "tampered.crt", party.replace(b"party.test", b"pasty.test", 1))
    (folder / "recipe").write_text(recipe())


def write_certificate(path: Path, data: bytes) -> None:
    text = base64.encodebytes(data).decode()
    path.write_text(f"-----BEGIN CERTIFICATE-----\n{text}-----END CERTIFICATE-----\n")


def ask_chain(case: Case, folder: Path) -> Verdict:
    question = Question(
        roots=certificates(folder / f"{case.root}.crt"),
        at=DATE,
        others=[certificate for name in case.others for certificate in certificates(folder / f"{name}.crt")],
        host=case.host,
        purpose=case.purpose,
        lists=None if case.lists is None else [revocation_lists(folder / f"{name}.crl")[0] for name in case.lists],
    )
    return verify(certificates(folder / f"{case.file}.crt")[0], question)


def command(case: Case, folder: Path) -> list[str]:
    """The same question for openssl."""
    arguments = ["openssl", "verify", "-no-CApath", "-no-CAstore", "-attime", str(int(DATE.timestamp()))]
    arguments += ["-CAfile", str(folder / f"{case.root}.crt")]
    for name in case.others:
        arguments += ["-untrusted", str(folder / f"{name}.crt")]
    if case.lists is not None:
        arguments.append("-crl_check_all")
        for name in case.lists:
            arguments += ["-CRLfile", str(folder / f"{name}.crl")]
    if case.host:
        arguments += ["-verify_hostname", case.host]
    if case.purpose:
        arguments += ["-purpose", PURPOSES[case.purpose]]
    return [*arguments, str(folder / f"{case.file}.crt")]


def ask_openssl(arguments: list[str]) -> tuple[bool, dict[int, str]]:
    """If openssl accepts, and the number and the text of each problem that it finds."""
    result = subprocess.run(arguments, check=False, capture_output=True, text=True)
    found = re.findall(r"^error (\d+) at \d+ depth lookup: (.*)$", result.stderr, flags=re.MULTILINE)
    if result.returncode and not found:
        raise RuntimeError(f"openssl did not answer: {result.stderr.strip()}")
    return result.returncode == 0, {int(number): text for number, text in found}
