"""Attention in NumPy, written as the formulas are read. The model in model.py does the same in PyTorch.

Shapes: t is the number of positions, d the width of a vector and h the number of heads. Any dimensions before them are
a batch.
"""

import numpy as np

Array = np.ndarray


def softmax(scores: Array) -> Array:
    """Numbers that are positive and add up to 1 along the last dimension. The largest score is taken away first, which
    changes nothing in the result and keeps the exponential from overflowing."""
    powers = np.exp(scores - scores.max(axis=-1, keepdims=True))
    return powers / powers.sum(axis=-1, keepdims=True)


def causal_mask(t: int) -> Array:
    """A t x t table, true where position i (row) may look at position j (column): itself and what came before."""
    return np.tril(np.ones((t, t), dtype=bool))


def attention(
    query: Array, key: Array, value: Array, mask: Array | None = None
) -> tuple[Array, Array]:
    """Scaled dot-product attention: softmax(Q K^T / sqrt(d)) V, and the weights, the softmax alone.

    Q has the shape (..., t, d), and K and V have (..., s, d) and (..., s, any width). Where the mask is false, the score
    becomes minus infinity and the weight 0. Every row of the mask needs a true entry.
    """
    scores = query @ np.swapaxes(key, -1, -2) / np.sqrt(query.shape[-1])
    if mask is not None:
        scores = np.where(mask, scores, -np.inf)
    weights = softmax(scores)
    return weights @ value, weights


def split_heads(x: Array, heads: int) -> Array:
    """(..., t, d) to (..., h, t, d/h): each head reads its own slice of every vector."""
    *batch, t, d = x.shape
    return np.swapaxes(x.reshape(*batch, t, heads, d // heads), -2, -3)


def join_heads(x: Array) -> Array:
    """(..., h, t, d/h) back to (..., t, d)."""
    x = np.swapaxes(x, -2, -3)
    return x.reshape(*x.shape[:-2], -1)


def multi_head(
    x: Array,
    to_query: Array,
    to_key: Array,
    to_value: Array,
    to_output: Array,
    heads: int,
    mask: Array | None = None,
) -> tuple[Array, Array]:
    """Multi-head self-attention. The four matrices are d x d and multiply the vectors, which are rows, on the right."""
    query, key, value = (
        split_heads(x @ matrix, heads) for matrix in (to_query, to_key, to_value)
    )
    output, weights = attention(query, key, value, mask)
    return join_heads(output) @ to_output, weights
