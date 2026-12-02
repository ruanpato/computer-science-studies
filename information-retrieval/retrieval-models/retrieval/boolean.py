"""Boolean retrieval: a query is an expression, and a document matches it or not.

    expression := both (OR both)*
    both       := factor ([AND] factor)*
    factor     := NOT factor | "(" expression ")" | "a phrase" | word

NOT binds tighter than AND, and AND tighter than OR. Two factors side by side have an AND between them. The
operators are written in capitals, in English or in Portuguese (E, OU, NÃO). A word is analysed like any other
query; one that is not indexed, as a stopword, has no effect on the expression.

The lists of documents are sorted, so each operator is one pass over both lists.
"""

import re
from collections.abc import Sequence
from dataclasses import dataclass

from ptindex.index import Index
from ptindex.query import EmptyQuery, phrase

OPERATORS = {"AND": "AND", "E": "AND", "OR": "OR", "OU": "OR", "NOT": "NOT", "NÃO": "NOT"}  # fmt: skip
TOKEN = re.compile(r'\s*(?:(?P<sign>[()])|"(?P<phrase>[^"]*)"|(?P<word>[^\s()"]+))')


class QueryError(Exception):
    """An expression that cannot be read."""


@dataclass(frozen=True)
class Leaf:
    """A word or a phrase, as typed."""

    text: str

    def __str__(self) -> str:
        return f'"{self.text}"' if " " in self.text else self.text


@dataclass(frozen=True)
class Not:
    operand: "Node"

    def __str__(self) -> str:
        return f"NOT {self.operand}"


@dataclass(frozen=True)
class And:
    operands: tuple["Node", ...]

    def __str__(self) -> str:
        return "(" + " AND ".join(map(str, self.operands)) + ")"


@dataclass(frozen=True)
class Or:
    operands: tuple["Node", ...]

    def __str__(self) -> str:
        return "(" + " OR ".join(map(str, self.operands)) + ")"


Node = Leaf | Not | And | Or


class Parser:
    def __init__(self, text: str) -> None:
        self.tokens: list[tuple[str, str]] = []
        end = len(text.rstrip())
        at = 0
        while at < end:
            match = TOKEN.match(text, at)
            if not match:
                raise QueryError("a quote opens a phrase and is not closed")
            kind = match.lastgroup or ""
            value = match.group(kind)
            if kind == "word" and value in OPERATORS:
                kind, value = "operator", OPERATORS[value]
            self.tokens.append((kind, value))
            at = match.end()
        self.at = 0

    @property
    def next(self) -> tuple[str, str] | None:
        return self.tokens[self.at] if self.at < len(self.tokens) else None

    def parse(self) -> Node:
        node = self.expression()
        if self.next:
            raise QueryError("a parenthesis closes and was not opened")
        return node

    def expression(self) -> Node:
        operands = [self.both()]
        while self.next == ("operator", "OR"):
            self.at += 1
            operands.append(self.both())
        return operands[0] if len(operands) == 1 else Or(tuple(operands))

    def both(self) -> Node:
        operands = [self.factor()]
        while self.next not in (None, ("operator", "OR"), ("sign", ")")):
            if self.next == ("operator", "AND"):
                self.at += 1
            operands.append(self.factor())
        return operands[0] if len(operands) == 1 else And(tuple(operands))

    def factor(self) -> Node:
        if self.next is None:
            raise QueryError("the expression ends where a word was expected")
        kind, value = self.next
        self.at += 1
        if (kind, value) == ("operator", "NOT"):
            return Not(self.factor())
        if (kind, value) == ("sign", "("):
            node = self.expression()
            if self.next != ("sign", ")"):
                raise QueryError("a parenthesis opens and is not closed")
            self.at += 1
            return node
        if kind in ("operator", "sign"):
            raise QueryError(f"{value} comes where a word was expected")
        return Leaf(value)


def parse(text: str) -> Node:
    return Parser(text).parse()


def intersect(a: Sequence[int], b: Sequence[int]) -> list[int]:
    """The numbers of two sorted lists that are in both."""
    found = []
    i = j = 0
    while i < len(a) and j < len(b):
        if a[i] == b[j]:
            found.append(a[i])
            i += 1
            j += 1
        elif a[i] < b[j]:
            i += 1
        else:
            j += 1
    return found


def union(a: Sequence[int], b: Sequence[int]) -> list[int]:
    """The numbers of two sorted lists that are in either."""
    found = []
    i = j = 0
    while i < len(a) and j < len(b):
        smallest = min(a[i], b[j])
        found.append(smallest)
        i += a[i] == smallest
        j += b[j] == smallest
    return [*found, *a[i:], *b[j:]]


def difference(a: Sequence[int], b: Sequence[int]) -> list[int]:
    """The numbers of the first sorted list that are not in the second."""
    found = []
    j = 0
    for number in a:
        while j < len(b) and b[j] < number:
            j += 1
        if j == len(b) or b[j] != number:
            found.append(number)
    return found


def evaluate(index: Index, node: Node) -> list[int] | None:
    """The documents that match, sorted, or None when nothing of the expression is indexed."""
    match node:
        case Leaf(text):
            terms = index.analyzer.query(text, index.accents).terms
            if not terms:
                return None
            if len(terms) == 1:
                return index.postings(terms[0].term).docs
            return [match.doc for match in phrase(index, terms)]
        case Not(operand):
            docs = evaluate(index, operand)
            return None if docs is None else difference(range(len(index)), docs)
        case Or(operands):
            lists = [evaluate(index, operand) for operand in operands]
            found = [docs for docs in lists if docs is not None]
            if not found:
                return None
            result = found[0]
            for docs in found[1:]:
                result = union(result, docs)
            return result
        case And(operands):
            return _and(index, operands)


def _and(index: Index, operands: Sequence[Node]) -> list[int] | None:
    """The intersection from the shortest list to the longest. A NOT inside an AND is a difference, so the
    long list of the documents without the word is never made."""
    wanted, unwanted = [], []
    for operand in operands:
        negative = isinstance(operand, Not)
        docs = evaluate(index, operand.operand if negative else operand)
        if docs is not None:
            (unwanted if negative else wanted).append(docs)
    if not wanted and not unwanted:
        return None
    wanted.sort(key=len)
    result: Sequence[int] = wanted[0] if wanted else range(len(index))
    for docs in wanted[1:]:
        result = intersect(result, docs)
    for docs in unwanted:
        result = difference(result, docs)
    return list(result)


def search(index: Index, text: str) -> list[int]:
    """The documents that match an expression, in the order of the collection. Raises QueryError, or
    EmptyQuery when nothing of it is indexed."""
    docs = evaluate(index, parse(text))
    if docs is None:
        raise EmptyQuery(text)
    return docs
