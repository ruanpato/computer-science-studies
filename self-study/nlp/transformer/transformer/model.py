"""A decoder-only transformer in PyTorch. Attention and layer normalisation are written here, not taken from torch.nn.

ids -> embedding + position -> block x layers -> layer norm -> scores of the next token
block:  x = x + attention(norm(x));  x = x + feed-forward(norm(x))
"""

import math
from dataclasses import dataclass

import torch
from torch import Tensor, nn
from torch.nn import functional as F

POSITIONS = ("learned", "sinusoidal", "none")
START = 0.02  # the spread of the weights of a new model


@dataclass(frozen=True)
class Config:
    """The size of a model. The width is a multiple of the number of heads."""

    vocabulary: int
    context: int  # the positions that the model can see at once
    width: int = 64
    heads: int = 4
    layers: int = 2
    dropout: float = 0.0
    positions: str = "learned"

    def __post_init__(self) -> None:
        if min(self.vocabulary, self.context, self.width, self.heads, self.layers) < 1:
            raise ValueError("every size of a model is 1 or more")
        if self.width % self.heads:
            raise ValueError("the width is not a multiple of the number of heads")
        if self.positions not in POSITIONS:
            raise ValueError(f"the positions are one of {', '.join(POSITIONS)}")


def causal_mask(t: int, device: torch.device | None = None) -> Tensor:
    """True where position i (row) may look at position j (column): itself and what came before."""
    return torch.ones(t, t, dtype=torch.bool, device=device).tril()


def attend(
    query: Tensor, key: Tensor, value: Tensor, mask: Tensor | None = None
) -> tuple[Tensor, Tensor]:
    """softmax(Q K^T / sqrt(d)) V and the weights, as attention.attention in NumPy."""
    scores = query @ key.transpose(-2, -1) / math.sqrt(query.shape[-1])
    if mask is not None:
        scores = scores.masked_fill(~mask, -math.inf)
    weights = torch.softmax(scores, dim=-1)
    return weights @ value, weights


def sinusoids(context: int, width: int) -> Tensor:
    """The fixed positions of the first transformer: sines and cosines whose wavelengths grow from 2 pi to 10000 * 2 pi."""
    place = torch.arange(context).unsqueeze(1)
    speed = torch.exp(-math.log(10_000) * torch.arange(0, width, 2) / width)
    table = torch.zeros(context, width)
    table[:, 0::2] = torch.sin(place * speed)
    table[:, 1::2] = torch.cos(place * speed[: width // 2])
    return table


class LayerNorm(nn.Module):
    """Each vector with mean 0 and variance 1, then a learned scale and shift for each of its numbers."""

    def __init__(self, width: int, epsilon: float = 1e-5) -> None:
        super().__init__()
        self.scale = nn.Parameter(torch.ones(width))
        self.shift = nn.Parameter(torch.zeros(width))
        self.epsilon = epsilon

    def forward(self, x: Tensor) -> Tensor:
        centred = x - x.mean(dim=-1, keepdim=True)
        variance = centred.pow(2).mean(dim=-1, keepdim=True)
        return centred / torch.sqrt(variance + self.epsilon) * self.scale + self.shift


# The keys and the values of one layer, each (batch, heads, positions, width / heads).
LayerCache = tuple[Tensor, Tensor]


class SelfAttention(nn.Module):
    def __init__(self, config: Config) -> None:
        super().__init__()
        self.heads = config.heads
        self.query = nn.Linear(config.width, config.width, bias=False)
        self.key = nn.Linear(config.width, config.width, bias=False)
        self.value = nn.Linear(config.width, config.width, bias=False)
        self.output = nn.Linear(config.width, config.width, bias=False)

    def split(self, x: Tensor) -> Tensor:
        batch, t, width = x.shape
        return x.view(batch, t, self.heads, width // self.heads).transpose(1, 2)

    def forward(
        self, x: Tensor, past: LayerCache | None = None
    ) -> tuple[Tensor, Tensor, LayerCache]:
        """The output, the weights, and the keys and values of all positions, which the next call can take as the past."""
        query, key, value = (
            self.split(to(x)) for to in (self.query, self.key, self.value)
        )
        if past is not None:
            key = torch.cat((past[0], key), dim=2)
            value = torch.cat((past[1], value), dim=2)
        t, seen = query.shape[2], key.shape[2]
        mask = causal_mask(seen, x.device)[seen - t :]
        mixed, weights = attend(query, key, value, mask)
        return (
            self.output(mixed.transpose(1, 2).reshape(x.shape)),
            weights,
            (key, value),
        )


class FeedForward(nn.Module):
    """Two linear maps with a GELU between them, applied to each position on its own."""

    def __init__(self, config: Config) -> None:
        super().__init__()
        self.widen = nn.Linear(config.width, 4 * config.width)
        self.narrow = nn.Linear(4 * config.width, config.width)

    def forward(self, x: Tensor) -> Tensor:
        return self.narrow(F.gelu(self.widen(x)))


class Block(nn.Module):
    def __init__(self, config: Config) -> None:
        super().__init__()
        self.attention_norm = LayerNorm(config.width)
        self.attention = SelfAttention(config)
        self.feed_forward_norm = LayerNorm(config.width)
        self.feed_forward = FeedForward(config)
        self.dropout = nn.Dropout(config.dropout)

    def forward(
        self, x: Tensor, past: LayerCache | None = None
    ) -> tuple[Tensor, Tensor, LayerCache]:
        mixed, weights, present = self.attention(self.attention_norm(x), past)
        x = x + self.dropout(mixed)
        x = x + self.dropout(self.feed_forward(self.feed_forward_norm(x)))
        return x, weights, present


class Transformer(nn.Module):
    """Scores for the token after each position. The table of embeddings is also the last matrix of the model."""

    def __init__(self, config: Config, seed: int = 0) -> None:
        super().__init__()
        self.config = config
        with torch.random.fork_rng(devices=[]):
            torch.manual_seed(seed)
            self.embedding = nn.Embedding(config.vocabulary, config.width)
            if config.positions == "learned":
                self.position = nn.Parameter(torch.zeros(config.context, config.width))
            elif config.positions == "sinusoidal":
                # Waves of height 1 would hide the embeddings, which start fifty times smaller, and nothing would be learned.
                table = sinusoids(config.context, config.width) * 3 * START
                self.register_buffer("position", table, persistent=False)
            self.dropout = nn.Dropout(config.dropout)
            self.blocks = nn.ModuleList(Block(config) for _ in range(config.layers))
            self.norm = LayerNorm(config.width)
            self._start()

    def _start(self) -> None:
        """Small random weights. Each block adds two terms to the sum that crosses the model, so the last matrix of each
        term starts smaller by the square root of their number."""
        for name, weight in self.named_parameters():
            if name.endswith(("output.weight", "narrow.weight")):
                nn.init.normal_(weight, std=START / math.sqrt(2 * self.config.layers))
            elif name == "position" or weight.dim() == 2:
                nn.init.normal_(weight, std=START)
            elif name.endswith(".bias"):
                nn.init.zeros_(weight)

    @property
    def parameters_count(self) -> int:
        return sum(weight.numel() for weight in self.parameters())

    def run(
        self, ids: Tensor, cache: list[LayerCache] | None = None
    ) -> tuple[Tensor, list[Tensor], list[LayerCache]]:
        """The scores (batch, t, vocabulary), the attention weights of each layer (batch, heads, t, positions seen) and
        the keys and values of each layer. With a cache of the positions before, ids has only the new ones."""
        seen = cache[0][0].shape[2] if cache else 0
        t = ids.shape[1]
        if seen + t > self.config.context:
            raise ValueError(
                f"{seen + t} positions do not fit in a context of {self.config.context}"
            )
        x = self.embedding(ids)
        if self.config.positions != "none":
            x = x + self.position[seen : seen + t]
        x = self.dropout(x)
        maps, caches = [], []
        for i, block in enumerate(self.blocks):
            x, weights, present = block(x, cache[i] if cache else None)
            maps.append(weights)
            caches.append(present)
        return F.linear(self.norm(x), self.embedding.weight), maps, caches

    def forward(self, ids: Tensor) -> Tensor:
        return self.run(ids)[0]

    @torch.no_grad()
    def attention_maps(self, ids: Tensor) -> Tensor:
        """The weights as (layers, batch, heads, t, t): how much each position (row) takes from each one (column)."""
        training = self.training
        self.eval()
        maps = torch.stack(self.run(ids)[1])
        self.train(training)
        return maps


def next_token_loss(scores: Tensor, targets: Tensor) -> Tensor:
    """The mean of -ln P(target) over the positions, without those whose target is -100."""
    return F.cross_entropy(scores.flatten(0, -2), targets.flatten(), ignore_index=-100)
