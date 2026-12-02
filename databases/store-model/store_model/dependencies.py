"""Functional dependencies: closures, candidate keys, normal forms and decompositions.

A relation is a set of attribute names, and X -> Y says that two rows with the same values in X have the same
values in Y. Everything here follows from the dependencies alone; no row is read.
"""

import tomllib
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from itertools import combinations
from pathlib import Path

Attributes = frozenset[str]

FORMS = ("1NF", "2NF", "3NF", "BCNF")


@dataclass(frozen=True)
class Dependency:
    """left -> right, with where it comes from and the reason for it."""

    left: Attributes
    right: Attributes
    source: str = field(default="", compare=False)
    why: str = field(default="", compare=False)


@dataclass(frozen=True)
class Claims:
    """What dependencies.toml says about one table: what holds, and what does not."""

    holds: tuple[Dependency, ...]
    fails: tuple[Dependency, ...]


@dataclass(frozen=True)
class Violation:
    """A dependency that keeps a relation out of a normal form, the lowest one that it breaks."""

    dependency: Dependency
    form: str
    reason: str


@dataclass(frozen=True)
class Split:
    """One step of a decomposition: the relation, what it violates and the two parts."""

    relation: Attributes
    violation: Violation
    parts: tuple[Attributes, Attributes]


def read_claims(path: Path, tables: dict[str, Sequence[str]]) -> dict[str, Claims]:
    """The dependencies of each table. `tables` has the columns, for "*" and to refuse unknown names."""
    document = tomllib.loads(path.read_text(encoding="utf-8"))
    claims = {}
    for table, columns in tables.items():
        groups = {}
        for group in ("holds", "fails"):
            found = []
            for entry in document.get(table, {}).get(group, []):
                left = frozenset(entry["left"])
                star = entry["right"] == ["*"]
                right = frozenset(columns) - left if star else frozenset(entry["right"])
                unknown = (left | right) - frozenset(columns)
                if unknown:
                    names = ", ".join(sorted(unknown))
                    raise ValueError(f"{path.name}: {table} has no column named {names}")
                found.append(Dependency(left, right, entry.get("source", ""), entry.get("why", "")))
            groups[group] = tuple(found)
        claims[table] = Claims(**groups)
    unknown = document.keys() - tables.keys()
    if unknown:
        raise ValueError(f"{path.name}: the schema has no table named {', '.join(sorted(unknown))}")
    return claims


def closure(attributes: Iterable[str], dependencies: Iterable[Dependency]) -> Attributes:
    """Every attribute that the given ones determine."""
    known = frozenset(attributes)
    waiting = list(dependencies)
    while True:
        useful = [dependency for dependency in waiting if dependency.left <= known]
        if not useful:
            return known
        known = known.union(*(dependency.right for dependency in useful))
        waiting = [dependency for dependency in waiting if dependency not in useful]


def follows(dependency: Dependency, dependencies: Iterable[Dependency]) -> bool:
    return dependency.right <= closure(dependency.left, dependencies)


def subsets(attributes: Attributes) -> Iterable[Attributes]:
    """Every subset, the smaller ones first and in alphabetical order."""
    names = sorted(attributes)
    for size in range(len(names) + 1):
        yield from map(frozenset, combinations(names, size))


def candidate_keys(relation: Attributes, dependencies: Sequence[Dependency]) -> list[Attributes]:
    """The smallest sets that determine the whole relation. Every subset is tried, so this is exponential."""
    keys: list[Attributes] = []
    for subset in subsets(relation):
        if not any(key <= subset for key in keys) and relation <= closure(subset, dependencies):
            keys.append(subset)
    return keys


def minimal_cover(dependencies: Iterable[Dependency]) -> list[Dependency]:
    """Dependencies that say the same, with one attribute on the right and nothing that can go."""
    cover = [
        Dependency(dependency.left, frozenset({attribute}))
        for dependency in dependencies
        for attribute in sorted(dependency.right - dependency.left)
    ]
    cover = list(dict.fromkeys(cover))
    for i, dependency in enumerate(cover):
        left = dependency.left
        for attribute in sorted(left):
            if dependency.right <= closure(left - {attribute}, cover):
                left -= {attribute}
        cover[i] = Dependency(left, dependency.right)
    for dependency in list(cover):
        others = list(cover)
        others.remove(dependency)
        if follows(dependency, others):
            cover = others
    return cover


def grouped(dependencies: Iterable[Dependency]) -> list[Dependency]:
    """One dependency for each left side."""
    rights: dict[Attributes, Attributes] = {}
    for dependency in dependencies:
        rights[dependency.left] = rights.get(dependency.left, frozenset()) | dependency.right
    return [Dependency(left, right) for left, right in rights.items()]


def project(relation: Attributes, dependencies: Sequence[Dependency]) -> list[Dependency]:
    """The dependencies that hold inside a part of a relation, as a minimal cover."""
    found = []
    for subset in subsets(relation):
        right = (closure(subset, dependencies) & relation) - subset
        smaller = any(d.left < subset and right <= closure(d.left, dependencies) for d in found)
        if right and not smaller:
            found.append(Dependency(subset, right))
    return minimal_cover(found)


def violations(relation: Attributes, dependencies: Sequence[Dependency]) -> list[Violation]:
    """What keeps the relation out of 2NF, 3NF and BCNF, the lowest form first.

    The definitions use every candidate key, and not only the one that was chosen as the primary key.
    """
    keys = candidate_keys(relation, dependencies)
    prime = frozenset().union(*keys)
    found: dict[tuple[str, Attributes], Violation] = {}
    for dependency in minimal_cover(dependencies):
        if relation <= closure(dependency.left, dependencies):
            continue
        partial = [
            key
            for key in keys
            if any(
                dependency.right <= closure(key - {attribute}, dependencies)
                for attribute in sorted(key)
            )
        ]
        if dependency.right <= prime:
            form, reason = (
                "BCNF",
                "the left side contains no key, and the right side is part of one",
            )
        elif partial:
            key = ", ".join(sorted(partial[0]))
            form, reason = "2NF", f"the right side depends on a part of the key {{{key}}}"
        else:
            form, reason = "3NF", "the left side contains no key, and the right side is in no key"
        old = found.get((form, dependency.left))
        right = dependency.right | (old.dependency.right if old else frozenset())
        found[form, dependency.left] = Violation(Dependency(dependency.left, right), form, reason)
    return sorted(found.values(), key=lambda v: (FORMS.index(v.form), sorted(v.dependency.left)))


def normal_form(relation: Attributes, dependencies: Sequence[Dependency]) -> str:
    """The highest form that the relation is in, given that its values are atomic."""
    broken = violations(relation, dependencies)
    return FORMS[FORMS.index(broken[0].form) - 1] if broken else "BCNF"


def decompose(
    relation: Attributes, dependencies: Sequence[Dependency]
) -> tuple[list[Attributes], list[Split]]:
    """Splits the relation on a violation until every part is in BCNF.

    The left side of the violation stays in both parts and is a key of the first one, so that joining them gives
    back the rows of the relation.
    """
    broken = violations(relation, dependencies)
    if not broken:
        return [relation], []
    left = broken[0].dependency.left
    first = closure(left, dependencies) & relation
    second = relation - (first - left)
    parts, steps = [], [Split(relation, broken[0], (first, second))]
    for part in (first, second):
        smaller, more = decompose(part, project(part, dependencies))
        parts += smaller
        steps += more
    return parts, steps


def lossless(
    relation: Attributes, parts: Sequence[Attributes], dependencies: Sequence[Dependency]
) -> bool:
    """The chase: do the parts always join back to exactly the relation?

    Each part is a row that has the known value 0 in its own attributes and a value of its own in the others.
    The dependencies make values equal, and the join is right when a row ends with 0 everywhere.
    """
    rows = [
        {attribute: 0 if attribute in part else number for attribute in relation}
        for number, part in enumerate(parts, start=1)
    ]
    changed = True
    while changed:
        changed = False
        for dependency in dependencies:
            for one, other in combinations(rows, 2):
                if any(one[attribute] != other[attribute] for attribute in dependency.left):
                    continue
                for attribute in dependency.right & relation:
                    low, high = sorted((one[attribute], other[attribute]))
                    if low != high:
                        changed = True
                        for row in rows:
                            if row[attribute] == high:
                                row[attribute] = low
    return any(not any(row.values()) for row in rows)


def is_kept(
    dependency: Dependency, parts: Iterable[Attributes], dependencies: Sequence[Dependency]
) -> bool:
    """Can the dependency be checked by looking at each part alone?"""
    parts, known, before = list(parts), dependency.left, None
    while known != before:
        before = known
        for part in parts:
            known |= closure(known & part, dependencies) & part
    return dependency.right <= known
