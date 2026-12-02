**English** · [Português](logistic-regression-and-naive-bayes.pt-BR.md)

# Logistic regression and Naive Bayes

A classifier reads the features $x$ of a sample and answers with a class, and a good one also says how sure
it is. Logistic regression and Naive Bayes are the two classic ways to get that probability: the first models
$P(y \mid x)$ directly and learns it by gradient descent; the second models how each class produces its
features, $P(x \mid y)$, and turns it around with Bayes' rule. This note derives both, the metrics that judge
them and the calibration that makes their probabilities honest.

**Before reading:** Bayes' rule (see [Bayesian updating of a proportion](bayesian-updating.md)), the
derivative of a function of several variables, and vectors and matrices.
**In this repository:** [logistic regression and Naive Bayes from scratch](../machine-learning/logistic-and-naive-bayes/README.md).

## Logistic regression

A linear score $z = w^\top x + b$ can be any real number; a probability lives in $[0, 1]$. The **sigmoid**
$\sigma(z) = 1/(1 + e^{-z})$ maps one to the other, and the model is

$$
P(y = 1 \mid x) = \sigma(w^\top x + b), \qquad \log\frac{P(y = 1 \mid x)}{P(y = 0 \mid x)} = w^\top x + b,
$$

so the score is the **log-odds** of the positive class, and the boundary $P = 1/2$ is the hyperplane $z = 0$.

### The loss

The likelihood of $n$ independent labels $`y_i \in \{0, 1\}`$ is $\prod_i p_i^{y_i}(1 - p_i)^{1 - y_i}$ with
$p_i = \sigma(z_i)$. Its negative logarithm, averaged, is the **cross-entropy**. With
$\log \sigma(z) = z - \log(1 + e^{z})$ and $\log(1 - \sigma(z)) = -\log(1 + e^{z})$ each term simplifies:

$$
\ell_i = -y_i \log p_i - (1 - y_i)\log(1 - p_i) = \log(1 + e^{z_i}) - y_i z_i .
$$

An L2 penalty keeps the weights finite when the classes can be separated. The work minimises the objective
of scikit-learn, $\tfrac12\lVert w\rVert^2 + C\sum_i \ell_i$, divided by $Cn$, which has the same minimum and
reads as a mean:

$$
J(w, b) = \frac{1}{n}\sum_{i=1}^{n} \big[\log(1 + e^{z_i}) - y_i z_i\big] + \frac{\lVert w \rVert^2}{2Cn}.
$$

The intercept $b$ is not penalised. A small $C$ means a strong penalty.

### The gradient

The sigmoid has the derivative $\sigma'(z) = \sigma(z)(1 - \sigma(z))$, so
$\frac{d}{dz}\log(1 + e^{z}) = \sigma(z)$ and $\partial \ell_i / \partial z_i = p_i - y_i$: the residual.
Since $\partial z_i / \partial w = x_i$ and $\partial z_i / \partial b = 1$, the chain rule gives

$$
\nabla_w J = \frac{1}{n} X^\top (p - y) + \frac{w}{Cn}, \qquad \frac{\partial J}{\partial b} = \frac{1}{n}\sum_i (p_i - y_i).
$$

The second derivative of $\ell_i$ in $z_i$ is $p_i(1 - p_i) \le 1/4$, so the Hessian of $J$ is positive
semidefinite (plus $`I/(Cn)`$): $J$ is convex and has one minimum.

### The softmax, for more classes

With $K$ classes there is one score per class, $z_k = w_k^\top x + b_k$, and the **softmax**
$P(y = k \mid x) = e^{z_k} / \sum_j e^{z_j}$. With one-hot targets $Y$ (row $i$ has a 1 in the column of
$y_i$), the loss of a sample is $-\log P(y_i \mid x_i) = \log\sum_j e^{z_{ij}} - z_{i,y_i}$, and the same
steps give the same shape of gradient:

$$
\nabla_W J = \frac{1}{n} X^\top (P - Y) + \frac{W}{Cn}, \qquad \nabla_b J = \frac{1}{n}\sum_i (P_i - Y_i).
$$

With two classes, only $w_1 - w_0$ matters to the probabilities, and the penalty
$\lVert w_0\rVert^2 + \lVert w_1\rVert^2$ is smallest at $w_0 = -w_1$, where it equals
$\tfrac12\lVert w_1 - w_0\rVert^2$: the softmax of two classes is the sigmoid with twice the $C$.

## Gradient descent

### How it works

```text
params <- 0
repeat until the largest component of the gradient is below tol:
    params <- params - eta * gradient(params)
```

A step $\eta = 1/L$ never raises the loss when $L$ bounds the curvature. For the sigmoid,
$L = \tfrac14 \lambda_{\max}(\tilde X^\top \tilde X / n) + \tfrac{1}{Cn}$, where $\tilde X$ is $X$ with a
column of ones for the intercept; the softmax uses $\tfrac12$ in place of $\tfrac14$. The largest eigenvalue
comes from the power method, which only multiplies by $\tilde X$ and $\tilde X^\top$.

**Nesterov's momentum** evaluates the gradient at a point pushed ahead along the last step,
$v = w_t + \frac{t_k - 1}{t_{k+1}}(w_t - w_{t-1})$ with $t_{k+1} = (1 + \sqrt{1 + 4t_k^2})/2$, and steps from
there. When the loss goes up, the momentum is dropped and a plain step taken (a restart).

### Worked example

Four samples with one feature: $x = (0, 1, 2, 3)$, $y = (0, 0, 1, 1)$, no penalty. At $w = b = 0$ every
$p_i = 1/2$ and $J = \log 2 \approx 0.6931$. The residuals are $p - y = (\tfrac12, \tfrac12, -\tfrac12, -\tfrac12)$, so

$$
\frac{\partial J}{\partial w} = \tfrac14\big(0 + \tfrac12 - 1 - \tfrac32\big) = -\tfrac12, \qquad \frac{\partial J}{\partial b} = 0 .
$$

Here $`\tilde X^\top \tilde X / 4 = \begin{pmatrix} 3.5 & 1.5 \\ 1.5 & 1 \end{pmatrix}`$ has
$\lambda_{\max} \approx 4.203$, so $L \approx 1.051$ and any step up to $1/L \approx 0.952$ is safe. A step
$\eta = 1/2$ gives $w = 1/4$, $b = 0$, and $J$ falls to $0.5950$.

### Checking the gradient

A wrong sign or a missing $1/n$ in a gradient still lets descent run, only to the wrong place. The
**gradient check** compares each component with a central difference,

$$
\frac{\partial J}{\partial w_j} \approx \frac{J(w + h e_j) - J(w - h e_j)}{2h}, \qquad \text{error } O(h^2),
$$

at a random point. With $h = 10^{-6}$ the largest relative error of the correct gradients of the work is
about $2 \times 10^{-9}$ for the sigmoid and $2 \times 10^{-8}$ for the softmax; a wrong one is off by far
more.

### Cost

One step costs two products with $X$: $O(nd)$ for the sigmoid, $O(ndK)$ for the softmax. Plain descent
needs a number of steps that grows with the condition number $L/\mu$; momentum with its square root. On the
breast cancer data, 760 steps with momentum against 17754 without.

## Naive Bayes

Bayes' rule gives $`P(c \mid x) = P(c)\,P(x \mid c) / P(x)`$. The denominator is the same for every class, so
the class with the largest posterior is the one with the largest $`P(c)\,P(x \mid c)`$. Modelling
$P(x \mid c)$ for all $d$ features together is hard; the **naive** assumption is that the features are
independent given the class, $P(x \mid c) = \prod_j P(x_j \mid c)$. In logarithms, the **decision rule** is

$$
\hat c = \arg\max_c \Big[\log P(c) + \sum_{j=1}^{d} \log P(x_j \mid c)\Big].
$$

The bracket is the **joint log-likelihood**; the posterior is its softmax over the classes. $P(c)$ is the
share of class $c$ in the training data.

### Gaussian

For real features, $x_j \mid c \sim \mathcal N(\theta_{cj}, \sigma^2_{cj})$, with the mean and the variance of
feature $j$ in class $c$:

$$
\log P(x_j \mid c) = -\tfrac12 \log(2\pi\sigma^2_{cj}) - \frac{(x_j - \theta_{cj})^2}{2\sigma^2_{cj}} .
$$

A feature that is constant inside a class has variance 0, so a share of the largest variance, $10^{-9}$ by
default, is added to every $\sigma^2_{cj}$. The joint log-likelihood is quadratic in $x$, so the boundaries
are quadrics; when two classes have the same variances, the square terms cancel and the boundary is a
hyperplane. With one feature, means 0 and 4 and variance 1, the boundary is the midpoint 2.

### Multinomial, with smoothing

For counts (words in a text, ink in a pixel of a small image), the sample is a draw of $\sum_j x_j$ items from the
class's distribution $\theta_c$ over the $d$ features, and $\log P(x \mid c) = \sum_j x_j \log\theta_{cj}$
plus a term that does not depend on $c$. The maximum-likelihood $\theta_{cj} = N_{cj}/N_c$, the share of
feature $j$ among all the counts of class $c$, gives probability 0 to a feature never seen in a class, and a
single such feature rules the class out. **Smoothing** adds $\alpha$ pseudo-counts to every feature
(Laplace's rule for $\alpha = 1$):

$$
\hat\theta_{cj} = \frac{N_{cj} + \alpha}{N_c + \alpha d}.
$$

The rule is then linear in $x$: $\log P(c) + x^\top \log\hat\theta_c$.

### Worked example

Two words, *whiskers* and *crust*. The "lost cat" letters have counts $(3, 1)$ and $(1, 1)$, so
$N_{\text{cat}} = (4, 2)$; the one "pie" letter has $(0, 2)$. With $\alpha = 1$ and $d = 2$:

| | $\hat\theta_{\cdot,\text{whiskers}}$ | $\hat\theta_{\cdot,\text{crust}}$ | $P(c)$ |
|---|---|---|---|
| cat | $(4 + 1)/(6 + 2) = 5/8$ | $(2 + 1)/8 = 3/8$ | $2/3$ |
| pie | $(0 + 1)/(2 + 2) = 1/4$ | $(2 + 1)/4 = 3/4$ | $1/3$ |

A new letter with one of each word scores $\tfrac23 \cdot \tfrac58 \cdot \tfrac38 = \tfrac{5}{32}$ for cat
and $\tfrac13 \cdot \tfrac14 \cdot \tfrac34 = \tfrac{2}{32}$ for pie, so $P(\text{cat} \mid x) = 5/7$. Without
smoothing, $\hat\theta_{\text{pie},\text{whiskers}} = 0$ and the letter could never be about pie.

### Two ends of one line

Multinomial Naive Bayes and logistic regression both end in a linear score. Naive Bayes sets the weights
from counts in one pass, without looking at how the features interact; logistic regression fits the weights
to the labels and pays with an iterative fit. Naive Bayes counts correlated features twice, which makes its
probabilities too close to 0 and 1, the reason for calibration below.

## Measuring a classifier

### The confusion matrix and what follows

The **confusion matrix** $C_{ij}$ counts the samples of true class $i$ predicted as $j$. For one class,
$TP$ is its diagonal cell, $FP$ the rest of its column and $FN$ the rest of its row:

```math
\text{precision} = \frac{TP}{TP + FP}, \qquad \text{recall} = \frac{TP}{TP + FN}, \qquad
F_1 = \frac{2\,\text{precision}\cdot\text{recall}}{\text{precision} + \text{recall}} = \frac{2TP}{2TP + FP + FN}.
```

The **macro** average gives each class the same weight, the **weighted** average weights by the number of
samples, and the **micro** average pools all decisions, which for one label per sample equals the accuracy.

Worked example: on ten mornings a smoke alarm rang on 2, 3, 5, 8 and 9, and there was smoke on 2, 3, 4 and
9. So $TP = 3$ (2, 3, 9), $FP = 2$ (5, 8), $FN = 1$ (4): precision $3/5$, recall $3/4$, $F_1 = 6/9 = 2/3$.

### The ROC curve and its area

A classifier that gives a score $s$ makes a decision only once a threshold $t$ is fixed: positive when
$s \ge t$. Each threshold gives a **true positive rate** $TP/(TP + FN)$ and a **false positive rate**
$FP/(FP + TN)$; the **ROC curve** joins these points from $t = +\infty$, at $(0, 0)$, down to the smallest
score, at $(1, 1)$. Samples with the same score cross the threshold together, so ties make diagonal steps.

```mermaid
flowchart LR
    A["sort the scores,<br/>largest first"] --> B["for each distinct score:<br/>count TP and FP at or above it"]
    B --> C["point (FP/N, TP/P)"]
    C --> D["area by trapezoids"]
```

The area under the curve has a meaning of its own: it is the probability that a random positive scores
above a random negative, ties counting $1/2$. Worked example: positives score $0.9, 0.5, 0.3$ and negatives
$0.9, 0.3$. The six pairs give $\tfrac12, 1, 0, 1, 0, \tfrac12$, so the area is $3/6 = 0.5$; the curve passes
through $(0, 0), (\tfrac12, \tfrac13), (\tfrac12, \tfrac23), (1, 1)$, and its trapezoids add up to $0.5$ too.

## Calibration

A model is **calibrated** when, among the samples to which it gives probability $0.8$, about 80% are
positive. The **reliability diagram** cuts $[0, 1]$ into bins, and for each bin plots the observed frequency
of positives against the mean predicted probability; a calibrated model stays on the diagonal. The
**expected calibration error** sums the gaps, weighted by the share of samples in each bin:
$`\mathrm{ECE} = \sum_b \frac{n_b}{n}\,\lvert \bar y_b - \bar p_b \rvert`$. The **Brier score**
$\frac1n\sum_i (p_i - y_i)^2$ and the log loss measure calibration and sharpness together.

A calibrator is fitted on data that the model did not see in training, a **calibration part**, and maps the
model's score $f$ to a new probability.

- **Platt scaling** fits $P(y = 1 \mid f) = 1/(1 + e^{Af + B})$: a logistic regression with one feature,
  solved here by Newton's method. Its targets are not 0 and 1 but $(N_+ + 1)/(N_+ + 2)$ and $1/(N_- + 2)$,
  so a perfect separation still gives a finite $A$.
- **Isotonic regression** fits the non-decreasing function of $f$ closest to the labels in squared error.
  **Pool-adjacent-violators** walks the labels in order of score and, whenever a value is below the block
  before it, merges the two into their weighted mean, merging backwards while the order is still broken.
  For $1, 3, 2, 4, 3, 5$: $3 > 2$ pools to $2.5, 2.5$ and $4 > 3$ to $3.5, 3.5$, giving
  $1, 2.5, 2.5, 3.5, 3.5, 5$. Between the fitted points the work interpolates linearly.

Platt scaling has two parameters and can only bend the scores along a sigmoid; isotonic regression follows
any monotone shape but needs more data, and on a small calibration part it gives probabilities of exactly 0
or 1.

```mermaid
flowchart LR
    D[dataset] --> S{stratified split}
    S -->|60%| T[fit the model]
    S -->|20%| K[fit the calibrator on the model's scores]
    S -->|20%| E[measure on the test part]
    T --> K --> E
```

## Common mistakes

- Standardising with the mean and the standard deviation of all the data: the test part then leaks into
  training. Fit the standardiser on the training part only.
- Computing $\log(1 + e^z)$ or the softmax directly: $e^{1000}$ overflows. Use $\log(1 + e^{z})$ as
  `logaddexp(0, z)` and subtract the row maximum before the softmax.
- Forgetting smoothing in the multinomial model, so that one word unseen in a class sets its probability to 0.
- Fitting the calibrator on the training part, where the model is overconfident: calibrate on held-out data.
- Reading the accuracy alone on unbalanced classes: a model that always answers "benign" scores 63% on the
  breast cancer data. Look at the confusion matrix and the recall of each class.

## Check yourself

1. Why is the gradient of the cross-entropy in $z$ just $p - y$? Derive it from $\sigma' = \sigma(1 - \sigma)$.
2. Two Gaussian classes with the same variances give a straight boundary; what makes it curve? Try
   `run plot` and compare the two panels of `boundaries-fruit-stall.svg`.
3. In the worked example of the multinomial model, what is $P(\text{cat} \mid x)$ for a letter with two
   *crust* and nothing else?
4. Run `run compare --dataset breast-cancer --C 0.01` and `--C 100`. How do the iterations change, and why?
5. Why does isotonic regression raise the log loss on `breast-cancer` while it lowers the Brier score?
   Look at the reliability table of `run calibrate`.

## References

- BISHOP, C. M. Pattern Recognition and Machine Learning. Springer, 2006. Chapter 4, linear models for
  classification: logistic regression, the softmax and their gradients, and generative models.
- MURPHY, K. P. Machine Learning: A Probabilistic Perspective. MIT Press, 2012. Chapter 3 for Naive Bayes
  and its smoothing, chapter 8 for logistic regression and its optimisation.
- MANNING, C. D.; RAGHAVAN, P.; SCHÜTZE, H. Introduction to Information Retrieval. Cambridge University
  Press, 2008. Chapter 13, the multinomial Naive Bayes for text, and the metrics of chapter 8.
- FAWCETT, T. An introduction to ROC analysis. Pattern Recognition Letters, 27(8), 861–874, 2006. The ROC
  curve, its construction with ties and the meaning of its area.
- BRIER, G. W. Verification of forecasts expressed in terms of probability. Monthly Weather Review, 78(1),
  1–3, 1950. The Brier score.
- ZADROZNY, B.; ELKAN, C. Transforming classifier scores into accurate multiclass probability estimates.
  KDD 2002, 694–699. Isotonic regression as a calibrator.
- NICULESCU-MIZIL, A.; CARUANA, R. Predicting good probabilities with supervised learning. ICML 2005,
  625–632. Platt scaling and isotonic regression compared, and why Naive Bayes pushes probabilities to the ends.

Where and when each entry was checked is in the [self-study references](../../docs/references/self-study.md).
