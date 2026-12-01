#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Downloads a dataset listed in datasets.toml into data/, checks its SHA-256 and shows its licence.

No dataset is committed to the repository. Each entry of datasets.toml says where a file comes from, what
its SHA-256 must be, under which licence it is published and where its terms are:

    [datasets.iris]
    url = "https://example.org/iris.csv"
    sha256 = "..."
    licence = "CC BY 4.0"
    source = "https://example.org/iris"     # the page with the terms
    file = "iris.csv"                       # optional; the last part of the URL by default

The data of a Kaggle competition is downloaded only with a Kaggle account that accepted the rules of the
competition, so such an entry names the competition and its url is the data page:

    [datasets.titanic]
    url = "https://www.kaggle.com/competitions/titanic/data"
    ...
    kaggle = "titanic"                      # the competition; the file is fetched by hand

For such an entry nothing is downloaded: a file already in data/<name>/ is checked, and a missing file is
reported with the ways to get it, without failing.

Usage:
    tools/fetch_dataset.py --list               # every dataset, with its licence
    tools/fetch_dataset.py iris                 # download into data/iris/iris.csv and check it
    tools/fetch_dataset.py iris --force         # replace a file whose checksum differs

The file is downloaded to a temporary name and kept only when its checksum matches. A file that is already
there is checked, and never replaced without --force.
"""
from __future__ import annotations

import argparse
import hashlib
import os
import sys
import tempfile
import tomllib
import urllib.parse
import urllib.request
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
REQUIRED = ("url", "sha256", "licence", "source")
CHUNK = 1 << 20


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(CHUNK), b""):
            digest.update(block)
    return digest.hexdigest()


def load_registry(path: Path) -> dict:
    if not path.is_file():
        raise SystemExit(f"No registry at {path}.")
    with open(path, "rb") as fh:
        datasets = tomllib.load(fh).get("datasets", {})
    for name, entry in datasets.items():
        missing = [k for k in REQUIRED if not entry.get(k)]
        if missing:
            raise SystemExit(f"{path.name}: dataset '{name}' has no {', '.join(missing)}.")
        if len(entry["sha256"]) != 64:
            raise SystemExit(f"{path.name}: the sha256 of '{name}' is not 64 hexadecimal characters.")
    return datasets


def file_name(entry: dict) -> str:
    return entry.get("file") or Path(urllib.parse.urlparse(entry["url"]).path).name or "data"


def shown(path: Path) -> Path:
    return path.relative_to(ROOT) if path.is_relative_to(ROOT) else path


def by_hand(entry: dict, target: Path) -> int:
    """A Kaggle entry: checks the file if it is there, and otherwise says how to get it."""
    competition = entry["kaggle"]
    if not target.exists():
        print(f"  not here: {shown(target)} is the data of the Kaggle competition '{competition}', which needs a"
              f" Kaggle account that accepted its rules ({entry['source']})")
        print(f"  download {target.name} from {entry['url']} into {shown(target.parent)}, or run"
              f" `kaggle competitions download -c {competition} -p {shown(target.parent)}`, and run this again"
              " to check it")
        return 0
    have = sha256_of(target)
    if have == entry["sha256"].lower():
        print(f"  already in {shown(target)}, checksum ok")
        return 0
    print(f"  error: {target} has another checksum ({have}); download it again from {entry['url']}", file=sys.stderr)
    return 1


def fetch(name: str, entry: dict, dest_root: Path, force: bool) -> int:
    target = dest_root / name / file_name(entry)
    want = entry["sha256"].lower()
    print(f"{name}: {entry['url']}")
    print(f"  licence: {entry['licence']} (terms: {entry['source']})")
    if entry.get("kaggle"):
        return by_hand(entry, target)
    if target.exists():
        have = sha256_of(target)
        if have == want:
            print(f"  already in {shown(target)}, checksum ok")
            return 0
        if not force:
            print(f"  error: {target} exists with another checksum ({have}); use --force to replace it", file=sys.stderr)
            return 1
        print("  the file there has another checksum; replacing it (--force)")
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{target.name}.", dir=target.parent)
    tmp = Path(tmp_name)
    try:
        request = urllib.request.Request(entry["url"], headers={"User-Agent": "computer-science-studies-dataset-fetcher"})
        digest = hashlib.sha256()
        size = 0
        with os.fdopen(fd, "wb") as out, urllib.request.urlopen(request, timeout=60) as response:
            for block in iter(lambda: response.read(CHUNK), b""):
                out.write(block)
                digest.update(block)
                size += len(block)
        have = digest.hexdigest()
        if have != want:
            print(f"  error: the checksum differs\n    expected {want}\n    got      {have}\n  nothing was kept",
                  file=sys.stderr)
            return 1
        os.replace(tmp, target)
        print(f"  saved {size} bytes to {shown(target)}, checksum ok")
        return 0
    except OSError as error:
        print(f"  error: the download failed: {error}", file=sys.stderr)
        return 1
    finally:
        if tmp.exists():
            tmp.unlink()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("names", nargs="*", help="datasets to fetch")
    ap.add_argument("--list", action="store_true", help="list the datasets of the registry")
    ap.add_argument("--force", action="store_true", help="replace a file whose checksum differs")
    ap.add_argument("--registry", type=Path, default=ROOT / "datasets.toml", help="default: datasets.toml at the root")
    ap.add_argument("--dest", type=Path, default=ROOT / "data", help="default: data/ at the root")
    args = ap.parse_args()
    datasets = load_registry(args.registry)
    if args.list or not args.names:
        if not datasets:
            print("No dataset is registered yet.")
        for name, entry in sorted(datasets.items()):
            print(f"{name:24} {entry['licence']:24} {entry['source']}")
        return 0
    unknown = [n for n in args.names if n not in datasets]
    if unknown:
        print(f"error: not in {args.registry.name}: {', '.join(unknown)}", file=sys.stderr)
        return 2
    return max(fetch(n, datasets[n], args.dest, args.force) for n in args.names)


if __name__ == "__main__":
    sys.exit(main())
