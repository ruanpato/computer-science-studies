"""The commands of the program."""

import argparse
import os
import sys
from collections.abc import Sequence
from pathlib import Path

import psycopg2

from store_model import database
from store_model.catalog import (
    Table,
    check_conceptual_diagram,
    check_schema_diagram,
    describe_end,
    has_atomic_types,
    read_tables,
)
from store_model.dependencies import (
    FORMS,
    Claims,
    Dependency,
    candidate_keys,
    decompose,
    follows,
    grouped,
    is_kept,
    lossless,
    minimal_cover,
    normal_form,
    project,
    read_claims,
    violations,
)
from store_model.mermaid import DiagramError, read_diagrams
from store_model.view import Painter, attributes, table, wants_colors

MODELS = ("model.md", "model.pt-BR.md")


class Model:
    """The tables of both schemas, as PostgreSQL has them, and what is claimed about the original."""

    def __init__(self, cursor) -> None:
        self.cursor = cursor
        self.original = read_tables(cursor, "original")
        self.normalised = read_tables(cursor, "normalised")
        columns = {name: list(found.types) for name, found in self.original.items()}
        claims_file = database.FOLDER / "dependencies.toml"
        self.claims: dict[str, Claims] = read_claims(claims_file, columns)

    def table_with(self, part: frozenset[str]) -> Table | None:
        """The table of the decomposed schema that has exactly these columns."""
        return next((t for t in self.normalised.values() if t.types.keys() == part), None)


def arrow(dependency: Dependency, order: Sequence[str]) -> str:
    return f"{attributes(dependency.left, order)} -> {attributes(dependency.right, order)}"


def indented(text: str, prefix: str) -> str:
    return "\n".join(prefix + line for line in text.splitlines())


def command_diagram(model: Model, paint: Painter, files: Sequence[Path]) -> int:
    wrong = 0
    for path in files:
        diagrams = read_diagrams(path.read_text(encoding="utf-8"))
        if len(diagrams) != 2:
            raise DiagramError(f"{path.name} has {len(diagrams)} diagrams, and not 2")
        conceptual, decomposed = diagrams
        print(paint(path.name, "bold"))
        differences, undeclared = check_conceptual_diagram(conceptual, model.original)
        for title, diagram, found in (
            ("the model, mapped to tables, and the original schema", conceptual, differences),
            (
                "the decomposed tables and their schema",
                decomposed,
                check_schema_diagram(decomposed, model.normalised),
            ),
        ):
            state = paint("different", "red") if found else paint("the same", "green")
            size = f"{len(diagram.entities)} tables, {len(diagram.relationships)} relationships"
            print(f"  {title}: {state} ({size})")
            for difference in found:
                print(f"    {difference}")
            wrong += len(found)
        for fact in undeclared:
            print(f"  {paint('in the model, not declared in the schema', 'yellow')}: {fact}")
    print(paint("\nthe relationships of the model", "bold"))
    rows = [
        (link.one, link.label, link.other, describe_end(link.other_end), describe_end(link.one_end))
        for link in read_diagrams(files[0].read_text(encoding="utf-8"))[0].relationships
    ]
    print(
        table(["one", "", "many", "the many, for each one", "the one, for each of the many"], rows)
    )
    return 1 if wrong else 0


def command_dependencies(
    model: Model, paint: Painter, tables: Sequence[str], show_sql: bool
) -> int:
    wrong = 0
    for name in tables:
        order, claims = list(model.original[name].types), model.claims[name]
        model.cursor.execute(f"SELECT COUNT(*) FROM original.{name}")
        print(paint(f"{name}, {model.cursor.fetchone()[0]} rows", "bold"))
        print("  claimed:")
        for dependency in claims.holds:
            groups = database.violating_groups(model.cursor, name, dependency)
            state = (
                paint("contradicted by the rows", "red")
                if groups
                else paint("no rows against it", "green")
            )
            print(f"    {arrow(dependency, order)}")
            reason = f": {dependency.why}" if dependency.why else ": the primary key"
            print(f"        {state}; {dependency.source}{reason}")
            if show_sql:
                print(indented(database.violating_query(name, dependency), "        | "))
            wrong += bool(groups)
        print("  rejected:")
        for dependency in claims.fails:
            print(f"    {arrow(dependency, order)}\n        {dependency.why}")
            rows = database.counterexample(model.cursor, name, dependency)
            if rows:
                same = ", ".join(f"{a} {rows[0][a]}" for a in order if a in dependency.left)
                one, other = (
                    ", ".join(str(row[a]) for a in order if a in dependency.right) for row in rows
                )
                print(f"        {paint('two rows', 'green')} with {same}: {one}; {other}")
            else:
                print(f"        {paint('no two rows show it', 'red')}")
                wrong += 1
        chance = by_chance(model, name)
        example = f", such as {arrow(chance[0], order)}" if chance else ""
        print(
            f"  neither: {len(chance)} with one column on each side are true in these rows{example}"
        )
        print()
    return 1 if wrong else 0


def by_chance(model: Model, name: str) -> list[Dependency]:
    """What no two rows contradict and does not follow from the claims, with one column on each side."""
    found, order = [], list(model.original[name].types)
    for left in order:
        for right in order:
            dependency = Dependency(frozenset({left}), frozenset({right}))
            if not follows(dependency, model.claims[name].holds) and not database.violating_groups(
                model.cursor, name, dependency
            ):
                found.append(dependency)
    return found


def command_forms(model: Model, paint: Painter, tables: Sequence[str]) -> int:
    rows = []
    for name in tables:
        relation, holds = frozenset(model.original[name].types), model.claims[name].holds
        atomic = has_atomic_types(model.original[name])
        reached = FORMS.index(normal_form(relation, holds)) if atomic else -1
        marks = [
            paint("yes", "green") if i <= reached else paint("no", "red") for i in range(len(FORMS))
        ]
        declared = [dependency for dependency in holds if dependency.source == "key"]
        rows.append([name, *marks, normal_form(relation, declared)])
    print(table(["table", *FORMS, "with the primary key as the only dependency"], rows))
    for name in tables:
        order, holds = list(model.original[name].types), model.claims[name].holds
        relation = frozenset(order)
        print(f"\n{paint(name, 'bold')}")
        print("  candidate keys:")
        for key in candidate_keys(relation, holds):
            print(f"    {attributes(key, order)}")
        broken = violations(relation, holds)
        for violation in broken:
            broken_form = paint(f"breaks {violation.form}", "red")
            print(f"  {broken_form}: {arrow(violation.dependency, order)}")
            print(f"    {violation.reason}")
        if not broken:
            print("  the left side of every dependency contains a key")
    return 0


def command_decompose(model: Model, paint: Painter, tables: Sequence[str]) -> int:
    wrong = 0
    for name in tables:
        order, holds = list(model.original[name].types), model.claims[name].holds
        relation = frozenset(order)
        parts, steps = decompose(relation, holds)
        print(paint(name, "bold"))
        if not steps:
            print("  in BCNF: it stays as it is")
        for step in steps:
            violation = step.violation
            print(f"  {arrow(violation.dependency, order)}")
            print(f"  breaks {violation.form}, and the table is split on it")
        part_tables = [model.table_with(part) for part in parts]
        for part, found in zip(parts, part_tables, strict=True):
            inside = project(part, holds)
            keys = candidate_keys(part, inside)
            print(f"    {found.name if found else 'no such table'} {attributes(part, order)}")
            print(f"      {normal_form(part, inside)}, keys: ", end="")
            print(", ".join(attributes(key, order) for key in keys))
            if not found or {found.primary_key, *found.unique} != set(keys):
                print(f"      {paint('normalised_schema.sql has other keys', 'red')}")
                wrong += 1
        for dependency in grouped(minimal_cover(holds)):
            if not is_kept(dependency, parts, holds):
                print(
                    f"  {paint('no longer inside one table', 'yellow')}: {arrow(dependency, order)}"
                )
        if None not in part_tables:
            missing, invented = database.joined_back(
                model.cursor, name, order, [part.name for part in part_tables]
            )
            always = lossless(relation, parts, holds)
            print(f"  joined back: {missing} rows missing and {invented} made up", end="")
            print(f"; with any rows, {'the same' if always else 'not always'}")
            wrong += bool(missing or invented or not always)
        print()
    return 1 if wrong else 0


def command_anomalies(model: Model, paint: Painter) -> int:
    script = database.FOLDER / "sql" / "anomalies.sql"
    for step, titles, rows, error in database.run_steps(model.cursor, script):
        # The comment at the top of the file is about the file.
        first = next((i for i, text in enumerate(step.comments) if text.startswith("# ")), 0)
        for comment in step.comments[first:]:
            heading = comment.startswith("# ")
            print(paint(f"== {comment[2:]}\n", "bold") if heading else comment)
        print(indented(step.statement, "    "))
        if error:
            print(f"  {paint('refused', 'red')}: {error}")
        elif titles:
            print(indented(table(titles, rows), "  "))
        print()
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="store_model",
        description="Checks the entity-relationship model and the normal forms of the store schema "
        "against PostgreSQL.",
        epilog=f"Each command starts the database {database.DATABASE} over, and leaves it for psql.",
    )
    parser.add_argument("--no-color", action="store_true", help="plain output (also NO_COLOR=1)")
    commands = parser.add_subparsers(dest="command", metavar="command")
    diagram = commands.add_parser("diagram", help="compare the diagrams with the tables")
    diagram.add_argument(
        "files",
        nargs="*",
        type=Path,
        help="Markdown files; model.md and model.pt-BR.md without any",
    )
    dependencies = commands.add_parser("dependencies", help="look for rows against each dependency")
    dependencies.add_argument("--sql", action="store_true", help="show the query of each one")
    forms = commands.add_parser(
        "forms", help="the candidate keys and the normal form of each table"
    )
    split = commands.add_parser("decompose", help="split the tables and join them back")
    for command in (dependencies, forms, split):
        command.add_argument("table", nargs="?", help="one table; all of them without it")
    commands.add_parser("anomalies", help="what goes wrong in tables that break the forms")
    return parser


def run(options: argparse.Namespace, paint: Painter, connection) -> int:
    with connection.cursor() as cursor:
        model = Model(cursor)
        tables = list(model.original)
        if (name := getattr(options, "table", None)) is not None:
            if name not in tables:
                print(
                    f"error: no table is named {name}. The tables are: {', '.join(tables)}.",
                    file=sys.stderr,
                )
                return 2
            tables = [name]
        match options.command:
            case "diagram":
                files = options.files or [database.FOLDER / name for name in MODELS]
                return command_diagram(model, paint, files)
            case "dependencies":
                return command_dependencies(model, paint, tables, options.sql)
            case "forms":
                return command_forms(model, paint, tables)
            case "decompose":
                return command_decompose(model, paint, tables)
            case _:
                return command_anomalies(model, paint)


def main(arguments: Sequence[str]) -> int:
    parser = build_parser()
    options = parser.parse_args(arguments)
    if options.command is None:
        parser.print_help()
        return 0
    name = os.environ.get("STORE_MODEL_DATABASE") or database.DATABASE
    try:
        connection = database.load_everything(name)
    except psycopg2.OperationalError as error:
        print(f"error: PostgreSQL: {str(error).splitlines()[0]}", file=sys.stderr)
        print("Start it with ./run, or set PGHOST, PGUSER and PGPASSWORD.", file=sys.stderr)
        return 1
    try:
        return run(options, Painter(wants_colors(options.no_color)), connection)
    except (DiagramError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    finally:
        connection.close()
