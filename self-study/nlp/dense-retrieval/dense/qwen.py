"""The decoder of Qwen2.5, written on the attention of self-study/nlp/transformer.

It is the block of that work with the changes that the models of today made to it:

    x = x + attention(norm(x));  x = x + feed-forward(norm(x))

- the positions are not added to the embeddings: the queries and the keys are rotated by an angle that grows with the place
  (rotary positions), so that their product depends on the distance between the two;
- the norm divides by the root of the mean square and subtracts nothing (RMSNorm);
- the feed-forward network has a third matrix whose output opens and closes the numbers of the second (SwiGLU);
- several heads share the same keys and values (grouped queries), which makes the cache smaller.

`run` has the same arguments and results as the one of the small transformer, so that its `generate` works with this model.
"""

from dataclasses import dataclass
from pathlib import Path

import torch
from torch import Tensor, nn
from torch.nn import functional as F
from transformer.model import LayerCache, attend, causal_mask

from dense import weights


@dataclass(frozen=True)
class Config:
    """The sizes of Qwen2.5-0.5B-Instruct."""

    vocabulary: int = 151_936
    context: int = 32_768
    width: int = 896
    heads: int = 14
    shared: int = 2  # the groups of keys and values that the heads share
    layers: int = 24
    inner: int = 4864
    turn: float = 1_000_000.0  # the base of the wavelengths of the rotation
    epsilon: float = 1e-6

    @property
    def head(self) -> int:
        return self.width // self.heads


def angles(config: Config, start: int, count: int) -> tuple[Tensor, Tensor]:
    """The cosines and the sines that rotate the positions from `start` on, (count, head)."""
    speed = config.turn ** (-torch.arange(0, config.head, 2).float() / config.head)
    angle = torch.arange(start, start + count).float().unsqueeze(1) * speed
    angle = torch.cat((angle, angle), dim=1)
    return angle.cos(), angle.sin()


def rotated(x: Tensor, cosines: Tensor, sines: Tensor) -> Tensor:
    """Each pair (x_i, x_{i + head/2}) turned by its angle, as a point of the plane around the origin."""
    first, second = x.chunk(2, dim=-1)
    return x * cosines + torch.cat((-second, first), dim=-1) * sines


class RmsNorm(nn.Module):
    def __init__(self, width: int, epsilon: float) -> None:
        super().__init__()
        self.scale = nn.Parameter(torch.ones(width))
        self.epsilon = epsilon

    def forward(self, x: Tensor) -> Tensor:
        mean_square = x.pow(2).mean(dim=-1, keepdim=True)
        return x / torch.sqrt(mean_square + self.epsilon) * self.scale


class Attention(nn.Module):
    def __init__(self, c: Config) -> None:
        super().__init__()
        self.c = c
        self.query = nn.Linear(c.width, c.heads * c.head)
        self.key = nn.Linear(c.width, c.shared * c.head)
        self.value = nn.Linear(c.width, c.shared * c.head)
        self.output = nn.Linear(c.heads * c.head, c.width, bias=False)

    def split(self, x: Tensor, heads: int) -> Tensor:
        return x.view(*x.shape[:2], heads, self.c.head).transpose(1, 2)

    def forward(
        self,
        x: Tensor,
        turn: tuple[Tensor, Tensor],
        mask: Tensor,
        past: LayerCache | None,
    ) -> tuple[Tensor, LayerCache]:
        c = self.c
        query = rotated(self.split(self.query(x), c.heads), *turn)
        key = rotated(self.split(self.key(x), c.shared), *turn)
        value = self.split(self.value(x), c.shared)
        if past is not None:
            key = torch.cat((past[0], key), dim=2)
            value = torch.cat((past[1], value), dim=2)
        each = c.heads // c.shared
        mixed, _ = attend(
            query,
            key.repeat_interleave(each, dim=1),
            value.repeat_interleave(each, dim=1),
            mask,
        )
        return self.output(mixed.transpose(1, 2).flatten(2)), (key, value)


class FeedForward(nn.Module):
    def __init__(self, c: Config) -> None:
        super().__init__()
        self.gate = nn.Linear(c.width, c.inner, bias=False)
        self.widen = nn.Linear(c.width, c.inner, bias=False)
        self.narrow = nn.Linear(c.inner, c.width, bias=False)

    def forward(self, x: Tensor) -> Tensor:
        return self.narrow(F.silu(self.gate(x)) * self.widen(x))


class Block(nn.Module):
    def __init__(self, c: Config) -> None:
        super().__init__()
        self.attention_norm = RmsNorm(c.width, c.epsilon)
        self.attention = Attention(c)
        self.feed_forward_norm = RmsNorm(c.width, c.epsilon)
        self.feed_forward = FeedForward(c)

    def forward(self, x, turn, mask, past) -> tuple[Tensor, LayerCache]:
        mixed, present = self.attention(self.attention_norm(x), turn, mask, past)
        x = x + mixed
        return x + self.feed_forward(self.feed_forward_norm(x)), present


class Qwen(nn.Module):
    def __init__(self, config: Config) -> None:
        super().__init__()
        self.config = config
        self.embedding = nn.Embedding(config.vocabulary, config.width)
        self.blocks = nn.ModuleList(Block(config) for _ in range(config.layers))
        self.norm = RmsNorm(config.width, config.epsilon)

    @property
    def parameters_count(self) -> int:
        return sum(weight.numel() for weight in self.parameters())

    def run(
        self, ids: Tensor, cache: list[LayerCache] | None = None, every: bool = False
    ) -> tuple[Tensor, list[Tensor], list[LayerCache]]:
        """The scores of the token after the last position, or after every one; no maps, which would fill the memory; and the
        keys and values of each layer."""
        seen = cache[0][0].shape[2] if cache else 0
        t = ids.shape[1]
        if seen + t > self.config.context:
            raise ValueError(f"{seen + t} positions do not fit in {self.config.context}")  # fmt: skip
        turn = angles(self.config, seen, t)
        mask = causal_mask(seen + t)[seen:]
        x = self.embedding(ids)
        caches = []
        for i, block in enumerate(self.blocks):
            x, present = block(x, turn, mask, cache[i] if cache else None)
            caches.append(present)
        x = self.norm(x if every else x[:, -1:])
        return F.linear(x, self.embedding.weight), [], caches

    def forward(self, ids: Tensor) -> Tensor:
        return self.run(ids, every=True)[0]


# The names of the file on the left, and those of this module on the right.
NAMES = {
    "model.embed_tokens": "embedding",
    "model.norm.weight": "norm.scale",
    "model.layers.": "blocks.",
    "input_layernorm.weight": "attention_norm.scale",
    "post_attention_layernorm.weight": "feed_forward_norm.scale",
    "self_attn.q_proj": "attention.query",
    "self_attn.k_proj": "attention.key",
    "self_attn.v_proj": "attention.value",
    "self_attn.o_proj": "attention.output",
    "mlp.gate_proj": "feed_forward.gate",
    "mlp.up_proj": "feed_forward.widen",
    "mlp.down_proj": "feed_forward.narrow",
}


def renamed(name: str) -> str:
    for theirs, ours in NAMES.items():
        name = name.replace(theirs, ours)
    return name


def load(path: Path, config: Config | None = None) -> Qwen:
    """The model with the weights of a file. Nothing is allocated before the file is read."""
    with torch.device("meta"):
        model = Qwen(config or Config())
    found = {renamed(name): tensor for name, tensor in weights.read(path).items()}
    model.load_state_dict(found, assign=True)
    return model.eval().requires_grad_(False)
