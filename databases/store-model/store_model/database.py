"""The databases: loading the scripts, and the queries that look for rows against a dependency."""

import os
import re
from collections.abc import Iterable, Iterator, Sequence
from dataclasses import dataclass, field
from pathlib import Path

import psycopg2
from psycopg2 import errors, sql

from store_model.dependencies import Dependency

FOLDER = Path(__file__).resolve().parent.parent
ORIGINAL_SCHEMA = FOLDER.parent / "store-schema" / "create_schema.sql"
DATABASE = "store_model"

# The local, throwaway credentials of compose.yaml.
SERVICE = {
    "PGHOST": "postgres",
    "PGUSER": "study",
    "PGPASSWORD": "study-local-only",
    "PGDATABASE": "study",
}


@dataclass
class Step:
    """One statement of a script, with the comments above it and the error that it must give."""

    statement: str
    comments: list[str] = field(default_factory=list)
    error: str | None = None


def read_steps(text: str) -> list[Step]:
    """The statements of a script, which end with the semicolon at the end of a line."""
    steps: list[Step] = []
    comments: list[str] = []
    lines: list[str] = []
    for line in text.splitlines():
        if line.startswith("-- fails: "):
            steps[-1].error = line.removeprefix("-- fails: ").strip()
        elif line.startswith("--"):
            comments.append(line.removeprefix("--").strip())
        elif line.strip():
            lines.append(line)
            if line.rstrip().endswith(";"):
                steps.append(Step("\n".join(lines), comments))
                comments, lines = [], []
    if lines:
        raise ValueError(f"the last statement has no semicolon: {lines[0]}")
    return steps


def connect(database: str | None = None):
    """A connection that commits each statement by itself."""
    settings = {name: os.environ.get(name) or value for name, value in SERVICE.items()}
    connection = psycopg2.connect(
        host=settings["PGHOST"],
        user=settings["PGUSER"],
        password=settings["PGPASSWORD"],
        dbname=database or settings["PGDATABASE"],
        connect_timeout=10,
    )
    connection.autocommit = True
    return connection


def execute_on_server(statement: str, database: str) -> None:
    """Creates or drops a database, only with a name that belongs to this work."""
    if not database.startswith((DATABASE, f"test_{DATABASE}")):
        raise ValueError(f"{database} is not a database of this work: call it {DATABASE}...")
    connection = connect()
    with connection.cursor() as cursor:
        cursor.execute(sql.SQL(statement).format(sql.Identifier(database)))
    connection.close()


def drop(database: str) -> None:
    execute_on_server("DROP DATABASE IF EXISTS {}", database)


def load(connection, path: Path, schema: str) -> None:
    """Runs a script with its tables in one schema. Its CREATE DATABASE, if any, is not run."""
    with connection.cursor() as cursor:
        cursor.execute(sql.SQL("SET search_path TO {}").format(sql.Identifier(schema)))
        for step in read_steps(path.read_text(encoding="utf-8")):
            if not step.statement.startswith("CREATE DATABASE"):
                cursor.execute(step.statement)
        cursor.execute("RESET search_path")


def load_everything(database: str):
    """A new database with the original and the decomposed tables, and the sample rows in both."""
    drop(database)
    execute_on_server("CREATE DATABASE {}", database)
    connection = connect(database)
    with connection.cursor() as cursor:
        for schema in ("original", "normalised", "variants"):
            cursor.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(schema)))
    load(connection, ORIGINAL_SCHEMA, "original")
    load(connection, FOLDER / "sql" / "sample_data.sql", "original")
    load(connection, FOLDER / "sql" / "normalised_schema.sql", "normalised")
    load(connection, FOLDER / "sql" / "migrate.sql", "normalised")
    return connection


def violating_query(table: str, dependency: Dependency) -> str:
    """The groups of rows that are equal on the left and not on the right.

    No group means that these rows do not contradict the dependency.
    """
    left, right = (", ".join(sorted(side)) for side in (dependency.left, dependency.right))
    values = right if len(dependency.right) == 1 else f"({right})"
    return (
        f"SELECT {left}\nFROM original.{table}\nGROUP BY {left}\n"
        f"HAVING COUNT(DISTINCT {values}) > 1\nORDER BY {left}"
    )


def violating_groups(cursor, table: str, dependency: Dependency) -> list[tuple]:
    cursor.execute(violating_query(table, dependency))
    return cursor.fetchall()


def counterexample(cursor, table: str, dependency: Dependency) -> list[dict[str, object]]:
    """Two rows that are equal on the left and not on the right, or nothing."""
    groups = violating_groups(cursor, table, dependency)
    if not groups:
        return []
    left, right = sorted(dependency.left), sorted(dependency.right)
    cursor.execute(
        f"SELECT DISTINCT {', '.join(left + right)} FROM original.{table} "
        f"WHERE {' AND '.join(f'{name} = %s' for name in left)} "
        f"ORDER BY {', '.join(right)} LIMIT 2",
        groups[0],
    )
    return [dict(zip(left + right, row, strict=True)) for row in cursor.fetchall()]


def joined_back(
    cursor, table: str, columns: Iterable[str], parts: Sequence[str]
) -> tuple[int, int]:
    """Rows of the original table that the join of its parts misses, and rows that it makes up."""
    shown = ", ".join(columns)
    tables = " NATURAL JOIN ".join(f"normalised.{part}" for part in parts)
    joined, original = f"SELECT {shown} FROM {tables}", f"SELECT {shown} FROM original.{table}"
    counts = []
    for one, other in ((original, joined), (joined, original)):
        cursor.execute(f"SELECT COUNT(*) FROM (({one}) EXCEPT ALL ({other})) AS difference")
        counts.append(cursor.fetchone()[0])
    return counts[0], counts[1]


def run_steps(cursor, path: Path) -> Iterator[tuple[Step, list[str], list[tuple], str]]:
    """Runs a script and gives each step, with its columns and rows, or the first line of its error.

    A statement that fails when it should not, or the other way round, stops everything.
    """
    for step in read_steps(path.read_text(encoding="utf-8")):
        try:
            cursor.execute(step.statement)
        except psycopg2.Error as error:
            if step.error is None or not isinstance(error, error_class(step.error)):
                raise
            yield step, [], [], str(error).splitlines()[0]
            continue
        if step.error is not None:
            raise AssertionError(f"there was no {step.error} in: {step.statement}")
        if cursor.description:
            yield step, [column.name for column in cursor.description], cursor.fetchall(), ""
        else:
            yield step, [], [], ""


def error_class(name: str) -> type[psycopg2.Error]:
    """foreign_key_violation, as PostgreSQL names it, is ForeignKeyViolation in psycopg2."""
    return getattr(errors, re.sub(r"(?:^|_)([a-z])", lambda match: match[1].upper(), name))
