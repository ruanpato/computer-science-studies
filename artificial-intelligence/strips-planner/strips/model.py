"""Facts, action schemas, domains and problems, as they are written in the files.

A state is a set of facts, and what is not in it is false. An action can happen in a state that has every
fact it needs, and leads to the state without the facts it deletes and with the facts it adds.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass
from typing import NamedTuple


class Fact(NamedTuple):
    """A predicate with the names it speaks of: objects in a state, parameters in a schema."""

    predicate: str
    arguments: tuple[str, ...] = ()

    def __str__(self) -> str:
        return call(self.predicate, self.arguments)

    def bind(self, binding: Mapping[str, str]) -> Fact:
        return Fact(self.predicate, tuple(binding[name] for name in self.arguments))


State = frozenset[Fact]


def call(name: str, arguments: tuple[str, ...]) -> str:
    """'on(a, b)', and 'hand-empty' without arguments."""
    return f"{name}({', '.join(arguments)})" if arguments else name


@dataclass(frozen=True)
class Predicate:
    """What can be said of objects, and the sentence that says it."""

    name: str
    parameters: tuple[str, ...] = ()
    text: str = ""


@dataclass(frozen=True)
class Action:
    """A schema: what an action needs, adds and deletes, with parameters in the place of objects."""

    name: str
    parameters: tuple[str, ...] = ()
    needs: tuple[Fact, ...] = ()
    adds: tuple[Fact, ...] = ()
    deletes: tuple[Fact, ...] = ()
    different: tuple[
        tuple[str, str], ...
    ] = ()  # pairs of parameters that cannot be the same object
    text: str = ""


@dataclass(frozen=True)
class Domain:
    """The predicates and the actions that the problems of a world share."""

    name: str
    predicates: tuple[Predicate, ...]
    actions: tuple[Action, ...]
    title: str = ""

    def predicate(self, name: str) -> Predicate | None:
        return next((p for p in self.predicates if p.name == name), None)

    def action(self, name: str) -> Action | None:
        return next((a for a in self.actions if a.name == name), None)


@dataclass(frozen=True)
class Problem:
    """Objects, the facts that are true at the start, and the facts that must be true at the end."""

    name: str
    domain: Domain
    objects: tuple[str, ...]
    start: tuple[Fact, ...]
    goal: tuple[Fact, ...]
    title: str = ""


def say(schema: Predicate | Action, arguments: tuple[str, ...]) -> str:
    """The sentence of a predicate or of an action about these objects, or its name when it has none."""
    if not schema.text:
        return call(schema.name, arguments)
    binding = dict(zip(schema.parameters, arguments, strict=True))
    return re.sub(r"\{([^{}]*)\}", lambda match: binding[match[1]], schema.text)
