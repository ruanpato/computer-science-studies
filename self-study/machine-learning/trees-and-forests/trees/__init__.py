"""k-nearest neighbours, decision trees and random forests from scratch with NumPy, compared with scikit-learn.

- distances: the Euclidean, Manhattan, Chebyshev and Minkowski distances between two sets of points;
- knn: the k-nearest neighbours classifier, with equal votes or votes by distance;
- impurity: entropy, Gini and the error rate of a vector of counts, and what a split gains;
- tree: the search for the best split and the tree that grows from it, with limits of depth and leaf size;
- forest: bagged trees with random subsets of the features, and their out-of-bag estimate;
- importance: the importance of a feature by permutation, for any model;
- render: a tree as text, as Graphviz DOT and as Mermaid;
- data: the goat Jurema and her hats, and the datasets of the classifiers work;
- reference: the comparison with scikit-learn;
- experiments: the out-of-bag error beside cross-validation, the importances and the nested validation;
- siblings: the path to the neighbouring works;
- cli, demo and plots: the terminal interface and the charts.

Other works import the models from here, for example `from trees import RandomForest`.
"""

from trees.forest import RandomForest
from trees.importance import permutation_importance
from trees.knn import KNearestNeighbours
from trees.tree import DecisionTree

__all__ = [
    "DecisionTree",
    "KNearestNeighbours",
    "RandomForest",
    "permutation_importance",
]
