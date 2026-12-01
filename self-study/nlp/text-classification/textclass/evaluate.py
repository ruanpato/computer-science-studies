"""Experiments: a held-out split, stratified cross-validation, the majority baseline, the comparison of the
two implementations, and training on some sites to test on another.

Every split comes from a seed, and the features are always fitted on the training part alone, so that no
word of a test text reaches the vocabulary or the idf before it is scored.
"""

from collections import Counter
from dataclasses import dataclass, replace

import numpy as np

from textclass.data import Document
from textclass.models import (
    Settings,
    TextClassifier,
    classifier_metrics,
    stratified_split,
)


@dataclass(frozen=True)
class Scores:
    """Accuracy, and precision, recall and F1 averaged over the classes (macro), with the confusion matrix."""

    accuracy: float
    precision: float
    recall: float
    f1: float
    matrix: np.ndarray
    labels: np.ndarray


def score(y_true, y_pred, labels=None) -> Scores:
    matrix, labels = classifier_metrics.confusion_matrix(y_true, y_pred, labels)
    per_class = classifier_metrics.class_scores(matrix, labels)
    precision, recall, f1 = per_class.average("macro")
    return Scores(
        classifier_metrics.accuracy(y_true, y_pred),
        precision,
        recall,
        f1,
        matrix,
        labels,
    )


def texts_and_labels(documents: list[Document]) -> tuple[list[str], np.ndarray]:
    return [d.text for d in documents], np.array([d.label for d in documents])


def holdout_indices(labels: np.ndarray, seed: int, test_fraction: float = 0.2):
    """Training and test indices, each with the same share of every class."""
    train, test = stratified_split(labels, (1.0 - test_fraction, test_fraction), seed)
    return train, test


def folds(labels: np.ndarray, k: int, seed: int) -> list[np.ndarray]:
    """k disjoint test folds that cover every index, each with about the same share of every class."""
    if k < 2:
        raise ValueError(f"cross-validation needs k >= 2, not {k}")
    return stratified_split(labels, tuple([1.0 / k] * k), seed)


def majority(train_labels: np.ndarray) -> str:
    """The most frequent class of the training labels; ties go to the first in alphabetical order."""
    counts = Counter(train_labels.tolist())
    return min(counts, key=lambda label: (-counts[label], label))


@dataclass
class Holdout:
    settings: Settings
    classifier: TextClassifier
    train: np.ndarray
    test: np.ndarray
    predicted: np.ndarray
    scores: Scores


def run_holdout(
    documents: list[Document], settings: Settings, seed: int, test_fraction: float = 0.2
) -> Holdout:
    texts, labels = texts_and_labels(documents)
    train, test = holdout_indices(labels, seed, test_fraction)
    classifier = TextClassifier(settings).fit([texts[i] for i in train], labels[train])
    predicted = classifier.predict([texts[i] for i in test])
    return Holdout(
        settings,
        classifier,
        train,
        test,
        predicted,
        score(labels[test], predicted, np.unique(labels)),
    )


def baseline_holdout(
    documents: list[Document], seed: int, test_fraction: float = 0.2
) -> Scores:
    _, labels = texts_and_labels(documents)
    train, test = holdout_indices(labels, seed, test_fraction)
    guess = majority(labels[train])
    return score(
        labels[test], np.full(len(test), guess, dtype=object), np.unique(labels)
    )


def cross_validate(
    documents: list[Document], settings: Settings, k: int, seed: int
) -> tuple[list[Scores], np.ndarray]:
    """The scores of each fold, and the prediction of every text by the model that did not see it."""
    texts, labels = texts_and_labels(documents)
    predicted = np.empty(len(labels), dtype=object)
    results = []
    everything = np.arange(len(labels))
    for fold in folds(labels, k, seed):
        train = np.setdiff1d(everything, fold)
        classifier = TextClassifier(settings).fit(
            [texts[i] for i in train], labels[train]
        )
        predicted[fold] = classifier.predict([texts[i] for i in fold])
        results.append(score(labels[fold], predicted[fold], np.unique(labels)))
    return results, predicted


def baseline_cross_validate(
    documents: list[Document], k: int, seed: int
) -> list[Scores]:
    _, labels = texts_and_labels(documents)
    everything = np.arange(len(labels))
    results = []
    for fold in folds(labels, k, seed):
        guess = majority(labels[np.setdiff1d(everything, fold)])
        results.append(
            score(
                labels[fold], np.full(len(fold), guess, dtype=object), np.unique(labels)
            )
        )
    return results


@dataclass(frozen=True)
class Row:
    name: str
    holdout: Scores
    cv_accuracy: tuple[float, float]
    cv_f1: tuple[float, float]


def mean_sd(values: list[float]) -> tuple[float, float]:
    return float(np.mean(values)), float(np.std(values, ddof=1)) if len(
        values
    ) > 1 else 0.0


def evaluation_table(
    documents: list[Document],
    base: Settings,
    seed: int,
    k: int,
    test_fraction: float = 0.2,
) -> list[Row]:
    """The majority baseline, then both models on counts and on TF-IDF: held-out scores and k-fold means."""
    base_cv = baseline_cross_validate(documents, k, seed)
    rows = [
        Row(
            "majority class",
            baseline_holdout(documents, seed, test_fraction),
            mean_sd([s.accuracy for s in base_cv]),
            mean_sd([s.f1 for s in base_cv]),
        )
    ]
    for features in ("counts", "tfidf"):
        for model in ("nb", "lr"):
            settings = replace(base, features=features, model=model)
            held = run_holdout(documents, settings, seed, test_fraction)
            cv, _ = cross_validate(documents, settings, k, seed)
            rows.append(
                Row(
                    settings.short(),
                    held.scores,
                    mean_sd([s.accuracy for s in cv]),
                    mean_sd([s.f1 for s in cv]),
                )
            )
    return rows


@dataclass(frozen=True)
class Agreement:
    """The same model from this repository and from scikit-learn, on the same features of the same split;
    the logistic regression of this repository runs to a gradient below 1e-9 here."""

    name: str
    scratch: Scores
    sklearn: Scores
    same_predictions: float
    largest_probability_gap: float


def compare_implementations(
    documents: list[Document], base: Settings, seed: int, test_fraction: float = 0.2
) -> list[Agreement]:
    texts, labels = texts_and_labels(documents)
    train, test = holdout_indices(labels, seed, test_fraction)
    train_texts, test_texts = [texts[i] for i in train], [texts[i] for i in test]
    rows = []
    for features in ("counts", "tfidf"):
        for model in ("nb", "lr"):
            settings = replace(base, features=features, model=model)
            ours = TextClassifier(replace(settings, implementation="scratch", tol=1e-9))
            theirs = TextClassifier(replace(settings, implementation="sklearn"))
            ours.fit(train_texts, labels[train])
            theirs.fit(train_texts, labels[train])
            mine, other = ours.predict(test_texts), theirs.predict(test_texts)
            gap = np.max(
                np.abs(
                    ours.predict_proba(test_texts) - theirs.predict_proba(test_texts)
                )
            )
            rows.append(
                Agreement(
                    settings.short(),
                    score(labels[test], mine, np.unique(labels)),
                    score(labels[test], other, np.unique(labels)),
                    float(np.mean(mine == other)),
                    float(gap),
                )
            )
    return rows


@dataclass(frozen=True)
class Transfer:
    """A model trained on the other sources and tested on this one, beside cross-validation within it."""

    source: str
    size: int
    across: Scores
    within: float


def domain_transfer(
    documents: list[Document], settings: Settings, seed: int, k: int
) -> list[Transfer]:
    rows = []
    for source in sorted({d.source for d in documents}):
        inside = [d for d in documents if d.source == source]
        outside = [d for d in documents if d.source != source]
        texts, labels = texts_and_labels(outside)
        classifier = TextClassifier(settings).fit(texts, labels)
        test_texts, test_labels = texts_and_labels(inside)
        across = score(
            test_labels, classifier.predict(test_texts), np.unique(test_labels)
        )
        within, _ = cross_validate(inside, settings, k, seed)
        rows.append(
            Transfer(
                source,
                len(inside),
                across,
                float(np.mean([s.accuracy for s in within])),
            )
        )
    return rows
