"""The search prompt: ranked results with a passage of each and its matches marked."""

import time
from collections.abc import Callable, Iterable
from typing import NamedTuple, TextIO

from ptindex.collection import Document, plain_text
from ptindex.index import Index
from ptindex.query import EmptyQuery
from ptindex.terminal import Style
from ptindex.text import normalize

from retrieval import boolean
from retrieval.models import Bm25, Model, Statistics, TfIdf, query_terms, rank

PASSAGE_WORDS = 24
HELP = """Type words to search. Other lines:
  :model bm25 | tf-idf | boolean   how to answer (boolean: AND, OR, NOT, "phrases", parentheses)
  :show N                          how many results to show
  :why N                           the score of result N, term by term
  :help, :quit"""


class Hit(NamedTuple):
    """A result: the number of the document and its score, None in the Boolean model."""

    doc: int
    score: float | None


class Texts:
    """The documents of a collection by their key. The file is read once, when the first one is asked."""

    def __init__(self, read_rows: Callable[[], Iterable[dict[str, str]]]) -> None:
        self._read = read_rows
        self._rows: dict[str, tuple[str, str]] = {}

    def __getitem__(self, key: str) -> Document:
        if not self._rows:
            self._rows = {
                row["KEY"]: (row["ENUNCIADO"], row["EXCERTO"]) for row in self._read()
            }
        statement, excerpt = self._rows[key]
        return Document(key, plain_text(statement), plain_text(excerpt))


def passage(
    index: Index, document: Document, terms: Iterable[str], style: Style
) -> str:
    """The run of words of the document with the most distinct terms of the query, and then the most
    occurrences, with the matches marked; the beginning of the document when it has none."""
    wanted = set(terms)
    best = (0, 0, 0)
    chosen = None
    for text in document.texts(index.field):
        analysed = index.analyzer.analyse(text)
        if chosen is None:
            chosen = (normalize(text), analysed, 0)
        places = [
            place for place, (_, term, _) in enumerate(analysed) if term in wanted
        ]
        for start in places:
            inside = [
                analysed[place].term
                for place in places
                if start <= place < start + PASSAGE_WORDS
            ]
            value = (len(set(inside)), len(inside), -start)
            if value > best:
                best, chosen = value, (normalize(text), analysed, max(0, start - 4))
    if chosen is None or not chosen[1]:
        return ""
    text, analysed, first = chosen
    window = analysed[first : first + PASSAGE_WORDS + 4]
    shown, at = "", window[0].token.start
    for token, term, _ in window:
        if term in wanted and token.start >= at:
            word = text[token.start : token.end]
            marked = style.yellow(word) if style.enabled else f"[{word}]"
            shown += text[at : token.start] + marked
            at = token.end
    end = max(at, window[-1].token.end)
    before = "..." if first else ""
    after = "..." if first + len(window) < len(analysed) else ""
    return before + shown + text[at:end] + after


def wanted_terms(index: Index, node: boolean.Node) -> list[str]:
    """The terms that a Boolean expression wants in a document: the ones outside a NOT."""
    match node:
        case boolean.Leaf(text):
            return query_terms(index, text)
        case boolean.Not():
            return []
        case boolean.And(operands) | boolean.Or(operands):
            return [t for operand in operands for t in wanted_terms(index, operand)]


class Session:
    """The state of the prompt, and what each line does to it."""

    def __init__(
        self,
        index: Index,
        texts: Texts,
        out: TextIO,
        style: Style,
        model: str = "bm25",
        show: int = 5,
    ) -> None:
        self.index, self.texts, self.out, self.style = index, texts, out, style
        statistics = Statistics(index)
        self.models: dict[str, Model] = {
            "bm25": Bm25(statistics),
            "tf-idf": TfIdf(statistics),
        }
        self.model = model
        self.show = show
        self.hits: list[Hit] = []
        self.terms: list[str] = []

    def say(self, text: str = "") -> None:
        print(text, file=self.out)

    def find(self, text: str) -> tuple[list[Hit], int]:
        """The results to show and how many there are in all."""
        if self.model == "boolean":
            docs = boolean.search(self.index, text)
            self.terms = wanted_terms(self.index, boolean.parse(text))
            return [Hit(doc, None) for doc in docs[: self.show]], len(docs)
        self.terms = query_terms(self.index, text)
        if not self.terms:
            raise EmptyQuery(text)
        scores = self.models[self.model].scores(self.terms)
        return [Hit(*item) for item in rank(scores, self.show)], len(scores)

    def search(self, text: str) -> None:
        self.hits = []
        started = time.perf_counter()
        self.hits, count = self.find(text)
        milliseconds = 1000 * (time.perf_counter() - started)
        for typed, word in self.index.analyzer.query(text, self.index.accents).restored:
            self.say(self.style.dim(f'"{typed}" read as "{word}"'))
        documents = "1 document" if count == 1 else f"{count:,} documents"
        order = (
            "in the order of the collection" if self.model == "boolean" else self.model
        )
        self.say(self.style.bold(f"{documents}, {order}, {milliseconds:.0f} ms"))
        for place, (doc, score) in enumerate(self.hits, 1):
            key = self.index.keys[doc]
            value = "" if score is None else f"  {score:.3f}"
            self.say(f"{place:>3}. {self.style.cyan(key)}{value}")
            shown = passage(self.index, self.texts[key], self.terms, self.style)
            self.say(f"     {shown}")

    def why(self, place: int) -> None:
        if self.model == "boolean" or not 1 <= place <= len(self.hits):
            self.say(
                "There is no such score; search with bm25 or tf-idf, then :why and a result."
            )
            return
        hit = self.hits[place - 1]
        parts = self.models[self.model].explain(self.terms, hit.doc)
        for term, df, tf, idf, score in parts:
            self.say(
                f"  {term:<16} in {df:>6,} documents, idf {idf:5.2f}, {tf:>3} times here: {score:7.3f}"
            )
        self.say(f"  {'sum':<58} {sum(part.score for part in parts):7.3f}")

    def line(self, text: str) -> bool:
        """Answer one line; False ends the session."""
        command, _, value = text.strip().partition(" ")
        value = value.strip()
        if command in (":quit", ":q"):
            return False
        if command == ":help":
            self.say(HELP)
        elif command == ":model":
            if value in (*self.models, "boolean"):
                self.model, self.hits = value, []
                self.say(f"model: {value}")
            else:
                self.say("The models are bm25, tf-idf and boolean.")
        elif command in (":show", ":why"):
            if not value.isdecimal() or int(value) < 1:
                self.say(f"{command} takes a number, 1 or more.")
            elif command == ":show":
                self.show = int(value)
                self.say(f"showing {self.show}")
            else:
                self.why(int(value))
        elif command.startswith(":"):
            self.say(f"There is no {command}; :help lists the commands.")
        elif command:
            try:
                self.search(text)
            except (EmptyQuery, boolean.QueryError) as error:
                self.say(self.style.red(str(error)))
        return True


def prompt(session: Session, lines: Iterable[str], echo: bool) -> None:
    """Answer lines until :quit or their end. With echo, each line is printed before its answer."""
    for text in lines:
        if echo:
            session.say(session.style.bold(f"> {text.strip()}"))
        if not session.line(text):
            break
        session.say()


def read_lines(ask: Callable[[str], str]) -> Iterable[str]:
    """The lines a person types, until the end of the input."""
    while True:
        try:
            yield ask("> ")
        except (EOFError, KeyboardInterrupt):
            return
