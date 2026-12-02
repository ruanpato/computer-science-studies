"""The map of the topics: one HTML file that opens in a browser, with no network and no library.

Each topic is a circle whose area is its number of documents. Topics that use similar words are close: the
distance between two is the Jensen-Shannon distance of their word distributions, laid out in two dimensions by
classical multidimensional scaling, as in LDAvis (Sievert and Shirley, 2014). The page holds words, numbers,
dates of weeks and the labels written by hand, never the text, the title or the address of an article.
"""

import json
from collections.abc import Sequence
from pathlib import Path

import numpy as np

from newstopics.labels import Label
from newstopics.model import Model, weeks

PAGE = Path(__file__).resolve().parent / "topicmap.html"
MARK = "/*DATA*/null"
STEPS = 11
SHOWN = 20


def jensen_shannon(p: np.ndarray, q: np.ndarray) -> float:
    """The Jensen-Shannon distance of two distributions: 0 when equal, 1 when they share no word."""
    middle = (p + q) / 2

    def divergence(a: np.ndarray) -> float:
        held = a > 0
        return float(np.sum(a[held] * np.log2(a[held] / middle[held])))

    return float(np.sqrt(max((divergence(p) + divergence(q)) / 2, 0.0)))


def distances(topic_word: np.ndarray) -> np.ndarray:
    n = len(topic_word)
    table = np.zeros((n, n))
    for a in range(n):
        for b in range(a + 1, n):
            table[a, b] = table[b, a] = jensen_shannon(topic_word[a], topic_word[b])
    return table


def scale(table: np.ndarray) -> tuple[np.ndarray, float]:
    """Classical multidimensional scaling: points in two dimensions whose distances follow the table.

    Returns the points and the share of the positive eigenvalues that the two dimensions keep.
    """
    n = len(table)
    centre = np.eye(n) - 1 / n
    values, vectors = np.linalg.eigh(-centre @ (table**2) @ centre / 2)
    kept = np.argsort(-values, kind="stable")[:2]
    points = vectors[:, kept] * np.sqrt(np.maximum(values[kept], 0))
    for axis in range(points.shape[1]):
        if points[np.argmax(np.abs(points[:, axis])), axis] < 0:
            points[:, axis] *= -1
    positive = values[values > 0].sum()
    share = np.maximum(values[kept], 0).sum() / positive if positive > 0 else 1.0
    return points, float(share)


def page_data(model: Model, labels: Sequence[Label | None]) -> dict:
    points, share = scale(distances(model.topic_word))
    used: set[str] = set()
    topics = []
    for t, size in enumerate(model.sizes):
        words = {
            word
            for step in range(STEPS)
            for word in model.relevant(t, step / (STEPS - 1), SHOWN)
        }
        used |= words
        index = {word: i for i, word in enumerate(model.words)}
        label = labels[t]
        topics.append(
            {
                "number": t + 1,
                "documents": size,
                "npmi": round(model.npmi[t], 3),
                "label": label.label if label else None,
                "x": round(float(points[t, 0]), 5),
                "y": round(float(points[t, 1]), 5),
                "words": [
                    [word, round(float(model.topic_word[t, index[word]]), 8)]
                    for word in sorted(words)
                ],
            }
        )
    return {
        "collection": model.collection,
        "documents": len(model.keys),
        "kept": round(share, 4),
        "shown": SHOWN,
        "share": {
            word: round(float(model.word_share[i]), 8)
            for i, word in enumerate(model.words)
            if word in used
        },
        "topics": topics,
        "weeks": [
            [monday, count, [round(float(v), 5) for v in shares]]
            for monday, count, shares in weeks(model.dates, model.document_topic)
        ],
    }


def write_map(model: Model, labels: Sequence[Label | None], path: Path) -> dict:
    """Write the page and return what it holds."""
    data = page_data(model, labels)
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    page = PAGE.read_text(encoding="utf-8")
    if page.count(MARK) != 1:
        raise ValueError(f"{PAGE.name} has to hold {MARK} once")
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(page.replace(MARK, text.replace("</", "<\\/")))
    return data
