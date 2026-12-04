"""The database: a hypertable of TimescaleDB, loaded in a way that can be repeated, and the queries of sql/."""

import io
import os
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import psycopg2
from psycopg2 import sql

FOLDER = Path(__file__).resolve().parent.parent / "sql"
DATABASE = "time_series"

# The local, throwaway credentials of compose.yaml.
SERVICE = {
    "PGHOST": "postgres",
    "PGUSER": "study",
    "PGPASSWORD": "study-local-only",
    "PGDATABASE": "study",
}


class NotLoadedError(RuntimeError):
    """The database, or a region of it, was not loaded; the message says how to load it."""


@dataclass(frozen=True)
class Region:
    code: str
    name: str
    time_zone: str


@dataclass(frozen=True)
class Loaded:
    """What a load did with its rows."""

    new: int
    corrected: int
    repeated: int


def connect(database: str | None = None):
    """A connection that commits each statement by itself and shows every instant in UTC."""
    settings = {name: os.environ.get(name) or value for name, value in SERVICE.items()}
    connection = psycopg2.connect(
        host=settings["PGHOST"],
        user=settings["PGUSER"],
        password=settings["PGPASSWORD"],
        dbname=database or settings["PGDATABASE"],
        port=os.environ.get("PGPORT") or 5432,
        connect_timeout=10,
        options="-c timezone=UTC",
    )
    connection.autocommit = True
    return connection


def name() -> str:
    return os.environ.get("TIME_SERIES_DATABASE") or DATABASE


def _on_server(statement: str, database: str) -> None:
    """Creates or drops a database, only with a name that belongs to this work."""
    if not database.startswith((DATABASE, f"test_{DATABASE}")):
        raise ValueError(f"{database} is not a database of this work: call it {DATABASE}...")
    connection = connect()
    try:
        with connection.cursor() as cursor:
            cursor.execute(sql.SQL(statement).format(sql.Identifier(database)))
    finally:
        connection.close()


def drop(database: str) -> None:
    _on_server("DROP DATABASE IF EXISTS {} WITH (FORCE)", database)


def create(database: str):
    """A new, empty database with the tables of schema.sql, in place of the one with the same name."""
    drop(database)
    _on_server("CREATE DATABASE {}", database)
    connection = connect(database)
    with connection.cursor() as cursor:
        for statement in statements("schema.sql"):
            cursor.execute(statement)
    return connection


def open_loaded(database: str):
    """A connection to a database that `create` made before."""
    try:
        return connect(database)
    except psycopg2.OperationalError as error:
        if "does not exist" in str(error):
            raise NotLoadedError(
                f"the database {database} does not exist; run the command load first"
            ) from None
        raise


def open_or_create(database: str):
    try:
        return open_loaded(database)
    except NotLoadedError:
        return create(database)


def text(file: str) -> str:
    return (FOLDER / file).read_text(encoding="utf-8")


def statements(file: str) -> list[str]:
    """The statements of a script, which end with a semicolon at the end of a line. A continuous aggregate cannot be
    created in the same transaction as other statements, so each one is sent alone."""
    found: list[str] = []
    lines: list[str] = []
    for line in text(file).splitlines():
        lines.append(line)
        if line.endswith(";"):
            found.append("\n".join(lines))
            lines = []
    return found


def ingest(connection, regions: Iterable[Region], readings: Iterable[tuple[str, datetime, float]]) -> Loaded:
    """Copies the rows to a temporary table and moves them to the hypertable, all in one transaction."""
    packed = io.StringIO()
    for code, instant, megawatts in readings:
        packed.write(f"{code}\t{instant.isoformat()}\t{megawatts!r}\n")
    packed.seek(0)
    connection.autocommit = False
    try:
        with connection, connection.cursor() as cursor:
            for region in regions:
                cursor.execute(
                    "INSERT INTO region VALUES (%s, %s, %s) ON CONFLICT (region_code) DO UPDATE"
                    " SET region_name = excluded.region_name, time_zone = excluded.time_zone",
                    (region.code, region.name, region.time_zone),
                )
            cursor.execute(
                "CREATE TEMPORARY TABLE incoming (region_code text, instant timestamptz,"
                " megawatts double precision) ON COMMIT DROP"
            )
            cursor.copy_expert("COPY incoming FROM STDIN", packed)
            cursor.execute(text("incoming_counts.sql"))
            counts = cursor.fetchone()
            cursor.execute(text("ingest.sql"))
            if cursor.rowcount != counts[0] + counts[1]:
                raise RuntimeError(
                    f"{cursor.rowcount} rows were written, and {counts[0] + counts[1]} were new or other"
                )
    finally:
        connection.autocommit = True
    return Loaded(*counts)


def refresh(connection, first: datetime | None = None, last: datetime | None = None) -> None:
    """Brings the continuous aggregate up to date with the hypertable, for all of it or between two instants."""
    with connection.cursor() as cursor:
        cursor.execute(
            "CALL refresh_continuous_aggregate('daily_load', %s::timestamptz, %s::timestamptz)", (first, last)
        )


def query(connection, file: str, **parameters) -> pd.DataFrame:
    """The rows of a query of sql/, with its first column as the index."""
    with connection.cursor() as cursor:
        cursor.execute(text(file), parameters)
        names = [column.name for column in cursor.description]
        frame = pd.DataFrame(cursor.fetchall(), columns=names)
    return frame.set_index(names[0])


def regions(connection) -> list[Region]:
    with connection.cursor() as cursor:
        cursor.execute("SELECT region_code, region_name, time_zone FROM region ORDER BY region_code")
        return [Region(*row) for row in cursor.fetchall()]


def span(connection, region: str) -> tuple[datetime, datetime]:
    """The first and the last reading of a region."""
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT min(instant), max(instant) FROM load_reading WHERE region_code = %s", (region,)
        )
        first, last = cursor.fetchone()
    if first is None:
        known = ", ".join(found.code for found in regions(connection)) or "none"
        raise NotLoadedError(f"there is no reading of the region {region}; the regions loaded are: {known}")
    return first, last


def readings(connection, region: str) -> pd.Series:
    """The rows of a region as they are, gaps included: what the calculations in pandas start from."""
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT instant, megawatts FROM load_reading WHERE region_code = %s ORDER BY instant", (region,)
        )
        rows = cursor.fetchall()
    index = pd.DatetimeIndex([row[0] for row in rows], tz="UTC")
    return pd.Series([row[1] for row in rows], index=index, name="megawatts", dtype=float)


@dataclass(frozen=True)
class HourlySeries:
    """The series that the models read: one value per hour, and which of them were filled."""

    instants: pd.DatetimeIndex
    megawatts: np.ndarray
    filled: np.ndarray


def hourly_series(connection, region: str) -> HourlySeries:
    first, last = span(connection, region)
    frame = query(connection, "series.sql", region=region, first=first, last=last)
    return HourlySeries(
        pd.DatetimeIndex(frame.index, tz="UTC"),
        frame["megawatts"].to_numpy(dtype=float),
        frame["filled"].to_numpy(dtype=bool),
    )


def chunks(connection) -> int:
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT count(*) FROM timescaledb_information.chunks WHERE hypertable_name = 'load_reading'"
        )
        return cursor.fetchone()[0]


def chunks_read(connection, region: str, first: datetime, last: datetime) -> int:
    """How many chunks the plan of a query between two instants reads."""
    with connection.cursor() as cursor:
        cursor.execute(
            "EXPLAIN SELECT avg(megawatts) FROM load_reading"
            " WHERE region_code = %s AND instant >= %s AND instant < %s",
            (region, first, last),
        )
        plan = "\n".join(row[0] for row in cursor.fetchall())
    return len({word for word in plan.split() if word.startswith("_hyper_") and word.endswith("_chunk")})
