"""The text format of knowledge bases and cases, and the reader that reports every mistake with its line.

A knowledge base is a list of statements, one per line; '#' starts a comment and case does not matter:

    title The silent pamonha car
    goal fault
    question dashboard: What do the dashboard lights do? [bright, dim, dark]
    fact car is a Kombi

    rule flat-battery
      if dashboard is dark
      then battery is flat
      because A flat battery lights nothing.

A fact is written 'attribute is value'. 'and' adds a condition after 'if', and a conclusion after 'then'.
A case has one fact per line, and 'expect' lines that say what should follow from them.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field
from functools import cached_property
from typing import NamedTuple

UNKNOWN = "unknown"
WORDS = re.compile(r"[^\W_]+(?:[-' ][^\W_]+)*")
NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


class Fact(NamedTuple):
    """Something that can be known: an attribute and one of its values."""

    attribute: str
    value: str

    def __str__(self) -> str:
        return f"{self.attribute} is {self.value}"


@dataclass(frozen=True)
class Question:
    """How to ask for an attribute, and the answers it takes besides 'unknown'."""

    attribute: str
    text: str
    values: tuple[str, ...]
    line: int = 0


@dataclass(frozen=True)
class Rule:
    """If every condition is known, then every conclusion is known too."""

    name: str
    conditions: tuple[Fact, ...]
    conclusions: tuple[Fact, ...]
    because: str = ""
    line: int = 0


@dataclass(frozen=True)
class KnowledgeBase:
    """Facts, questions and rules. The order of the rules in the file is the order in which they are tried."""

    rules: tuple[Rule, ...]
    facts: tuple[Fact, ...] = ()
    questions: tuple[Question, ...] = ()
    title: str = ""
    goal: str | None = None

    @cached_property
    def by_conclusion(self) -> dict[Fact, tuple[Rule, ...]]:
        """The rules that conclude each fact, in their order."""
        table: dict[Fact, list[Rule]] = {}
        for rule in self.rules:
            for fact in rule.conclusions:
                table.setdefault(fact, []).append(rule)
        return {fact: tuple(rules) for fact, rules in table.items()}

    @cached_property
    def question_of(self) -> dict[str, Question]:
        return {question.attribute: question for question in self.questions}

    @cached_property
    def attributes(self) -> set[str]:
        """Every attribute that the base mentions."""
        return {fact.attribute for fact in self.mentioned()} | set(self.question_of)

    def mentioned(self) -> Iterator[Fact]:
        yield from self.facts
        for rule in self.rules:
            yield from rule.conditions
            yield from rule.conclusions

    def candidates(self, attribute: str) -> list[Fact]:
        """The facts about an attribute that the base can establish, in the order of the file."""
        found = [fact for fact in (*self.facts, *self.by_conclusion) if fact.attribute == attribute]
        if attribute in self.question_of:
            found += [Fact(attribute, value) for value in self.question_of[attribute].values]
        return list(dict.fromkeys(found))


@dataclass(frozen=True)
class Case:
    """What is known about one situation, and what is expected to follow from it."""

    facts: tuple[Fact, ...]
    expected: tuple[Fact, ...] = ()  # the value 'unknown' expects that no value is established

    def answer(self, attribute: str) -> str | None:
        """The value that the case gives to an attribute, or None when it does not say."""
        return next((fact.value for fact in self.facts if fact.attribute == attribute), None)


class Mistake(NamedTuple):
    """One problem of a text, and the line where it is."""

    line: int
    text: str


class LanguageError(ValueError):
    """A text that cannot be read, with all its mistakes."""

    def __init__(self, mistakes: Iterable[Mistake]) -> None:
        self.mistakes = sorted(set(mistakes))
        super().__init__("; ".join(f"line {m.line}: {m.text}" for m in self.mistakes))


def parse_fact(text: str) -> Fact:
    """Reads 'attribute is value'. Raises ValueError with what to write instead."""
    words = " ".join(text.lower().split())
    attribute, separator, value = words.partition(" is ")
    if not separator:
        raise ValueError(f"{text.strip()!r} is not a fact; write it as 'attribute is value'")
    for part in (attribute, value):
        if not WORDS.fullmatch(part):
            raise ValueError(
                f"{part!r} is not a name; use letters, digits, spaces, hyphens and apostrophes"
            )
    return Fact(attribute, value)


@dataclass
class _Draft:
    """A rule while its lines are read."""

    name: str
    line: int
    conditions: list[Fact] = field(default_factory=list)
    conclusions: list[Fact] = field(default_factory=list)
    because: str = ""
    section: list[Fact] | None = None


class _Reader:
    """Reads a knowledge base line by line and keeps going after a mistake, to report them all."""

    def __init__(self) -> None:
        self.mistakes: list[Mistake] = []
        self.rules: list[Rule] = []
        self.facts: list[Fact] = []
        self.questions: list[Question] = []
        self.title = ""
        self.goal: tuple[int, str] | None = None
        self.draft: _Draft | None = None
        self.names: dict[str, int] = {}
        self.uses: list[tuple[int, Fact]] = []  # every fact of the text, with its line
        self.line = 0

    def mistake(self, text: str, line: int | None = None) -> None:
        self.mistakes.append(Mistake(self.line if line is None else line, text))

    def read(self, text: str) -> KnowledgeBase:
        for self.line, raw in enumerate(text.splitlines(), start=1):
            statement = raw.split("#", 1)[0].strip()
            if statement:
                word, _, rest = statement.partition(" ")
                self.statement(word.lower(), rest.strip())
        self.finish_rule()
        self.check_whole()
        if self.mistakes:
            raise LanguageError(self.mistakes)
        return KnowledgeBase(
            tuple(self.rules),
            tuple(self.facts),
            tuple(self.questions),
            self.title,
            self.goal[1] if self.goal else None,
        )

    def statement(self, word: str, rest: str) -> None:
        if word in ("if", "and", "then", "because"):
            self.inside_rule(word, rest)
            return
        self.finish_rule()
        if word == "rule":
            self.start_rule(rest)
        elif word == "fact":
            if (fact := self.fact(rest)) is not None:
                if fact in self.facts:
                    self.mistake(f"the fact '{fact}' is already given above")
                self.facts.append(fact)
        elif word == "question":
            self.question(rest)
        elif word == "goal":
            if self.goal is not None:
                self.mistake(f"there is already a goal on line {self.goal[0]}")
            elif not WORDS.fullmatch(rest.lower()):
                self.mistake("'goal' takes the name of an attribute, as in 'goal fault'")
            else:
                self.goal = self.line, " ".join(rest.lower().split())
        elif word == "title":
            self.title = rest
        else:
            self.mistake(
                f"{word!r} does not start a statement; use title, goal, question, fact, rule, "
                "if, and, then or because"
            )

    def fact(self, text: str) -> Fact | None:
        try:
            fact = parse_fact(text)
        except ValueError as error:
            self.mistake(str(error))
            return None
        if fact.value == UNKNOWN:
            self.mistake("'unknown' is an answer, not a value: a rule cannot use or conclude it")
            return None
        self.uses.append((self.line, fact))
        return fact

    def question(self, rest: str) -> None:
        match = re.fullmatch(r"(?P<attribute>[^:]+):(?P<text>.+)\[(?P<values>[^\]]*)\]", rest)
        if match is None:
            self.mistake("write a question as 'question attribute: Text? [value, value]'")
            return
        attribute = " ".join(match["attribute"].lower().split())
        values = [" ".join(value.lower().split()) for value in match["values"].split(",")]
        for part in (attribute, *values):
            if not WORDS.fullmatch(part):
                self.mistake(f"{part!r} is not a name in this question")
                return
        if UNKNOWN in values:
            self.mistake("every question already takes the answer 'unknown'; leave it out")
            return
        if len(set(values)) != len(values):
            self.mistake("the question lists the same value twice")
            return
        for other in self.questions:
            if other.attribute == attribute:
                self.mistake(
                    f"there is already a question about '{attribute}' on line {other.line}"
                )
                return
        self.questions.append(Question(attribute, match["text"].strip(), tuple(values), self.line))

    def start_rule(self, name: str) -> None:
        if not NAME.fullmatch(name):
            self.mistake(
                "a rule needs a name of lower-case letters, digits and hyphens, as in 'rule flat-battery'"
            )
        elif name in self.names:
            self.mistake(f"there is already a rule '{name}' on line {self.names[name]}")
        self.names.setdefault(name, self.line)
        self.draft = _Draft(name, self.line)

    def inside_rule(self, word: str, rest: str) -> None:
        draft = self.draft
        if draft is None:
            self.mistake(f"'{word}' is outside a rule; start one with 'rule name'")
            return
        if word == "because":
            if not draft.conclusions:
                self.mistake("'because' comes after 'then'")
            draft.because = f"{draft.because} {rest}".strip()
            return
        if word == "if":
            if draft.section is not None:
                self.mistake("a rule has one 'if', at its start; use 'and' for more conditions")
            draft.section = draft.conditions
        elif word == "then":
            if draft.section is not draft.conditions:
                self.mistake("'then' comes once, after 'if'")
            draft.section = draft.conclusions
        elif draft.section is None:
            self.mistake("'and' comes after 'if' or 'then'")
            return
        fact = self.fact(rest)
        if fact is None:
            return
        if fact in draft.section:
            self.mistake(f"the rule says '{fact}' twice")
        draft.section.append(fact)

    def finish_rule(self) -> None:
        draft, self.draft = self.draft, None
        if draft is None:
            return
        if draft.section is None:
            self.mistake(f"the rule '{draft.name}' has no 'if'", draft.line)
        elif draft.section is draft.conditions:
            self.mistake(f"the rule '{draft.name}' has no 'then'", draft.line)
        self.rules.append(
            Rule(
                draft.name,
                tuple(draft.conditions),
                tuple(draft.conclusions),
                draft.because,
                draft.line,
            )
        )

    def check_whole(self) -> None:
        """What can only be checked after the last line."""
        allowed = {question.attribute: question.values for question in self.questions}
        concluded = {fact for rule in self.rules for fact in rule.conclusions} | set(self.facts)
        for line, fact in self.uses:
            values = allowed.get(fact.attribute)
            if values is not None and fact.value not in values and fact not in concluded:
                self.mistake(
                    f"'{fact.value}' is not an answer to the question about '{fact.attribute}', which "
                    f"takes: {', '.join(values)}",
                    line,
                )
        if self.goal is not None:
            line, attribute = self.goal
            known = {fact.attribute for fact in concluded} | set(allowed)
            if attribute not in known:
                self.mistake(
                    f"nothing in the base says anything about the goal '{attribute}'", line
                )


def parse_base(text: str) -> KnowledgeBase:
    """Reads a knowledge base. Raises LanguageError with every mistake of the text."""
    return _Reader().read(text)


def parse_case(text: str, base: KnowledgeBase) -> Case:
    """Reads a case and checks it against its base. Raises LanguageError with every mistake."""
    mistakes, facts, expected = [], [], []
    for line, raw in enumerate(text.splitlines(), start=1):
        statement = raw.split("#", 1)[0].strip()
        if not statement:
            continue
        expects = statement.lower().startswith("expect ")
        try:
            fact = parse_fact(statement[len("expect ") :] if expects else statement)
        except ValueError as error:
            mistakes.append(Mistake(line, str(error)))
            continue
        if problem := fact_problem(fact, base, answer=not expects):
            mistakes.append(Mistake(line, problem))
        elif expects:
            expected.append(fact)
        elif any(fact.attribute == other.attribute for other in facts):
            mistakes.append(
                Mistake(line, f"the case already says something about '{fact.attribute}'")
            )
        else:
            facts.append(fact)
    if mistakes:
        raise LanguageError(mistakes)
    return Case(tuple(fact for fact in facts if fact.value != UNKNOWN), tuple(expected))


def fact_problem(fact: Fact, base: KnowledgeBase, answer: bool = False) -> str | None:
    """Why a fact written by a person makes no sense in a base, or None when it does."""
    if fact.attribute not in base.attributes:
        return f"the base says nothing about '{fact.attribute}'"
    if fact.value == UNKNOWN:
        return None
    question = base.question_of.get(fact.attribute)
    if question is not None and fact.value not in question.values:
        if answer or fact not in base.by_conclusion:
            return (
                f"'{fact.value}' is not an answer to the question about '{fact.attribute}', which "
                f"takes: {', '.join(question.values)}"
            )
    elif question is None and fact not in set(base.mentioned()):
        values = sorted({f.value for f in base.mentioned() if f.attribute == fact.attribute})
        return f"the base never says '{fact}'; it knows {fact.attribute}: {', '.join(values)}"
    return None
