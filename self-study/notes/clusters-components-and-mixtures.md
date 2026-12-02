**English** · [Português](clusters-components-and-mixtures.pt-BR.md)

# Clusters, components and mixtures

What can be learned from data that nobody labelled? Three answers that belong together. k-means cuts the samples into
groups around centres; principal component analysis finds the few directions along which they differ; and a mixture
of Gaussians describes where they come from, with probabilities. This note derives the EM updates of the mixture, and
shows that k-means is one of its limits and a hidden Markov model one of its extensions.

**Before reading:** means, variances and covariances; the normal distribution; Bayes' rule (see
[Bayesian updating of a proportion](bayesian-updating.md)); QR, Cholesky and eigenvalues (see
[Linear algebra](../../mathematics-for-computing/notes/linear-algebra.md)).
**In this repository:** [k-means, PCA and mixtures from scratch](../machine-learning/clustering-and-mixtures/README.md),
where every example below comes from, and [Hidden Markov models](hidden-markov-models.md), learned by the same
algorithm.

## k-means

Choose $k$ centres $\mu_1, \dots, \mu_k$ and give each sample to one of them, $`z_i \in \{1, \dots, k\}`$, so that the
**inertia** is small:

$$
J(z, \mu) = \sum_{i=1}^{n} \lVert x_i - \mu_{z_i} \rVert^2 .
$$

Finding the best of all the groupings is hard: there are $k^n$ of them. Finding the best $z$ for given centres is
easy, and so is finding the best centres for a given $z$. Lloyd's algorithm does one and then the other.

### How it works

```text
choose k centres
repeat until no sample changes its group:
    assign: each sample goes to its closest centre
    update: each centre moves to the mean of its samples
```

Neither step can raise $J$. In the first one each term becomes the smallest it can be. In the second, the sum of the
squared distances of a group to a point $c$ is
$\sum \lVert x_i - c \rVert^2 = \sum \lVert x_i - \bar x \rVert^2 + m \lVert \bar x - c \rVert^2$ for its $m$ samples,
which is smallest at $c = \bar x$. There are finitely many groupings, and one cannot come back with a larger $J$, so
the algorithm stops. It stops in **a** valley, not in the deepest one.

### Worked example

Six snails on a wall, at 1, 2, 3, 10, 11 and 12 cm, and two centres that start at 1 and 2.

| Step | Centres | Groups | $J$ |
|---|---|---|---:|
| assign | 1 and 2 | $`\{1\}`$ and $`\{2, 3, 10, 11, 12\}`$ | 246.00 |
| update, assign | 1 and 7.6 | $`\{1, 2, 3\}`$ and $`\{10, 11, 12\}`$ | 41.68 |
| update, assign | 2 and 11 | the same | 4.00 |

### Where to start

**k-means++** draws the centres among the samples: the first one at random, and each next one with a probability
proportional to $D(x)^2$, the squared distance from $x$ to the closest centre so far. A group that has no centre yet is
far from all of them, so it is likely to receive the next one. From this start the inertia is, on average, at most a
factor of the order of $\ln k$ above the best possible, before the first iteration.

From 200 starts of each kind on 300 bees of five hives (`run starts`):

| Start | Reached the best grouping | Mean inertia, divided by the best | Iterations |
|---|---:|---:|---:|
| k-means++ | 94.5% | 1.096 | 3.1 |
| five random bees | 81.5% | 1.522 | 7.6 |

Either way, start several times and keep the smallest inertia.

### Cost

$O(nkd)$ per iteration, and usually few iterations.

### What it assumes

The closest centre decides, whatever the group looks like. So k-means expects groups that are round and of about the
same width, and it needs features in comparable units. On 400 socks that the wind spread along three clothes lines, it
cuts the long clouds across (adjusted Rand index 0.42, where 1 is the truth and 0 is chance).

### In the code

[kmeans.py](../machine-learning/clustering-and-mixtures/clusters/kmeans.py). A centre that loses all its samples moves
to the sample farthest from its own centre, which lowers $J$ too.

## How many groups?

$J$ always falls as $k$ grows, down to 0 with one group per sample, so its minimum says nothing. Three ways to read a
number out of the data:

- **The elbow.** Plot $J$ against $k$ and look for the place where the curve stops falling fast. A common rule takes
  the point farthest below the line between the two ends. It depends on where the ends are.
- **The silhouette.** For a sample, let $a$ be its mean distance to the others of its group and $b$ the mean distance to
  the closest other group; then $s = (b - a)/\max(a, b)$, near 1 for a sample in its place and near 0 on a border. Take
  the $k$ with the largest mean.
- **The BIC**, for models with a likelihood: $-2 \ln p(X) + q \ln n$, where $q$ is the number of free parameters.
  Lower is better: each parameter must pay for itself.

### Worked example

In the six snails with their true groups, the snail at 3 cm has $a = (1 + 2)/2 = 1.5$ and $b = (7 + 8 + 9)/3 = 8$, so
$s = 1 - 1.5/8 = 0.81$.

The truth and the three criteria on three invented datasets (`run choose`), for $k$ from 1 to 8:

| Data | Groups | Elbow | Silhouette | BIC |
|---|---:|---:|---:|---:|
| bees of five hives, round | 5 | 4 | 5 (0.711) | 5, spherical |
| socks of three lines, long | 3 | 3 | 2 (0.458) | 3, full |
| fog: uniform points | **none** | 4 | 4 (0.441) | 4, spherical |

The last row matters most. Every criterion names a number, also when there is nothing to count, and four Gaussians do
describe a square of fog better than one. The silhouette there stays below 0.5. A grouping is a description, and
whether the groups exist is another question.

## Principal components

Sixty-four pixels of a handwritten digit are not sixty-four independent facts. Look for the direction $v$, with
$\lVert v \rVert = 1$, along which the projections $v^\top x$ vary the most.

With $S = \frac{1}{n-1} \sum (x_i - \bar x)(x_i - \bar x)^\top$, the variance along $v$ is $v^\top S v$. To maximise it
with $v^\top v = 1$, take the Lagrangian $v^\top S v - \lambda (v^\top v - 1)$; its gradient is zero when

$$
S v = \lambda v, \qquad \text{and then } v^\top S v = \lambda .
$$

So the candidates are the eigenvectors, and the variance along each one is its eigenvalue. The first **principal
component** is the eigenvector of the largest eigenvalue $\lambda_1$; the next one is the best direction orthogonal to
it, the eigenvector of $\lambda_2$, and so on. The share $\lambda_j / \sum_l \lambda_l$ is the **explained variance
ratio**, where the sum is the total variance, the trace of $S$.

Keeping $q$ components is also the best drawing from $q$ numbers: among all the planes of dimension $q$, the one of
the first components is the closest to the samples, and the mean squared distance that remains is
$\lambda_{q+1} + \dots + \lambda_d$ (with the divisor $n - 1$).

### How it works: two roads

1. **Through the covariance.** Form $S$ and find its largest eigenpairs. Here: the power method, one component at a
   time, with deflation. It is cheap when $q$ and $d$ are small.
2. **Through the singular value decomposition.** Write the centred data as $X_c = U \Sigma V^\top$. Then
   $S = V \frac{\Sigma^2}{n-1} V^\top$: the components are the columns of $V$, and $\lambda_j = \sigma_j^2 / (n-1)$. $S$
   is never formed.

Why bother with the second road? Forming $X_c^\top X_c$ squares the numbers. The matrix with the rows $(1, 1)$,
$(10^{-9}, 0)$ and $(0, 10^{-9})$ has the singular values $\sqrt 2$ and $10^{-9}$. In its square the small one is
$10^{-18}$ beside entries of size 1, which have 16 digits, and it is gone: the power method on the square answers about
$3 \cdot 10^{-31}$, and the SVD gives the $10^{-9}$ to six digits.

**The SVD by Jacobi rotations.** Take two columns $a$ and $b$ of a matrix and turn them in their plane by the angle
$\theta$ that makes them orthogonal, with $`\tan 2\theta = 2\, a^\top b / (b^\top b - a^\top a)`$. Visit all the pairs,
again and again, until no pair needs a turn. The columns are then $U\Sigma$, their lengths are the singular values, and
the product of the turns is $V$. A QR factorisation first leaves only a small triangle to work on.

### Worked example

The points $(0, 0)$, $(1, 2)$, $(2, 4)$. The variances are 1 and 4 and the covariance is 2, so
$`S = \begin{pmatrix} 1 & 2 \\ 2 & 4 \end{pmatrix}`$, with the eigenvalues 5 and 0. The first component is
$(1, 2)/\sqrt 5$, it explains everything, and the coordinates of the points along it are $-\sqrt 5, 0, \sqrt 5$.

The 1,797 digits (`run pca`): one component explains 14.9% of the variance, two 28.5%, ten 73.8% and forty 98.8%. With
10 numbers instead of 64, a 3 is still a 3.

### What to watch for

- The components depend on the units. A feature in grams beats the same one in kilograms. Standardise, unless the units
  are the same, as with pixels.
- A component and its opposite are the same axis. Two programs may disagree on the sign, and both be right.
- Much variance does not mean much meaning. A direction with little variance may be the one that tells two classes
  apart.

### In the code

[pca.py](../machine-learning/clustering-and-mixtures/clusters/pca.py) and
[svd.py](../machine-learning/clustering-and-mixtures/clusters/svd.py); the power method, the deflation and the QR come
from the [linear algebra](../../mathematics-for-computing/linear-algebra/README.md) of this repository.

## Mixtures of Gaussians

A story of how the data was made: for each sample, draw a component $z_i$ with the probabilities $\pi_1, \dots, \pi_k$,
and then draw $x_i$ from the Gaussian of that component. Only $x_i$ is seen. The density is

```math
p(x) = \sum_{k} \pi_k\, \mathcal N(x \mid \mu_k, \Sigma_k), \qquad
\mathcal N(x \mid \mu, \Sigma) = \frac{\exp\bigl(-\frac12 (x - \mu)^\top \Sigma^{-1} (x - \mu)\bigr)}{(2\pi)^{d/2} |\Sigma|^{1/2}} .
```

If the $z_i$ were known, learning would be one mean and one covariance per group. If the parameters were known, Bayes'
rule would give the probability of each $z_i$. Neither is known, and expectation-maximisation, **EM**, alternates
between the two, as k-means does.

### The two steps, derived

Write $\theta$ for all the parameters. We want to raise
$\ell(\theta) = \sum_i \ln \sum_k \pi_k \mathcal N(x_i \mid \mu_k, \Sigma_k)$. The sum inside the logarithm is what
stops us from solving it. Take any probabilities $r_{ik}$ with $\sum_k r_{ik} = 1$ and use the concavity of the
logarithm (Jensen's inequality):

```math
\ell(\theta) = \sum_i \ln \sum_k r_{ik} \frac{\pi_k \mathcal N(x_i \mid \mu_k, \Sigma_k)}{r_{ik}}
\;\ge\; \sum_i \sum_k r_{ik} \ln \frac{\pi_k \mathcal N(x_i \mid \mu_k, \Sigma_k)}{r_{ik}} = F(r, \theta) .
```

**E step: raise $F$ over $r$.** The gap $\ell - F$ is zero when the fraction does not depend on $k$, that is, when
$r_{ik}$ is proportional to $\pi_k \mathcal N(x_i \mid \mu_k, \Sigma_k)$:

```math
r_{ik} = \frac{\pi_k\, \mathcal N(x_i \mid \mu_k, \Sigma_k)}{\sum_l \pi_l\, \mathcal N(x_i \mid \mu_l, \Sigma_l)} = P(z_i = k \mid x_i, \theta) .
```

These are the **responsibilities**, and they are Bayes' rule: $\pi_k$ is the prior, the density is the likelihood, and
$r_{ik}$ is the posterior.

**M step: raise $F$ over $\theta$.** With $r$ fixed, the logarithm reaches the Gaussian directly:

$$
F = \sum_{i,k} r_{ik} \Bigl( \ln \pi_k - \tfrac12 \ln |\Sigma_k| - \tfrac12 (x_i - \mu_k)^\top \Sigma_k^{-1} (x_i - \mu_k) \Bigr) + \text{constant} .
$$

Let $N_k = \sum_i r_{ik}$, the expected number of samples of the component $k$.

- **Means.** $\partial F / \partial \mu_k = \Sigma_k^{-1} \sum_i r_{ik} (x_i - \mu_k) = 0$ gives
  $`\mu_k = \frac{1}{N_k} \sum_i r_{ik}\, x_i`$.
- **Covariances.** With $\Lambda = \Sigma_k^{-1}$, use $\partial \ln|\Lambda| / \partial \Lambda = \Lambda^{-1}$ and
  $\partial (u^\top \Lambda u)/\partial \Lambda = u u^\top$. Then
  $\frac12 \sum_i r_{ik} \bigl( \Sigma_k - (x_i - \mu_k)(x_i - \mu_k)^\top \bigr) = 0$ gives
  $\Sigma_k = \frac{1}{N_k} \sum_i r_{ik} (x_i - \mu_k)(x_i - \mu_k)^\top$.
- **Weights.** Maximise $\sum_k N_k \ln \pi_k$ with $\sum_k \pi_k = 1$. The Lagrangian gives $N_k / \pi_k = \lambda$ for
  every $k$, and adding up, $\lambda = n$, so $\pi_k = N_k / n$.

Each one is the estimate we would use if the groups were known, with each sample counted as a fraction in each group.

### Why the likelihood never falls

After the E step, $F(r, \theta) = \ell(\theta)$. The M step finds $\theta'$ with $F(r, \theta') \ge F(r, \theta)$. And
$F$ is always below $\ell$. So

$$
\ell(\theta') \ge F(r, \theta') \ge F(r, \theta) = \ell(\theta) .
$$

The likelihood climbs to a local maximum, as the inertia goes down to a local minimum, and the result depends on the
start. A fall in the history, without the ridge described below, is a defect of the code.

### Worked example

Samples at $-1$ and $1$; two components with $\pi = \frac12$, means $-1$ and $1$, and variance 1. For the sample at
$-1$, the density of the far component is $e^{-2}$ times that of the near one, so
$r = 1/(1 + e^{-2}) = 0.881$. Then $N_1 = N_2 = 1$, and the new parameters are

$$
\mu_1 = -0.881 + 0.119 = -0.762, \qquad \mu_2 = 0.762, \qquad \sigma^2 = 1 - 0.762^2 = 0.420 .
$$

The means came closer, since each component claims a little of the other sample, and the components got narrower.

On the 400 socks, from the best of five starts, $\ln p(X)$ goes from $-1658.08$ to $-1511.55$ in 25 iterations, and
each sock's most likely component is its clothes line in almost all cases (adjusted Rand index 0.955). The learned
parameters beside the true ones:

| | Weight | Mean | Deviations | Correlation |
|---|---:|---|---|---:|
| learned | 0.490 | (4.06, 2.99) | 2.14, 0.71 | 0.69 |
| true | 0.500 | (4.00, 3.00) | 2.13, 0.75 | 0.72 |
| learned | 0.326 | (5.20, 6.19) | 1.84, 0.68 | 0.74 |
| true | 0.300 | (5.00, 6.20) | 1.74, 0.64 | 0.68 |
| learned | 0.185 | (10.00, 4.99) | 0.68, 1.52 | −0.48 |
| true | 0.200 | (10.00, 5.00) | 0.71, 1.55 | −0.50 |

### Three practical matters

- **Logarithms.** In 64 dimensions a density is easily $e^{-1000}$, which is 0 in floating point. Work with
  $\ln(\pi_k \mathcal N)$, and add up with
  $\ln \sum_k e^{a_k} = m + \ln \sum_k e^{a_k - m}$, where $m = \max a_k$.
- **No inverse.** With $\Sigma = L L^\top$ by Cholesky, solve $L y = x - \mu$; the quadratic form is
  $\lVert y \rVert^2$, and $\ln |\Sigma| = 2 \sum_j \ln L_{jj}$.
- **Collapse.** A component on a single sample can shrink without limit, and its density there grows without limit. The
  likelihood of a mixture with free covariances has no maximum! A small ridge on the diagonal of each covariance stops
  it. With fewer parameters, as in diagonal or spherical covariances, it is also less likely.

### Cost

Each iteration factors $k$ covariances and solves for $n$ samples: $O(k d^3 + n k d^2)$.

### In the code

`expectation`, `maximisation` and `em` in
[mixture.py](../machine-learning/clustering-and-mixtures/clusters/mixture.py).

## Two relatives of the mixture

### k-means is a limit

Fix equal weights and $\Sigma_k = \varepsilon I$ for all the components. Then

```math
r_{ik} = \frac{\exp(-\lVert x_i - \mu_k \rVert^2 / 2\varepsilon)}{\sum_l \exp(-\lVert x_i - \mu_l \rVert^2 / 2\varepsilon)}
\;\xrightarrow{\;\varepsilon \to 0\;}\; \begin{cases} 1 & \text{if } \mu_k \text{ is the closest centre} \\ 0 & \text{otherwise,} \end{cases}
```

and the M step for the means is the mean of each group. Lloyd's algorithm is EM for round groups of the same width,
with certainty instead of probabilities. That explains both its speed and its blindness to long groups.

### A hidden Markov model is an extension

In a mixture, the component of each sample is drawn anew. In a [hidden Markov model](hidden-markov-models.md) it
depends on the one before, through a transition matrix $A$.

```mermaid
flowchart LR
    subgraph mixture [Mixture]
        z1((z1)) --> x1[x1]
        z2((z2)) --> x2[x2]
        z3((z3)) --> x3[x3]
    end
    subgraph markov [Hidden Markov model]
        q1((q1)) --> q2((q2)) --> q3((q3))
        q1 --> o1[o1]
        q2 --> o2[o2]
        q3 --> o3[o3]
    end
```

If every row of $A$ is $\pi$, the past says nothing and the model is the mixture. Then $\gamma_t(k)$ of the
forward-backward algorithm must be $r_{tk}$, $\ln P(o)$ must be $\ell$, and the expected moves
$\xi_t(j, k)$ must be $`r_{tj}\, r_{t+1,k}`$. `run hmm` feeds the mixture of the socks to the code of that work, and the
two agree to rounding. Baum-Welch is EM too: its E step needs the two passes because the states are tied together, and
its M step is again a share of expected counts.

### The Bayesian view

EM gives one value for the parameters, and is Bayesian only about the $z_i$. Put a prior on the parameters as well, and
the M step changes in the way of the [Beta-Binomial model](bayesian-updating.md), where a prior acts as samples seen
before: with a Dirichlet prior on the weights, the version of the Beta for $k$ outcomes, with parameters
$\alpha_k \ge 1$, the maximum of the posterior is

$$
\pi_k = \frac{N_k + \alpha_k - 1}{n + \sum_l (\alpha_l - 1)} .
$$

The ridge on the covariances plays a similar part: something believed before seeing the data, which keeps a component
with few samples in its senses.

## The digits, without their labels

The 1,797 digits, cut into ten groups by two methods, after a projection on $q$ components. The labels are only used to
judge (`run digits`):

| Components | Explained variance | k-means, Rand | Mixture with full covariances, Rand |
|---:|---:|---:|---:|
| 2 | 0.285 | 0.392 | 0.339 |
| 10 | 0.738 | 0.652 | 0.733 |
| 20 | 0.894 | 0.672 | **0.748** |
| 40 | 0.988 | 0.670 | 0.668 |
| all 64 pixels | 1 | 0.663 | – |

Ten components are enough for k-means: the rest is noise for it. The mixture gains from the shapes of the groups, up to
the point where a full covariance in 40 dimensions, 820 numbers, asks too much of 180 samples. Most groups are one
digit, the 1 is split in three, and the 3 and the 9 share a group: the groups are about shapes, and nobody told them
about digits.

## Common mistakes

- Running k-means once. Start again several times, and keep the smallest inertia.
- Clustering features in different units.
- Taking the number of groups from a criterion without looking. All of them find groups in a fog.
- Reading the names of the groups: group 1 of one run may be group 3 of another. Compare groupings with an index that
  ignores the names, such as the adjusted Rand index.
- Fitting PCA on all the data before cutting the folds of a cross-validation. It learns from the folds held out, as any
  other step (see [Model validation](model-validation.md#leakage)).
- Comparing likelihoods of mixtures with different numbers of components. More components always fit better; use the
  BIC, or data held out.

## Check yourself

1. Start the six snails with the centres 10 and 11. Where do the centres end? (At 2 and 11, after passing by 4 and
   11.5.)
2. Why can an iteration of k-means leave a centre without samples, and why does moving it to any sample that is not a
   centre lower $J$?
3. A covariance matrix has the eigenvalues 6, 3 and 1. What share do two components explain, and what is the mean
   squared distance to their plane? (90%, and 1.)
4. In the worked example of EM, what do the responsibilities become if the variance is 0.01 instead of 1? Compare with
   k-means. (The far component has $e^{-200}$ of the near one.)
5. Run `./run self-study/machine-learning/clustering-and-mixtures run watch` in a terminal, and then with
   `--model kmeans`. Which one is still moving when the other has stopped?

## References

- BISHOP, C. M. Pattern Recognition and Machine Learning. Springer, 2006. Chapter 9 on k-means, mixtures and EM, with
  the bound used here, and chapter 12 on principal components.
- HASTIE, T.; TIBSHIRANI, R.; FRIEDMAN, J. The Elements of Statistical Learning. 2. ed. Springer, 2009. Chapter 14,
  Unsupervised Learning.
- LLOYD, S. Least squares quantization in PCM. IEEE Transactions on Information Theory, 28(2), 1982. The two steps of
  k-means.
- BAHMANI, B. et al. Scalable k-means++. Proceedings of the VLDB Endowment, 5(7), 2012. The k-means++ start, its
  guarantee, and a version for large data.
- ROUSSEEUW, P. J. Silhouettes: a graphical aid to the interpretation and validation of cluster analysis. Journal of
  Computational and Applied Mathematics, 20, 1987.
- HUBERT, L.; ARABIE, P. Comparing partitions. Journal of Classification, 2(1), 1985. The adjusted Rand index.
- HOTELLING, H. Analysis of a complex of statistical variables into principal components. Journal of Educational
  Psychology, 24(6), 1933.
- ECKART, C.; YOUNG, G. The approximation of one matrix by another of lower rank. Psychometrika, 1(3), 1936. Why the
  first components are the best drawing from few numbers.
- HESTENES, M. R. Inversion of matrices by biorthogonalization and related results. Journal of the Society for
  Industrial and Applied Mathematics, 6(1), 1958. The rotations that make columns orthogonal.
- DEMPSTER, A. P.; LAIRD, N. M.; RUBIN, D. B. Maximum likelihood from incomplete data via the EM algorithm. Journal of
  the Royal Statistical Society, Series B, 39(1), 1977.
- SCHWARZ, G. Estimating the dimension of a model. The Annals of Statistics, 6(2), 1978. The BIC.

The ISBNs, the DOIs and where each one was checked are in the
[self-study references](../../docs/references/self-study.md).
