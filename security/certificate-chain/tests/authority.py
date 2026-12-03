"""What the tests share: a fresh authority, made once by the scripts of openssl/ in a temporary folder."""

import atexit
import shutil
import subprocess
import tempfile
from datetime import datetime
from functools import cache
from pathlib import Path

from chain import cases
from chain.certificate import Certificate, certificates


@cache
def folder() -> Path:
    path = Path(tempfile.mkdtemp())
    atexit.register(shutil.rmtree, path, ignore_errors=True)
    cases.make(path)
    return path


def read(name: str) -> Certificate:
    return certificates(folder() / f"{name}.crt")[0]


def openssl(*arguments: str | Path, data: bytes = b"") -> bytes:
    result = subprocess.run(["openssl", *map(str, arguments)], check=False, input=data, capture_output=True)
    if result.returncode:
        raise AssertionError(f"openssl {arguments[0]} failed: {result.stderr.decode()}")
    return result.stdout


def issue(
    file: str, subject: str, key: str, issuer: str, issuer_key: str, dates: tuple[datetime, datetime], extensions: str
) -> None:
    """Signs a certificate with any extensions. Without an issuer, it signs itself. The keys are those of the folder."""
    root = folder()
    sections = root / f"{file}.cnf"
    sections.write_text(extensions)
    who = (
        ("-CA", root / f"{issuer}.crt", "-CAkey", root / f"{issuer_key}.key")
        if issuer
        else ("-key", root / f"{key}.key")
    )
    first, last = (f"{date:%Y%m%d%H%M%SZ}" for date in dates)
    subject_key = ("-force_pubkey", root / f"{key}.key") if issuer else ()
    openssl(
        *("x509", "-new", "-subj", subject, *subject_key, *who, "-sha256"),
        *("-not_before", first, "-not_after", last, "-extfile", sections, "-out", root / f"{file}.crt"),
    )
