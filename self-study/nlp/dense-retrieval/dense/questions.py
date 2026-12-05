"""The questions with known answers of samples/, and what each way of finding passages makes of them."""

import csv
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path

from dense.answers import Reader, Reply, ask, gives_up, is_right
from dense.passages import Passage
from dense.paths import SAMPLES


@dataclass(frozen=True)
class Question:
    """A question, the passages that have its answer, and the forms of the answer that are accepted. With no passage, the
    answer is not in the collection, and what is right is to say so."""

    id: str
    text: str
    keys: tuple[str, ...]
    accepted: tuple[str, ...]


def read_questions(path: Path) -> list[Question]:
    with open(path, encoding="utf-8", newline="") as file:
        return [
            Question(
                row["ID"],
                row["QUESTION"],
                tuple(row["KEYS"].split("|")) if row["KEYS"] else (),
                tuple(row["ANSWERS"].split("|")),
            )
            for row in csv.DictReader(file)
        ]


def questions_of(collection: str) -> list[Question]:
    return read_questions(SAMPLES / f"{collection}-questions.csv")


@dataclass(frozen=True)
class Outcome:
    question: Question
    reply: Reply

    @property
    def right(self) -> bool:
        return is_right(self.reply.text, self.question.accepted)

    @property
    def found(self) -> bool:
        """Whether a passage with the answer was in front of the reader."""
        return any(p.key in self.question.keys for p in self.reply.passages)

    @property
    def gave_up(self) -> bool:
        return gives_up(self.reply.text)


def answer_all(
    questions: Sequence[Question],
    find: Callable[[str], list[Passage]],
    reader: Reader,
    report: Callable[[Outcome], None] = lambda _: None,
) -> list[Outcome]:
    outcomes = []
    for question in questions:
        reply = ask(question.text, find(question.text), reader)
        outcomes.append(Outcome(question, reply))
        report(outcomes[-1])
    return outcomes


@dataclass(frozen=True)
class Summary:
    name: str
    asked: int
    answerable: int
    found: int
    right: int
    gave_up: int  # among the questions whose answer is in the collection
    refused: (
        int  # among those whose answer is not there: the ones where giving up is right
    )
    seconds: float  # mean of the questions

    @classmethod
    def of(cls, name: str, outcomes: Sequence[Outcome]) -> "Summary":
        inside = [o for o in outcomes if o.question.keys]
        outside = [o for o in outcomes if not o.question.keys]
        return cls(
            name,
            len(outcomes),
            len(inside),
            sum(o.found for o in inside),
            sum(o.right for o in inside),
            sum(o.gave_up for o in inside),
            sum(o.right for o in outside),
            sum(o.reply.seconds for o in outcomes) / len(outcomes),
        )
