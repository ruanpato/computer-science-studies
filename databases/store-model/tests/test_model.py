"""The diagrams, the schemas and the claims, in a database of the postgres service."""

import re
import unittest
from itertools import combinations

from store_model import database
from store_model.catalog import (
    check_conceptual_diagram,
    check_schema_diagram,
    read_tables,
    relationships_of,
)
from store_model.cli import MODELS, Model, arrow
from store_model.dependencies import FORMS, Dependency, normal_form, read_claims
from store_model.mermaid import MANY, DiagramError, read_diagrams

DATABASE = "test_store_model_unit"


class WithDatabase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.connection = database.load_everything(DATABASE)
        cls.addClassCleanup(database.drop, DATABASE)
        cls.addClassCleanup(cls.connection.close)
        cls.cursor = cls.connection.cursor()
        cls.model = Model(cls.cursor)


class Diagrams(WithDatabase):
    """A change in a diagram, or in a table, has to be noticed."""

    def setUp(self):
        self.text = (database.FOLDER / "model.md").read_text(encoding="utf-8")

    def differences(self, before: str, after: str, which: int) -> list[str]:
        """What is found after a change in the first place where `before` is in one of the diagrams."""
        blocks = self.text.split("```mermaid\n")
        self.assertIn(before, blocks[which + 1])
        blocks[which + 1] = blocks[which + 1].replace(before, after, 1)
        diagrams = read_diagrams("```mermaid\n".join(blocks))
        if which == 0:
            return check_conceptual_diagram(diagrams[0], self.model.original)[0]
        return check_schema_diagram(diagrams[1], self.model.normalised)

    def test_each_kind_of_mistake_in_the_model_is_found(self):
        for before, after, expected in [
            ("        REAL price\n", "", "product: only in PostgreSQL: price REAL"),
            (
                "VARCHAR(50) name",
                "VARCHAR(60) name",
                "customer: only in the diagram: name VARCHAR(60)",
            ),
            ("cpf UK", "cpf PK", "customer: only in the diagram: primary key (cpf, customer_code)"),
            (
                "customer ||--o{",
                "customer |o--o{",
                "purchase_order: only in the diagram: customer_code can be empty",
            ),
            (
                "customer ||--o{",
                "customer ||--|{",
                "only in the diagram: customer (exactly 1) with purchase_order (1 or more)",
            ),
            (
                "    address ||--o{ purchase_order",
                "    address ||--o{ customer",
                "customer: only in the diagram: foreign key (address_id) to address (address_id)",
            ),
        ]:
            with self.subTest(after=after):
                self.assertIn(expected, self.differences(before, after, 0))

    def test_each_kind_of_mistake_in_the_decomposed_tables_is_found(self):
        for before, after, expected in [
            ("name FK", "name", "product: FK only in PostgreSQL: name"),
            (
                "postal_code PK",
                "postal_code",
                "place: only in PostgreSQL: primary key (postal_code)",
            ),
            ("email UK", "email", "customer: only in PostgreSQL: unique (email)"),
            (
                "place ||--o{ address",
                "place ||--o| address",
                "only in the diagram: address (0 or 1) with place (exactly 1)",
            ),
            (
                "    place ||--o{ address",
                "    place ||--o{ customer",
                "only in PostgreSQL: address",
            ),
        ]:
            with self.subTest(after=after):
                found = self.differences(before, after, 1)
                self.assertTrue(any(text.startswith(expected) for text in found), found)

    def test_only_one_to_many_is_mapped(self):
        with self.assertRaises(DiagramError):
            self.differences("customer ||--o{", "customer }o--o{", 0)

    def test_a_line_that_is_not_understood_is_refused(self):
        with self.assertRaisesRegex(DiagramError, "line 2 is not an entity or a relationship"):
            read_diagrams("```mermaid\nerDiagram\n    customer owns everything\n```\n")

    def test_cardinalities_come_from_null_and_unique(self):
        """A foreign key that can be empty has 0 or 1 at its end, and one that is a key is used once."""
        self.cursor.execute(
            "CREATE SCHEMA ends;"
            "CREATE TABLE ends.hat (hat_id INTEGER PRIMARY KEY);"
            "CREATE TABLE ends.head (head_id INTEGER PRIMARY KEY,"
            " hat_id INTEGER UNIQUE REFERENCES ends.hat);"
            "CREATE TABLE ends.hair (hair_id INTEGER PRIMARY KEY,"
            " head_id INTEGER NOT NULL REFERENCES ends.head)"
        )
        found = {
            (link.one, link.other): (link.one_end, link.other_end)
            for link in relationships_of(read_tables(self.cursor, "ends").values())
        }
        self.cursor.execute("DROP SCHEMA ends CASCADE")
        self.assertEqual(
            found, {("hat", "head"): ((0, 1), (0, 1)), ("head", "hair"): ((1, 1), (0, MANY))}
        )


class Claims(WithDatabase):
    def test_the_query_agrees_with_a_comparison_of_every_two_rows(self):
        """For each dependency with one or two columns on the left and one on the right."""
        for name, table in self.model.original.items():
            self.cursor.execute(f"SELECT {', '.join(table.types)} FROM original.{name}")
            rows = [dict(zip(table.types, row, strict=True)) for row in self.cursor.fetchall()]
            for size in (1, 2):
                for left in combinations(table.types, size):
                    for right in table.types.keys() - left:
                        dependency = Dependency(frozenset(left), frozenset({right}))
                        contradicted = any(
                            all(one[a] == other[a] for a in left) and one[right] != other[right]
                            for one, other in combinations(rows, 2)
                        )
                        groups = database.violating_groups(self.cursor, name, dependency)
                        self.assertEqual(bool(groups), contradicted, (name, left, right))

    def test_a_row_against_an_assumption_is_found(self):
        """Nothing in the original schema refuses a postal code in two cities; the query sees it."""
        in_one_city = Dependency(frozenset({"postal_code"}), frozenset({"city", "state"}))
        self.assertEqual(database.violating_groups(self.cursor, "address", in_one_city), [])
        self.cursor.execute(
            "INSERT INTO original.address (address_id, postal_code, street, number, city, state)"
            " VALUES (99, 2000, 'Wrong Turn', '1', 'Elsewhere', 'Upper Nowhere')"
        )
        self.addCleanup(self.cursor.execute, "DELETE FROM original.address WHERE address_id = 99")
        self.assertEqual(database.violating_groups(self.cursor, "address", in_one_city), [(2000,)])

    def test_a_claim_about_a_column_that_does_not_exist_is_refused(self):
        with self.assertRaisesRegex(ValueError, "customer has no column named cpf"):
            read_claims(database.FOLDER / "dependencies.toml", {"customer": ["customer_code"]})

    def test_only_databases_of_this_work_are_dropped(self):
        with self.assertRaisesRegex(ValueError, "study is not a database of this work"):
            database.drop("study")


class Document(WithDatabase):
    """What model.md and model.pt-BR.md write about the dependencies and the forms is what the program finds."""

    def test_the_documents_have_every_dependency_and_no_other(self):
        expected = {
            arrow(dependency, list(self.model.original[name].types))
            for name, claims in self.model.claims.items()
            for dependency in (*claims.holds, *claims.fails)
        }
        for name in MODELS:
            with self.subTest(document=name):
                text = (database.FOLDER / name).read_text(encoding="utf-8")
                self.assertEqual(set(re.findall(r"`(\{[^`]*\} -> \{[^`]*\})`", text)), expected)

    def test_the_documents_have_the_normal_form_of_each_table(self):
        for name, yes in zip(MODELS, ("yes", "sim"), strict=True):
            text = (database.FOLDER / name).read_text(encoding="utf-8")
            for table, columns in self.model.original.items():
                holds = self.model.claims[table].holds
                reached = FORMS.index(normal_form(frozenset(columns.types), holds))
                with self.subTest(document=name, table=table):
                    row = re.search(rf"^\| `{table}` \|((?: \w+ \|){{4}})$", text, re.MULTILINE)
                    self.assertIsNotNone(row)
                    cells = [cell == yes for cell in re.findall(r"\w+", row[1])]
                    self.assertEqual(cells, [i <= reached for i in range(len(FORMS))])


if __name__ == "__main__":
    unittest.main()
