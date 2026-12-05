"""A question, the passages found for it, and an answer that says which passages it had in front of it."""

import re
import time
import unicodedata
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Protocol

import numpy as np
from ngram.text import split_sentences
from transformer.generation import generate

from dense import qwen
from dense.passages import Passage
from dense.paths import LANGUAGE_MODEL, LANGUAGE_TOKENS
from dense.tokens import Subwords
from dense.vectors import Embedder

Message = tuple[str, str]  # who speaks, and what is said
WITH_PASSAGES = (
    "Você responde a perguntas em português com base em trechos numerados. Responda com poucas palavras, usando só o que está"
    " escrito nos trechos. Se a resposta não estiver neles, escreva: não sei."
)
WITHOUT_PASSAGES = "Você responde a perguntas em português. Responda com poucas palavras. Se não souber a resposta, escreva: não sei."
MOST_TOKENS = 80


def prompt(question: str, passages: Sequence[Passage]) -> list[Message]:
    """What the language model receives. The passages come before the question, numbered from 1."""
    if not passages:
        return [("system", WITHOUT_PASSAGES), ("user", question)]
    numbered = "\n".join(f"[{i}] {p.text}" for i, p in enumerate(passages, 1))
    return [
        ("system", WITH_PASSAGES),
        ("user", f"Trechos:\n{numbered}\n\nPergunta: {question}"),
    ]


def conversation(tokens: Subwords, messages: Sequence[Message]) -> list[int]:
    """The ids of a conversation in the format that the model was trained on, up to where its answer begins."""
    begin, end = tokens.special["<|im_start|>"], tokens.special["<|im_end|>"]
    ids: list[int] = []
    for who, text in messages:
        ids += [begin, *tokens.encode(f"{who}\n{text}"), end, *tokens.encode("\n")]
    return [*ids, begin, *tokens.encode("assistant\n")]


class Reader(Protocol):
    name: str

    def read(self, question: str, passages: Sequence[Passage]) -> str: ...


class LanguageModel:
    """Qwen2.5-0.5B-Instruct, which writes the best token at each step, so that the same question has the same answer."""

    name = "language model"

    def __init__(
        self, model: qwen.Qwen | None = None, tokens: Subwords | None = None
    ) -> None:
        self.model = model or qwen.load(LANGUAGE_MODEL.path)
        self.tokens = tokens or Subwords.read(LANGUAGE_TOKENS.path)

    def read(self, question: str, passages: Sequence[Passage]) -> str:
        ids = conversation(self.tokens, prompt(question, passages))
        stop = self.tokens.special["<|im_end|>"]
        written = generate(self.model, ids, MOST_TOKENS, temperature=0, stop=stop)
        return self.tokens.decode(written).strip()


class ClosestSentence:
    """No generation: the sentence of the passages whose vector is closest to the one of the question. It cannot invent, and
    it cannot put two sentences together either."""

    name = "closest sentence"

    def __init__(self, embedder: Embedder) -> None:
        self.embedder = embedder

    def read(self, question: str, passages: Sequence[Passage]) -> str:
        sentences = [s for passage in passages for s in split_sentences(passage.text)]
        if not sentences:
            return "não sei"
        rows = self.embedder.embed([question, *sentences])
        return sentences[int(np.argmax(rows[1:] @ rows[0]))]


@dataclass(frozen=True)
class Reply:
    question: str
    text: str
    passages: list[Passage]  # all that the reader had in front of it, the closest first
    seconds: float


def ask(question: str, passages: Sequence[Passage], reader: Reader) -> Reply:
    started = time.perf_counter()
    text = reader.read(question, passages)
    return Reply(question, text, list(passages), time.perf_counter() - started)


def plain(text: str) -> str:
    """Lower case, without accents, with one space between words and no other punctuation than that inside numbers."""
    decomposed = unicodedata.normalize("NFD", text.lower())
    kept = "".join(c for c in decomposed if not unicodedata.combining(c))
    return " ".join(re.findall(r"\d+(?:[.,/]\d+)*|[^\W\d_]+", kept))


def is_right(text: str, accepted: Sequence[str]) -> bool:
    """Whether one of the accepted answers is in the text, as whole words."""
    inside = f" {plain(text)} "
    return any(f" {plain(answer)} " in inside for answer in accepted)


def gives_up(text: str) -> bool:
    return "nao sei" in plain(text)
