"""What a fitted model says: the topics by number of documents, their words, and the files on disk.

Topics are numbered from 1 in the order of how many documents have them as their dominant topic, the largest
share of the document; a tie between topics of a document goes to the larger of them.
"""

import json
from collections import Counter
from collections.abc import Sequence
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np
from scipy import sparse

from newstopics import gibbs
from newstopics.coherence import (
    document_counts,
    npmi_coherence,
    umass_coherence,
    window_counts,
)
from newstopics.dictionary import (
    MAX_SHARE,
    MIN_DOCUMENTS,
    Dictionary,
    build_dictionary,
    count_matrix,
)
from newstopics.documents import Collection, Document
from newstopics.phrases import (
    MIN_COUNT,
    THRESHOLD,
    Phrase,
    find_phrases,
    join_documents,
)

FORMAT = "newstopics/1"
TOP = 10


@dataclass(frozen=True)
class Limits:
    """What becomes a phrase and what enters the dictionary."""

    phrase_count: int = MIN_COUNT
    phrase_npmi: float = THRESHOLD
    min_documents: int = MIN_DOCUMENTS
    max_share: float = MAX_SHARE


@dataclass(frozen=True)
class Corpus:
    """A collection ready for the topics: phrases joined, dictionary built, words counted."""

    collection: Collection
    limits: Limits
    phrases: list[Phrase]
    documents: list[Document]
    dictionary: Dictionary
    matrix: sparse.csr_array


def prepare(collection: Collection, limits: Limits | None = None) -> Corpus:
    limits = limits or Limits()
    phrases = find_phrases(
        collection.documents, limits.phrase_count, limits.phrase_npmi
    )
    documents = join_documents(collection.documents, phrases)
    dictionary = build_dictionary(documents, limits.min_documents, limits.max_share)
    return Corpus(
        collection,
        limits,
        phrases,
        documents,
        dictionary,
        count_matrix(documents, dictionary),
    )


def top_words(
    weights: np.ndarray, words: Sequence[str], count: int = TOP
) -> list[list[str]]:
    """The words with the highest weight in each row, ties in the order of the dictionary."""
    order = np.argsort(-weights, axis=1, kind="stable")[:, :count]
    return [[words[i] for i in row] for row in order]


def dominant(document_topic: np.ndarray) -> np.ndarray:
    return document_topic.argmax(axis=1)


def sizes(document_topic: np.ndarray) -> np.ndarray:
    """How many documents each topic dominates; they add up to the number of documents."""
    return np.bincount(dominant(document_topic), minlength=document_topic.shape[1])


def by_size(document_topic: np.ndarray) -> np.ndarray:
    """The topics from the one that dominates most documents to the one that dominates fewest.

    A document with two largest shares that are equal goes to the topic that comes first, so a new order can
    move it. The order is taken again until it holds; each time, a document only moves to a larger topic.
    """
    order = np.arange(document_topic.shape[1])
    while True:
        step = np.argsort(-sizes(document_topic[:, order]), kind="stable")
        if np.array_equal(step, np.arange(len(step))):
            return order
        order = order[step]


@dataclass(frozen=True)
class Model:
    """topic_word is K x V and document_topic D x K, with the topics already in order of documents."""

    collection: str
    digest: str
    settings: dict
    words: list[str]
    keys: list[int]
    dates: list[str]
    topic_word: np.ndarray
    document_topic: np.ndarray
    word_share: np.ndarray
    npmi: list[float]
    umass: list[float]
    trace: list[tuple[int, float]]

    @property
    def topics(self) -> int:
        return self.topic_word.shape[0]

    @property
    def sizes(self) -> list[int]:
        return [int(n) for n in sizes(self.document_topic)]

    def top(self, count: int = TOP) -> list[list[str]]:
        return top_words(self.topic_word, self.words, count)

    def relevant(self, topic: int, weight: float, count: int) -> list[str]:
        """The words most relevant to a topic (Sievert and Shirley, 2014), topic counted from 0.

        relevance = weight log P(word | topic) + (1 - weight) log (P(word | topic) / P(word))
        """
        phi = self.topic_word[topic]
        scores = weight * np.log(phi) + (1 - weight) * np.log(phi / self.word_share)
        order = np.argsort(-scores, kind="stable")[:count]
        return [self.words[i] for i in order]

    def examples(self, topic: int, count: int) -> list[tuple[int, str, float]]:
        """The documents with the largest share of a topic: id, date and share."""
        share = self.document_topic[:, topic]
        order = np.argsort(-share, kind="stable")[:count]
        return [(self.keys[d], self.dates[d], float(share[d])) for d in order]


def build(corpus: Corpus, settings: gibbs.Settings, progress=None) -> Model:
    """Fit a model and put its topics in order of documents."""
    result = gibbs.fit(corpus.matrix, settings, progress)
    order = by_size(result.document_topic)
    topic_word = result.topic_word[order]
    document_topic = result.document_topic[:, order]
    tops = top_words(topic_word, corpus.dictionary.words)
    vocabulary = {word for words in tops for word in words}
    windows = window_counts(corpus.documents, vocabulary)
    held = document_counts(corpus.documents, vocabulary)
    totals = corpus.matrix.sum(axis=0)
    return Model(
        corpus.collection.name,
        corpus.collection.digest,
        {**asdict(settings), **asdict(corpus.limits)},
        corpus.dictionary.words,
        [d.key for d in corpus.documents],
        [d.date for d in corpus.documents],
        topic_word,
        document_topic,
        totals / totals.sum(),
        [npmi_coherence(words, windows) for words in tops],
        [umass_coherence(words, held) for words in tops],
        result.log_joint,
    )


def save(model: Model, folder: Path) -> None:
    """Write a model; the same model gives the same bytes."""
    folder.mkdir(parents=True, exist_ok=True)
    count = [
        {
            "topic": t + 1,
            "documents": n,
            "npmi": round(model.npmi[t], 6),
            "umass": round(model.umass[t], 6),
            "words": words,
        }
        for t, (n, words) in enumerate(zip(model.sizes, model.top(), strict=True))
    ]
    manifest = {
        "format": FORMAT,
        "collection": model.collection,
        "digest": model.digest,
        "documents": len(model.keys),
        "settings": model.settings,
        "topics": count,
        "coherence": {"npmi": model.npmi, "umass": model.umass},
        "log_joint": model.trace,
    }
    with open(folder / "model.json", "w", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(manifest, ensure_ascii=False, indent=1) + "\n")
    with open(folder / "words.tsv", "w", encoding="utf-8", newline="\n") as handle:
        handle.write("word\tshare\n")
        handle.writelines(
            f"{word}\t{float(share)!r}\n"
            for word, share in zip(model.words, model.word_share, strict=True)
        )
    with open(folder / "documents.tsv", "w", encoding="utf-8", newline="\n") as handle:
        handle.write("id\tdate\ttopic\tshare\n")
        chosen = dominant(model.document_topic)
        handle.writelines(
            f"{key}\t{date}\t{t + 1}\t{model.document_topic[d, t]:.4f}\n"
            for d, (key, date, t) in enumerate(
                zip(model.keys, model.dates, chosen, strict=True)
            )
        )
    np.save(folder / "topic_word.npy", model.topic_word)
    np.save(folder / "document_topic.npy", model.document_topic)


def load(folder: Path) -> Model:
    path = folder / "model.json"
    if not path.is_file():
        raise FileNotFoundError(
            f"there is no model at {folder}; fit one with: python -m newstopics fit"
        )
    manifest = json.loads(path.read_text(encoding="utf-8"))
    if manifest.get("format") != FORMAT:
        raise ValueError(
            f"{path}: format {manifest.get('format')!r}, not {FORMAT!r}; fit the model again"
        )
    rows = [
        line.split("\t")
        for line in (folder / "words.tsv").read_text(encoding="utf-8").split("\n")[1:-1]
    ]
    documents = [
        line.split("\t")
        for line in (folder / "documents.tsv")
        .read_text(encoding="utf-8")
        .split("\n")[1:-1]
    ]
    return Model(
        manifest["collection"],
        manifest["digest"],
        manifest["settings"],
        [word for word, _ in rows],
        [int(row[0]) for row in documents],
        [row[1] for row in documents],
        np.load(folder / "topic_word.npy"),
        np.load(folder / "document_topic.npy"),
        np.array([float(share) for _, share in rows]),
        manifest["coherence"]["npmi"],
        manifest["coherence"]["umass"],
        [(s, value) for s, value in manifest["log_joint"]],
    )


def weeks(
    dates: Sequence[str], document_topic: np.ndarray
) -> list[tuple[str, int, np.ndarray]]:
    """The mean share of each topic per week: the Monday, the documents and the shares.

    Only the year with most documents is counted: those of other years are too few and too far apart.
    """
    year = Counter(date[:4] for date in dates).most_common(1)[0][0]
    days = np.array([date[:10] for date in dates], dtype="datetime64[D]")
    mondays = days - ((days.astype(np.int64) + 3) % 7).astype("timedelta64[D]")
    inside = np.array([date.startswith(f"{year}-") for date in dates])
    table = []
    for monday in np.unique(mondays[inside]):
        chosen = inside & (mondays == monday)
        share = document_topic[chosen].mean(axis=0)
        table.append((str(monday), int(chosen.sum()), share))
    return table
