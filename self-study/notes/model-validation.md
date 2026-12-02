**English** · [Português](model-validation.pt-BR.md)

# Model validation and the bias-variance trade-off

A model is fitted on the data at hand and used on data that has not arrived yet. Its error on the first says
little about the second, and most ways of estimating the second can be fooled, often by the person who uses
them. This note explains where the error on new data comes from, how cross-validation estimates it, how to
read the curves that diagnose a model, and how to choose among many models without believing one's own luck.

**Before reading:** least squares and Ridge (see [Linear regression three ways](linear-regression.md)), the
accuracy of a classifier (see
[Logistic regression and Naive Bayes](logistic-regression-and-naive-bayes.md)), and the mean and the variance
of a random variable.
**In this repository:** [model validation from scratch](../machine-learning/model-validation/README.md), where
every example below comes from, and the
[Titanic competition on Kaggle](../../machine-learning/titanic-competition/README.md), which applies the same
practice with scikit-learn.

## Bias, variance and noise

Measure a quantity at the points $x_1, \dots, x_n$: $y_i = f(x_i) + \varepsilon_i$, with noise of mean 0 and
variance $\sigma^2$. Fit a model $\hat f$ on these $y$. Had the noise been other, the model would be other, so
$\hat f(x)$ is a random variable, and the error on a new measurement $y = f(x) + \varepsilon$ is an average over
both noises.

### How it works

Write $\bar f = \mathbb E \hat f(x)$ for the model one would get on average, and split the error at $x$ in
three:

$$
y - \hat f = \underbrace{\varepsilon}_{\text{new noise}} + \underbrace{(f - \bar f)}_{\text{constant}} + \underbrace{(\bar f - \hat f)}_{\text{mean } 0} .
$$

Square it and take the mean. The new noise is independent of $\hat f$, and the last term has mean 0, so the
three cross products vanish:

```math
\mathbb E\,(y - \hat f)^2 = \underbrace{(\bar f - f)^2}_{\text{bias}^2} + \underbrace{\mathbb E\,(\hat f - \bar f)^2}_{\text{variance}} + \underbrace{\sigma^2}_{\text{noise}} .
```

- The **bias** is being wrong in the same way every time: a straight line cannot follow a curve.
- The **variance** is being wrong in a new way every time: a flexible model follows the noise it was given.
- The **noise** belongs to the data, and no model removes it.

Least squares and Ridge are **linear in $y$**: their predictions at the $n$ points are $\hat y = Hy$ for a
matrix $H$ that depends only on the $x_i$. Then $\mathbb E \hat y = Hf$, the covariance of $\hat y$ is
$\sigma^2 H H^\top$, and the averages over the points are exact:

$$
\text{bias}^2 = \frac{1}{n} \lVert Hf - f \rVert^2, \qquad \text{variance} = \frac{\sigma^2}{n} \lVert H \rVert_F^2 .
$$

For least squares with $p$ coefficients, $H$ is the projection on the columns of $X$, so $H H^\top = H$, its
trace is $p$, and the variance is $\sigma^2 p / n$: each coefficient costs the same, whether it helps or not.
Ridge shrinks $H$, which lowers the variance and raises the bias.

### Worked example

Three points $x = -1, 0, 1$, the truth $f = (0, 2, 4)$, noise of variance 1.

| Model | $p$ | Mean prediction | Bias² | Variance | Noise | Error on new data |
|---|---:|---|---:|---:|---:|---:|
| constant | 1 | $(2, 2, 2)$ | $(4 + 0 + 4)/3 = 8/3$ | $1/3$ | 1 | $4$ |
| line | 2 | $(0, 2, 4)$ | $0$ | $2/3$ | 1 | $5/3$ |
| parabola | 3 | $(0, 2, 4)$ | $0$ | $1$ | 1 | $2$ |

The parabola goes through any three points, so its error on the training data is always 0, the best of the
three, and on new data it loses to the line. In general the training error of least squares is
$\text{bias}^2 + \sigma^2 (1 - p/n)$ on average: it is too good by $2 \sigma^2 p / n$, and more so the more
complex the model.

### A rooster

Maestro Percival crows 25 times at fixed times between 4:00 and 8:00. The truth is
$f(x) = 72 + 10 \sin(3.5 x) + 4x$ dB, and the meter errs by $\sigma = 3$ dB. `run tradeoff` fits polynomials to
500 imagined mornings, which differ only in the noise:

| Degree | Bias² (exact) | Variance (exact, $9(d+1)/25$) | Noise | Sum | Measured on new crows |
|---:|---:|---:|---:|---:|---:|
| 1 | 31.51 | 0.72 | 9 | 41.23 | 40.98 |
| 3 | 1.38 | 1.44 | 9 | 11.82 | 11.71 |
| **5** | 0.01 | 2.16 | 9 | **11.17** | 11.16 |
| 12 | 0.00 | 4.68 | 9 | 13.68 | 13.61 |

```mermaid
flowchart LR
    A[degree 1: too stiff] -->|more terms| B[degree 5: least error] -->|more terms| C[degree 12: follows the noise]
    A -.- A1[high bias, low variance]
    B -.- B1[both small]
    C -.- C1[no bias, high variance]
```

The best degree depends on the noise and on $n$, not on the truth alone: with more noise a simpler model wins,
since a bias of 1.38 is cheaper than a variance that grew.

### In the code

[tradeoff.py](../machine-learning/model-validation/validation/tradeoff.py): `simulate` draws the mornings,
`smoother` finds $H$ by fitting the model to the targets $(1, 0, \dots)$, $(0, 1, 0, \dots)$ and so on, and
`exact` uses it.

## Cross-validation

The decomposition needs the truth. With real data there is one sample, and the error on new data has to be
estimated from it: hide a part, fit on the rest, measure on the part hidden. **k-fold cross-validation** hides
each sample exactly once.

### How it works

```text
shuffle the samples with a fixed seed and cut them into k folds
for j = 1..k:
    fit every step of the model on the samples outside fold j
    s_j = the metric on fold j
report the mean of s_1..s_k and their spread
```

Two properties make it work: the folds are **disjoint** and **cover** the data. A model in it is trained on
$n(k-1)/k$ samples, a little fewer than the final one, so the estimate is usually a little pessimistic; a larger
$k$ lessens that and costs more fits.

**Stratified** folds keep the share of each class. Sort the labels by class and deal them to the folds one at a
time, like cards: fold $j$ gets the labels $j, j+k, j+2k, \dots$. The sizes of two folds differ by at most one,
and so do their counts of each class.

### Worked example

Targets $0, 2, 4, 6$, the model that predicts the mean of its training part, and two folds in order. The model
that does not see $0$ and $2$ predicts $5$, with squared errors $25$ and $9$, so $s_1 = 17$. The one that does
not see $4$ and $6$ predicts $1$, and $s_2 = 17$. On its own training part each one errs by $1$. Seventeen times
worse: these folds are cut from data sorted by its target, which is why one shuffles.

Now deal the labels `a a b a a b b` to three folds. Sorted they are `a a a a b b b`; fold 1 gets cards 1, 4 and
7 (a, a, b), fold 2 cards 2 and 5 (a, b) and fold 3 cards 3 and 6 (a, b). Without dealing, 23 loaves of which
the first 6 are burnt, cut in order into five folds, give folds with 5, 1, 0, 0 and 0 burnt loaves, and three of
them cannot say anything about burnt loaves (`run folds --ordered`).

### Cost

$k$ fits. The case study below uses $k = 5$.

### What the spread says, and what it does not

The standard deviation of the $s_j$ shows how far one fold is from another. Dividing it by $\sqrt k$ as if the
$s_j$ were independent is tempting and wrong in principle: any two training parts of 5 folds share three
quarters of their samples. The **bootstrap** takes the result of each sample when it was held out (1 for right, 0
for wrong), draws $n$ of them with replacement, takes the mean, and repeats; the interval goes from the 2.5%
to the 97.5% quantile of the means. It does not fit the models again, so it misses what another training set
would change.

How good are these intervals? With invented loaves the true accuracy of each fitted model can be computed, and
`run intervals` counts how often the interval holds it. Over 300 batches of 120 loaves, the bootstrap interval
does in 93.0% and the one from the folds in 92.3%, both promising 95%, with an error of about 2.5 points in the
count itself. On this problem both are usable; neither is a guarantee.

## Learning curves

A **learning curve** plots the training and the validation scores as the training part grows. It answers
whether more data would help.

### How to read it

| Shape | What it says | What to do |
|---|---|---|
| the two curves meet early, at a bad value | bias: the model cannot say what the data says | a richer model, better features; more data will not help |
| the training score is far better than the validation score, and the gap closes | variance: the model memorises | more data, a stronger penalty, a simpler model |
| the two curves meet at a good value | neither | stop; the rest is noise |

### Worked example

`run learning-curve`, in dB², with 5 folds of 200 crows; the noise is 9:

| Crows in the training part | 20 | 30 | 50 | 80 | 160 |
|---|---:|---:|---:|---:|---:|
| degree 1, training | 39.41 | 42.23 | 41.29 | 41.80 | 43.89 |
| degree 1, validation | 47.61 | 47.29 | 50.02 | 46.94 | 45.57 |
| degree 9, training | 4.51 | 5.41 | 6.21 | 6.47 | 7.94 |
| degree 9, validation | 1103.85 | 11.58 | 11.73 | 9.31 | 8.94 |

The line stops at about 45 whatever the number of crows: 36 of them are bias. Degree 9 begins with a training
error of 4.51, half of the noise, which is a sign of memory and not of skill, and ends with both errors near 9.
The training error *rises* with the data in both cases: more points are harder to follow.

## Validation curves

A **validation curve** plots the same two scores against one setting: a degree, a penalty, a number of
neighbours. The training score always prefers the complex end. The validation score improves while the bias
falls and turns back when the variance takes over, and the turn is the setting to use.

With 40 crows, the training error falls at every degree, from 95.70 for a constant to 7.75 for degree 12; the
validation error is 12.29 at degree 5, its least value, and 3543.88 at degree 12. The true risk on new crows is
12.54 at degree 5 and between 12.54 and 12.56 from 5 to 8: cross-validation found a good degree, but it
could not have told these four apart. For high degrees the estimate is far above the risk (17.84 at degree 12),
and a single crow does it: in one fold the crow held out is at 4:00 and the first training crow at 4:18. Before
its first point the polynomial shoots off, and that crow alone has a squared error of 140,896.

## Leakage

**Leakage** is information that the model will not have when it is used, present while it is measured. Its most
common form in a validation is a step that learns, such as a scaler, a filling of empty fields or a choice of
features, fitted on all the samples *before* the folds are cut. Each held-out fold has then taken part in the
training.

```mermaid
flowchart TB
    subgraph wrong [Leaks]
        A1[all samples] --> S1[choose features] --> F1[cut the folds] --> M1[fit and measure]
    end
    subgraph right [Does not leak]
        A2[all samples] --> F2[cut the folds] --> S2["choose features on the training part"] --> M2[fit and measure]
    end
```

### Worked example

Madame Zuleika has 2000 omens on each of 60 bakers, and a fair coin decides the ribbons. The correlation of a
useless omen with the ribbons is not 0 on 60 bakers: its standard deviation is $1/\sqrt{59} \approx 0.13$. Among
2000, the best 20, one in a hundred, are beyond $2.58$ deviations, $|r| > 0.34$. Those 20 describe *these* 60
bakers very well, those of every fold included, and cross-validating a classifier on them gives 0.908 on average
over 20 contests. With the choice repeated inside each fold the mean is 0.496, and on 1000 new bakers 0.498
(`run leakage`).

How much a step leaks depends on what it reads. Choosing features reads the labels, and it leaks the most. A
standardiser reads only the means and deviations, which a fold hardly moves: on 427 samples of breast-cancer
the difference is 0.0024, and in this case the leaking score is the lower one. The rule does not depend on the
size: put every step that learns in the **pipeline**, and give the pipeline to the cross-validation.

### In the code

`Pipeline` in [pipeline.py](../machine-learning/model-validation/validation/pipeline.py) fits each step on the
output of the one before. Cross-validation receives a function that makes a new pipeline, so nothing can be
carried from one fold to the next. A test checks it with a model that writes down the samples it is fitted on.

## Choosing among models: nested cross-validation

A search measures $m$ settings on the same folds and keeps the best. The score of the winner is flattered: part
of it is merit and part is that its errors happened to fall well on these folds. If the settings are all equally
good, all of it is luck.

### Worked example

Fifty models that read one omen each are all worth 0.5. Each score over 60 bakers has a standard deviation of
about $\sqrt{0.25/60} \approx 0.065$, and the largest of 50 independent normal draws is, on average, 2.25
deviations above the mean, so the winner should show about $0.5 + 2.25 \times 0.065 \approx 0.65$. The simulation
gives 0.653, and no contest below 0.617.

### How it works

**Nested cross-validation** measures the procedure instead of its winner:

```text
for each outer fold i:
    run the whole search, with its own inner folds, on the samples outside fold i
    refit its winner on all of those samples
    measure it once on fold i
report the mean over the outer folds
```

```mermaid
flowchart TB
    O["outer fold i, kept away"] --> E["measure once"]
    R["the other samples"] --> I["inner folds: search among m settings"] --> W["the winner, refitted"] --> E
```

Each outer fold may choose another setting, and that is information: settings that change from fold to fold are
not told apart by the data. The nested estimate is the estimate of *"search like this, then refit"*, the model one
gets by running the search once on everything. On the fifty omens it is 0.476 on average over the 20 contests,
with a standard error of 0.016: a half, to within the noise. Over 150 other contests it is 0.498, and the winner
still claims 0.661.

### Cost

$K(km + 1)$ fits for $K$ outer folds, $k$ inner folds and $m$ settings. Keeping the outer score of every
setting costs $K(km + m)$, and then one run gives the nested estimate of the search over any family of settings:
the choice is read in the inner table and the value in the outer one (`Nested.estimate` in
[crossval.py](../machine-learning/model-validation/validation/crossval.py)).

### Which settings to try

A **grid** tries every combination of a few values per setting; a **random search** draws the settings. With $b$
trials over two settings, the grid sees $\sqrt b$ values of each and the draws see $b$, which helps when only one
of them matters. On the rooster, with the degree and Ridge's penalty, neither wins: from 4 to 25 trials the mean
true risk of the choice goes from 11.89 to 11.18 with the grid and from 11.80 to 11.28 with the draws
(`run budget`).

## The whole study, in order

1. Cut a part off, by class, and do not read it.
2. Fix the metric, and measure a baseline: the majority class, or one simple rule.
3. Write down the candidates, each one a pipeline, from the simplest to the most complex.
4. On the development part, estimate the whole procedure by nested cross-validation. Run the search once, and
   refit the winner.
5. Measure it on the part held out, **once**, with an interval. If the result sends you back to step 3, the part
   is no longer held out: it has become one more validation fold.

On Breast Cancer Wisconsin (Diagnostic) this gives a nested estimate of 0.9765 on 427 samples and 140 right of 142
on the part held out, 0.986, with a 95% Wilson interval from 0.950 to 0.996. The two agree, and the interval is
the honest one to quote. What the numbers support, and what they do not, is in the
[conclusions of the case study](../machine-learning/model-validation/README.md#conclusions-and-how-far-they-go).

## Common mistakes

- Judging a model by its training error. It falls with the complexity even when the model only memorises.
- Scaling, filling or choosing features on all the samples before cutting the folds.
- Reporting the best score of a search as the expected score. Use a nested estimate or a part held out.
- Going back to change the model after reading the part held out, and reading it again.
- Ranking models whose difference is smaller than the spread of the folds.
- Cutting folds at random when samples come in groups (several photographs of one person) or in time. The same
  person, or the future, is then on both sides; such data needs folds by group or by date, which this work does
  not have.
- Looking for a cure in more data when the learning curve has already met: that is bias.

## Check yourself

1. In the worked example with three points, for which $\sigma^2$ do the constant and the line cost the same?
   ($8/3 + \sigma^2/3 = 2\sigma^2/3$, so 8; with more noise, the constant wins.)
2. Why does the training error of degree 1 *rise* from 39 to 44 as crows are added?
3. Run `./run self-study/machine-learning/model-validation run tradeoff --sigma 12`. Which degree wins now, and
   which of the two parts changed?
4. Run `run tradeoff` with `--alpha 0.01` and with `--alpha 0`. On the exact values, the penalty harms degree 5
   and helps degrees 6 and above. Why?
5. With $K = k = 5$ and 21 settings, how many fits does a nested run need, without and with the outer score of
   every setting? (530 and 630.)

## References

- HASTIE, T.; TIBSHIRANI, R.; FRIEDMAN, J. The Elements of Statistical Learning. 2. ed. Springer, 2009. Chapter
  7, Model Assessment and Selection: the decomposition, the optimism of the training error, cross-validation, and
  the wrong and the right way to do it.
- STONE, M. Cross-validatory choice and assessment of statistical predictions. Journal of the Royal Statistical
  Society, Series B, 36(2), 1974. Cross-validation both to choose a model and to assess the choice.
- GEMAN, S.; BIENENSTOCK, E.; DOURSAT, R. Neural networks and the bias/variance dilemma. Neural Computation, 4(1),
  1992. The trade-off for flexible models.
- AMBROISE, C.; MCLACHLAN, G. J. Selection bias in gene extraction on the basis of microarray gene-expression data.
  Proceedings of the National Academy of Sciences, 99(10), 2002. Features chosen outside the folds, on real data.
- VARMA, S.; SIMON, R. Bias in error estimation when using cross-validation for model selection. BMC
  Bioinformatics, 7, 2006. The flattery of the winner, and nested cross-validation.
- KAUFMAN, S.; ROSSET, S.; PERLICH, C.; STITELMAN, O. Leakage in data mining. ACM Transactions on Knowledge
  Discovery from Data, 6(4), 2012. Leakage as a general problem, and how to avoid it.
- EFRON, B. Bootstrap methods: another look at the jackknife. The Annals of Statistics, 7(1), 1979. The bootstrap.
- BATES, S.; HASTIE, T.; TIBSHIRANI, R. Cross-validation: what does it estimate and how well does it do it? Journal
  of the American Statistical Association, 119(546), 2024. What the intervals from the folds miss.

The ISBN, the DOIs and where each one was checked are in the
[self-study references](../../docs/references/self-study.md).
