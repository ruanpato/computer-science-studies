"""Text from a model, one token at a time: temperature, top-k, and a cache of keys and values."""

from collections.abc import Iterator, Sequence

import torch
from torch import Tensor

from transformer.model import Transformer


def distribution(
    scores: Tensor, temperature: float = 1.0, top_k: int | None = None
) -> Tensor:
    """The probabilities that a token is drawn with. A temperature below 1 sharpens them, and 0 leaves the best token
    alone; top_k keeps the k best tokens and shares the probability of the others among them."""
    if temperature < 0:
        raise ValueError("the temperature is 0 or more")
    if top_k is not None and top_k < 1:
        raise ValueError("top-k is 1 or more")
    if temperature == 0:
        temperature, top_k = 1.0, 1
    scores = scores / temperature
    if top_k is not None and top_k < len(scores):
        best = torch.topk(scores, top_k).indices
        kept = torch.full_like(scores, -torch.inf)
        kept[best] = scores[best]
        scores = kept
    return torch.softmax(scores, dim=-1)


def window_start(length: int, context: int) -> int:
    """How many of the first tokens are out of sight when the text is longer than the context. The window moves by half a
    context at a time: with a step of one token, the positions would change at each step and no cache would last."""
    hop = max(1, context // 2)
    return -(-max(0, length - context) // hop) * hop


@torch.inference_mode()
def generate(
    model: Transformer,
    ids: Sequence[int],
    count: int,
    temperature: float = 1.0,
    top_k: int | None = None,
    seed: int = 0,
    cache: bool = True,
    stop: int | None = None,
) -> Iterator[int]:
    """Up to count new tokens after the given ones, which are at least one. The token `stop` ends the text and is not
    given out. The cache changes the time and not the text."""
    if not ids:
        raise ValueError("a text starts from at least one token")
    model.eval()
    generator = torch.Generator().manual_seed(seed)
    text = list(ids)
    caches, start = None, 0
    for _ in range(count):
        now = window_start(len(text), model.config.context)
        if caches is None or now != start or not cache:
            scores, _, caches = model.run(torch.tensor([text[now:]]))
            start = now
        else:
            scores, _, caches = model.run(torch.tensor([text[-1:]]), caches)
        chances = distribution(scores[0, -1], temperature, top_k)
        token = int(torch.multinomial(chances, 1, generator=generator))
        if token == stop:
            return
        text.append(token)
        yield token
