"""A text classifier: features from textclass.features, then a model.

The models come from two places. "scratch" takes the multinomial Naive Bayes and the logistic regression of
the work self-study/machine-learning/logistic-and-naive-bayes, written with NumPy; "sklearn" takes
MultinomialNB and LogisticRegression of scikit-learn. Both get the same sparse matrix, so their results can
be compared one to one.
"""

import sys
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from textclass.features import BagOfWords, Tfidf, make_features
from textclass.text import Analyzer

CLASSIFIERS_WORK = (
    Path(__file__).resolve().parents[3]
    / "machine-learning"
    / "logistic-and-naive-bayes"
)
if str(CLASSIFIERS_WORK) not in sys.path:
    sys.path.insert(0, str(CLASSIFIERS_WORK))

import classifiers
from classifiers import metrics as classifier_metrics  # noqa: F401
from classifiers.data import stratified_split  # noqa: F401

MODELS = ("nb", "lr")
IMPLEMENTATIONS = ("scratch", "sklearn")
MODEL_NAMES = {"nb": "Naive Bayes", "lr": "logistic regression"}


def make_model(
    name: str,
    implementation: str = "scratch",
    C: float = 10.0,
    alpha: float = 1.0,
    tol: float = 1e-6,
):
    """nb: multinomial Naive Bayes with Laplace smoothing alpha; lr: logistic regression with L2 penalty 1/C."""
    if name not in MODELS:
        raise ValueError(f"the model must be one of {', '.join(MODELS)}, not {name!r}")
    if implementation == "scratch":
        if name == "nb":
            return classifiers.MultinomialNB(alpha=alpha)
        return classifiers.LogisticRegression(C=C, tol=tol)
    if implementation == "sklearn":
        from sklearn import linear_model, naive_bayes

        if name == "nb":
            return naive_bayes.MultinomialNB(alpha=alpha)
        return linear_model.LogisticRegression(C=C, tol=1e-10, max_iter=10000)
    raise ValueError(
        f"the implementation must be one of {', '.join(IMPLEMENTATIONS)}, not {implementation!r}"
    )


@dataclass
class Settings:
    """Everything that decides a classifier, so that an experiment can be repeated from it."""

    features: str = "tfidf"
    model: str = "lr"
    implementation: str = "scratch"
    low: int = 1
    high: int = 2
    negation: bool = False
    min_df: int = 1
    C: float = 10.0
    alpha: float = 1.0
    tol: float = 1e-6  # of the gradient, for the logistic regression of this repository

    def grams(self) -> str:
        grams = "unigrams" if self.high == 1 else f"{self.low}- to {self.high}-grams"
        return grams + (", negation marked" if self.negation else "")

    def short(self) -> str:
        return f"{MODEL_NAMES[self.model]} on {self.features}"

    def label(self) -> str:
        return f"{self.short()} of {self.grams()}"


@dataclass
class TextClassifier:
    settings: Settings = field(default_factory=Settings)
    features_: BagOfWords | Tfidf = field(init=False, repr=False)
    model_: object = field(init=False, repr=False)

    @property
    def classes_(self) -> np.ndarray:
        return self.model_.classes_

    def fit(self, texts: list[str], labels) -> "TextClassifier":
        s = self.settings
        analyzer = Analyzer(s.low, s.high, s.negation)
        self.features_ = make_features(s.features, analyzer, s.min_df)
        X = self.features_.fit_transform(list(texts))
        self.model_ = make_model(s.model, s.implementation, s.C, s.alpha, s.tol).fit(
            X, np.asarray(labels)
        )
        return self

    def transform(self, texts: list[str]):
        return self.features_.transform(list(texts))

    def predict(self, texts: list[str]) -> np.ndarray:
        return self.model_.predict(self.transform(texts))

    def predict_proba(self, texts: list[str]) -> np.ndarray:
        return self.model_.predict_proba(self.transform(texts))

    def feature_names(self) -> np.ndarray:
        return self.features_.feature_names()

    def weights(self) -> tuple[np.ndarray, float]:
        """For two classes: w and b such that x . w + b is the log-odds of classes_[1] against classes_[0].

        For logistic regression they are the coefficients and the intercept. For Naive Bayes they are
        w_j = log P(t_j | c1) - log P(t_j | c0) and b = log P(c1) - log P(c0): the difference of the two
        joint log-likelihoods is linear in the features too.
        """
        if len(self.classes_) != 2:
            raise ValueError("the weights of one log-odds need exactly two classes")
        model = self.model_
        if hasattr(model, "feature_log_prob_"):
            w = model.feature_log_prob_[1] - model.feature_log_prob_[0]
            b = model.class_log_prior_[1] - model.class_log_prior_[0]
            return np.asarray(w, dtype=float), float(b)
        return np.asarray(model.coef_[0], dtype=float), float(model.intercept_[0])
