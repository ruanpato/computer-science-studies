**English** · [Português](README.pt-BR.md)

# Classical machine learning

Studies of the classic models of machine learning, written from scratch with NumPy and compared with
scikit-learn. Each folder below is a work of its own, with its README, its `work.toml` and its tests.

| Work | What it shows | Runs in |
|---|---|---|
| [linear-regression](linear-regression/README.md) | least squares by the normal equation (Cholesky and QR from the linear algebra of this repository), batch, mini-batch and stochastic gradient descent with learning-rate schedules, Ridge in closed form and by descent, Lasso by coordinate descent, regularisation paths and feature scaling; compared with scikit-learn on invented data and Airfoil Self-Noise | `python`, with a dataset fetched by `tools/fetch_dataset.py` |
| [logistic-and-naive-bayes](logistic-and-naive-bayes/README.md) | binary and softmax logistic regression by gradient descent, Gaussian and multinomial Naive Bayes, the confusion matrix, precision, recall, F1, ROC curves, reliability diagrams with Platt scaling and isotonic regression; compared with scikit-learn | `python` |
| [model-validation](model-validation/README.md) | k-fold and stratified cross-validation, the bias-variance decomposition by simulation and exactly, learning and validation curves, leakage and its correction by a pipeline, nested cross-validation, bootstrap intervals, grid and random search, and a case study with a part held out; compared with scikit-learn | `python` |
| [trees-and-forests](trees-and-forests/README.md) | k-nearest neighbours with four distances, decision trees by entropy and Gini with limits, random forests with the out-of-bag error, importance by impurity and by permutation, trees drawn as text, DOT and Mermaid, and the three families by nested cross-validation; compared with scikit-learn, the trees split by split | `python` |
| [support-vector-machines](support-vector-machines/README.md) | a linear machine by subgradient descent on the hinge loss with a duality gap, the dual with linear, polynomial and RBF kernels by sequential minimal optimisation, the margin and the support vectors drawn, what $`C`$ and $`\gamma`$ do, a page with sliders, and the two families by nested cross-validation; compared with scikit-learn, and the problem that each of its classes solves | `python` |
| [clustering-and-mixtures](clustering-and-mixtures/README.md) | k-means with the k-means++ start, the elbow, the silhouette and the BIC, principal components through the covariance and through an SVD by Jacobi rotations, mixtures of Gaussians by EM with its log-likelihood, the iterations as a film, and the mixture read as a hidden Markov model; compared with scikit-learn | `python` |
| [time-series](time-series/README.md) | an hourly series in a TimescaleDB hypertable, moving averages, time buckets, gap filling and a continuous aggregate equal to pandas; the classical decomposition, STL, MSTL and Holt-Winters from scratch, a seasonal ARIMA, and a regression on lags with the least squares of linear-regression; a backtest with a rolling origin against two naive forecasts, and the coverage of the intervals; compared with statsmodels | `python`, with the `postgres` service and a dataset fetched by `tools/fetch_dataset.py` |

The ideas are explained in [Linear regression three ways](../notes/linear-regression.md),
[Logistic regression and Naive Bayes](../notes/logistic-regression-and-naive-bayes.md),
[Model validation and the bias-variance trade-off](../notes/model-validation.md),
[Neighbours, trees and forests](../notes/neighbours-trees-and-forests.md),
[Support vector machines and kernels](../notes/support-vector-machines.md),
[Clusters, components and mixtures](../notes/clusters-components-and-mixtures.md) and
[Time series](../notes/time-series.md),
and the references are in the [self-study references](../../docs/references/self-study.md).

[Supervised learning](../../machine-learning/notes/supervised-learning.md) and
[Unsupervised learning](../../machine-learning/notes/unsupervised-learning.md) put all of these models side by side on one
table of six samples, and say when to use each.

The [machine learning](../../machine-learning/README.md) area at the root works on real collections of text,
starting with the [preprocessing of a COVID-19 news collection](../../machine-learning/covid-news-preprocessing/README.md),
and on the [Titanic competition on Kaggle](../../machine-learning/titanic-competition/README.md), which compares
classifiers of scikit-learn by stratified cross-validation with every step fitted inside the folds, the practice
that [model-validation](model-validation/README.md) builds from scratch.
