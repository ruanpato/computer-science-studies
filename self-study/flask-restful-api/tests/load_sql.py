"""Loads the schema and the sample data of resources/extra/ into the PostgreSQL service and runs select.sql.

Everything goes in a schema of its own, flask_restful_api, which is dropped and made again on each run, so
that the tables of other works in the same database are not touched. The connection takes its settings from
the PG variables of libpq, which tests/run-tests.sh sets to the local, throwaway credentials of compose.yaml.
Each row is printed with its columns separated by |, apart from the e-mail addresses.
"""

import pathlib

import psycopg2

EXTRA = pathlib.Path("resources/extra")
SCHEMA = "flask_restful_api"
TABLES = ["Person", "Contact", "Role", "Person_Role", "Address", "City", "Country"]
HIDDEN = {"E-Mail"}  # columns that the queries return and the expected file leaves out

connection = psycopg2.connect("")
connection.autocommit = True
cursor = connection.cursor()
cursor.execute(
    f"DROP SCHEMA IF EXISTS {SCHEMA} CASCADE; CREATE SCHEMA {SCHEMA}; SET search_path TO {SCHEMA}"
)


def run(label: str, sql: str) -> None:
    """Runs one piece of SQL and prints its rows, or the first line of the error that stops it."""
    try:
        cursor.execute(sql)
    except psycopg2.Error as error:
        print(f"{label}: {error.pgerror.splitlines()[0]}")
        return
    if cursor.description is None:
        print(f"{label}: done")
        return
    columns = [column.name for column in cursor.description]
    shown = [index for index, column in enumerate(columns) if column not in HIDDEN]
    rows = cursor.fetchall()
    print(
        f"{label}: {len(rows)} rows of {', '.join(columns[index] for index in shown)}"
    )
    for row in rows:
        print("   ", " | ".join(str(row[index]) for index in shown))


for name in ("database.sql", "insert.sql"):
    run(name, (EXTRA / name).read_text(encoding="utf-8-sig"))
for table in TABLES:
    run(f"rows of {table}", f'SELECT count(*) FROM "{table}"')
queries = [
    part
    for part in (EXTRA / "select.sql").read_text(encoding="utf-8-sig").split(";")
    if part.strip()
]
for number, query in enumerate(queries, start=1):
    run(f"select.sql, query {number}", query)
connection.close()
