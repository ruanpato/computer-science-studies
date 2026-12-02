**English** · [Português](README.pt-BR.md)

# k-means, PCA and Gaussian mixtures

Learning without labels, from scratch with NumPy: k-means with its careful start and the criteria for the number of
groups, principal components by two roads, and mixtures of Gaussians learned by expectation-maximisation. Bees of five
hives, socks blown off three clothes lines and a fog where there is nothing to find show what each method sees, and
1,797 handwritten digits show what they find when nobody says which digit is which.

| | |
|---|---|
| Area | [Self-study](../../README.md), [classical machine learning](../README.md) |
| Language and tools | Python 3.12 or newer with NumPy; scikit-learn as the reference and for the public dataset; matplotlib for the charts and the animations; ruff; unittest |
| Runs in | `python` |

Python keeps this work next to the pieces it is built on: the Cholesky and QR factorisations and the power method of
the [linear algebra](../../../mathematics-for-computing/linear-algebra/README.md) of this repository, the distances of
[k-NN, trees and forests](../trees-and-forests/README.md), the digits of
[logistic regression and Naive Bayes](../logistic-and-naive-bayes/README.md), and the forward-backward algorithm of
[hidden Markov models](../../bayesian-and-stochastic/hidden-markov-models/README.md).

## What it asks

A study of three methods that learn without labels:

- k-means with the k-means++ start, and the elbow and the silhouette to choose the number of groups;
- principal component analysis through the covariance matrix and through the singular value decomposition, with the
  explained variance;
- expectation-maximisation for mixtures of Gaussians, following the log-likelihood, which must never fall;
- the three compared with scikit-learn on the same data;
- plots of groups, principal components and the contours of a mixture;
- the updates of EM derived with formulas, and their relation to the Bayesian studies of this repository.

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run self-study/machine-learning/clustering-and-mixtures test                      # ruff and the 66 tests
./run self-study/machine-learning/clustering-and-mixtures run datasets              # one public dataset and three invented ones
./run self-study/machine-learning/clustering-and-mixtures run kmeans                # groups drawn with letters
./run self-study/machine-learning/clustering-and-mixtures run starts                # k-means++ beside random starts
./run self-study/machine-learning/clustering-and-mixtures run choose --dataset fog  # elbow, silhouette and BIC
./run self-study/machine-learning/clustering-and-mixtures run pca                   # components by two roads, and a digit
./run self-study/machine-learning/clustering-and-mixtures run em                    # a mixture, beside the true one
./run self-study/machine-learning/clustering-and-mixtures run watch --model kmeans  # the iterations as a film of letters
./run self-study/machine-learning/clustering-and-mixtures run hmm                   # the mixture as a hidden Markov model
./run self-study/machine-learning/clustering-and-mixtures run digits                # the digits without their labels
./run self-study/machine-learning/clustering-and-mixtures run compare               # each algorithm against scikit-learn's
./run self-study/machine-learning/clustering-and-mixtures run plot                  # four charts and two animations in build/plots
./run self-study/machine-learning/clustering-and-mixtures demo                      # eight scenes, each checked
./run self-study/machine-learning/clustering-and-mixtures shell                     # a shell in the python image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. Most commands take `--dataset`, `--k` and `--seed`, and
the same seed gives the same numbers; `--no-color` (before the command) or the `NO_COLOR` variable turns the colours
off, and then `watch` prints a few pictures one below the other. `python -m clusters <command> --help` lists the other
options.

### Natively

| System | Requirements | Commands, from this folder |
|---|---|---|
| Linux | Python 3.12 or newer; `pip install numpy scikit-learn matplotlib`; ruff for the format and lint checks | `python3 -m clusters em`, `python3 -m clusters demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | the same | the same |
| Windows | the same, in PowerShell | `python -m clusters em`, `python -m clusters demo`, `python -m unittest discover -s tests -v` |

The work finds its neighbours in the repository by itself (`clusters/siblings.py`), so it needs the whole clone, not
only this folder. The whole test ran in the container (Python 3.14.10, NumPy 2.5.5, scikit-learn 1.9.1, matplotlib
3.11.2, ruff 0.17.6). Nothing was run natively on Linux, macOS or Windows.

### Example

Four hundred lost socks were found in Vila Sossego. Which clothes line did each one fall from, and how does the wind
blow there? (Some lines of the output were cut.)

```text
$ ./run self-study/machine-learning/clustering-and-mixtures run em
socks: a mixture of 3 Gaussians with full covariances, the best of 5 starts
iteration      ln p(X)        gain
        0   -1658.0838       start
        1   -1634.7598   23.323974
        2   -1603.8479   30.911946
       10   -1517.5625   11.979362
       20   -1511.5466    0.000082
       25   -1511.5466    0.000002
smallest gain of the 25 iterations: 2.3e-06

|                 b      b    bb bbbbbbb b  bb b  c       c      |
|                      b bb bbbbBbbb b bbb   b        ccc        |
|                   bb bbbb bbbbbb b   bbbbb      ccccc c        |
|        b     b b b bbbbb  bb   b b               cc  c c       |
|            bb  bb         b  b                    cccCcc   c   |
|                 b                   a               cc cc      |
|              b  b       a aa    aa a          a   cc c cccc    |
|                a     a aaa  aaaa   aaaaa a a a    c cc  c c    |
|                    a  aa  aaaaaaa aa   aaaaa   a   c      c c  |
|               aaaa aaaaaAaaaaaaaa  aaa             c c cc cc   |

learned
component   weight            mean    deviations  correlation
A            0.490    (4.06, 2.99)    2.14, 0.71         0.69
B            0.326    (5.20, 6.19)    1.84, 0.68         0.74
C            0.185   (10.00, 4.99)    0.68, 1.52        -0.48
true
component   weight            mean    deviations  correlation
A            0.500    (4.00, 3.00)    2.13, 0.75         0.72
B            0.300    (5.00, 6.20)    1.74, 0.64         0.68
C            0.200   (10.00, 5.00)    0.71, 1.55        -0.50
```

## Data

| Dataset | What it is | Licence | Used for |
|---|---|---|---|
| `digits` | Optical Recognition of Handwritten Digits: 1797 digits as 8 by 8 counts | CC BY 4.0 | principal components, and ten groups without labels |
| `bees` | invented: 300 bees around five hives, round groups of the same width | none, made from a seed | k-means, its starts and the number of groups |
| `socks` | invented: 400 socks from three clothes lines, long groups of different sizes and directions, drawn from a known mixture | none, made from a seed | mixtures, where k-means fails |
| `fog` | invented: 300 uniform points | none, made from a seed | what the criteria say when there are no groups |

The public dataset comes from the UCI Machine Learning Repository and is part of the scikit-learn package, so nothing is
downloaded. The loader of the classifiers work checks the SHA-256 of the file before reading it and refuses another
file. The licence, the checksum and the citation are in the
[list of datasets](../../../docs/datasets.md#datasets-that-come-with-a-library). The true groups are known for all the
datasets; no model reads them, and they only serve to judge.

## Results

- **Beside scikit-learn** (`run compare`), from the same starting point: the groups of k-means are the same, sample by
  sample, and the inertia agrees to $10^{-15}$; ten components of the digits agree to $10^{-13}$ by the SVD and to
  $10^{-8}$ by the power method, up to the sign; after 15 iterations of EM the likelihood, the weights, the means and the
  covariances agree to $10^{-14}$ for full, diagonal and spherical covariances.
- **The start matters** (`run starts`). On the bees, one descent from k-means++ reaches the best grouping 94.5% of the
  time, and one from random bees 81.5%.
- **Long groups need covariances.** On the socks the adjusted Rand index is 0.955 for the mixture and 0.423 for
  k-means, which cuts the clouds across.
- **The number of groups** (`run choose`). On the bees the silhouette and the BIC say 5 and the elbow 4; on the socks the
  elbow and the BIC say 3 and the silhouette 2. In the fog all three say 4, and the truth is none: the criteria choose
  among groupings, and none of them asks whether there are groups.
- **The digits without labels** (`run digits`). Ten groups by k-means have a Rand index of 0.663 on the 64 pixels and of
  0.672 on 20 principal components; a mixture on those 20 components reaches 0.748, and in 83.7% of the samples the
  digit is the most common one of the group. The 1 is split in three groups, and the 3 and the 9 share one.

## Concepts

- **k-means.** Repeat: each sample to its closest centre, each centre to the mean of its samples. Neither step raises the
  inertia $\sum \lVert x_i - \mu_{z_i} \rVert^2$, so it stops, in a local minimum. $O(nkd)$ per iteration.
- **k-means++.** Draw each first centre with a probability proportional to the squared distance to the ones already
  drawn.
- **Silhouette.** $s = (b - a)/\max(a, b)$, with $a$ the mean distance to one's own group and $b$ to the closest other.
- **Principal components.** The eigenvectors of the covariance matrix, by decreasing eigenvalue, or the right singular
  vectors of the centred data, with $\lambda_j = \sigma_j^2 / (n - 1)$. The SVD does not square the numbers, so it keeps
  the small ones.
- **EM for a mixture.** E: $r_{ik} \propto \pi_k \mathcal N(x_i \mid \mu_k, \Sigma_k)$, the posterior of the component by
  Bayes' rule. M: weights, means and covariances with each sample counted by its $r_{ik}$. The log-likelihood never
  falls.
- **BIC.** $-2 \ln p(X) + q \ln n$ for $q$ free parameters; the lowest one wins.
- **Two relatives.** With equal spheres of vanishing variance, EM is k-means. With a component that depends on the one
  before, the mixture is a hidden Markov model, and with equal rows in its transition matrix it is the mixture again.

The full explanation, with the derivation of EM and worked examples, is in
[Clusters, components and mixtures](../../notes/clusters-components-and-mixtures.md).

## Tests

`tests/run-tests.sh` runs three checks: `ruff format --check`, `ruff check` with the rules of `ruff.toml`, and the 66
tests of `tests/` with unittest, each named after what it shows, in about a minute:

- `test_kmeans.py`: a descent by hand; 200 random ones where the inertia never rises; every grouping of six snails; the
  chances of k-means++; a silhouette, an elbow and a Rand index by hand; the fog;
- `test_pca.py`: the SVD on matrices by hand, random, without full rank, and where squaring loses the answer; components
  by hand and by both roads; what is dropped is what is lost;
- `test_mixture.py`: densities and one iteration by hand; the M step against 200 neighbours; 60 starts whose likelihood
  never falls; the true clothes lines found; a collapse; k-means as a limit, and the hidden Markov model;
- `test_reference.py`: k-means, PCA, EM at several iterations, the silhouettes and the Rand index equal to
  scikit-learn's;
- `test_cli.py`: each command, the film with and without a terminal, the messages for wrong requests, the demo, the
  charts and the animations.

```sh
./run self-study/machine-learning/clustering-and-mixtures test
```

## Limitations

- k-means uses the squared Euclidean distance only. There are no versions by medians, by parts of the data or with the
  triangle inequality to save distances.
- EM and k-means end in a local optimum. The restarts make a bad one less likely, and do not exclude it: on the digits,
  one of 100 descents from k-means++ reached the smallest inertia that any of them found.
- The likelihood of a mixture with free covariances has no maximum. The ridge that stops a collapse is a choice (a
  millionth of the mean variance), and near the end it may make the likelihood fall by about as little.
- The three criteria for the number of groups never answer "none".
- The power method separates two components only as fast as their variances differ. With equal variances the axes are
  arbitrary, and the method may not converge; the SVD has no such trouble.
- The Jacobi SVD visits every pair of columns in Python: about a second for 64 features, and the time grows with the cube
  of their number.
- A mixture of full covariances needs many samples per component. On 40 components of the digits it is worse than on 20.
- The pictures of letters show one letter per cell, so they hide samples where many fall together.

## Beyond the assignment

- **The iterations as a film**: in the terminal, each picture over the one before, with `run watch` and
  `run watch --model kmeans`; and as `kmeans.gif` and `em.gif`, with `run plot`.
- **The number of components by the BIC**, for three shapes of covariance, beside the elbow and the silhouette:
  `run choose`, and `number-of-groups.svg`.
- **A singular value decomposition from scratch**, by Jacobi rotations, which the linear algebra of the repository does
  not have: `clusters/svd.py`.
- **The same posteriors by the forward-backward algorithm** of the hidden Markov models: `run hmm`.
- **The fog**, to see what the criteria say about nothing: `run choose --dataset fog`.
- **A digit drawn from 2, 10 and 30 numbers**, in letters: `run pca`.
- **A scripted demo** of eight scenes, each checked: `demo`.

## For other works

```python
import sys

sys.path.insert(0, "/work/self-study/machine-learning/clustering-and-mixtures")
from clusters import PCA, GaussianMixture, KMeans

Z = PCA(10).fit(X).transform(X)  # X: an array with one sample per row
KMeans(5, seed=1).fit(Z).labels_
mixture = GaussianMixture(5, "diagonal", seed=1).fit(Z)
mixture.predict_proba(Z), mixture.bic_
```

`PCA` has `fit` and `transform`, so it can be a step of the `Pipeline` of
[model validation](../model-validation/README.md), which fits it inside each fold. The posteriors of
[hidden Markov models](../../bayesian-and-stochastic/hidden-markov-models/README.md) accept any densities, and
`clusters/markov.py` shows how to give them the ones of a Gaussian. The
[word embeddings](../../nlp/word-embeddings/README.md) draw their maps of words with `PCA`.

## References

- BISHOP, C. M. Pattern Recognition and Machine Learning. Springer, 2006.
- HASTIE, T.; TIBSHIRANI, R.; FRIEDMAN, J. The Elements of Statistical Learning. 2. ed. Springer, 2009.
- LLOYD, S. Least squares quantization in PCM. IEEE Transactions on Information Theory, 28(2), 129–137, 1982.
- BAHMANI, B. et al. Scalable k-means++. Proceedings of the VLDB Endowment, 5(7), 622–633, 2012.
- ROUSSEEUW, P. J. Silhouettes: a graphical aid to the interpretation and validation of cluster analysis. Journal of
  Computational and Applied Mathematics, 20, 53–65, 1987.
- HUBERT, L.; ARABIE, P. Comparing partitions. Journal of Classification, 2(1), 193–218, 1985.
- HOTELLING, H. Analysis of a complex of statistical variables into principal components. Journal of Educational
  Psychology, 24(6), 417–441, 1933.
- ECKART, C.; YOUNG, G. The approximation of one matrix by another of lower rank. Psychometrika, 1(3), 211–218, 1936.
- HESTENES, M. R. Inversion of matrices by biorthogonalization and related results. Journal of the Society for
  Industrial and Applied Mathematics, 6(1), 51–90, 1958.
- DEMPSTER, A. P.; LAIRD, N. M.; RUBIN, D. B. Maximum likelihood from incomplete data via the EM algorithm. Journal of
  the Royal Statistical Society, Series B, 39(1), 1–22, 1977.
- SCHWARZ, G. Estimating the dimension of a model. The Annals of Statistics, 6(2), 461–464, 1978.
- scikit-learn 1.9.1, the reference models and the public dataset.

Where and when each entry was checked is in the [self-study references](../../../docs/references/self-study.md).
