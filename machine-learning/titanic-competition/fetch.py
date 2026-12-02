#!/usr/bin/env -S uv run --no-project
"""Puts the files of the Kaggle Titanic competition into data/titanic/titanic.zip and checks them.

Run it on the host, not in the container: it needs the network and, without --zip, the Kaggle API token of
the account that joined the competition, configured outside the repository as the Kaggle client documents.
This script never reads the token; the client does.

    uv run --no-project fetch.py --zip PATH/titanic.zip   # a zip downloaded from the Data page
    uv run --no-project fetch.py                          # download with the Kaggle client
    uv run --no-project fetch.py --check                  # check the file already in data/titanic/

The download runs `kaggle competitions download -c titanic` of the kaggle package 2.2.5 through uvx, which
fetches that package and its dependencies from PyPI the first time. The zip is kept only when train.csv and
test.csv inside it have the SHA-256 this work was written for; a file already there is replaced only with
--force.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from titanic.data import (
    COMPETITION,
    MEMBERS,
    ZIP_PATH,
    ZIP_SHA256,
    DataChanged,
    check_members,
    read_zip_members,
    sha256_file,
)

KAGGLE = "kaggle==2.2.5"


def check(path: Path) -> list[str]:
    """Lines that describe a checked zip; DataChanged when it is not the expected one."""
    members = read_zip_members(path)
    check_members(members, str(path))
    lines = [
        f"{name}: {len(members[name]):,} bytes, SHA-256 ok"
        for name in sorted(members)
        if name in MEMBERS
    ]
    digest = sha256_file(path)
    if digest == ZIP_SHA256:
        lines.append(f"{path.name}: SHA-256 ok")
    else:
        lines.append(
            f"{path.name}: SHA-256 {digest}, not {ZIP_SHA256}, but the files inside it are the same"
        )
    return lines


def download(folder: Path) -> Path:
    uvx = shutil.which("uvx")
    if not uvx:
        raise SystemExit(
            "uvx is not on the PATH; install uv, or download the zip from the Data page and use --zip"
        )
    command = [
        uvx,
        "--from",
        KAGGLE,
        "kaggle",
        "competitions",
        "download",
        "-c",
        COMPETITION,
        "-p",
        str(folder),
    ]
    print("running:", " ".join(command[1:]))
    if subprocess.run(command, check=False).returncode != 0:
        raise SystemExit(
            "the Kaggle client failed; check that the API token is configured and that this account has joined "
            "the competition at https://www.kaggle.com/competitions/titanic, or download the zip from the Data "
            "page and use --zip"
        )
    found = sorted(folder.glob("*.zip"))
    if not found:
        raise SystemExit(f"the Kaggle client wrote no zip into {folder}")
    return found[0]


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "--zip", type=Path, help="a titanic.zip downloaded from the Data page"
    )
    parser.add_argument(
        "--check", action="store_true", help="only check the file in data/titanic/"
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="replace a file in data/titanic/ that differs",
    )
    args = parser.parse_args()
    try:
        if args.check:
            if not ZIP_PATH.is_file():
                print(f"there is no {ZIP_PATH}", file=sys.stderr)
                return 1
            print("\n".join(check(ZIP_PATH)))
            return 0
        with tempfile.TemporaryDirectory() as tmp:
            source = args.zip if args.zip else download(Path(tmp))
            if not source.is_file():
                print(f"there is no file {source}", file=sys.stderr)
                return 1
            lines = check(source)
            if (
                ZIP_PATH.is_file()
                and sha256_file(ZIP_PATH) != sha256_file(source)
                and not args.force
            ):
                print(
                    f"{ZIP_PATH} is there with other content; use --force to replace it",
                    file=sys.stderr,
                )
                return 1
            ZIP_PATH.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, ZIP_PATH)
        print("\n".join(lines))
        print(f"saved to {ZIP_PATH}")
        return 0
    except DataChanged as error:
        print(f"error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
