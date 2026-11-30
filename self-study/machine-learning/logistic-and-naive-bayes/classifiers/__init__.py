"""Logistic regression and Naive Bayes from scratch with NumPy, with their metrics and calibration.

- logistic: binary (sigmoid) and multiclass (softmax) logistic regression with an L2 penalty, fitted by
  gradient descent, with the loss and its gradient as functions of their own;
- naive_bayes: the Gaussian and the multinomial Naive Bayes, with smoothing;
- metrics: the confusion matrix, precision, recall, F1, the ROC curve and its area, log loss, the Brier
  score and the reliability of predicted probabilities;
- calibration: Platt scaling and isotonic regression;
- data: the datasets, the stratified split and the standardiser;
- experiments: the comparison with scikit-learn and the calibration study;
- cli, demo and plots: the terminal interface and the charts.

Other works import the models from here, for example `from classifiers import LogisticRegression`.
"""

from classifiers.calibration import (
    CalibratedClassifier,
    IsotonicCalibration,
    PlattScaling,
)
from classifiers.logistic import LogisticRegression
from classifiers.naive_bayes import GaussianNB, MultinomialNB

__all__ = [
    "CalibratedClassifier",
    "GaussianNB",
    "IsotonicCalibration",
    "LogisticRegression",
    "MultinomialNB",
    "PlattScaling",
]
