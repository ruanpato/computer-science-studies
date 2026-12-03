"""The text formats of domains, problems and plans, and readers that report every mistake with its line.

A domain says what can be true and what can be done. Case and indentation do not matter, '#' starts a comment,
and what follows a colon is a sentence for people, with the parameters in braces:

    domain blocks: blocks on a table, and a hand that holds one at a time
    predicate on(x, y): {x} is on {y}
    predicate clear(x): nothing is on {x}
    predicate holding(x): the hand holds {x}

    action stack(x, y): put {x} on {y}
      needs holding(x), clear(y)
      adds on(x, y), clear(x)
      deletes holding(x), clear(y)

'needs' also takes 'x != y'. A problem names a domain, and the file of the domain is the one of that name beside
it, 'blocks.domain' here:

    problem two-blocks: put one on the other
    domain blocks
    objects a, b
    start holding(a), clear(b)
    goal on(a, b)

A plan has one action per line, such as 'stack(a, b)'.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Iterable, Iterator
from dataclasses import dataclass, field
from pathlib import Path
from typing import NamedTuple

from strips.model import Action, Domain, Fact, Predicate, Problem, call

NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


class Mistake(NamedTuple):
    """One problem of a text, and the line where it is."""

    line: int
    text: str


class LanguageError(ValueError):
    """A text that cannot be read, with all its mistakes."""

    def __init__(self, mistakes: Iterable[Mistake]) -> None:
        self.mistakes = sorted(set(mistakes))
        self.path: Path | None = None  # the file, when it is not the one that was asked for
        super().__init__("; ".join(f"line {m.line}: {m.text}" for m in self.mistakes))


def parse_fact(text: str) -> Fact:
    """Reads 'on(a, b)' or 'hand-empty'. Raises ValueError with what to write instead."""
    text = " ".join(text.lower().split())
    name, bracket, rest = text.partition("(")
    name = name.strip()
    if not NAME.fullmatch(name) or (bracket and not rest.endswith(")")) or "(" in rest:
        raise ValueError(f"{text!r} is not a fact; write it as on(a, b), or as a name alone")
    if not bracket:
        return Fact(name)
    return Fact(name, parse_names(rest[:-1]))


def parse_names(text: str) -> tuple[str, ...]:
    """Reads 'a, b, c'."""
    names = [part.strip() for part in text.lower().split(",")]
    for name in names:
        if not NAME.fullmatch(name):
            shown = repr(name) if name else "nothing between two commas"
            raise ValueError(f"{shown} is not a name; use letters, digits and hyphens")
    return tuple(names)


def split_list(text: str) -> list[str]:
    """Cuts at the commas that are outside brackets."""
    parts, depth, begin = [], 0, 0
    for i, character in enumerate(text):
        depth += (character == "(") - (character == ")")
        if character == "," and depth == 0:
            parts.append(text[begin:i])
            begin = i + 1
    return [part.strip() for part in (*parts, text[begin:])]


def statements(text: str) -> Iterator[tuple[int, str, str]]:
    """The lines that say something: number, first word and the rest."""
    for number, line in enumerate(text.splitlines(), 1):
        words = line.partition("#")[0].split(maxsplit=1)
        if words:
            yield number, words[0].lower(), words[1].strip() if len(words) > 1 else ""


def count(number: int, name: str) -> str:
    return f"{number:,} {name}" + ("" if number == 1 else "s")


class _Reader:
    """What the reading of domains and of problems shares: the mistakes found so far."""

    def __init__(self) -> None:
        self.mistakes: list[Mistake] = []

    def wrong(self, line: int, text: str) -> None:
        self.mistakes.append(Mistake(line, text))

    def attempt(self, line: int, read: Callable, text: str):
        """What `read` makes of the text, or None and one more mistake."""
        try:
            return read(text)
        except ValueError as error:
            self.wrong(line, str(error))
            return None

    def header(self, line: int, word: str, rest: str, old: str) -> tuple[str, str]:
        """'NAME: title', once per file."""
        name, _, title = rest.partition(":")
        name = name.strip().lower()
        if old:
            self.wrong(line, f"the {word} already has the name {old!r}; keep one")
        if not NAME.fullmatch(name):
            self.wrong(line, f"{word!r} needs a name of letters, digits and hyphens")
        return old or name or "?", title.strip()

    def facts(self, line: int, rest: str, domain: _Predicates) -> list[Fact]:
        """A list of facts whose predicates exist and have the right number of names."""
        found = []
        for part in split_list(rest):
            fact = self.attempt(line, parse_fact, part)
            if fact and self.known(line, fact, domain):
                found.append(fact)
        return found

    def known(self, line: int, fact: Fact, predicates: _Predicates) -> bool:
        predicate = predicates.get(fact.predicate)
        if predicate is None:
            names = ", ".join(predicates) or "none"
            self.wrong(line, f"there is no predicate {fact.predicate!r}; there is: {names}")
            return False
        if len(fact.arguments) != len(predicate.parameters):
            form = call(predicate.name, predicate.parameters)
            self.wrong(line, f"{fact} has {count(len(fact.arguments), 'name')}; write it as {form}")
            return False
        return True


_Predicates = dict[str, Predicate]


# Domains


@dataclass
class _Draft:
    """An action while its lines are read."""

    line: int
    name: str
    parameters: tuple[str, ...]
    text: str
    needs: list[Fact] = field(default_factory=list)
    adds: list[Fact] = field(default_factory=list)
    deletes: list[Fact] = field(default_factory=list)
    different: list[tuple[str, str]] = field(default_factory=list)
    broken: bool = False


class _DomainReader(_Reader):
    def __init__(self) -> None:
        super().__init__()
        self.name = self.title = ""
        self.predicates: _Predicates = {}
        self.drafts: list[_Draft] = []
        self.current: _Draft | None = None

    def read(self, text: str) -> Domain:
        lines = list(statements(text))
        # Predicates first, so that an action may come before them in the file.
        for line, word, rest in lines:
            if word == "predicate":
                self.predicate(line, rest)
        for line, word, rest in lines:
            if word == "domain":
                self.name, self.title = self.header(line, word, rest, self.name)
            elif word == "action":
                self.action(line, rest)
            elif word in ("needs", "adds", "deletes"):
                self.part(line, word, rest)
            elif word != "predicate":
                self.wrong(
                    line,
                    f"a line of a domain cannot start with {word!r}; "
                    "use domain, predicate, action, needs, adds or deletes",
                )
        last = lines[-1][0] if lines else 1
        if not self.name:
            self.wrong(1, "the domain has no name; start with 'domain NAME'")
        if self.current is None:
            self.wrong(last, "the domain has no action; write 'action NAME(x, y)'")
        for draft in self.drafts:
            self.finish(draft)
        if self.mistakes:
            raise LanguageError(self.mistakes)
        actions = tuple(
            Action(
                d.name,
                d.parameters,
                tuple(dict.fromkeys(d.needs)),
                tuple(dict.fromkeys(d.adds)),
                tuple(dict.fromkeys(d.deletes)),
                tuple(dict.fromkeys(d.different)),
                d.text,
            )
            for d in self.drafts
        )
        return Domain(self.name, tuple(self.predicates.values()), actions, self.title)

    def schema(self, line: int, rest: str) -> tuple[Fact, str] | None:
        """'name(x, y): sentence about {x}', with every parameter once."""
        form, _, text = rest.partition(":")
        fact = self.attempt(line, parse_fact, form)
        if fact is None:
            return None
        for name in dict.fromkeys(fact.arguments):
            if fact.arguments.count(name) > 1:
                self.wrong(line, f"the parameter {name!r} of {fact.predicate!r} appears twice")
        text = re.sub(r"\{([^{}]*)\}", lambda m: "{" + m[1].strip().lower() + "}", text.strip())
        for name in dict.fromkeys(re.findall(r"\{([^{}]*)\}", text)):
            if name not in fact.arguments:
                self.wrong(line, f"the sentence speaks of {{{name}}}, which is not in {fact}")
        return fact, text

    def predicate(self, line: int, rest: str) -> None:
        found = self.schema(line, rest)
        if found is None:
            return
        fact, text = found
        if fact.predicate in self.predicates:
            self.wrong(line, f"the predicate {fact.predicate!r} is declared twice")
        self.predicates[fact.predicate] = Predicate(fact.predicate, fact.arguments, text)

    def action(self, line: int, rest: str) -> None:
        found = self.schema(line, rest)
        if found is None:
            # The lines below still belong to an action, whose parameters are not known.
            self.current = _Draft(line, "?", (), "", broken=True)
            return
        fact, text = found
        if any(draft.name == fact.predicate for draft in self.drafts):
            self.wrong(line, f"the action {fact.predicate!r} is written twice")
        self.current = _Draft(line, fact.predicate, fact.arguments, text)
        self.drafts.append(self.current)

    def part(self, line: int, word: str, rest: str) -> None:
        draft = self.current
        if draft is None:
            self.wrong(line, f"{word!r} must come after an action")
            return
        if not rest:
            self.wrong(line, f"{word!r} needs facts after it, separated by commas")
            draft.broken = True
            return
        pairs = [part for part in split_list(rest) if "!=" in part] if word == "needs" else []
        for pair in pairs:
            names = self.attempt(line, parse_names, pair.replace("!=", ","))
            if names is None:
                continue
            if len(names) != 2 or names[0] == names[1]:
                self.wrong(line, f"{pair!r} is not a pair; write it as x != y")
            elif self.parameters(line, draft, pair, names):
                draft.different.append((names[0], names[1]))
        others = ", ".join(part for part in split_list(rest) if part not in pairs)
        if not others and pairs:
            return
        found = self.facts(line, others, self.predicates)
        if not found:
            draft.broken = True
        for fact in found:
            if self.parameters(line, draft, str(fact), fact.arguments):
                getattr(draft, word).append(fact)

    def parameters(self, line: int, draft: _Draft, where: str, names: Iterable[str]) -> bool:
        """Whether the names are parameters of the action; a schema speaks of no object in particular."""
        if draft.broken and not draft.parameters:
            return True
        unknown = [name for name in dict.fromkeys(names) if name not in draft.parameters]
        for name in unknown:
            form = call(draft.name, draft.parameters)
            self.wrong(line, f"{name!r} in {where!r} is not a parameter of {form}")
        draft.broken |= bool(unknown)
        return not unknown

    def finish(self, draft: _Draft) -> None:
        if draft.broken:
            return
        if not draft.adds and not draft.deletes:
            self.wrong(
                draft.line, f"the action {draft.name!r} changes nothing; give it adds or deletes"
            )
        for fact in dict.fromkeys(draft.adds):
            if fact in draft.deletes:
                self.wrong(draft.line, f"the action {draft.name!r} both adds and deletes {fact}")


def parse_domain(text: str) -> Domain:
    """Reads a domain. Raises LanguageError with every mistake of the text."""
    return _DomainReader().read(text)


# Problems


class _ProblemReader(_Reader):
    def __init__(self, find: Callable[[str], Domain]) -> None:
        super().__init__()
        self.find = find
        self.name = self.title = ""
        self.domain_name = ""
        self.domain: Domain | None = None
        self.objects: dict[str, None] = {}
        self.lost = False  # a list of objects could not be read, so a name may be missing for that
        self.parts: dict[str, dict[Fact, None]] = {"start": {}, "goal": {}}
        self.seen: set[str] = set()

    def read(self, text: str) -> Problem:
        lines = list(statements(text))
        for line, word, rest in lines:
            if word == "problem":
                self.name, self.title = self.header(line, word, rest, self.name)
            elif word == "domain":
                self.choose(line, rest.lower())
            elif word == "objects":
                self.more_objects(line, rest)
        predicates = {p.name: p for p in self.domain.predicates} if self.domain else {}
        for line, word, rest in lines:
            if word in self.parts:
                self.part(line, word, rest, predicates)
            elif word not in ("problem", "domain", "objects"):
                self.wrong(
                    line,
                    f"a line of a problem cannot start with {word!r}; "
                    "use problem, domain, objects, start or goal",
                )
        last = lines[-1][0] if lines else 1
        if not self.name:
            self.wrong(1, "the problem has no name; start with 'problem NAME'")
        if not self.domain_name:
            self.wrong(last, "the problem does not say its domain; write 'domain NAME'")
        for word, what in (("objects", "a, b, c"), ("start", "on(a, b)"), ("goal", "on(b, a)")):
            if word not in self.seen:
                self.wrong(last, f"the problem has no line {word!r}; write {f'{word} {what}'!r}")
        if self.mistakes or self.domain is None:
            raise LanguageError(self.mistakes)
        start, goal = (tuple(self.parts[word]) for word in ("start", "goal"))
        return Problem(self.name, self.domain, tuple(self.objects), start, goal, self.title)

    def choose(self, line: int, name: str) -> None:
        if self.domain_name:
            self.wrong(line, f"the problem already has the domain {self.domain_name!r}; keep one")
            return
        self.domain_name = name or "?"
        if not NAME.fullmatch(name):
            self.wrong(line, "'domain' needs the name of a domain, as in 'domain blocks'")
            return
        self.domain = self.attempt(line, self.find, name)

    def more_objects(self, line: int, rest: str) -> None:
        self.seen.add("objects")
        found = self.attempt(line, parse_names, rest)
        self.lost |= found is None
        for name in found or ():
            if name in self.objects:
                self.wrong(line, f"the object {name!r} is listed twice")
            self.objects[name] = None

    def part(self, line: int, word: str, rest: str, predicates: _Predicates) -> None:
        self.seen.add(word)
        if not rest:
            self.wrong(line, f"{word!r} needs facts after it, separated by commas")
            return
        if self.domain is None:
            return  # Without a domain no predicate can be checked, and the missing domain is reported.
        for fact in self.facts(line, rest, predicates):
            for name in dict.fromkeys(fact.arguments):
                if name not in self.objects and not self.lost:
                    self.wrong(line, f"{name!r} in {str(fact)!r} is not in the line 'objects'")
            if fact in self.parts[word]:
                self.wrong(line, f"{fact} is written twice in {word!r}")
            self.parts[word][fact] = None


def parse_problem(text: str, find: Callable[[str], Domain]) -> Problem:
    """Reads a problem; `find` gives the domain of a name, or raises ValueError with what is wrong."""
    return _ProblemReader(find).read(text)


def load_domain(path: Path) -> Domain:
    return parse_domain(path.read_text(encoding="utf-8"))


def load_problem(path: Path) -> Problem:
    """Reads a problem and the domain beside it. In a mistake of the domain, `path` is its file."""

    def find(name: str) -> Domain:
        beside = path.with_name(f"{name}.domain")
        if not beside.is_file():
            there = sorted(other.stem for other in path.parent.glob("*.domain"))
            raise ValueError(
                f"there is no {beside.name} beside the problem; there is: {', '.join(there) or 'none'}"
            )
        try:
            return load_domain(beside)
        except LanguageError as error:
            error.path = beside
            raise _DomainError(error) from None

    try:
        return parse_problem(path.read_text(encoding="utf-8"), find)
    except _DomainError as error:
        raise error.error from None


class _DomainError(Exception):
    """Carries the mistakes of a domain past the reader of the problem."""

    def __init__(self, error: LanguageError) -> None:
        self.error = error


# Plans


def parse_plan(text: str) -> list[tuple[int, Fact]]:
    """The actions of a plan, one per line, with their lines. A number such as '3.' before one is ignored."""
    steps, mistakes = [], []
    for number, line in enumerate(text.splitlines(), 1):
        line = re.sub(r"^\s*\d+\.\s+", "", line.partition("#")[0]).strip()
        if not line:
            continue
        try:
            steps.append((number, parse_fact(line)))
        except ValueError:
            mistakes.append(
                Mistake(number, f"{line!r} is not an action; write it as stack(a, b), one per line")
            )
    if mistakes:
        raise LanguageError(mistakes)
    return steps
