"""How well a model predicts a text that it did not see, in units that let models and vocabularies be compared."""

import math
from collections.abc import Sequence
from dataclasses import dataclass

import torch
from torch import Tensor
from torch.nn import functional as F

from transformer import siblings  # noqa: F401  (puts ngram on the path)
from transformer.model import Transformer
from transformer.tokens import Tokens

from ngram.counts import NgramCounts, Vocabulary  # isort: skip
from ngram.models import KneserNey  # isort: skip


@dataclass(frozen=True)
class Score:
    """The surprise of a text: -ln P in total, with the tokens and the characters it is shared among. The end of each
    text counts as one token and as one character."""

    nats: float
    tokens: int
    characters: int

    @property
    def loss(self) -> float:
        return self.nats / self.tokens

    @property
    def perplexity(self) -> float:
        """The size of a fair die that would be as hard to guess as a token. It depends on the vocabulary."""
        return math.exp(self.loss)

    @property
    def bits_per_character(self) -> float:
        """The same surprise per character, which does not depend on how the text was cut into tokens."""
        return self.nats / math.log(2) / self.characters


def stream(tokens: Tokens, texts: Sequence[str]) -> Tensor:
    """All the texts in a row, with an end of text before the first one and after each one."""
    ids = [tokens.end_of_text]
    for text in texts:
        ids += [*tokens.encode(text), tokens.end_of_text]
    return torch.tensor(ids)


@torch.inference_mode()
def surprises(model: Transformer, ids: Tensor, batch: int = 64) -> Tensor:
    """-ln P of each token of a stream but the first. Windows overlap by half, and only the second half of each one counts
    (the whole of the first), so every token has at least half a context before it, or all the text there is."""
    model.eval()
    context = model.config.context
    half = max(1, context // 2)
    found = torch.empty(len(ids) - 1)
    count = len(ids) - 1
    starts = [0, *range(half, count - (context - half), half)]
    full = [start for start in starts if start + context <= count]
    for first in range(0, len(full), batch):
        some = torch.tensor(full[first : first + batch])
        rows = ids[some.unsqueeze(1) + torch.arange(context + 1)]
        losses = F.cross_entropy(
            model(rows[:, :-1]).transpose(1, 2), rows[:, 1:], reduction="none"
        )
        for start, row in zip(some.tolist(), losses, strict=True):
            skip = 0 if start == 0 else context - half
            found[start + skip : start + context] = row[skip:]
    done = full[-1] + context if full else 0
    if done < count:
        start = max(0, count - context)
        rows = ids[start:].unsqueeze(0)
        row = F.cross_entropy(model(rows[:, :-1])[0], rows[0, 1:], reduction="none")
        found[done:] = row[done - start :]
    return found


def score(model: Transformer, tokens: Tokens, texts: Sequence[str]) -> Score:
    ids = stream(tokens, texts)
    characters = sum(len(text) + 1 for text in texts)
    return Score(float(surprises(model, ids).double().sum()), len(ids) - 1, characters)


class Ngrams:
    """The Kneser-Ney models of self-study/nlp/ngram-models on the ids of a tokenizer. The vocabulary has every id, seen or
    not, and the end of text is the end of a sentence, so the tokens to predict are those of the transformer."""

    def __init__(self, tokens: Tokens, texts: Sequence[str], order: int) -> None:
        self.tokens = tokens
        self.order = order
        names = [str(i) for i in range(tokens.size) if i != tokens.end_of_text]
        vocabulary = Vocabulary(names, open_vocabulary=False)
        self.counts = NgramCounts(
            [self.names(text) for text in texts], order, vocabulary
        )
        self.model = KneserNey(self.counts)

    def names(self, text: str) -> list[str]:
        return [str(i) for i in self.tokens.encode(text)]

    def choose_discount(
        self, texts: Sequence[str], values: Sequence[float] = (0.5, 0.75, 0.9)
    ) -> None:
        """Keep the discount that predicts the given texts best."""
        models = [KneserNey(self.counts, value) for value in values]
        self.model = min(models, key=lambda model: self._nats(model, texts))

    def _nats(self, model: KneserNey, texts: Sequence[str]) -> float:
        nats, reach = 0.0, self.order - 1
        for text in texts:
            names = [*self.names(text), self.counts.vocab.targets[-1]]
            for i, name in enumerate(names):
                nats -= math.log(model.prob(name, names[max(0, i - reach) : i]))
        return nats

    def score(self, texts: Sequence[str]) -> Score:
        count = sum(len(self.names(text)) + 1 for text in texts)
        characters = sum(len(text) + 1 for text in texts)
        return Score(self._nats(self.model, texts), count, characters)
