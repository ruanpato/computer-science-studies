"""The merges learned from a corpus: merge the most frequent adjacent pair, and repeat.

Every token has an id: 0 to 255 are the bytes, and each merge makes the next one. Among the pairs with the
highest count, the one with the lowest ids is merged: the lowest left id and, if they are equal, the lowest
right id. `train_naive` counts every pair again at each step, as the algorithm is defined; `train` updates the
counts of the pieces that changed, and finds the same merges.
"""

import heapq
from collections import Counter, defaultdict
from collections.abc import Mapping, Sequence
from itertools import pairwise
from typing import NamedTuple

Pair = tuple[int, int]
BYTES = 256


class Merge(NamedTuple):
    left: int
    right: int
    count: int  # how many times the pair occurred when it was merged


def merge_pair(ids: Sequence[int], pair: Pair, new_id: int) -> list[int]:
    """Replace each occurrence of the pair, from left to right: in x x x, the first two are merged."""
    merged: list[int] = []
    i = 0
    while i < len(ids):
        if i + 1 < len(ids) and ids[i] == pair[0] and ids[i + 1] == pair[1]:
            merged.append(new_id)
            i += 2
        else:
            merged.append(ids[i])
            i += 1
    return merged


def count_pairs(pieces: Sequence[tuple[Sequence[int], int]]) -> Counter[Pair]:
    """The adjacent pairs of every piece, each weighted by how many times the piece occurs."""
    pairs: Counter[Pair] = Counter()
    for ids, n in pieces:
        for pair in pairwise(ids):
            pairs[pair] += n
    return pairs


def _check(merges: int, min_count: int) -> None:
    if merges < 0:
        raise ValueError("the number of merges cannot be negative")
    if min_count < 1:
        raise ValueError("the lowest count must be at least 1")


def train_naive(
    pieces: Mapping[bytes, int], merges: int, min_count: int = 2
) -> list[Merge]:
    """The definition: at each step, count every pair of the corpus and merge the most frequent one."""
    _check(merges, min_count)
    words = [(list(piece), n) for piece, n in pieces.items()]
    learned: list[Merge] = []
    while len(learned) < merges:
        pairs = count_pairs(words)
        if not pairs:
            break
        pair = min(pairs, key=lambda p: (-pairs[p], p))
        if pairs[pair] < min_count:
            break
        new_id = BYTES + len(learned)
        learned.append(Merge(*pair, pairs[pair]))
        words = [(merge_pair(ids, pair, new_id), n) for ids, n in words]
    return learned


def train(
    pieces: Mapping[bytes, int],
    merges: int,
    min_count: int = 2,
    byte_order: Sequence[int] | None = None,
) -> list[Merge]:
    """The same merges, touching at each step only the pieces that have the merged pair.

    `where` says which pieces have each pair, and a heap gives the most frequent one. An entry of the heap
    may be out of date: its count is checked when it is taken out, and it goes back with the right count.

    `byte_order`, a permutation of 0 to 255, gives the place of each byte when ties are decided; a library
    that numbers the bytes in another order decides them in that order.
    """
    _check(merges, min_count)
    if byte_order is not None and sorted(byte_order) != list(range(BYTES)):
        raise ValueError("byte_order must be a permutation of the numbers 0 to 255")
    place = list(range(BYTES) if byte_order is None else byte_order)
    words = [list(piece) for piece in pieces]
    times = list(pieces.values())
    pairs = count_pairs(list(zip(words, times, strict=True)))
    where: defaultdict[Pair, set[int]] = defaultdict(set)
    for index, ids in enumerate(words):
        for pair in pairwise(ids):
            where[pair].add(index)

    def entry(pair: Pair) -> tuple[int, int, int, Pair]:
        return -pairs[pair], place[pair[0]], place[pair[1]], pair

    heap = [entry(pair) for pair in pairs]
    heapq.heapify(heap)
    learned: list[Merge] = []
    while heap and len(learned) < merges:
        negative, _, _, pair = heapq.heappop(heap)
        if pairs[pair] != -negative:
            if pairs[pair] > 0:
                heapq.heappush(heap, entry(pair))
            continue
        if pairs[pair] < min_count:
            break
        new_id = BYTES + len(learned)
        place.append(new_id)
        learned.append(Merge(*pair, pairs[pair]))
        grown: set[Pair] = set()
        for index in where.pop(pair):
            old, n = words[index], times[index]
            new = merge_pair(old, pair, new_id)
            words[index] = new
            for gone in pairwise(old):
                pairs[gone] -= n
            for found in pairwise(new):
                pairs[found] += n
                if new_id in found:
                    where[found].add(index)
                    grown.add(found)
        del pairs[pair]
        for found in grown:
            heapq.heappush(heap, entry(found))
    return learned
