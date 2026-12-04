"""Where the readings come from: the invented villages, and the load curve of ONS when its files were fetched."""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime

from timeseries import ons, synthetic
from timeseries.database import Region

Readings = list[tuple[str, datetime, float]]


@dataclass(frozen=True)
class Source:
    name: str
    about: str
    regions: tuple[Region, ...]
    read: Callable[[], Readings]


def villages() -> Readings:
    return [reading for village in synthetic.VILLAGES for reading in synthetic.readings(village)]


SOURCES = {
    "synthetic": Source(
        "synthetic",
        "invented: two villages, two years, with known parts and gaps",
        tuple(Region(village.code, village.name, str(synthetic.ZONE)) for village in synthetic.VILLAGES),
        villages,
    ),
    "ons": Source(
        "ons",
        "the load of the four subsystems of Brazil, 2016 to 2019, from ONS",
        tuple(Region(code, name, str(ons.ZONE)) for code, name in ons.NAMES.items()),
        ons.read,
    ),
}
