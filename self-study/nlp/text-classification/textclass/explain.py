"""What a two-class model learned and why it decided: the terms that weigh most for each class, and the
contribution of each term of one text to its log-odds.

Both models score a text by a linear function of its features, x . w + b, the log-odds of the second class
(see TextClassifier.weights). The contribution of term j to one text is x_j w_j, so the contributions and
the bias add up to the score, and the probability of the second class is the sigmoid of that sum.
"""

from dataclasses import dataclass

import numpy as np

from textclass.models import TextClassifier


def top_features(
    classifier: TextClassifier, top: int = 10
) -> dict[str, list[tuple[str, float]]]:
    """For each class, the terms whose weight pushes hardest toward it, with the size of the push."""
    w, _ = classifier.weights()
    names = classifier.feature_names()
    first, second = classifier.classes_
    toward_second = np.argsort(-w, kind="stable")[:top]
    toward_first = np.argsort(w, kind="stable")[:top]
    return {
        str(first): [(str(names[j]), float(-w[j])) for j in toward_first],
        str(second): [(str(names[j]), float(w[j])) for j in toward_second],
    }


@dataclass(frozen=True)
class Explanation:
    text: str
    predicted: str
    probability: float  # of the predicted class
    bias: float
    score: float  # log-odds of the second class
    contributions: list[
        tuple[str, float]
    ]  # every term found in the vocabulary, largest |x_j w_j| first
    unknown: list[str]  # terms of the text that the vocabulary does not hold


def explain(classifier: TextClassifier, text: str) -> Explanation:
    w, b = classifier.weights()
    x = classifier.transform([text]).tocsr()
    names = classifier.feature_names()
    pairs = [
        (str(names[j]), float(v * w[j])) for j, v in zip(x.indices, x.data, strict=True)
    ]
    pairs.sort(key=lambda pair: (-abs(pair[1]), pair[0]))
    score = b + sum(c for _, c in pairs)
    p_second = 1.0 / (1.0 + np.exp(-score))
    first, second = classifier.classes_
    predicted, probability = (
        (second, p_second) if score > 0 else (first, 1.0 - p_second)
    )
    analyzer = classifier.features_.analyzer
    known = set(names.tolist())
    unknown = [
        t for t in dict.fromkeys(analyzer(text)) if t not in known and " " not in t
    ]
    return Explanation(
        text, str(predicted), float(probability), b, float(score), pairs, unknown
    )
