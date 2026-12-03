"""The text format of a controller, and the reader that reports every mistake with its line.

One statement per line; '#' starts a comment, and upper case and indentation do not matter:

    title The brigadeiro stall

    input temperature in °C from 15 to 45
      cool is trapezoid 15 15 20 26
      warm is triangle 20 26 32
      hot is trapezoid 26 32 45 45

    output fan in % from 0 to 100
      slow is triangle 0 0 60
      fast is triangle 40 100 100
      otherwise 50

    rule if temperature is hot then fan is fast
    rule if temperature is cool or temperature is warm then fan is slow

'in UNIT' may be missing. 'and' binds more tightly than 'or', and 'is not' is the complement of a set.
'otherwise' is what the controller answers when no rule fires; without it that is an error.
"""

from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import dataclass, field
from fractions import Fraction
from typing import NamedTuple

from fuzzy.model import And, Condition, Controller, FuzzySet, Is, Or, Rule, Variable

NAME = re.compile(r"[^\W\d_][^\W_]*(?:-[^\W_]+)*")
NUMBER = re.compile(r"[-+]?\d+(?:\.\d+)?")
RESERVED = {
    *("title", "input", "output", "rule", "otherwise"),
    *("if", "then", "is", "not", "and", "or", "in", "from", "to"),
}
SHAPES = {"triangle": 3, "trapezoid": 4}


class Mistake(NamedTuple):
    """One problem of a text, and the line where it is."""

    line: int
    text: str


class LanguageError(ValueError):
    """A text that cannot be read, with all its mistakes."""

    def __init__(self, mistakes: Iterable[Mistake]) -> None:
        self.mistakes = sorted(set(mistakes))
        super().__init__("; ".join(f"line {m.line}: {m.text}" for m in self.mistakes))


class _Wrong(ValueError):
    """What is wrong with the line that is being read."""


def number(text: str) -> Fraction:
    """A number such as 12, -3 or 0.25, as a fraction. Raises ValueError."""
    if not NUMBER.fullmatch(text):
        raise ValueError(f"{text!r} is not a number; write it as 12 or 0.25")
    return Fraction(text)


def plain(value: object) -> str:
    """A number as a person writes it: 12, 0.25."""
    return f"{float(value):.10g}"


@dataclass
class _Draft:
    """A variable while its lines are read."""

    kind: str
    name: str
    unit: str
    low: Fraction
    high: Fraction
    line: int
    sets: dict[str, FuzzySet] = field(default_factory=dict)
    broken: bool = False  # a set has a mistake, so an unknown name may be that set


class _Reader:
    def __init__(self) -> None:
        self.mistakes: list[Mistake] = []
        self.title = ""
        self.variables: dict[str, _Draft] = {}
        self.lost = False  # a variable has a mistake, so its sets and its rules cannot be checked
        self.current: _Draft | None = None
        self.output: _Draft | None = None
        self.otherwise: tuple[Fraction, int] | None = None
        self.rule_lines: list[tuple[int, str]] = []
        self.line = 0

    def read(self, text: str) -> Controller:
        for self.line, raw in enumerate(text.splitlines(), start=1):
            statement = raw.split("#", 1)[0].strip()
            if not statement:
                continue
            word, _, rest = statement.partition(" ")
            try:
                self.statement(word.lower(), rest.strip(), statement.lower())
            except _Wrong as wrong:
                self.mistakes.append(Mistake(self.line, str(wrong)))
        rules = self.read_rules()
        self.check_whole(rules)
        if self.mistakes:
            raise LanguageError(self.mistakes)
        variables = [
            Variable(d.name, d.unit, d.low, d.high, tuple(d.sets.values()), d.line)
            for d in self.variables.values()
        ]
        return Controller(
            tuple(v for v in variables if v.name != self.output.name),
            next(v for v in variables if v.name == self.output.name),
            tuple(rules),
            self.otherwise[0] if self.otherwise else None,
            self.title,
        )

    def statement(self, word: str, rest: str, whole: str) -> None:
        if word == "title":
            self.title = rest
        elif word in ("input", "output"):
            self.variable(word, rest)
        elif word == "rule":
            # The rules are read at the end, so that they may come before the variables.
            self.rule_lines.append((self.line, rest.lower()))
        elif word == "otherwise":
            self.default(rest)
        elif whole.split()[1:2] == ["is"]:
            self.fuzzy_set(whole.split())
        else:
            raise _Wrong(
                f"{word!r} does not start a statement; use title, input, output, otherwise, rule, "
                "or a set as in 'warm is triangle 20 26 32'"
            )

    def variable(self, kind: str, rest: str) -> None:
        self.current = None
        match = re.fullmatch(
            r"(?P<name>\S+)(?:\s+in\s+(?P<unit>.+?))?\s+from\s+(?P<low>\S+)\s+to\s+(?P<high>\S+)",
            rest,
            re.IGNORECASE,
        )
        try:
            if match is None:
                raise _Wrong(
                    f"write it as '{kind} name in unit from 0 to 100'; 'in unit' may be missing"
                )
            name = self.name(match["name"].lower())
            if name in self.variables:
                line = self.variables[name].line
                raise _Wrong(f"there is already a variable {name!r} on line {line}")
            low, high = self.numbers((match["low"], match["high"]))
            if low >= high:
                raise _Wrong(f"the universe is empty: {plain(low)} is not below {plain(high)}")
            if kind == "output" and self.output is not None:
                raise _Wrong(
                    f"there is already an output on line {self.output.line}; a controller has one"
                )
        except _Wrong:
            self.lost = True
            raise
        draft = _Draft(kind, name, match["unit"] or "", low, high, self.line)
        self.current = self.variables[name] = draft
        if kind == "output":
            self.output = draft

    @staticmethod
    def name(text: str) -> str:
        if not NAME.fullmatch(text) or text in RESERVED:
            raise _Wrong(
                f"{text!r} cannot be a name; use letters, digits and hyphens, and none of the words "
                "of the format"
            )
        return text

    @staticmethod
    def numbers(texts: Iterable[str]) -> list[Fraction]:
        try:
            return [number(text) for text in texts]
        except ValueError as error:
            raise _Wrong(str(error)) from None

    def fuzzy_set(self, words: list[str]) -> None:
        draft = self.current
        if draft is None:
            if self.lost:
                return  # The line of the variable was already reported.
            raise _Wrong("a set comes after the 'input' or 'output' that it belongs to")
        try:
            name, shape, values = self.name(words[0]), " ".join(words[2:3]), words[3:]
            if shape not in SHAPES:
                raise _Wrong(f"{shape!r} is not a shape; use triangle or trapezoid")
            if len(values) != SHAPES[shape]:
                raise _Wrong(
                    f"a {shape} takes {SHAPES[shape]} numbers, its corners from left to right, "
                    f"and there are {len(values)}"
                )
            if name in draft.sets:
                raise _Wrong(
                    f"{draft.name} already has a set {name!r} on line {draft.sets[name].line}"
                )
            corners = self.numbers(values)
            if shape == "triangle":
                corners.insert(1, corners[1])
            for corner in corners:
                if not draft.low <= corner <= draft.high:
                    raise _Wrong(
                        f"the corner {plain(corner)} is outside the universe of {draft.name}, "
                        f"from {plain(draft.low)} to {plain(draft.high)}"
                    )
            try:
                draft.sets[name] = FuzzySet(name, tuple(corners), self.line)
            except ValueError as error:
                raise _Wrong(str(error)) from None
        except _Wrong:
            draft.broken = True
            raise

    def default(self, rest: str) -> None:
        if self.current is None and self.lost:
            return
        if self.current is None or self.current.kind != "output":
            raise _Wrong("'otherwise' comes after the 'output' that it belongs to")
        if self.otherwise is not None:
            raise _Wrong(f"there is already an 'otherwise' on line {self.otherwise[1]}")
        (value,) = self.numbers([rest])
        if not self.current.low <= value <= self.current.high:
            raise _Wrong(f"{plain(value)} is outside the universe of {self.current.name}")
        self.otherwise = value, self.line

    # The rules

    def read_rules(self) -> list[Rule]:
        rules = []
        for line, text in self.rule_lines:
            try:
                rules.append(self.rule(line, text))
            except _Wrong as wrong:
                self.mistakes.append(Mistake(line, str(wrong)))
        return rules

    def rule(self, line: int, text: str) -> Rule:
        words = text.split()
        if words[:1] != ["if"] or words.count("then") != 1:
            raise _Wrong("write a rule as 'rule if temperature is hot then fan is fast'")
        middle = words.index("then")
        condition = self.condition(words[1:middle])
        conclusion = self.term(words[middle + 1 :], "output")
        if conclusion.negated:
            raise _Wrong("a conclusion is one set of the output, without 'not'")
        return Rule(condition, conclusion.set, line)

    def condition(self, words: list[str]) -> Condition:
        options = []
        for option in _split(words, "or"):
            terms = tuple(self.term(term, "input") for term in _split(option, "and"))
            options.append(terms[0] if len(terms) == 1 else And(terms))
        return options[0] if len(options) == 1 else Or(tuple(options))

    def term(self, words: list[str], kind: str) -> Is:
        negated = words[2:3] == ["not"]
        rest = words[3:] if negated else words[2:]
        if words[1:2] != ["is"] or len(rest) != 1:
            said = " ".join(words) or "nothing"
            raise _Wrong(
                f"{said!r} is not a condition or a conclusion; write it as 'temperature is hot'"
            )
        variable, value = words[0], rest[0]
        draft = self.variables.get(variable)
        if draft is None:
            if self.lost:
                return Is(variable, value, negated)
            names = [d.name for d in self.variables.values() if d.kind == kind]
            raise _Wrong(f"there is no {kind} {variable!r}; there is: {', '.join(names) or 'none'}")
        if draft.kind != kind and not self.lost:
            place = "after 'if'" if kind == "input" else "after 'then'"
            raise _Wrong(f"{variable!r} is an {draft.kind}, and {place} comes an {kind}")
        if value not in draft.sets and draft.sets and not draft.broken:
            sets = ", ".join(draft.sets)
            raise _Wrong(f"{variable} has no set {value!r}; it has: {sets}")
        return Is(variable, value, negated)

    def check_whole(self, rules: list[Rule]) -> None:
        """What can only be checked after the last line."""
        for draft in self.variables.values():
            if not draft.sets and not draft.broken:
                self.mistakes.append(Mistake(draft.line, f"{draft.name} has no sets"))
        if self.mistakes:
            return
        for kind in ("input", "output"):
            if not any(d.kind == kind for d in self.variables.values()):
                self.mistakes.append(Mistake(self.line or 1, f"the controller has no '{kind}'"))
        if not rules:
            self.mistakes.append(Mistake(self.line or 1, "the controller has no 'rule'"))


def _split(words: list[str], separator: str) -> list[list[str]]:
    parts: list[list[str]] = [[]]
    for word in words:
        if word == separator:
            parts.append([])
        else:
            parts[-1].append(word)
    return parts


def parse_controller(text: str) -> Controller:
    """Reads a controller. Raises LanguageError with every mistake of the text."""
    return _Reader().read(text)
