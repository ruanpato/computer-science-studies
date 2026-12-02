"""RSLP, the suffix stripper for Portuguese of Orengo and Huyck, driven by a file of rules.

The file has one block per step. A block starts with the name of the step, the length under which a word
skips it, whether the exceptions are whole words (1) or endings (0), and the endings without which a word
skips it. Each rule then has a suffix, the shortest stem it may leave, the text that replaces it and the
exceptions, the last two optional:

    {"Plural", 3, 1, {"s"},
      {"ões", 3, "ão"},
      {"s", 2, "", {"lápis", "pires"}}};

A step applies the first rule that fits the word, or none. The steps run in the order Plural, Adverb,
Feminine, Augmentative and Noun; Verb runs only when Noun changed nothing, and Vowel only when Verb
changed nothing either. At the end the accents are removed.

read_rules() reads such a file, and Stemmer(steps).stem(word) stems a word in lower case. nltk_style() gives
the same rules with the reading of NLTK's RSLPStemmer, for the comparison of both programs.
"""

import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from typing import NamedTuple

from ptindex.text import fold_accents

ORDER = ("Plural", "Adverb", "Feminine", "Augmentative")
NLTK_ORDER = ("Plural", "Feminine", "Augmentative", "Adverb")
FALLBACKS = ("Noun", "Verb", "Vowel")
STEPS = (*ORDER, *FALLBACKS)


class RuleError(Exception):
    """A rule file that does not follow the format."""


@dataclass(frozen=True)
class Rule:
    suffix: str
    min_stem: int
    replacement: str = ""
    exceptions: tuple[str, ...] = ()


@dataclass(frozen=True)
class Step:
    name: str
    min_word: int
    whole_words: bool
    endings: tuple[str, ...]
    rules: tuple[Rule, ...]

    def is_exception(self, word: str, rule: Rule) -> bool:
        if self.whole_words:
            return word in rule.exceptions
        return bool(rule.exceptions) and word.endswith(rule.exceptions)

    def match(self, word: str) -> Rule | None:
        """The rule this step applies to the word, or None."""
        if len(word) < self.min_word or (
            self.endings and not word.endswith(self.endings)
        ):
            return None
        for rule in self.rules:
            if (
                word.endswith(rule.suffix)
                and len(word) - len(rule.suffix) >= rule.min_stem
                and not self.is_exception(word, rule)
            ):
                return rule
        return None


class Change(NamedTuple):
    """One entry of a trace: the step, the rule it applied (None when none fits) and the word after it."""

    step: str
    rule: Rule | None
    word: str


TOKEN = re.compile(
    r'\s*(?:(?P<comment>\#[^\n]*)|"(?P<string>[^"\n]*)"|(?P<number>\d+)|(?P<sign>[{},;]))'
)


def scan(text: str) -> list[tuple[str, str, int]]:
    """The strings, numbers and signs of a rule file, with their lines; comments are dropped."""
    tokens: list[tuple[str, str, int]] = []
    at = 0
    end = len(text.rstrip())
    while at < end:
        match = TOKEN.match(text, at)
        if not match:
            at += len(text[at:]) - len(text[at:].lstrip())
            line = text.count("\n", 0, at) + 1
            raise RuleError(
                f"line {line}: expected a string, a number or one of {{}},;"
            )
        kind = match.lastgroup or ""
        if kind != "comment":
            line = text.count("\n", 0, match.start(kind)) + 1
            tokens.append((kind, match.group(kind), line))
        at = match.end()
    return tokens


class Parser:
    def __init__(self, text: str) -> None:
        self.tokens = scan(text)
        self.at = 0

    def peek(self, sign: str) -> bool:
        return self.at < len(self.tokens) and self.tokens[self.at][:2] == ("sign", sign)

    def take(self, kind: str, value: str | None = None) -> str:
        wanted = f'"{value}"' if value else f"a {kind}"
        if self.at >= len(self.tokens):
            raise RuleError(f"the file ends where {wanted} was expected")
        found, text, line = self.tokens[self.at]
        if found != kind or (value is not None and text != value):
            raise RuleError(f'line {line}: expected {wanted}, found "{text}"')
        self.at += 1
        return text

    def comma(self) -> bool:
        if self.peek(","):
            self.at += 1
            return True
        return False

    def strings(self) -> tuple[str, ...]:
        self.take("sign", "{")
        strings = []
        while not self.peek("}"):
            strings.append(self.take("string"))
            if not self.comma():
                break
        self.take("sign", "}")
        return tuple(strings)

    def rule(self) -> Rule:
        self.take("sign", "{")
        suffix = self.take("string")
        self.take("sign", ",")
        min_stem = int(self.take("number"))
        replacement, exceptions = "", ()
        if self.comma():
            replacement = self.take("string")
            if self.comma():
                exceptions = self.strings()
        self.take("sign", "}")
        return Rule(suffix, min_stem, replacement, exceptions)

    def step(self) -> Step:
        self.take("sign", "{")
        name = self.take("string")
        self.take("sign", ",")
        min_word = int(self.take("number"))
        self.take("sign", ",")
        whole_words = self.take("number") == "1"
        self.take("sign", ",")
        endings = self.strings()
        rules = []
        while self.comma():
            rules.append(self.rule())
        self.take("sign", "}")
        self.take("sign", ";")
        return Step(name, min_word, whole_words, endings, tuple(rules))

    def steps(self) -> dict[str, Step]:
        steps = {}
        while self.at < len(self.tokens):
            step = self.step()
            steps[step.name] = step
        missing = [name for name in STEPS if name not in steps]
        if missing:
            raise RuleError(f"no step named {', '.join(missing)}")
        return steps


def parse_rules(text: str) -> dict[str, Step]:
    return Parser(text).steps()


def read_rules(path: Path) -> dict[str, Step]:
    try:
        return parse_rules(path.read_text(encoding="utf-8"))
    except RuleError as error:
        raise RuleError(f"{path}: {error}") from error


class Stemmer:
    def __init__(
        self,
        steps: Mapping[str, Step],
        order: Sequence[str] = ORDER,
        fold: bool = True,
    ) -> None:
        self.first = [steps[name] for name in order]
        self.fallbacks = [steps[name] for name in FALLBACKS]
        self.fold = fold

    def trace(self, word: str) -> list[Change]:
        """Every step that ran, in order, with the rule it applied and the word it left."""
        changes = []
        for step in self.first:
            rule = step.match(word)
            if rule:
                word = word[: len(word) - len(rule.suffix)] + rule.replacement
            changes.append(Change(step.name, rule, word))
        for step in self.fallbacks:
            before = word
            rule = step.match(word)
            if rule:
                word = word[: len(word) - len(rule.suffix)] + rule.replacement
            changes.append(Change(step.name, rule, word))
            if word != before:
                break
        if self.fold:
            changes.append(Change("Accents", None, fold_accents(word)))
        return changes

    def stem(self, word: str) -> str:
        return self.trace(word)[-1].word


def nltk_style(steps: Mapping[str, Step]) -> Stemmer:
    """The stemmer that reads the rules as NLTK's RSLPStemmer does: the feminine before the adverb and only
    for words in -a, no minimum length of a word, exceptions that are always whole words, accents kept."""
    endings = {"Plural": ("s",), "Feminine": ("a",)}
    changed = {
        name: replace(step, min_word=0, whole_words=True, endings=endings.get(name, ()))
        for name, step in steps.items()
    }
    return Stemmer(changed, order=NLTK_ORDER, fold=False)
