**English** · [Português](neighbours-trees-and-forests.pt-BR.md)

# Neighbours, trees and forests

Three classifiers that fit no equation. The nearest neighbours keep the data and ask who is close; a decision tree
asks a sequence of questions and keeps only the questions; a random forest grows many trees that are wrong in
different ways and lets them vote. This note explains the entropy and the Gini impurity that choose the questions,
why averaging works, and what the importance of a feature does and does not say.

**Before reading:** accuracy and cross-validation, and the trade-off between bias and variance (see
[Model validation and the bias-variance trade-off](model-validation.md)).
**In this repository:** [k-NN, trees and forests from scratch](../machine-learning/trees-and-forests/README.md),
where every example below comes from. The [Titanic competition](../../machine-learning/titanic-competition/README.md)
uses the ones of scikit-learn, explained in
[Supervised learning on a table](../../machine-learning/notes/supervised-learning-on-a-table.md).

## The nearest neighbours

A new sample is probably like the known samples that are close to it. There is nothing to fit: the model **is** the
training set.

### How it works

```text
fit:      keep X and y
predict:  for each new sample x
              compute its distance to every training sample
              take the k smallest
              answer the class with the most votes among them
```

Two choices make the model. The first is the **distance**. For $x, z \in \mathbb R^d$,

$$
d_p(x, z) = \Bigl(\sum_{j=1}^{d} |x_j - z_j|^p\Bigr)^{1/p}, \qquad p \ge 1,
$$

is the Euclidean distance for $p = 2$ and the Manhattan distance for $p = 1$, and it tends to
$\max_j |x_j - z_j|$, the Chebyshev distance, as $p$ grows. With $p < 1$ two legs of a triangle can be shorter than
the third side, and the name distance is no longer deserved.

The second is **$k$**. With $k = 1$ the model repeats every training label, the wrong ones too: no bias and much
variance. With $k = n$ it always answers the majority class: much bias and no variance. A vote can also weigh
$1/d$, so that the closer neighbours count more.

The features must be in comparable units. A distance adds them up, and the one with the largest numbers decides
alone; so each feature is standardised with the mean and the deviation of the training part.

### Worked example

Hats at $0, 1, 3, 7, 8$ metres from the gate; the goat ate those at 1 and 3. What about one at $2.4$?

| $k$ | Neighbours, from the closest | Votes | Answer |
|---:|---|---|---|
| 1 | 3 (at 0.6) | 1 eaten | eaten |
| 3 | 3, 1, 0 (at 0.6, 1.4, 2.4) | 2 eaten, 1 ignored | eaten |
| 5 | all | 2 eaten, 3 ignored | ignored |

On 300 hats in a pasture, of which 8% have a fate that makes no sense, the choice of $k$ shows both ends. The
accuracies are those of 5 folds of 224 hats (`run neighbours --dataset pasture`):

| $k$ | 1 | 5 | 15 | 25 | 45 |
|---|---:|---:|---:|---:|---:|
| training samples | 1.000 | 0.885 | 0.874 | 0.867 | 0.858 |
| folds held out | 0.799 | 0.808 | 0.835 | 0.852 | 0.848 |

### Cost

Nothing to fit, and $O(nd)$ for **each** prediction, plus the sort. Every other model of this note is the other way
around. In high dimension there is a deeper cost: distances concentrate, the nearest and the farthest sample are
almost equally far, and "close" stops meaning "alike" unless the data lies on something of fewer dimensions.

### In the code

[distances.py](../machine-learning/trees-and-forests/trees/distances.py) and
[knn.py](../machine-learning/trees-and-forests/trees/knn.py), which computes the distances in blocks so that the
memory does not grow with the number of new samples.

## Impurity: how mixed is a group?

A tree needs a number that says how far a group of samples is from having a single class. Let $p_c$ be the share of
the class $c$ in the group.

$$
H = -\sum_c p_c \log_2 p_c, \qquad G = 1 - \sum_c p_c^2 = \sum_c p_c (1 - p_c), \qquad E = 1 - \max_c p_c .
$$

- The **entropy** $H$ is the number of yes-or-no answers, on average, that the best code needs to tell the class of
  a sample of the group, in bits. The term of a class that is not there is 0.
- The **Gini impurity** $G$ is the chance that two samples drawn from the group, with replacement, are of different
  classes; or the share of mistakes of somebody who guesses with the frequencies of the group.
- The **error rate** $E$ is the share of mistakes of the majority class.

All three are 0 for one class alone and largest for equal shares: $\log_2 K$, $1 - 1/K$ and $1 - 1/K$ for $K$
classes.

### What a split gains

A split sends the $n$ samples of a node to a left child with $n_L$ and a right child with $n_R$. Its value is the
decrease of the impurity $I$:

```math
\Delta = I(\text{node}) - \frac{n_L}{n}\, I(\text{left}) - \frac{n_R}{n}\, I(\text{right}) .
```

With the entropy, $\Delta$ is the **information gain**: what the answer to the question tells about the class, on
average. The shares of the node are the weighted mean of the shares of its children, and $H$, $G$ and $E$ are
concave functions of the shares, so $\Delta \ge 0$ always (Jensen's inequality).

Why not grow by the error rate, which is what we want to lower in the end? Because it is made of straight pieces. A
node with 4 samples of each class can be cut in two ways:

| Split | $\Delta E$ | $\Delta G$ | $\Delta H$ |
|---|---:|---:|---:|
| $[3, 1]$ and $[1, 3]$ | $1/2 - 1/4 = 1/4$ | $1/2 - 3/8 = 1/8$ | $1 - 0.811 = 0.189$ |
| $[2, 4]$ and $[2, 0]$ | $1/2 - 1/4 = 1/4$ | $1/2 - 1/3 = 1/6$ | $1 - 0.689 = 0.311$ |

The second one has a side that is finished. $E$ cannot see it; $G$ and $H$, which bend, can. Between these two the
choice rarely matters.

## A decision tree

A tree is a sequence of questions "is the feature $j$ at most $t$?". Each leaf answers with the majority class of
the training samples that reach it, and the shares of the classes there are its probabilities.

### How it works

```text
grow(samples):
    if they are of one class, or too few, or the path is too long:  make a leaf
    for each feature j, for each threshold t between two neighbouring values:
        compute the decrease of the impurity
    keep the best (j, t)
    grow(samples with x_j <= t)
    grow(samples with x_j > t)
```

It is **greedy**: each question is the best one for now, and is never taken back. Finding the smallest tree that
classifies the samples is NP-complete (Hyafil and Rivest, 1976), and the greedy one is usually good. It can be
misled: in an exclusive or, where a hat is eaten if it is old or wet but not both, no single question lowers the
impurity, and the right first question has $\Delta = 0$. The tree of this work asks it anyway, and the next one
settles everything.

### Worked example

Ten hats, their smell of cheese from 0 to 9 and the width of the brim in centimetres. The goat Jurema ate five.

| Cheese | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|---|
| Brim | 9 | 14 | 7 | 12 | 8 | 11 | 16 | 6 | 10 | 13 |
| Eaten | no | no | no | no | yes | yes | no | yes | yes | yes |

The root has five of each: $H = 1$ bit and $G = 1/2$. The question "cheese $\le 3.5$?" leaves $[4, 0]$ on one side,
which is pure, and $[1, 5]$ on the other:

$$
H([1, 5]) = -\tfrac16 \log_2 \tfrac16 - \tfrac56 \log_2 \tfrac56 = 0.650, \qquad
\Delta H = 1 - \tfrac{6}{10} \cdot 0.650 = 0.610,
$$

$$
G([1, 5]) = 1 - \tfrac{1}{36} - \tfrac{25}{36} = \tfrac{5}{18}, \qquad
\Delta G = \tfrac12 - \tfrac{6}{10} \cdot \tfrac{5}{18} = \tfrac13 .
$$

No other question does better (`run splits` prints them); the second best are the cheese at 2.5 and at 6.5, with a
gain of 0.396 bits. On the side $[1, 5]$, "brim $\le 14.5$?" separates the hat of 16 cm, which does not fit in her
mouth, and the tree is done:

```mermaid
flowchart TB
    n0["smell of cheese #lt;= 3.5?<br>5, 5"]
    n1(["ignored<br>4, 0"])
    n2["brim (cm) #lt;= 14.5?<br>1, 5"]
    n3(["eaten<br>0, 5"])
    n4(["ignored<br>1, 0"])
    n0 -->|yes| n1
    n0 -->|no| n2
    n2 -->|yes| n3
    n2 -->|no| n4
```

The work drew this diagram: `run tree --dataset ten-hats --format mermaid`.

### What a tree can and cannot see

Every question compares **one** feature with a number, so the regions of a tree are boxes with sides parallel to the
axes. A circle becomes a staircase, or a box if the tree is small. On the other hand only the order of the values
matters: a feature in other units, or its logarithm, gives the same groups, and no standardiser is needed.

Without limits a tree goes on until each leaf is pure, and then it has learned every odd fate by heart. The limits
(`max_depth`, `min_samples_leaf`) trade that variance for bias. On the pasture, where the truth is a circle that the
author of the data knows:

| Model | Right on its 300 hats | Agrees with the circle on |
|---|---:|---:|
| a tree of one question | 61.7% | 58.1% of the area |
| a tree of depth 5 with leaves of 5 hats or more | 90.0% | 92.3% |
| a tree without limits | 100.0% | 87.1% |
| 1 nearest neighbour | 100.0% | 89.9% |
| 15 nearest neighbours | 90.0% | 96.2% |
| a forest of 100 trees without limits | 100.0% | 95.7% |

### Cost

Sort each feature of the node once and go through the cuts from left to right, moving one sample at a time from the
right counts to the left ones: $`O(d\,n \log n)`$ per node instead of $`O(d\,n^2)`$. A prediction costs one comparison
per level.

### In the code

`cuts` in [tree.py](../machine-learning/trees-and-forests/trees/tree.py) sorts the columns and computes every cut at
once from cumulative counts. `margin` keeps how much worse the second best cut was. When it is 0 there was a **tie**,
and two correct programs may choose different trees; the comparison with scikit-learn uses it to know where to stop.

## Bagging: why averaging works

A tree without limits has little bias and much variance: change a few samples and the questions change. Averaging
lowers variance. If $B$ estimates have the same variance $\sigma^2$ and are independent, their mean has
$\sigma^2 / B$. But they come from one dataset, so they are alike. With a correlation $\rho$ between each two,

```math
\mathrm{Var}\Bigl(\frac1B \sum_{b=1}^{B} T_b\Bigr)
= \frac{1}{B^2}\Bigl(B \sigma^2 + B(B - 1)\,\rho\,\sigma^2\Bigr)
= \rho\,\sigma^2 + \frac{1 - \rho}{B}\,\sigma^2 .
```

More trees remove the second term and never the first. So a forest works on $\rho$, with two kinds of chance:

1. **Bagging** (bootstrap aggregating): each tree grows on $n$ samples drawn *with replacement* from the $n$.
2. **Random subsets of the features**: each node may only look at $m$ features, drawn for that node. Usually
   $m \approx \sqrt d$. Without it, a strong feature is at the top of every tree, and the trees repeat each other.

A smaller $m$ makes each tree worse ($\sigma^2$ grows) and the trees less alike ($\rho$ falls). The answer is the
class with the largest mean probability. Adding trees does not overfit: the mean only settles.

### Worked example

Forests of 100 trees on 1,347 handwritten digits of 64 pixels, measured on 450 others
(`run forest --dataset digits`):

| Pixels per node | One tree, on average | Two trees give the same answer | The forest |
|---:|---:|---:|---:|
| 1 | 0.646 | 0.483 | 0.969 |
| 8 ($\sqrt{64}$) | 0.769 | 0.650 | **0.971** |
| 21 | 0.804 | 0.702 | **0.971** |
| 42 | 0.817 | 0.731 | 0.964 |
| 64 (bagging alone) | 0.823 | 0.755 | 0.949 |

The best single trees are in the last row and the best forest is not. With one pixel per node a tree is wrong one
time in three, two trees agree less than half of the time, and a hundred of them together are right on 97%.

### Out of bag

A sample is missed by all the $n$ draws of a tree with probability

$$
\Bigl(1 - \frac1n\Bigr)^n \to e^{-1} \approx 0.368 .
$$

So each tree has about 37% of the samples that it never saw, and each sample about 37% of the trees that can judge
it fairly. The share of mistakes of those votes is the **out-of-bag error**: an estimate of the error on new data
that costs no extra fit and holds nothing out. With few trees it is too high, because each sample is judged by only
a third of them. With 200 trees on breast-cancer it is 0.042, and 5 folds, which cost five more forests, give 0.038.

### In the code

[forest.py](../machine-learning/trees-and-forests/trees/forest.py): each tree has a generator of its own, derived
from the seed, so a forest of 200 trees begins with the forest of 100. `staged_oob_error` follows the estimate tree by
tree.

## Which features matter?

### By impurity

Add up, for each feature, the decrease $\Delta$ of every node that uses it, weighted by the share of the samples in
the node, and divide by the total. In the tree of the ten hats, with Gini, the cheese brings
$\frac{10}{10} \cdot \frac13$ and the brim $\frac{6}{10} \cdot \frac{5}{18} = \frac16$, so their importances are
$2/3$ and $1/3$. A forest averages its trees. It comes for free with the growth, and it has two faults: it is
measured on the training samples, and a feature with many different values has many chances of finding a cut that
looks good by luck.

### By permutation

Take a fitted model and samples it has not seen. Shuffle one column and measure the accuracy again; the points lost
are the importance of the feature. It works for any model. A feature that the model does not need loses nothing.

### Worked example

400 hats with six columns. The last three say nothing about their fate: the price and the serial number, with about
as many values as hats, and whether there is a ribbon, with two. A forest of 100 trees (`run importance`):

| Feature | By impurity | Shuffled, training part | Shuffled, test part |
|---|---:|---:|---:|
| metres from the pond | 0.300 | 0.251 | 0.225 |
| paces from the gate | 0.242 | 0.129 | 0.108 |
| metres from the gate | 0.224 | 0.099 | 0.058 |
| serial number | **0.111** | 0.033 | −0.014 |
| price of the hat | **0.105** | 0.045 | −0.013 |
| has a ribbon | 0.018 | 0.002 | 0.007 |

Two things to read in it. The impurity gives a tenth of the merit to a serial number, and the shuffles on new hats
take it back. And the two distances to the gate, which are the same thing measured twice, **share** their
importance: when one is shuffled the trees still have the other. Each looks less important than the distance to the
pond, though the goat cares for both directions alike. A small importance means "the model can do without it",
and not "it has nothing to do with the answer".

## Which one to use?

`run validate` puts the three families beside the logistic regression on the same folds of 427 samples of
breast-cancer, by nested cross-validation:

| Family | Estimate | Spread over the outer folds |
|---|---:|---:|
| k-NN | 0.967 | 0.017 |
| tree | 0.925 | 0.020 |
| forest of 50 trees | 0.956 | 0.010 |
| logistic regression | **0.977** | 0.008 |

A single tree pays for being readable. The forest and the neighbours are close, and the linear model wins, because
on these measurements the border between the classes is almost flat. On the pasture, where it is a circle, the
linear model would be lost. No family wins everywhere: that is what the validation is for.

## Common mistakes

- Giving k-NN features in different units, or standardising before cutting the folds.
- Judging a tree without limits, or 1-NN, by its accuracy on the training samples. It is 1 by construction.
- Choosing $k$ even with two classes, and being surprised by ties.
- Reading the importance by impurity as a cause, or comparing it between a feature with two values and one with a
  thousand.
- Dropping every feature with a small permutation importance at once. Two copies of the same feature protect each
  other; without both, the model loses them.
- Tuning the number of trees as if more could hurt. Use as many as the time allows, and tune the features per node.

## Check yourself

1. Compute the entropy and the Gini impurity of a node with the counts $[2, 1, 1]$. (1.5 bits and $5/8$.)
2. What are the importances by impurity in the tree of the ten hats, with the entropy instead of Gini? ($0.610$ and
   $0.390$: the root had 1 bit and the leaves have none, so the decreases add up to 1.)
3. In a forest of 5 trees, how many trees judge a sample out of bag, on average? Why does the out-of-bag error of a
   small forest tend to be too high? ($5 \times 0.37$, less than two trees: it measures a smaller forest.)
4. With $\rho = 0.5$, how much of the variance of one tree does a forest of infinitely many trees keep? And of 10?
   (A half; $0.5 + 0.5/10 = 0.55$.)
5. Run `./run self-study/machine-learning/trees-and-forests run map --model full-tree`. Where do the thin stripes
   come from?

## References

- HASTIE, T.; TIBSHIRANI, R.; FRIEDMAN, J. The Elements of Statistical Learning. 2. ed. Springer, 2009. Chapter 9 on
  trees and the impurities, chapter 13 on nearest neighbours and chapter 15 on forests and the variance of the mean.
- COVER, T.; HART, P. Nearest neighbor pattern classification. IEEE Transactions on Information Theory, 13(1), 1967.
  With unlimited data, one neighbour errs at most twice as much as the best possible rule.
- QUINLAN, J. R. Induction of decision trees. Machine Learning, 1(1), 1986. Trees grown by the information gain.
- HYAFIL, L.; RIVEST, R. L. Constructing optimal binary decision trees is NP-complete. Information Processing
  Letters, 5(1), 1976. Why trees are grown greedily.
- BREIMAN, L. Bagging predictors. Machine Learning, 24(2), 1996. Averaging over bootstrap samples.
- BREIMAN, L. Random forests. Machine Learning, 45(1), 2001. Random subsets of the features, the out-of-bag estimate
  and the importance by permutation.
- STROBL, C.; BOULESTEIX, A.-L.; ZEILEIS, A.; HOTHORN, T. Bias in random forest variable importance measures. BMC
  Bioinformatics, 8, 2007. Why features with many values look important.

The ISBN, the DOIs and where each one was checked are in the
[self-study references](../../docs/references/self-study.md).
