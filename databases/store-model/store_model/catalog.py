"""Tables as PostgreSQL describes them in its catalog, and as the diagrams ask for them."""

from collections.abc import Iterable
from dataclasses import dataclass, field

from store_model.mermaid import MANY, Diagram, DiagramError, Relationship

TYPES = {
    "bigint": "BIGINT",
    "character": "CHAR",
    "character varying": "VARCHAR",
    "date": "DATE",
    "integer": "INTEGER",
    "real": "REAL",
}


@dataclass(frozen=True)
class ForeignKey:
    columns: tuple[str, ...]
    target: str
    target_columns: tuple[str, ...]


@dataclass
class Table:
    name: str
    types: dict[str, str] = field(default_factory=dict)  # in the order of the columns
    nullable: set[str] = field(default_factory=set)
    primary_key: frozenset[str] = frozenset()
    unique: set[frozenset[str]] = field(default_factory=set)
    foreign_keys: set[ForeignKey] = field(default_factory=set)


def read_tables(cursor, schema: str) -> dict[str, Table]:
    """The tables of a schema, with their columns and keys, in the order in which they were created."""
    cursor.execute(
        """
        SELECT c.relname, a.attname, format_type(a.atttypid, NULL), a.atttypmod, a.attnotnull,
            COALESCE(pg_get_expr(d.adbin, d.adrelid) LIKE 'nextval(%%', FALSE)
        FROM pg_class c
        JOIN pg_attribute a ON a.attrelid = c.oid AND a.attnum > 0 AND NOT a.attisdropped
        LEFT JOIN pg_attrdef d ON d.adrelid = c.oid AND d.adnum = a.attnum
        WHERE c.relnamespace = %s::regnamespace AND c.relkind = 'r'
        ORDER BY c.oid, a.attnum
        """,
        [schema],
    )
    tables: dict[str, Table] = {}
    for name, column, type_name, modifier, required, from_sequence in cursor.fetchall():
        table = tables.setdefault(name, Table(name))
        # The modifier of a text type is its length plus the four bytes of a header.
        length = f"({modifier - 4})" if type_name.startswith("character") else ""
        shown = "SERIAL" if from_sequence else TYPES.get(type_name, type_name.upper())
        table.types[column] = shown + length
        if not required:
            table.nullable.add(column)
    cursor.execute(
        """
        SELECT c.relname, k.contype, t.relname, columns_of.names, columns_of.targets
        FROM pg_constraint k
        JOIN pg_class c ON c.oid = k.conrelid
        LEFT JOIN pg_class t ON t.oid = k.confrelid
        CROSS JOIN LATERAL (
            SELECT array_agg(a.attname::TEXT ORDER BY u.place) AS names,
                array_agg(b.attname::TEXT ORDER BY u.place) AS targets
            FROM unnest(k.conkey, k.confkey) WITH ORDINALITY AS u (here, there, place)
            JOIN pg_attribute a ON a.attrelid = k.conrelid AND a.attnum = u.here
            LEFT JOIN pg_attribute b ON b.attrelid = k.confrelid AND b.attnum = u.there
        ) AS columns_of
        WHERE k.connamespace = %s::regnamespace AND k.contype IN ('p', 'u', 'f')
        """,
        [schema],
    )
    for name, kind, target, columns, targets in cursor.fetchall():
        if kind == "p":
            tables[name].primary_key = frozenset(columns)
        elif kind == "u":
            tables[name].unique.add(frozenset(columns))
        else:
            tables[name].foreign_keys.add(ForeignKey(tuple(columns), target, tuple(targets)))
    return tables


def has_atomic_types(table: Table) -> bool:
    """1NF, as far as the catalog shows it: a key, and no array, composite or document column.

    A text column can still hide a list, and no catalog knows that.
    """
    simple = {"SERIAL", *TYPES.values()}
    return bool(table.primary_key) and all(
        type_name.split("(")[0] in simple for type_name in table.types.values()
    )


def relationships_of(tables: Iterable[Table]) -> list[Relationship]:
    """What the foreign keys say: how many rows of each table go with one row of the other.

    A foreign key that cannot be empty has exactly one row at its other end, and one that can, at most one. A row of
    that other table goes with at most one row when the foreign key contains a key, and with any number when it does
    not. SQL has no declaration for "at least one" on that side.
    """
    found = []
    for table in tables:
        keys = {table.primary_key, *table.unique}
        for foreign_key in table.foreign_keys:
            columns = frozenset(foreign_key.columns)
            at_least = 0 if columns & table.nullable else 1
            at_most = 1 if any(key <= columns for key in keys) else MANY
            found.append(Relationship(foreign_key.target, (at_least, 1), table.name, (0, at_most)))
    return found


def drawn_tables(diagram: Diagram) -> dict[str, Table]:
    """Each entity as a table, with PK and UK as its keys, and without the foreign keys."""
    return {
        name: Table(
            name,
            {attribute.name: attribute.type for attribute in attributes},
            primary_key=frozenset(a.name for a in attributes if "PK" in a.marks),
            unique={frozenset({a.name}) for a in attributes if "UK" in a.marks},
        )
        for name, attributes in diagram.entities.items()
    }


def map_to_tables(diagram: Diagram) -> dict[str, Table]:
    """The tables that a conceptual diagram becomes. Its entities have no foreign keys.

    1. An entity becomes a table: the attributes are its columns, and the identifier its primary key.
    2. A relationship between one and many becomes a foreign key in the table of the many: the
       identifier of the one. The column can be empty only when there may be none.
    """
    tables = drawn_tables(diagram)
    for link in diagram.relationships:
        one, one_end, many, many_end = link.one, link.one_end, link.other, link.other_end
        if one_end[1] == MANY:
            one, one_end, many, many_end = many, many_end, one, one_end
        if one_end[1] == MANY or many_end[1] != MANY:
            raise DiagramError(f"{link.one} and {link.other}: only one to many is mapped")
        identifier = [name for name in tables[one].types if name in tables[one].primary_key]
        for name in identifier:
            tables[many].types[name] = tables[one].types[name].replace("SERIAL", "INTEGER")
            if one_end[0] == 0:
                tables[many].nullable.add(name)
        tables[many].foreign_keys.add(ForeignKey(tuple(identifier), one, tuple(identifier)))
    return tables


def check_conceptual_diagram(
    diagram: Diagram, tables: dict[str, Table]
) -> tuple[list[str], list[str]]:
    """Differences between the mapped model and the tables, and the keys that only the model has."""
    differences = compare(map_to_tables(diagram), tables)
    undeclared = [text for text in differences if "only in the diagram: unique" in text]
    differences = [text for text in differences if text not in undeclared]
    differences += compare_links(diagram.relationships, relationships_of(tables.values()))
    return differences, [text.replace("only in the diagram: ", "") for text in undeclared]


def check_schema_diagram(diagram: Diagram, tables: dict[str, Table]) -> list[str]:
    """Differences between a diagram with foreign keys and the tables.

    UK marks one column, and Mermaid has no mark for a key of several, so those are not compared.
    """
    real, marks = {}, []
    for name, table in tables.items():
        single = {columns for columns in table.unique if len(columns) == 1}
        real[name] = Table(name, table.types, table.nullable, table.primary_key, single)
        marked = {a.name for a in diagram.entities.get(name, []) if "FK" in a.marks}
        inside = {column for key in table.foreign_keys for column in key.columns}
        marks += [f"{name}: FK only in the diagram: {column}" for column in sorted(marked - inside)]
        marks += [f"{name}: FK only in PostgreSQL: {column}" for column in sorted(inside - marked)]
    links = compare_links(diagram.relationships, relationships_of(tables.values()))
    return compare(drawn_tables(diagram), real) + marks + links


def compare(drawn: dict[str, Table], real: dict[str, Table]) -> list[str]:
    """What is in only one of them. The order of the columns does not matter."""
    differences = []
    for name in sorted(drawn.keys() | real.keys()):
        if name not in real:
            differences.append(f"{name}: only in the diagram")
        elif name not in drawn:
            differences.append(f"{name}: only in PostgreSQL")
        else:
            one, other = facts(drawn[name]), facts(real[name])
            differences += [f"{name}: only in the diagram: {fact}" for fact in sorted(one - other)]
            differences += [f"{name}: only in PostgreSQL: {fact}" for fact in sorted(other - one)]
    return differences


def facts(table: Table) -> set[str]:
    """Everything that is compared about a table."""
    found = {f"{name} {type_name}" for name, type_name in table.types.items()}
    found |= {f"{name} can be empty" for name in table.nullable}
    found |= {f"unique ({', '.join(sorted(columns))})" for columns in table.unique}
    found.add(f"primary key ({', '.join(sorted(table.primary_key))})")
    for key in table.foreign_keys:
        pairs = sorted(zip(key.columns, key.target_columns, strict=True))
        here, there = (", ".join(side) for side in zip(*pairs, strict=True))
        found.add(f"foreign key ({here}) to {key.target} ({there})")
    return found


def compare_links(drawn: Iterable[Relationship], real: Iterable[Relationship]) -> list[str]:
    one, other = ({sentence(link) for link in links} for links in (drawn, real))
    return [f"only in the diagram: {link}" for link in sorted(one - other)] + [
        f"only in PostgreSQL: {link}" for link in sorted(other - one)
    ]


def sentence(link: Relationship) -> str:
    """The same text for a relationship and for the same one drawn from the other side."""
    one, other = (link.one, describe_end(link.one_end)), (link.other, describe_end(link.other_end))
    return " with ".join(f"{name} ({end})" for name, end in sorted([one, other]))


def describe_end(end: tuple) -> str:
    at_least, at_most = end
    if at_least == at_most:
        return f"exactly {at_most}"
    return f"{at_least} or more" if at_most == MANY else f"{at_least} or {at_most}"
