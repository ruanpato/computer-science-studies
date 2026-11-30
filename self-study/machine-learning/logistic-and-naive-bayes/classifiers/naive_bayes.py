"""Naive Bayes: Gaussian for real features, multinomial for counts.

Both pick the class with the largest joint log-likelihood

    log P(c) + sum_j log P(x_j | c),

the features being independent given the class. The parameters are the maximum-likelihood ones, smoothed:
a small variance added to every Gaussian, and alpha pseudo-counts added to every multinomial count.
"""

from dataclasses import dataclass, field

import numpy as np

from classifiers.logistic import log_softmax


def one_hot(y) -> tuple[np.ndarray, np.ndarray]:
    classes, codes = np.unique(np.asarray(y), return_inverse=True)
    return classes, np.eye(len(classes))[codes]


class NaiveBayes:
    """What both models share: the posterior from the joint log-likelihood, and the prediction."""

    classes_: np.ndarray
    class_log_prior_: np.ndarray

    def joint_log_likelihood(self, X) -> np.ndarray:
        raise NotImplementedError

    def predict_log_proba(self, X) -> np.ndarray:
        """log P(c | x): the joint log-likelihood normalised by log-sum-exp over the classes."""
        return log_softmax(self.joint_log_likelihood(X))

    def predict_proba(self, X) -> np.ndarray:
        return np.exp(self.predict_log_proba(X))

    def decision_function(self, X) -> np.ndarray:
        """For two classes, the log-odds of the second; otherwise the joint log-likelihood of each class."""
        jll = self.joint_log_likelihood(X)
        return jll[:, 1] - jll[:, 0] if len(self.classes_) == 2 else jll

    def predict(self, X) -> np.ndarray:
        return self.classes_[np.argmax(self.joint_log_likelihood(X), axis=1)]


@dataclass
class GaussianNB(NaiveBayes):
    """x_j | c ~ N(theta_cj, var_cj), with var_smoothing times the largest feature variance added to each
    variance, as scikit-learn does. The prior is the frequency of each class."""

    var_smoothing: float = 1e-9
    theta_: np.ndarray = field(init=False, repr=False)
    var_: np.ndarray = field(init=False, repr=False)
    class_count_: np.ndarray = field(init=False, repr=False)

    def fit(self, X, y) -> "GaussianNB":
        X = np.asarray(X, dtype=float)
        self.classes_, Y = one_hot(y)
        self.class_count_ = Y.sum(axis=0)
        epsilon = self.var_smoothing * X.var(axis=0).max()
        rows = [X[Y[:, c] == 1] for c in range(len(self.classes_))]
        self.theta_ = np.array([r.mean(axis=0) for r in rows])
        self.var_ = np.array([r.var(axis=0) for r in rows]) + epsilon
        self.class_log_prior_ = np.log(self.class_count_ / self.class_count_.sum())
        return self

    def joint_log_likelihood(self, X) -> np.ndarray:
        X = np.asarray(X, dtype=float)
        normaliser = -0.5 * np.log(2.0 * np.pi * self.var_).sum(axis=1)
        distance = (
            ((X[:, np.newaxis, :] - self.theta_[np.newaxis, :, :]) ** 2)
            / self.var_[np.newaxis, :, :]
        ).sum(axis=2)
        return self.class_log_prior_ + normaliser - 0.5 * distance


@dataclass
class MultinomialNB(NaiveBayes):
    """x | c ~ Multinomial(theta_c), theta_cj = (N_cj + alpha) / (N_c + alpha d): Laplace smoothing for
    alpha = 1, Lidstone for other alpha. X holds counts (or any non-negative weights, such as TF-IDF); it
    may be a SciPy sparse matrix."""

    alpha: float = 1.0
    feature_count_: np.ndarray = field(init=False, repr=False)
    feature_log_prob_: np.ndarray = field(init=False, repr=False)
    class_count_: np.ndarray = field(init=False, repr=False)

    def fit(self, X, y) -> "MultinomialNB":
        if self.alpha < 0:
            raise ValueError(f"alpha must be 0 or more, not {self.alpha}")
        minimum = X.min()
        if minimum < 0:
            raise ValueError(
                "MultinomialNB needs non-negative features, such as counts"
            )
        self.classes_, Y = one_hot(y)
        self.class_count_ = Y.sum(axis=0)
        self.feature_count_ = np.asarray(X.T @ Y).T
        smoothed = self.feature_count_ + self.alpha
        self.feature_log_prob_ = np.log(smoothed) - np.log(
            smoothed.sum(axis=1, keepdims=True)
        )
        self.class_log_prior_ = np.log(self.class_count_ / self.class_count_.sum())
        return self

    def joint_log_likelihood(self, X) -> np.ndarray:
        return np.asarray(X @ self.feature_log_prob_.T) + self.class_log_prior_

    def most_informative_features(self, names, top: int = 5) -> dict:
        """For each class, the features with the largest log P(x_j | c) - max over the other classes."""
        names = np.asarray(names)
        result = {}
        for c, label in enumerate(self.classes_):
            others = np.delete(self.feature_log_prob_, c, axis=0).max(axis=0)
            margin = self.feature_log_prob_[c] - others
            order = np.argsort(-margin, kind="stable")[:top]
            result[label] = [(str(names[j]), float(margin[j])) for j in order]
        return result
