"""The passenger lists: where they are, their SHA-256, and a reader that turns each row into a Passenger.

The competition files come from Kaggle as titanic.zip, which the user downloads with an account that took
part in the competition, and which lands in data/titanic/ at the root of the repository, a folder Git
ignores. The rules of the competition do not allow the files to be published, so none of their rows is in
this repository: the tests and the demo read the invented passengers of samples/ and of
titanic.synthetic. This module uses the standard library only, so that fetch.py can import it outside
the container.
"""

from __future__ import annotations

import csv
import hashlib
import io
import zipfile
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path

WORK = Path(__file__).resolve().parent.parent
ROOT = WORK.parent.parent
DATA_DIR = ROOT / "data" / "titanic"
ZIP_PATH = DATA_DIR / "titanic.zip"
SAMPLES = WORK / "samples"
SAMPLE_PASSENGERS = SAMPLES / "gravy-boat.csv"
BUILD = WORK / "build"

COMPETITION = "titanic"
ZIP_SHA256 = "bb1bda464cc6819d412b41d34be69fd89d26b372dc24c09421c3dbca1b0dbe9f"
MEMBERS = {
    "train.csv": "7d118fef8b6ccf7f81111877bc388536f7b1e498a655e3d649d19aaa010e9f6f",
    "test.csv": "56023b9948236f3c7a1c9448fcf418b283e109ef177fa8c7e069158dd7dd52b2",
    "gender_submission.csv": "7a262a7f4cb807f53911dccc84257ed3976b21b7b50ffc468b58446bff8bb6a4",
}
FETCH_HINT = (
    "download titanic.zip from https://www.kaggle.com/competitions/titanic/data with an account that has "
    "joined the competition, then, from the root of the repository: "
    "uv run --no-project machine-learning/titanic-competition/fetch.py --zip PATH/titanic.zip "
    "(or, with the Kaggle API token configured: uv run --no-project "
    "machine-learning/titanic-competition/fetch.py)"
)

TRAIN_COLUMNS = (
    "PassengerId",
    "Survived",
    "Pclass",
    "Name",
    "Sex",
    "Age",
    "SibSp",
    "Parch",
    "Ticket",
    "Fare",
    "Cabin",
    "Embarked",
)
TEST_COLUMNS = tuple(c for c in TRAIN_COLUMNS if c != "Survived")


class DataMissing(Exception):
    """The competition files are not where they are looked for."""


class DataChanged(Exception):
    """A file is there, but its SHA-256 is not the registered one."""


class BadRow(ValueError):
    """A row of a passenger list that cannot be read."""


@dataclass(frozen=True)
class Passenger:
    """One row of a passenger list; None stands for an empty field."""

    passenger_id: int
    pclass: int
    name: str
    sex: str
    age: float | None
    sibsp: int
    parch: int
    ticket: str
    fare: float | None
    cabin: str | None
    embarked: str | None
    survived: int | None = None


@dataclass(frozen=True)
class Voyage:
    """A training list with outcomes and a test list without them, with where they came from."""

    train: list[Passenger]
    test: list[Passenger]
    source: str
    competition: bool


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def _optional_float(text: str, field: str, line: int) -> float | None:
    if text.strip() == "":
        return None
    try:
        return float(text)
    except ValueError:
        raise BadRow(f"line {line}: {field} is {text!r}, not a number") from None


def _integer(text: str, field: str, line: int) -> int:
    try:
        return int(text)
    except ValueError:
        raise BadRow(f"line {line}: {field} is {text!r}, not a whole number") from None


def read_passengers(text: str, labelled: bool | None = None) -> list[Passenger]:
    """The passengers of a CSV text in the columns of the competition; with labelled=None, the presence
    of the Survived column decides. Empty fields become None; a row that cannot be read raises BadRow
    with its line number."""
    reader = csv.DictReader(io.StringIO(text.lstrip("﻿")))
    header = tuple(reader.fieldnames or ())
    has_outcome = "Survived" in header
    if labelled is None:
        labelled = has_outcome
    expected = TRAIN_COLUMNS if labelled else TEST_COLUMNS
    missing = [c for c in expected if c not in header]
    if missing:
        raise BadRow(f"line 1: the header has no {', '.join(missing)}")
    passengers = []
    for line, row in enumerate(reader, start=2):
        if None in row:
            raise BadRow(f"line {line}: more fields than the header")
        sex = row["Sex"].strip()
        if sex not in ("male", "female"):
            raise BadRow(f"line {line}: Sex is {sex!r}, not male or female")
        survived = None
        if labelled:
            survived = _integer(row["Survived"], "Survived", line)
            if survived not in (0, 1):
                raise BadRow(f"line {line}: Survived is {survived}, not 0 or 1")
        pclass = _integer(row["Pclass"], "Pclass", line)
        if pclass not in (1, 2, 3):
            raise BadRow(f"line {line}: Pclass is {pclass}, not 1, 2 or 3")
        passengers.append(
            Passenger(
                passenger_id=_integer(row["PassengerId"], "PassengerId", line),
                pclass=pclass,
                name=row["Name"].strip(),
                sex=sex,
                age=_optional_float(row["Age"], "Age", line),
                sibsp=_integer(row["SibSp"], "SibSp", line),
                parch=_integer(row["Parch"], "Parch", line),
                ticket=row["Ticket"].strip(),
                fare=_optional_float(row["Fare"], "Fare", line),
                cabin=row["Cabin"].strip() or None,
                embarked=row["Embarked"].strip() or None,
                survived=survived,
            )
        )
    ids = [p.passenger_id for p in passengers]
    if len(set(ids)) != len(ids):
        raise BadRow("a PassengerId appears more than once")
    return passengers


def write_passengers(passengers: Iterable[Passenger], labelled: bool) -> str:
    """The CSV text of a list of passengers, in the columns of the competition."""

    def number(value: float | None) -> str:
        if value is None:
            return ""
        return str(int(value)) if float(value).is_integer() else repr(value)

    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(TRAIN_COLUMNS if labelled else TEST_COLUMNS)
    for p in passengers:
        row = [
            p.passenger_id,
            p.pclass,
            p.name,
            p.sex,
            number(p.age),
            p.sibsp,
            p.parch,
            p.ticket,
            number(p.fare),
            p.cabin or "",
            p.embarked or "",
        ]
        if labelled:
            row.insert(1, p.survived)
        writer.writerow(row)
    return out.getvalue()


def check_members(members: dict[str, bytes], where: str) -> None:
    """Raises DataChanged unless train.csv and test.csv are there, and unless every file of MEMBERS that is
    there has its registered SHA-256."""
    for name in ("train.csv", "test.csv"):
        if name not in members:
            raise DataChanged(f"{where} has no {name}; {FETCH_HINT}")
    for name in sorted(set(members) & set(MEMBERS)):
        digest = sha256_bytes(members[name])
        if digest != MEMBERS[name]:
            raise DataChanged(
                f"{name} in {where} has the SHA-256 {digest}, not {MEMBERS[name]}: it is not the file "
                f"this work was written for; {FETCH_HINT}"
            )


def read_zip_members(path: Path) -> dict[str, bytes]:
    with zipfile.ZipFile(path) as archive:
        return {
            Path(info.filename).name: archive.read(info)
            for info in archive.infolist()
            if Path(info.filename).name in MEMBERS
        }


def read_dir_members(path: Path) -> dict[str, bytes]:
    return {
        name: (path / name).read_bytes() for name in MEMBERS if (path / name).is_file()
    }


def load_competition(path: Path | None = None) -> Voyage:
    """The training and test lists of the competition, from titanic.zip or from a folder that holds
    train.csv and test.csv (as on Kaggle), after their SHA-256 are checked."""
    path = Path(path) if path else ZIP_PATH
    if path.is_dir():
        members = read_dir_members(path)
    elif path.is_file():
        try:
            members = read_zip_members(path)
        except zipfile.BadZipFile:
            raise DataChanged(f"{path} is not a zip archive; {FETCH_HINT}") from None
    else:
        raise DataMissing(f"the competition files are not at {path}; {FETCH_HINT}")
    check_members(members, str(path))
    return Voyage(
        train=read_passengers(members["train.csv"].decode("utf-8"), labelled=True),
        test=read_passengers(members["test.csv"].decode("utf-8"), labelled=False),
        source="the passenger lists of the Kaggle competition",
        competition=True,
    )


def competition_available(path: Path | None = None) -> bool:
    return Path(path or ZIP_PATH).exists()


def load_sample() -> list[Passenger]:
    """The hand-written passengers of the Gravy Boat, with their outcomes."""
    return read_passengers(SAMPLE_PASSENGERS.read_text(encoding="utf-8"), labelled=True)


def outcomes(passengers: Sequence[Passenger]) -> list[int]:
    missing = [p.passenger_id for p in passengers if p.survived is None]
    if missing:
        raise ValueError(f"passengers without an outcome: {missing[:5]}")
    return [int(p.survived) for p in passengers]  # type: ignore[arg-type]
