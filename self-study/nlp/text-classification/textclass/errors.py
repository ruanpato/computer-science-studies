"""Error analysis: the misclassified texts, each put in the first group whose rule it meets.

The rules are checked in this order, and each one names a reason a bag of words can go wrong:

1. negation: a negation word ("not", "never", "não", a word in n't) turns the meaning of the words after it,
   which the bag counts as they are;
2. contrast: "but", "although", "mas", "porém" join a part of each sign, and the model weighs both;
3. unknown words: at least half of the words never appeared in training, so little is left to decide on;
4. short: three words or fewer;
5. weak evidence: the score is close to the boundary, |log-odds| < 1, without any of the above;
6. other: confident and wrong with none of the above, such as irony, or words whose sign depends on what
   they describe ("long" battery against "long" film).

The groups are a first sort; the README reports what reading a sample of each group showed.
"""

from collections import Counter
from dataclasses import dataclass

from textclass.explain import Explanation, explain
from textclass.models import TextClassifier
from textclass.text import is_negation, tokenize

CONTRASTS = frozenset(
    {
        "but",
        "although",
        "though",
        "however",
        "yet",
        "except",
        "mas",
        "porém",
        "embora",
        "contudo",
        "entretanto",
        "todavia",
    }
)

CAUSES = ("negation", "contrast", "unknown words", "short", "weak evidence", "other")


def cause(tokens: list[str], unknown_share: float, score: float) -> str:
    words = [t for t in tokens if t not in ("!", "?")]
    if any(is_negation(t) for t in words):
        return "negation"
    if any(t in CONTRASTS for t in words):
        return "contrast"
    if words and unknown_share >= 0.5:
        return "unknown words"
    if len(words) <= 3:
        return "short"
    if abs(score) < 1.0:
        return "weak evidence"
    return "other"


@dataclass(frozen=True)
class Mistake:
    true: str
    cause: str
    explanation: Explanation
    source: str


def analyse(
    classifier: TextClassifier,
    texts: list[str],
    labels,
    sources: list[str] | None = None,
) -> list[Mistake]:
    """Every text the classifier gets wrong, with its group and the explanation of its score."""
    mistakes = []
    sources = sources or [""] * len(texts)
    known = set(classifier.feature_names().tolist())
    for text, label, source in zip(texts, labels, sources, strict=True):
        why = explain(classifier, text)
        if why.predicted == label:
            continue
        tokens = tokenize(text, classifier.settings.negation)
        words = [t for t in tokens if t not in ("!", "?")]
        share = sum(w not in known for w in words) / len(words) if words else 0.0
        plain = tokenize(text)
        mistakes.append(
            Mistake(str(label), cause(plain, share, why.score), why, source)
        )
    return mistakes


def group_counts(mistakes: list[Mistake]) -> dict[str, int]:
    counts = Counter(m.cause for m in mistakes)
    return {c: counts[c] for c in CAUSES}
