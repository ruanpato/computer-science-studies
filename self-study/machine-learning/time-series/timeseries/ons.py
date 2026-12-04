"""The hourly load of the Brazilian power system, published by ONS, the operator of that system.

Each file has a year, with a row per hour and subsystem: `N;NORTE;2016-01-01 00:00:00;4857.53100000`, in mean megawatts.
The times are those of the clock of Brasilia and say nothing about the daylight saving time, which ended in 2019:

- when the clock went forward, at midnight, that hour did not exist; its row is there, without a value or with a zero;
- when it went back, the hour from 23:00 happened twice and has one row. Its value is that of the first time: the load falls
  from 22:00 to 23:00 as on other Saturdays, and from 23:00 to midnight twice as much. The second time has no reading.
"""

import csv
import hashlib
import io
import tomllib
from datetime import UTC, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ZONE = ZoneInfo("America/Sao_Paulo")
ROOT = Path(__file__).resolve().parents[4]
YEARS = (2016, 2017, 2018, 2019)
DATASETS = [f"ons-load-curve-{year}" for year in YEARS]
COLUMNS = ["id_subsistema", "nom_subsistema", "din_instante", "val_cargaenergiahomwmed"]
NAMES = {"N": "Norte", "NE": "Nordeste", "S": "Sul", "SE": "Sudeste"}


class MissingDatasetError(FileNotFoundError):
    """A file of the public series is not in data/, or is another one; the message says how to fetch it."""


def files(root: Path = ROOT) -> list[Path]:
    """The four files, each one checked against the SHA-256 of datasets.toml."""
    registry = tomllib.loads((root / "datasets.toml").read_text(encoding="utf-8"))["datasets"]
    found = []
    for name in DATASETS:
        entry = registry[name]
        path = root / "data" / name / entry["url"].rsplit("/", 1)[-1]
        if not path.is_file():
            raise MissingDatasetError(
                f"the load curve of ONS is not in {path.parent}; fetch it from the root of the repository with"
                f" 'uv run tools/fetch_dataset.py {' '.join(DATASETS)}' (6.1 MB, CC BY)"
            )
        if hashlib.sha256(path.read_bytes()).hexdigest() != entry["sha256"]:
            raise MissingDatasetError(
                f"{path} has another SHA-256 than the one in datasets.toml; fetch it again with --force, and if it is"
                " still another one, ONS corrected the file after it was registered"
            )
        found.append(path)
    return found


def to_utc(wall: datetime) -> datetime | None:
    """The instant of a time of the clock of Brasilia, the first one if it happened twice, and None if it never did."""
    instant = wall.replace(tzinfo=ZONE, fold=0).astimezone(UTC)
    return instant if instant.astimezone(ZONE).replace(tzinfo=None) == wall else None


def parse(text: str) -> list[tuple[str, datetime, float]]:
    """The readings of a file: (subsystem, instant in UTC, mean megawatts). Hours without a value are left for the gaps."""
    rows = csv.reader(io.StringIO(text), delimiter=";")
    header = next(rows, [])
    if header != COLUMNS:
        raise ValueError(
            f"the file starts with {';'.join(header)[:80]!r}, and not with the columns of the load curve"
        )
    readings = []
    for line, row in enumerate(rows, start=2):
        if len(row) != len(COLUMNS) or row[0] not in NAMES:
            raise ValueError(f"line {line} is not a reading of the load curve: {';'.join(row)[:80]!r}")
        instant = to_utc(datetime.fromisoformat(row[2]))
        if instant is not None and row[3]:
            readings.append((row[0], instant, float(row[3])))
    return readings


def read(root: Path = ROOT) -> list[tuple[str, datetime, float]]:
    return [reading for path in files(root) for reading in parse(path.read_text(encoding="utf-8"))]
