"""The theory of dependencies, against the definitions and on relations made at random."""

import random
import unittest
from itertools import combinations

from store_model.dependencies import (
    FORMS,
    Dependency,
    candidate_keys,
    closure,
    decompose,
    follows,
    is_kept,
    lossless,
    minimal_cover,
    normal_form,
    project,
    subsets,
)


def fd(text: str) -> Dependency:
    """AB->C, with one letter for each attribute."""
    left, right = text.split("->")
    return Dependency(frozenset(left), frozenset(right))


def fds(text: str) -> list[Dependency]:
    return [fd(part) for part in text.split()]


def keys(relation: str, dependencies: str) -> set[str]:
    found = candidate_keys(frozenset(relation), fds(dependencies))
    return {"".join(sorted(key)) for key in found}


def random_case(generator: random.Random) -> tuple[frozenset[str], list[Dependency]]:
    relation = "ABCDE"[: generator.randint(2, 5)]
    dependencies = [
        Dependency(
            frozenset(generator.sample(relation, generator.randint(1, min(3, len(relation))))),
            frozenset(generator.sample(relation, generator.randint(1, 2))),
        )
        for _ in range(generator.randint(0, 5))
    ]
    return frozenset(relation), dependencies


def closure_by_rows(left: frozenset, relation: frozenset, dependencies: list[Dependency]):
    """What every pair of rows that respects the dependencies has equal when it has `left` equal.

    Two rows are described by the set of attributes in which they are equal, so all the pairs can be tried.
    """
    equal = relation
    for same in subsets(relation):
        respects = all(d.right <= same for d in dependencies if d.left <= same)
        if respects and left <= same:
            equal &= same
    return equal


def form_by_definition(relation: frozenset, dependencies: list[Dependency]) -> str:
    """The highest normal form, from the closure of every subset and the textbook definitions."""
    closures = {
        subset: closure_by_rows(subset, relation, dependencies) for subset in subsets(relation)
    }
    superkeys = {subset for subset, known in closures.items() if known == relation}
    found_keys = [key for key in superkeys if not any(other < key for other in superkeys)]
    prime = {attribute for key in found_keys for attribute in key}
    pairs = [(x, a) for x, known in closures.items() for a in known - x if x not in superkeys]
    if any(a not in prime and any(x < key for key in found_keys) for x, a in pairs):
        return "1NF"
    if any(a not in prime for _, a in pairs):
        return "2NF"
    return "3NF" if pairs else "BCNF"


class KnownCases(unittest.TestCase):
    def test_a_dependency_opens_the_way_to_the_next(self):
        self.assertEqual(closure("A", fds("C->D B->C A->B")), frozenset("ABCD"))

    def test_keys_that_share_attributes(self):
        # Street, city and postal code: the street with the city, or with the code.
        self.assertEqual(keys("SCP", "SC->P P->C"), {"CS", "PS"})

    def test_no_dependency_makes_everything_the_key(self):
        self.assertEqual(keys("ABC", ""), {"ABC"})

    def test_each_form_has_a_relation_that_stops_there(self):
        for relation, dependencies, form in [
            ("ABC", "AB->C A->C", "1NF"),
            ("ABC", "A->B B->C", "2NF"),
            ("SCP", "SC->P P->C", "3NF"),
            ("ABC", "A->BC", "BCNF"),
        ]:
            with self.subTest(form=form):
                self.assertEqual(normal_form(frozenset(relation), fds(dependencies)), form)

    def test_a_split_that_loses_a_dependency(self):
        relation, dependencies = frozenset("SCP"), fds("SC->P P->C")
        parts, steps = decompose(relation, dependencies)
        self.assertEqual(parts, [frozenset("CP"), frozenset("PS")])
        self.assertEqual(len(steps), 1)
        self.assertFalse(is_kept(dependencies[0], parts, dependencies))
        self.assertTrue(is_kept(dependencies[1], parts, dependencies))

    def test_an_identifier_gives_a_split_that_keeps_every_dependency(self):
        # The address of the store: identifier I, postal code C, street and number S, place P (city, state).
        relation, dependencies = frozenset("ICSP"), fds("I->PSC C->P SP->C CS->I")
        for parts, kept in [(["CP", "ICS"], False), (["CP", "ISP", "IC"], True)]:
            parts = [frozenset(part) for part in parts]
            self.assertTrue(lossless(relation, parts, dependencies))
            for part in parts:
                self.assertEqual(normal_form(part, project(part, dependencies)), "BCNF")
            self.assertEqual(all(is_kept(d, parts, dependencies) for d in dependencies), kept)

    def test_a_split_that_invents_rows(self):
        self.assertFalse(
            lossless(frozenset("ABC"), [frozenset("AB"), frozenset("BC")], fds("A->B"))
        )
        self.assertTrue(lossless(frozenset("ABC"), [frozenset("AB"), frozenset("BC")], fds("B->C")))


class RandomCases(unittest.TestCase):
    """The same 400 relations in each test, with up to five attributes."""

    def setUp(self):
        generator = random.Random(83)
        self.cases = [random_case(generator) for _ in range(400)]

    def test_the_closure_is_what_every_pair_of_rows_respects(self):
        for relation, dependencies in self.cases:
            for left in subsets(relation):
                self.assertEqual(
                    closure(left, dependencies), closure_by_rows(left, relation, dependencies)
                )

    def test_the_normal_form_is_the_one_of_the_definitions(self):
        found = {form: 0 for form in FORMS}
        for relation, dependencies in self.cases:
            form = normal_form(relation, dependencies)
            self.assertEqual(form, form_by_definition(relation, dependencies), dependencies)
            found[form] += 1
        self.assertTrue(all(found.values()), f"a form that no case has: {found}")

    def test_a_minimal_cover_says_the_same_and_nothing_can_go(self):
        for _, dependencies in self.cases:
            cover = minimal_cover(dependencies)
            self.assertTrue(all(follows(d, cover) for d in dependencies))
            self.assertTrue(all(follows(d, dependencies) for d in cover))
            for dependency in cover:
                others = [other for other in cover if other != dependency]
                self.assertFalse(follows(dependency, others))
                for attribute in dependency.left:
                    shorter = Dependency(dependency.left - {attribute}, dependency.right)
                    self.assertFalse(follows(shorter, cover))

    def test_every_part_of_a_decomposition_is_in_bcnf_and_the_join_is_lossless(self):
        split = 0
        for relation, dependencies in self.cases:
            parts, steps = decompose(relation, dependencies)
            split += bool(steps)
            self.assertEqual(frozenset().union(*parts), relation)
            self.assertTrue(lossless(relation, parts, dependencies))
            for part in parts:
                inside = project(part, dependencies)
                self.assertEqual(form_by_definition(part, inside), "BCNF")
                for left in subsets(part):
                    self.assertEqual(
                        closure(left, inside), closure(left, dependencies) & part | left
                    )
        self.assertGreater(split, 100)

    def test_the_join_gives_back_the_rows(self):
        """Rows at random that respect the dependencies, split and joined, against the chase."""
        generator = random.Random(84)
        for relation, dependencies in self.cases[:150]:
            parts, _ = decompose(relation, dependencies)
            rows: list[dict[str, int]] = []
            for _ in range(12):
                row = {attribute: generator.randint(0, 2) for attribute in sorted(relation)}
                if row not in rows and respects([*rows, row], dependencies):
                    rows.append(row)
            joined = [{}]
            for part in parts:
                pieces = {tuple(sorted((a, row[a]) for a in part)) for row in rows}
                joined = [
                    {**one, **dict(piece)}
                    for one in joined
                    for piece in pieces
                    if all(one.get(a, value) == value for a, value in piece)
                ]
            as_sets = ({tuple(sorted(row.items())) for row in table} for table in (rows, joined))
            self.assertEqual(*as_sets)


def respects(rows: list[dict[str, int]], dependencies: list[Dependency]) -> bool:
    return not any(
        all(one[a] == other[a] for a in d.left) and any(one[a] != other[a] for a in d.right)
        for d in dependencies
        for one, other in combinations(rows, 2)
    )


if __name__ == "__main__":
    unittest.main()
