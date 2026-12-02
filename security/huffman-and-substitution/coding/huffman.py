"""Huffman codes: the tree from the counts of the symbols, the code it gives, and the canonical code.

A symbol is a byte, 0 to 255. A code is a string of the characters 0 and 1, so that a table can be read as it
is printed.
"""

import heapq
import math
from collections import Counter
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from itertools import pairwise


@dataclass(frozen=True, slots=True)
class Leaf:
    weight: int
    symbol: int


@dataclass(frozen=True, slots=True)
class Branch:
    weight: int
    zero: "Node"
    one: "Node"


Node = Leaf | Branch


def build_tree(counts: Mapping[int, int]) -> Node | None:
    """The Huffman tree of the counts, or None when there is no symbol.

    The two lightest nodes become the children of a new one until a single node is left. Among equal weights
    the leaves come first, by symbol, and then the branches, from the oldest to the newest: the same counts
    always give the same tree.
    """
    heap: list[tuple[int, int, Node]] = [
        (count, order, Leaf(count, symbol))
        for order, (symbol, count) in enumerate(sorted(counts.items()))
    ]
    if any(weight <= 0 for weight, _, _ in heap):
        raise ValueError("every count must be positive")
    heapq.heapify(heap)
    order = len(heap)
    while len(heap) > 1:
        weight0, _, zero = heapq.heappop(heap)
        weight1, _, one = heapq.heappop(heap)
        weight = weight0 + weight1
        heapq.heappush(heap, (weight, order, Branch(weight, zero, one)))
        order += 1
    return heap[0][2] if heap else None


def tree_codes(tree: Node | None) -> dict[int, str]:
    """The code of each symbol: the path from the root to its leaf, 0 to one side and 1 to the other.

    A tree that is a single leaf has an empty path; its symbol gets the code 0, so that it takes one bit.
    """
    if tree is None:
        return {}
    if isinstance(tree, Leaf):
        return {tree.symbol: "0"}
    codes: dict[int, str] = {}
    pending: list[tuple[Node, str]] = [(tree, "")]
    while pending:
        node, path = pending.pop()
        if isinstance(node, Leaf):
            codes[node.symbol] = path
        else:
            pending += [(node.one, path + "1"), (node.zero, path + "0")]
    return codes


def code_lengths(codes: Mapping[int, str]) -> dict[int, int]:
    return {symbol: len(code) for symbol, code in codes.items()}


def canonical_codes(lengths: Mapping[int, int]) -> dict[int, str]:
    """The canonical code with these lengths.

    The symbols are sorted by length and then by value. The first one gets zeros, and each of the others gets
    the code before it plus one, with zeros added to the right when the length grows. The lengths alone are
    enough to write the whole table again.
    """
    codes: dict[int, str] = {}
    value = previous = 0
    for length, symbol in sorted(
        (length, symbol) for symbol, length in lengths.items()
    ):
        if codes:
            value += 1
        value <<= length - previous
        previous = length
        codes[symbol] = f"{value:0{length}b}"
    return codes


def is_prefix_free(codes: Iterable[str]) -> bool:
    """Whether no code is the beginning of another: in sorted order, such a pair would be neighbours."""
    ordered = sorted(codes)
    return not any(longer.startswith(shorter) for shorter, longer in pairwise(ordered))


def encoded_bits(counts: Mapping[int, int], codes: Mapping[int, str]) -> int:
    """The number of bits that a text with these counts takes in this code."""
    return sum(count * len(codes[symbol]) for symbol, count in counts.items())


def entropy(counts: Mapping[int, int]) -> float:
    """Shannon's entropy of the counts, in bits per symbol: no code by symbol has a smaller average length."""
    total = sum(counts.values())
    return sum(
        count / total * math.log2(total / count) for count in counts.values() if count
    )


def count_symbols(data: bytes) -> Counter[int]:
    return Counter(data)
