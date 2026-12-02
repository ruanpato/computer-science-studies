"""Model validation from scratch with NumPy, compared with scikit-learn.

- folds: k-fold, stratified and repeated cross-validation splits;
- pipeline: a chain of steps fitted together, with a standardiser and a selector of features;
- crossval: scores per fold, searches over settings, nested cross-validation, learning and validation curves;
- tradeoff: the bias-variance decomposition by simulation and exactly;
- leakage: what a step fitted outside the folds does to a score, and what picking the best score does;
- intervals: bootstrap intervals for a cross-validation score, and how often they hold the true value;
- budget: grid and random search with the same number of settings;
- reference: the comparison with scikit-learn;
- curves: the curves of the interface and the charts;
- case_study: one complete study, from the split to one measurement on the part held out;
- models, data and neighbours: the models and data, most of them from the neighbouring works;
- cli, demo and plots: the terminal interface and the charts.

Other works import the tools from here, for example `from validation import StratifiedKFold, nested`.
"""

from validation.crossval import (
    ACCURACY,
    MSE,
    Candidate,
    Metric,
    cross_validate,
    learning_curve,
    nested,
    out_of_fold,
    search,
    validation_curve,
)
from validation.folds import KFold, RepeatedFolds, StratifiedKFold
from validation.pipeline import Pipeline, SelectBest, Standardise

__all__ = [
    "ACCURACY",
    "MSE",
    "Candidate",
    "KFold",
    "Metric",
    "Pipeline",
    "RepeatedFolds",
    "SelectBest",
    "Standardise",
    "StratifiedKFold",
    "cross_validate",
    "learning_curve",
    "nested",
    "out_of_fold",
    "search",
    "validation_curve",
]
