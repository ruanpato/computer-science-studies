"""What reference/run_transformers.py ran with the published libraries, and the same runs of this work beside it."""

import hashlib
import json
import random
from collections.abc import Iterator
from typing import NamedTuple

import torch
from transformer.generation import generate

from dense import paths, qwen
from dense.answers import conversation, prompt
from dense.passages import gazette
from dense.tokens import Subwords

SAVED = paths.WORK / "reference" / "transformers.json"
TEXTS = (
    "As capivaras do Lago Municipal atravessam a avenida às 17h.",
    "Art. 57, inciso II, da Lei 8.666/1993: R$ 12.345,67 (doze mil...)",
    "  dois  espaços,\ttabulação\n\n\ne linhas  ",
    "AÇÃO acao Ação árvore coração ñandu ß ﬁm 中文 🦆🦆 l'eau I'LL it's",
)
# A question and the places of the passages of the gazette that go with it.
PROMPTS = (
    ("Quantos decibéis de aplausos o fiscal do coral mediu?", (9, 5, 2)),
    ("Quem provou 63 pastéis de queijo?", (2, 7)),
    ("Qual é a capital da França?", ()),
)
NEW_TOKENS = 24
CLOSE = 0.01  # how far two scores may be, which are around 20
ALPHABET = "aeioubcdçãéÀÍ 0123456789.,;:!?'\"/-()\n\r\t_ªº§ÃÑ̃ß€中🦆 sS'tdmLl"


def odd_texts(rng: random.Random, count: int) -> list[str]:
    """Texts of characters drawn at random, which look like no language and meet every branch of the cut into pieces."""
    return ["".join(rng.choices(ALPHABET, k=rng.randint(1, 60))) for _ in range(count)]


def digest(rows: list[list[int]]) -> str:
    return hashlib.sha256(json.dumps(rows).encode()).hexdigest()


def saved() -> dict:
    return json.loads(SAVED.read_text(encoding="utf-8"))


class Compared(NamedTuple):
    right: bool
    text: str


def same_tokens(kind: str, tokens: Subwords, texts: list[str]) -> Compared:
    """The ids of many texts, through the digest that the library gave."""
    theirs = saved()[kind]
    rows = [tokens.encode(text) for text in texts]
    right = digest(rows) == theirs["odd sha256"]
    right &= [tokens.encode(text) for text in TEXTS] == theirs["examples"]
    return Compared(
        right, f"{len(rows) + len(TEXTS):,} texts, {sum(map(len, rows)):,} tokens"
    )


@torch.inference_mode()
def same_answer(
    place: int, model: qwen.Qwen, tokens: Subwords, theirs: dict
) -> Compared:
    """The five best scores after a prompt, and the text that each one goes on to write."""
    question, some = PROMPTS[place]
    passages = gazette().passages
    ids = conversation(tokens, prompt(question, [passages[i] for i in some]))
    best = torch.topk(model.run(torch.tensor([ids]))[0][0, -1], 5)
    apart = max(
        abs(a - b) for a, b in zip(best.values.tolist(), theirs["scores"], strict=True)
    )
    stop = tokens.special["<|im_end|>"]
    written = list(generate(model, ids, NEW_TOKENS, temperature=0, stop=stop))
    right = (
        len(ids) == theirs["tokens"]
        and best.indices.tolist() == theirs["best"]
        and apart < CLOSE
        and written == theirs["written"]
    )
    return Compared(
        right,
        f"{len(ids)} tokens read, scores up to {apart:.4f} apart, {tokens.decode(written)!r}",
    )


def differences() -> Iterator[tuple[str, Compared]]:
    versions = saved()["versions"]
    texts = odd_texts(random.Random(162), 2000)
    for kind, dataset in (
        ("sentence tokens", paths.SENTENCE_TOKENS),
        ("language tokens", paths.LANGUAGE_TOKENS),
    ):
        found = same_tokens(kind, Subwords.read(dataset.path), texts)
        yield f"{kind}, tokenizers {versions['tokenizers']}", found
    model = qwen.load(paths.LANGUAGE_MODEL.path)
    tokens = Subwords.read(paths.LANGUAGE_TOKENS.path)
    for place, theirs in enumerate(saved()["answers"]):
        yield (
            f"language model, transformers {versions['transformers']}",
            same_answer(place, model, tokens, theirs),
        )
