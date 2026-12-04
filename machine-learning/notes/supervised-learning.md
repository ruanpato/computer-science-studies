**English** · [Português](supervised-learning.pt-BR.md)

# Supervised learning

Supervised learning fits a function to examples with a known answer, and uses it on cases without one. Its
models look very different, from a line to a hundred trees, and they share one skeleton: a family of functions,
a loss that says what a mistake costs, and a brake on the complexity. This note puts the models of this
repository on that skeleton, on one table of six capybaras that fits in the head, and says where each one is
derived and implemented.

**Before reading:** derivatives, matrices, probability and Bayes' rule. Each section links to the note that
derives its model from the start.
**In this repository:** [six capybaras through every model](../six-capybaras/README.md), which computes every
number below with the code of the linked works; the models themselves are in
[classical machine learning](../../self-study/machine-learning/README.md), and their use on real data in the
[Titanic competition](../titanic-competition/README.md) and in
[text classification](../../self-study/nlp/text-classification/README.md). The other half is
[unsupervised learning](unsupervised-learning.md).

```mermaid
flowchart TD
    Q{What is known?} -->|"a number for each example"| R[regression]
    Q -->|"a class for each example"| C[classification]
    Q -->|"only the examples"| U[unsupervised learning]
    R --> R1["line, Ridge, Lasso"]
    R --> R2["boosted trees"]
    C --> C1["linear: logistic regression, Naive Bayes, SVM"]
    C --> C2["by examples: nearest neighbours"]
    C --> C3["by questions: trees, forests, boosting"]
    U --> U1["groups: k-means, mixtures"]
    U --> U2["fewer dimensions: principal components"]
    U --> U3["topics: NMF, LDA"]
```

## The table

Six capybaras of the Lagoa do Cochilo lay in the sun, ate watermelon, and some fell asleep in the wheelbarrow:

| | Amora | Bento | Cacau | Dalva | Eusebio | Farofa |
|---|---:|---:|---:|---:|---:|---:|
| hours of sun, $x$ | 1 | 2 | 3 | 4 | 5 | 6 |
| slices of watermelon | 3 | 2 | 3 | 6 | 6 | 7 |
| fell asleep | no | no | no | yes | no | yes |

Predicting the slices from the sun is **regression**: the answer is a number. Predicting the nap is
**classification**: the answer is a class, and better still a probability.

## One skeleton for every model

A model is a family of functions $f_\theta$. Learning chooses the parameters $\theta$ that make the mean loss on
the $n$ examples small, plus a penalty:

```math
\hat\theta = \arg\min_\theta \; \frac1n \sum_{i=1}^{n} \ell\bigl(y_i, f_\theta(x_i)\bigr) + \lambda\, \Omega(\theta) .
```

The first part is the **empirical risk**. What we want to be small is the mean loss on examples that have not
arrived yet, the **risk**, and it cannot be computed. The whole difficulty of the subject is in the distance
between the two.

Four choices make a model: the family $f_\theta$, the loss $\ell$, the penalty $\Omega$ with its weight
$\lambda$, and the way to find the minimum. A closed formula, gradient descent, coordinate descent and the
greedy growth of a tree are all in this repository.

### Where losses come from

A loss can be a price list, and it can be a probability. If the model says how likely each answer is,
$p_\theta(y \mid x)$, and the examples are independent, the probability of all the answers is
$\prod_i p_\theta(y_i \mid x_i)$. Making it large is the same as making
$-\frac1n\sum_i \ln p_\theta(y_i \mid x_i)$ small: **maximum likelihood** is empirical risk with the loss
$-\ln p$.

- A number with normal noise, $y = f(x) + \varepsilon$ with $\varepsilon \sim \mathcal N(0, \sigma^2)$, gives
  $-\ln p = \frac{(y - f)^2}{2\sigma^2}$ plus a constant: the **squared error**.
- A class with probability $p$ gives $-\ln p$ for the class that came: the **log loss**, or cross-entropy.

## Regression

### The line

Least squares chooses $w$ and $b$ to make $\sum_i (w x_i + b - y_i)^2$ small. With one feature, and with
$\bar x = 3.5$ and $\bar y = 4.5$,

$$
w = \frac{\sum_i (x_i - \bar x)(y_i - \bar y)}{\sum_i (x_i - \bar x)^2} = \frac{17.5}{17.5} = 1, \qquad b = \bar y - w \bar x = 1 :
$$

each hour in the sun is worth one slice, and there is one more for being there. The residuals $\hat y - y$ are
$-1, 1, 1, -1, 0, 0$.

Derivation with many features, by the normal equations, by QR and by three kinds of gradient descent:
[Linear regression three ways](../../self-study/notes/linear-regression.md). Code: `normal_equation` in
[closed_form.py](../../self-study/machine-learning/linear-regression/regression/closed_form.py) and `descend` in
[descent.py](../../self-study/machine-learning/linear-regression/regression/descent.py).

### Which loss?

The best constant under the squared error is the **mean**, and under the absolute error $|y - f|$ it is the
**median**. Suppose Farofa had eaten 70 slices instead of 7. The mean goes from 4.5 to 15, and the median stays
at 4.5. The squared error charges a mistake of 10 a hundred times what it charges a mistake of 1, so it listens
to the extremes: that is right when they are real, and wrong when they are typing errors.

### Measuring a regression

With the residuals $r_i = \hat y_i - y_i$:

$$
\text{MSE} = \frac1n \sum_i r_i^2, \quad \text{RMSE} = \sqrt{\text{MSE}}, \quad \text{MAE} = \frac1n \sum_i |r_i|, \quad
R^2 = 1 - \frac{\sum_i r_i^2}{\sum_i (y_i - \bar y)^2} .
$$

For the line, the MSE is $4/6 = 0.667$, the RMSE $0.816$ slices, the MAE $0.667$ slices and
$R^2 = 1 - 4/21.5 = 0.814$. RMSE and MAE are in the unit of $y$, and a large gap between them means a few large
mistakes. $R^2$ compares with the model that always answers the mean; on new data it can be negative, which
means that the mean would have been better.

## Overfitting

A polynomial of degree 5 has six coefficients and passes through all six capybaras. Its training error is zero.
`run degrees` measures each degree on the capybaras it was fitted on, and on each capybara when the other five
did the fitting (leaving one out):

| Degree | MSE, training | MSE, held out | Slices with no sun | With 7 hours |
|---:|---:|---:|---:|---:|
| 0 | 3.583 | 5.160 | 4.5 | 4.5 |
| **1** | 0.667 | **1.567** | 1.0 | 8.0 |
| 2 | 0.595 | 4.040 | 2.0 | 9.0 |
| 3 | 0.225 | 5.911 | 6.7 | 4.3 |
| 4 | 0.130 | 68.600 | 12.7 | 10.3 |
| 5 | 0.000 | none | −13.0 | 36.0 |

The training error falls with every degree, and the error held out turns around at the line. The perfect
polynomial says that a capybara without sun *returns* thirteen slices. It is the polynomial of
[interpolation](../../mathematics-for-computing/notes/numerical-methods.md#polynomial-interpolation), and the
interpolation is right: it was the noise that it learned.

- **Bias** is the error of a model that is too simple: the constant misses in the same way whatever the sample.
- **Variance** is the error of a model that follows its sample: with six other capybaras the degree 5 would be
  another curve.
- The training error only sees the bias.

The decomposition into bias, variance and noise, and the curves that show which one hurts, are in
[Model validation](../../self-study/notes/model-validation.md). Code: `Polynomial` in
[models.py](../../self-study/machine-learning/model-validation/validation/models.py), `cross_validate` in
[crossval.py](../../self-study/machine-learning/model-validation/validation/crossval.py) and the decomposition
in [tradeoff.py](../../self-study/machine-learning/model-validation/validation/tradeoff.py).

## Regularisation

Three ways to hold a model back: a smaller family (degree 1, a tree of depth 3), a penalty on the parameters, or
an average of many models (the forests below).

### Ridge and the Lasso

**Ridge** adds $\alpha w^2$ to the sum of squares, and the **Lasso** adds $\alpha |w|$ to the mean of squares
divided by 2, the two conventions of scikit-learn, which the code of this repository follows. With one feature
both have a formula, with $S_{xx} = S_{xy} = 17.5$ and $n = 6$:

```math
w_{\text{Ridge}} = \frac{S_{xy}}{S_{xx} + \alpha}, \qquad
w_{\text{Lasso}} = \frac{\max\bigl(S_{xy}/n - \alpha,\; 0\bigr)}{S_{xx}/n} \quad \text{for } S_{xy} \ge 0 .
```

| Ridge, $\alpha$ | $w$ | Lasso, $\alpha$ | $w$ |
|---:|---:|---:|---:|
| 1 | 0.946 | 0.5 | 0.829 |
| 5 | 0.778 | 1 | 0.657 |
| 17.5 | 0.500 | 2 | 0.314 |
| 100 | 0.149 | 3 | 0.000 |

Ridge divides and never reaches zero; the Lasso subtracts, and from $\alpha = 2.917$ on the slope is exactly
zero. With many features that means Ridge shares the weight among features that say the same, and the Lasso
drops some. Derivation of both, with the paths of all the coefficients:
[Ridge](../../self-study/notes/linear-regression.md#ridge) and
[Lasso](../../self-study/notes/linear-regression.md#lasso). Code: `ridge` in
[closed_form.py](../../self-study/machine-learning/linear-regression/regression/closed_form.py) and
[lasso.py](../../self-study/machine-learning/linear-regression/regression/lasso.py).

### The penalty is an opinion

Say, before seeing the capybaras, that $w$ is probably near zero: $w \sim \mathcal N(0, \tau^2)$. By Bayes' rule
the posterior of $w$ is proportional to the likelihood times this prior, and its negative logarithm is, but for
a constant,

$$
\frac{1}{2\sigma^2} \sum_i (w x_i + b - y_i)^2 + \frac{w^2}{2\tau^2} .
$$

Multiply by $2\sigma^2$, and it is Ridge with $\alpha = \sigma^2 / \tau^2$: the penalty is strong when the data
is noisy ($\sigma$ large) or the opinion is firm ($\tau$ small). A prior $\propto e^{-|w|/s}$, with its peak at
zero, gives the Lasso in the same way. The most probable parameters are the **MAP** estimate, and the smoothing
of Naive Bayes is one too. Priors and posteriors from the start:
[Bayesian updating](../../self-study/notes/bayesian-updating.md).

Two rules follow. Standardise the features, since one $\alpha$ for all the weights assumes comparable units. And
choose $\alpha$ by cross-validation, since the training error always prefers $\alpha = 0$.

## Classification

Write the class as $`y \in \{-1, 1\}`$ and let the model give a score $z = f(x)$, whose sign is the answer. The
**margin** $m = yz$ is positive when the answer is right, and large when it is right with room to spare. What we
count in the end is mistakes, the loss $[m \le 0]$. It is flat almost everywhere, so no gradient can improve it,
and the classifiers minimise something that bends in its place:

| Margin $m$ | −2 | −1 | 0 | 1 | 3 | Who uses it |
|---|---:|---:|---:|---:|---:|---|
| mistake, $[m \le 0]$ | 1 | 1 | 1 | 0 | 0 | the accuracy |
| hinge, $\max(0, 1 - m)$ | 3 | 2 | 1 | 0 | 0 | support vector machines |
| log loss, $\ln(1 + e^{-m})$ | 2.127 | 1.313 | 0.693 | 0.313 | 0.049 | logistic regression, boosting |

The hinge is zero from $m = 1$ on, so only the examples near the border, the **support vectors**, hold the model
up. The log loss never reaches zero, every example pulls a little, and in exchange the score is a probability.

### Logistic regression and Naive Bayes

**Logistic regression** gives $P(y = 1 \mid x) = \sigma(wx + b)$ with $\sigma(z) = 1/(1 + e^{-z})$, and
minimises the log loss by gradient descent. On the capybaras the log-odds of a nap are $`1.145\, x - 5.243`$: they
grow by 1.145 for each hour, and $P = 1/2$ at $x = 4.58$ hours.

**Naive Bayes** goes the other way round. It describes the sun of each class, here by a normal distribution, and
turns it with Bayes' rule. The awake have mean 2.75 and variance 2.1875, the sleepers mean 5 and variance 1. For
Dalva, with 4 hours,

```math
P(\text{nap} \mid 4) = \frac{\frac26\, \mathcal N(4 \mid 5, 1)}{\frac26\, \mathcal N(4 \mid 5, 1) + \frac46\, \mathcal N(4 \mid 2.75, 2.1875)}
= \frac{0.0807}{0.0807 + 0.1258} = 0.391 .
```

| | Amora | Bento | Cacau | Dalva | Eusebio | Farofa |
|---|---:|---:|---:|---:|---:|---:|
| hours of sun | 1 | 2 | 3 | 4 | 5 | 6 |
| $P(\text{nap})$, logistic regression | 0.016 | 0.050 | 0.141 | 0.340 | 0.618 | 0.836 |
| $P(\text{nap})$, Naive Bayes | 0.000 | 0.009 | 0.092 | 0.391 | 0.702 | 0.834 |

The first is **discriminative**: it only learns the border. The second is **generative**: it learns what each
class looks like, needs fewer examples when the description is right, and is misled when it is wrong.
Derivations, the softmax for more classes, and the multinomial version for words:
[Logistic regression and Naive Bayes](../../self-study/notes/logistic-regression-and-naive-bayes.md). Code:
[logistic.py](../../self-study/machine-learning/logistic-and-naive-bayes/classifiers/logistic.py) and
[naive_bayes.py](../../self-study/machine-learning/logistic-and-naive-bayes/classifiers/naive_bayes.py). One
neuron with a sigmoid is logistic regression, and stacking them gives the
[neural networks](../../artificial-intelligence/notes/neural-networks.md) of another area.

### Support vector machines

A linear support vector machine minimises
$\tfrac12 \lVert w \rVert^2 + C \sum_i \max(0, 1 - y_i (w^\top x_i + b))$: the hinge, with a Ridge penalty. The
distance from the border to the line $m = 1$ is $1/\lVert w \rVert$, so a small $\lVert w \rVert$ is a wide
street between the classes. The solution only needs products $x_i^\top x_j$. Replace them by a **kernel**
$K(x_i, x_j)$, such as $e^{-\gamma \lVert x_i - x_j \rVert^2}$, and the border bends while the algorithm stays
the same. The primal, the dual and the kernels, derived:
[Support vector machines and kernels](../../self-study/notes/support-vector-machines.md). Code:
[linear.py](../../self-study/machine-learning/support-vector-machines/svm/linear.py) and
[smo.py](../../self-study/machine-learning/support-vector-machines/svm/smo.py). The Titanic competition uses the one
of scikit-learn ([models.py](../titanic-competition/titanic/models.py)).

### Nearest neighbours

Keep the examples, and answer with the majority class among the $k$ closest. There is no loss and no training;
$k$ is the brake. For Eusebio, with 5 hours, $k = 3$ looks at 4, 5 and 6 hours, finds two sleepers, and says
that he sleeps. He did not. Distances, the choice of $k$ and the trouble with many dimensions:
[Neighbours](../../self-study/notes/neighbours-trees-and-forests.md#the-nearest-neighbours). Code:
[knn.py](../../self-study/machine-learning/trees-and-forests/trees/knn.py).

### Trees

A tree asks "is $x_j \le t$?", and chooses the question that makes the two groups purest. The Gini impurity of
shares $p_c$ is $1 - \sum_c p_c^2$, and the entropy is $-\sum_c p_c \log_2 p_c$. The herd has 4 awake and 2
asleep, so its Gini is $1 - \frac{16}{36} - \frac{4}{36} = \frac49$. The question "sun $\le 3.5$?" leaves
$[3, 0]$ on one side, which is pure, and $[1, 2]$ on the other, also with $\frac49$. The gain is

$$
\frac49 - \frac36 \cdot 0 - \frac36 \cdot \frac49 = \frac29 = 0.222 ,
$$

the largest of the five possible questions (the next is "sun $\le 5.5$?", with 0.178), and with the entropy the
same question wins, with 0.459 bits. Two more questions finish the tree, and it is right about all six. Growth,
limits and cost: [A decision tree](../../self-study/notes/neighbours-trees-and-forests.md#a-decision-tree).
Code: [tree.py](../../self-study/machine-learning/trees-and-forests/trees/tree.py).

### Forests and boosting: many trees

Both add trees, against opposite faults.

- A **random forest** grows deep trees, which have little bias and much variance, each on a sample drawn with
  replacement and with a random choice of features at each question, and averages them. Averaging lowers the
  variance. Trees can be grown in any order, and more trees do not overfit. Derivation:
  [Bagging](../../self-study/notes/neighbours-trees-and-forests.md#bagging-why-averaging-works). Code:
  [forest.py](../../self-study/machine-learning/trees-and-forests/trees/forest.py).
- **Boosting** adds shallow trees, which have much bias and little variance, one after the other, each fitted to
  what the sum still gets wrong. Trees depend on the order, and too many do overfit.

A round of boosting for the squared error, by hand. Begin with the mean, 4.5. The errors left are
$y - 4.5 = (-1.5, -2.5, -1.5, 1.5, 1.5, 2.5)$, with a sum of squares of 21.5. A tree of one question fits them
best at "sun $\le 3.5$?", with the means $-1.833$ and $1.833$. Added to the mean, the prediction is 2.667 for
the first three and 6.333 for the others, and the sum of squares left is 1.333. The second tree leaves 0.800,
the third 0.539.

In general each tree is fitted to the negative gradient of the loss at the current prediction, which for
$\frac12 (y - F)^2$ is the error $y - F$, and is added with a small **learning rate** $\nu$:

```math
F_m(x) = F_{m-1}(x) + \nu\, h_m(x), \qquad h_m \approx -\frac{\partial \ell(y, F)}{\partial F}\Big|_{F = F_{m-1}} .
```

It is gradient descent in which the parameter is the function itself. This repository does not implement
boosting; the [Titanic competition](supervised-learning-on-a-table.md#the-models-compared) compares the one of
scikit-learn with seven other models.

## Measuring a classifier

### What the answers say

For a class, count the true and false positives and negatives:

$$
\text{accuracy} = \frac{TP + TN}{n}, \quad \text{precision} = \frac{TP}{TP + FP}, \quad \text{recall} = \frac{TP}{TP + FN}, \quad
F_1 = \frac{2TP}{2TP + FP + FN} .
$$

The probabilities of the logistic regression above, cut at two thresholds:

| Threshold | TP | FP | FN | TN | Accuracy | Precision | Recall | $F_1$ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.5 | 1 | 1 | 1 | 3 | 0.667 | 0.500 | 0.500 | 0.500 |
| 0.25 | 2 | 1 | 0 | 3 | 0.833 | 0.667 | 1.000 | 0.800 |

With the usual threshold, the accuracy is that of somebody who always says "awake". Always compare with the
majority class.

### The threshold is a decision

The model gives a probability and the cost of a mistake decides what to do with it. Say that moving a
wheelbarrow with a sleeping capybara costs $c_{FN} = 3$, and checking one that is awake costs $c_{FP} = 1$.
Saying "asleep" costs $`(1 - p)\, c_{FP}`$ on average, and saying "awake" costs $`p\, c_{FN}`$. The first is cheaper
when

$$
p \ge \frac{c_{FP}}{c_{FP} + c_{FN}} = \frac14 ,
$$

the second row of the table. This needs honest probabilities, which is what
[calibration](../../self-study/notes/logistic-regression-and-naive-bayes.md#calibration) checks and repairs.

### Without a threshold

The **ROC curve** shows the recall against the share of false alarms, $FP/(FP + TN)$, for every threshold. The
area under it is the probability that a positive scores above a negative. There are $2 \cdot 4 = 8$ pairs of a
sleeper and an awake one. Only Dalva, below Eusebio, is in the wrong order, so the area is $7/8 = 0.875$.

The ROC does not see how rare the positives are, and the precision does. A detector with a recall of 0.9 and 5
false alarms in 100 has, for a share $\pi$ of positives,

```math
\text{precision} = \frac{0.9\, \pi}{0.9\, \pi + 0.05\, (1 - \pi)} ,
```

0.947 when half are positive and 0.154 when one in a hundred is: the same ROC, and five alarms in six are false.
With rare positives look at precision and recall.

The confusion matrix, the averages over classes and the ROC in detail:
[Measuring a classifier](../../self-study/notes/logistic-regression-and-naive-bayes.md#measuring-a-classifier).
Code: [metrics.py](../../self-study/machine-learning/logistic-and-naive-bayes/classifiers/metrics.py).

## From data to a validated model

```mermaid
flowchart TB
    D[data with answers] --> H["hold a part out, and do not read it"]
    D --> V[the other part]
    V --> B["baseline: the mean, or the majority class"]
    V --> F["cut into k folds"]
    F --> P["on the training folds: fill, scale, choose features, fit"]
    P --> S["score on the fold left"]
    S -->|"next fold, next setting"| P
    S --> C["choose the settings by the mean score"]
    C --> R["fit them once on the whole part"]
    R --> T["measure once on the part held out, with an interval"]
    H --> T
    T --> U["use it, and watch whether the data changes"]
```

Every step that learns from data, a mean for scaling included, stays inside the folds; otherwise the score has
seen its own answers. The best score of a search flatters its winner, and
[nested cross-validation](../../self-study/notes/model-validation.md#choosing-among-models-nested-cross-validation)
measures the search itself. [Supervised learning on a table](supervised-learning-on-a-table.md) goes through
these steps on a passenger list, with the leaks shown one by one, and
[Model validation](../../self-study/notes/model-validation.md) derives them.

What do the six capybaras say at the end? `run classifiers` holds out one at a time:

| Classifier | Right, training | Right, held out |
|---|---:|---:|
| majority class | 0.667 | **0.667** |
| logistic regression, $C = 1$ | 0.667 | 0.500 |
| Naive Bayes | 0.667 | 0.500 |
| 1 neighbour | 1.000 | 0.500 |
| 3 neighbours | 0.667 | 0.500 |
| tree without limits | 1.000 | 0.500 |

The two that are perfect on the training part are no better than the others, and nobody beats "awake". Six
examples are enough to show how a model works, and not to show that it does.

## Which one, when

| Model | Loss and brake | Reach for it when | Watch for |
|---|---|---|---|
| [Linear regression, Ridge, Lasso](../../self-study/machine-learning/linear-regression/README.md) | squared error; $\alpha$ | the effect of each feature must be read; few examples | curves and interactions that nobody gave it; scales |
| [Logistic regression](../../self-study/machine-learning/logistic-and-naive-bayes/README.md) | log loss; $C$ | a first classifier, probabilities, many sparse features such as words | the same as the line |
| [Naive Bayes](../../self-study/machine-learning/logistic-and-naive-bayes/README.md) | likelihood of each class; smoothing | very few examples, text, one pass over the data | correlated features counted twice: probabilities too sure |
| [Support vector machine](../../self-study/machine-learning/support-vector-machines/README.md) | hinge; $C$ and the kernel | borders that bend, up to some thousands of examples | scales, the choice of $\gamma$, no direct probabilities |
| [Nearest neighbours](../../self-study/machine-learning/trees-and-forests/README.md) | none; $k$ | few dimensions, and a distance that means something | slow answers, scales, many dimensions |
| [Tree](../../self-study/machine-learning/trees-and-forests/README.md) | impurity; depth, size of a leaf | the answer must be explained as questions | a small change in the data gives another tree |
| [Random forest](../../self-study/machine-learning/trees-and-forests/README.md) | impurity; the number of features per question | a table of mixed columns, with little tuning | size, no extrapolation |
| Boosting (scikit-learn) | any with a gradient; rounds, $\nu$, depth | a table, and time to tune | overfits with too many rounds |
| [Neural network](../../artificial-intelligence/neural-networks/README.md) | any with a gradient; size, penalty | images, sound, text, a lot of data | many settings, and a lot of data |

Begin with the baseline and the linear model. A complex one has to earn its place on data held out.

## Common mistakes

- **Reading the training error as a result.** It is 0 for the degree 5, the single neighbour and the tree, and
  none of them is good.
- **Reporting the accuracy without the majority class beside it.**
- **Keeping the threshold at 0.5 when the two mistakes cost differently.**
- **Comparing penalties across models.** $\alpha$ multiplies another thing in Ridge and in the Lasso, and $C$ is
  the inverse of a penalty.
- **Scaling, filling or choosing features before cutting the folds.**
- **Extrapolating.** Nothing in the six capybaras speaks of 12 hours of sun. A line answers 13 slices without a
  blink, and a tree answers the same as for 6.

## Check yourself

1. Add a seventh capybara with 7 hours and 8 slices. Do $w$ and $b$ change? Answer without computing.
2. Which $\alpha$ makes the slope of Ridge $0.25$? And the one of the Lasso?
3. With $c_{FN} = 1$ and $c_{FP} = 9$, what is the threshold? What do the two capybaras above 0.5 become?
4. Why is the area under the ROC curve the same for the probabilities of Naive Bayes?
5. Run `./run machine-learning/six-capybaras run cuts` and compute the line of "sun $\le 5.5$" by hand, with
   both impurities.
6. In `run degrees`, why can the degree 5 not be held out?

## References

- HASTIE, T.; TIBSHIRANI, R.; FRIEDMAN, J. The Elements of Statistical Learning. 2. ed. Springer, 2009. Chapters
  2 and 3 for the skeleton and the linear models, 7 for model assessment, 10 for boosting, 12 for support vector
  machines and 15 for forests.
- BISHOP, C. M. Pattern Recognition and Machine Learning. Springer, 2006. The probabilistic reading of losses
  and penalties.
- MURPHY, K. P. Machine Learning: A Probabilistic Perspective. MIT Press, 2012. The same, with more models.
- JAMES, G.; WITTEN, D.; HASTIE, T.; TIBSHIRANI, R. An Introduction to Statistical Learning. 2. ed. Springer,
  2021. The same subjects with less mathematics.
- FRIEDMAN, J. H. Greedy function approximation: a gradient boosting machine. The Annals of Statistics, 29(5),
  2001. Boosting as a descent in the space of functions.
- CORTES, C.; VAPNIK, V. Support-vector networks. Machine Learning, 20(3), 1995.
- SAITO, T.; REHMSMEIER, M. The Precision-Recall Plot Is More Informative than the ROC Plot When Evaluating
  Binary Classifiers on Imbalanced Datasets. PLOS ONE, 10(3), e0118432, 2015.

The ISBNs, DOIs and links are in the [machine learning references](../../docs/references/machine-learning.md).
Each linked note has the references of its own models.
