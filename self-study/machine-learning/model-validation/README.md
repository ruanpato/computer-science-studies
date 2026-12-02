**English** · [Português](README.pt-BR.md)

# Model validation and the bias-variance trade-off

How good is a model on data it has not seen, and how do you find out without fooling yourself? This work
writes the tools from scratch with NumPy: k-fold and stratified cross-validation, the bias-variance
decomposition by simulation, learning and validation curves, searches and nested cross-validation. It then
shows two ways to get a wonderful score on coin flips, and closes with a complete case study on a public
dataset, from the split to a single measurement on samples nobody had looked at.

| | |
|---|---|
| Area | [Self-study](../../README.md), [classical machine learning](../README.md) |
| Language and tools | Python 3.12 or newer with NumPy; scikit-learn as the reference and for the public dataset; matplotlib for the charts; ruff; unittest |
| Runs in | `python` |

Python keeps this work next to the models it validates: the least squares and Ridge of
[linear regression three ways](../linear-regression/README.md), and the logistic regression and the Gaussian
Naive Bayes of [logistic regression and Naive Bayes](../logistic-and-naive-bayes/README.md). The intervals of
the final measurement are the Wilson intervals of the
[Beta-Binomial model](../../bayesian-and-stochastic/beta-binomial/README.md).

## What it asks

A study of how to measure a model, in six parts:

- implement k-fold and stratified k-fold cross-validation, and compare them with scikit-learn; the folds must
  be disjoint and cover the data;
- show the bias-variance decomposition by simulation, with models of growing complexity;
- plot learning curves and validation curves, and say how to read them;
- show data leakage from a preprocessing step fitted outside the folds, and its correction with a pipeline;
- run a case study on a public dataset whose licence was checked: split, baseline, model selection with nested
  cross-validation, and one measurement on a part held out;
- write its conclusions with the limits of the evidence; every result comes from a fixed seed.

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run self-study/machine-learning/model-validation test                     # ruff and the 58 tests
./run self-study/machine-learning/model-validation run folds --ordered      # plain and stratified folds
./run self-study/machine-learning/model-validation run compare              # each tool against scikit-learn's
./run self-study/machine-learning/model-validation run tradeoff             # bias, variance and noise by degree
./run self-study/machine-learning/model-validation run learning-curve --degree 9
./run self-study/machine-learning/model-validation run validation-curve --dataset breast-cancer
./run self-study/machine-learning/model-validation run leakage              # wonderful scores on coin flips
./run self-study/machine-learning/model-validation run case-study           # the complete study, about 15 seconds
./run self-study/machine-learning/model-validation run intervals            # how often an interval holds the truth
./run self-study/machine-learning/model-validation run budget               # grid against random search
./run self-study/machine-learning/model-validation run plot                 # six SVG charts in build/plots
./run self-study/machine-learning/model-validation demo                     # seven scenes, each checked
./run self-study/machine-learning/model-validation shell                    # a shell in the python image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. Every command except `compare` and `demo`
takes `--seed`, and the same seed gives the same numbers; `--no-color` (before the command) or the `NO_COLOR`
variable turns the colours off, and `python -m validation <command> --help` lists the other options.

### Natively

| System | Requirements | Commands, from this folder |
|---|---|---|
| Linux | Python 3.12 or newer; `pip install numpy scikit-learn matplotlib`; ruff for the format and lint checks | `python3 -m validation case-study`, `python3 -m validation demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | the same | the same |
| Windows | the same, in PowerShell | `python -m validation case-study`, `python -m validation demo`, `python -m unittest discover -s tests -v` |

The work finds its neighbours in the repository by itself (`validation/neighbours.py`), so it needs the whole
clone, not only this folder. The whole test ran in the container (Python 3.14.10, NumPy 2.5.5, scikit-learn
1.9.1, matplotlib 3.11.2, ruff 0.17.6). Nothing was run natively on Linux, macOS or Windows.

### Example

Madame Zuleika writes down 2000 omens for each of 60 bakers of the pie contest, and a coin decides who wins a
ribbon. She keeps the 20 omens that match the ribbons best and cross-validates a Gaussian Naive Bayes on them:

```text
$ ./run self-study/machine-learning/model-validation run leakage
1. Choosing features outside the folds: 60 bakers, 2000 omens, coin-flip ribbons, 20 contests
                                               accuracy     min     max
20 omens chosen on all bakers, then 5 folds       0.908   0.867   0.983  ###########################
20 omens chosen inside each fold (pipeline)       0.496   0.350   0.650  ###############
the same model on 1000 new bakers                 0.498   0.440   0.522  ###############

2. Reporting the winner's own score: 50 models that read one omen each, 20 contests
                                               accuracy     min     max
cross-validation score of the best of 50          0.653   0.617   0.700  ####################
nested cross-validation of the same search        0.476   0.317   0.633  ##############
```

The omens were chosen with the ribbons of the fold that was going to be held out, so the score is 91% on
something nobody can predict. With the choice inside the pipeline it is a coin flip again. The third part of the
command, not shown, does the same to a step that does not read the labels, the standardiser, where the
difference is 0.0024.

The other character is Maestro Percival, the rooster of Vila Sossego, whose crow has a true loudness for each
time between 4:00 and 8:00 and is measured with a meter that errs by 3 dB. Since the truth is known, every
estimate can be set beside it.

## Data

| Dataset | What it is | Licence | Used for |
|---|---|---|---|
| `breast-cancer` | Breast Cancer Wisconsin (Diagnostic): 569 samples, 30 measurements of cell nuclei, malignant or benign | CC BY 4.0 | the case study, two curves and one part of `leakage` |
| `rooster` | invented: the loudness of a crow by its time, $f(x) = 72 + 10 \sin(3.5x) + 4x$ plus noise of 3 dB | none, made from a seed | the decomposition, the curves, the search budget |
| omens | invented: standard normal numbers and balanced labels that do not depend on them | none, made from a seed | the leaks |
| `sourdough` | invented, from the classifiers work: loaves by hours of proofing and kitchen temperature, flat or risen | none, made from a seed | the intervals, and a quick case study |

The public dataset comes from the UCI Machine Learning Repository and is part of the scikit-learn package, as
`breast_cancer.csv`, so nothing is downloaded. The loader of the classifiers work checks the SHA-256 of the
file before reading it and refuses another file. The licence, the checksum and the citation are in the
[list of datasets](../../../docs/datasets.md#datasets-that-come-with-a-library).

## The case study

`run case-study` asks how well a simple model tells malignant from benign samples. The order of the steps is
the point, and `validation/case_study.py` is written in that order.

1. **Split.** A quarter of each class is held out: 142 samples, 53 of them malignant. The other 427 are the
   development part, and everything below until step 5 reads only them, the curves of this work included.
2. **Baselines.** The majority class is right 62.8% of the time. A logistic regression on one measurement,
   the one most correlated with the class in the training folds, reaches 91.3% on the five folds.
3. **Candidates.** 21 settings in five families: the two baselines, the Gaussian Naive Bayes with the $k$
   best measurements, logistic regression over six values of $C$, and the two steps together. The scaler and
   the choice of measurements are inside the pipeline. The metric is the accuracy, fixed before the search,
   and a tie goes to the simpler setting.
4. **Selection and its price.** The search chooses the 20 best measurements and $C = 1$, with 0.9812 on the
   folds. Nested cross-validation, where each outer fold is kept from a search of its own, gives the whole
   procedure **0.9765**, with a spread of 0.012 over the folds.
5. **One measurement.** The chosen model, fitted on the 427 samples, is measured once on the 142:

| Model | Accuracy | 95% interval | Malignant found | 95% interval |
|---|---:|---|---:|---|
| majority class | 0.6268 | 0.545 to 0.702 | 0/53 | 0.000 to 0.068 |
| one measurement | 0.8944 | 0.833 to 0.935 | 46/53 | 0.752 to 0.935 |
| 20 measurements, logistic, $C = 1$ | **0.9859** | 0.950 to 0.996 | 51/53 | 0.872 to 0.990 |

### Conclusions, and how far they go

- **What the evidence supports.** A linear model on these measurements is right on about 95% to 99.6% of
  samples like these, clearly more than a single measurement, whose interval ends at 93.5%. The nested
  estimate, 0.9765, made before the part held out was read, is inside that interval.
- **What it does not.** It does not say that this setting is the best one. The five outer folds chose four
  different settings, the best nine candidates are within 1.7 points of each other, and the spread of a score
  over the folds is about one point. "Logistic regression with a moderate penalty" is the finding; "20
  measurements" is mostly chance.
- **The search cost nothing visible here.** The inner scores (0.9748) are not above the outer ones (0.9765):
  with a few good candidates and 427 samples the flattery is smaller than the noise. The omens show the case
  where it is not.
- **The result that matters is the least certain.** Missing a malignant sample is the costly mistake, and 2 of
  53 were missed: the interval for the share found, 0.872 to 0.990, is two and a half times as wide as the other.
  The model was chosen by accuracy, which counts both mistakes alike, with the threshold at 0.5.
- **More of the same data would add little.** The learning curve of the logistic regression goes from 0.939
  with 30 samples to 0.977 with 340, and the gap to the training score closes from 6 points to less than 1.
- **One dataset, one split.** The intervals count the chance of drawing these 142 samples, and nothing else:
  not another split, nor samples collected in another place, with other instruments or another share of
  malignant cases. The part held out was not read before, but the dataset is well known, and the
  classifiers work had measured similar models on it with another split; the choice of the candidates was not
  made in ignorance. None of this is evidence for use on patients.

## Concepts

- **k-fold cross-validation.** Cut the $n$ samples into $k$ disjoint folds; fit on $k - 1$ and measure on the
  one left, $k$ times; average. *Stratified*: the labels, sorted by class, are dealt to the folds like cards,
  so that the counts of each class differ by at most one between folds.
- **Bias and variance.** At a fixed $x$, over training sets that differ in their noise,
  $\mathbb E\,(y - \hat f)^2 = (\mathbb E \hat f - f)^2 + \operatorname{Var}\hat f + \sigma^2$. For a model
  that is linear in $y$, $\hat f = Hy$, both parts are exact: the bias is $(H - I)f$, and the variance, averaged
  over the $n$ points, is $\sigma^2 \lVert H \rVert_F^2 / n$, which for least squares with $p$ coefficients is
  $\sigma^2 p / n$.
- **Learning curve.** The two scores against the size of the training part. Two curves that meet at a bad
  value: bias, and more data will not help. A gap that closes as data arrives: variance, and it will.
- **Validation curve.** The two scores against one setting. The training score always prefers the most
  complex model; the validation score turns back.
- **Leakage.** A step that learns from the validation fold. Fit every step inside the folds: the `Pipeline`
  is what goes into the cross-validation, not its output.
- **Nested cross-validation.** The best score of a search is flattered by the choice. An outer loop keeps a
  fold from each search and measures the procedure "search, then refit". It costs $K(km + 1)$ fits for $m$
  settings, $k$ inner and $K$ outer folds; this work fits every setting on each outer part, $K(km + m)$, to be
  able to answer for each family from a single run.
- **Bootstrap interval.** Draw the $n$ out-of-fold results with replacement many times, and cut 2.5% of the
  means on each side.

The full explanation, with worked examples, is in
[Model validation and the bias-variance trade-off](../../notes/model-validation.md).

## Tests

`tests/run-tests.sh` runs three checks: `ruff format --check`, `ruff check` with the rules of `ruff.toml`,
and the 58 tests of `tests/` with unittest, each named after what it shows, in about 40 seconds:

- `test_folds.py`: folds by hand; over 200 random sizes and labels, disjoint folds that cover the data;
  stratified folds that differ by at most one sample of each class; what is refused;
- `test_crossval.py`: a cross-validation by hand; a model that writes down what it is fitted on, to prove that
  no fit sees its validation fold and no inner search sees its outer one; a nested estimate by hand, where
  the inner score is perfect and the outer one is zero; curves; the pipeline and the choice of features;
- `test_tradeoff.py`: the variance $\sigma^2 p / n$ and the projection $H^2 = H$; no bias when the truth is a
  polynomial of the degree fitted; 2000 simulated training sets against the exact values; the true risk
  against a million new crows;
- `test_leakage.py`: above 85% on coin flips with the leak and 50% without it; the flattery of the best of 50
  models; the intervals by hand and their coverage; the two searches;
- `test_reference.py`: folds equal to `KFold` and `StratifiedKFold` index by index; the scores of each fold,
  both curves and a nested search equal to `cross_val_score`, `learning_curve`, `validation_curve` and
  `GridSearchCV` to $10^{-6}$; `SelectBest` equal to `SelectKBest`;
- `test_cli.py`: the case study (turning around every label of the part held out changes no choice, only the
  last measurement), each command, the messages for wrong requests, the demo and the charts.

```sh
./run self-study/machine-learning/model-validation test
```

## Limitations

- The decomposition is for the squared error, at fixed times, over the noise alone. The accuracy of a
  classifier has no such sum of three parts, and it is not decomposed here.
- The exact bias and variance hold for models linear in $y$; for any other model only the simulation answers.
- The folds assume that the samples are independent. There are no folds by group (several samples of one
  person) nor by time, and for such data these folds leak.
- `SelectBest` looks at one feature at a time, with classes coded 0 and 1 or a numeric target.
- The intervals of `run intervals` promise 95%, and over 300 batches of 120 loaves the bootstrap one holds the
  truth in 93.0% and the one from the folds in 92.3%. The simulation itself errs by about 2.5 points, so these
  numbers do not prove that the intervals are too short, and other sizes or models would give other numbers.
  Neither interval counts what another training set would have changed.
- The comparison of searches uses one problem with two settings. It shows that neither wins there, and no more.
- The case study compares linear models and the Gaussian Naive Bayes only, by accuracy, from one split.
- Shuffled folds differ from scikit-learn's for the same seed, because the generators differ; the counts of
  each class are the same.

## Beyond the assignment

- **Bootstrap intervals for the score, and their coverage** measured on invented data, where the true accuracy
  can be computed: `run intervals`, and `intervals.svg`.
- **Grid against random search with the same budget**, judged by the true risk of the choice. Over 40
  datasets the mean risk falls from 11.9 to 11.2 dB² with the grid and from 11.8 to 11.3 with the random draws,
  as the budget goes from 4 to 25 settings; the noise alone is 9: `run budget`.
- **The exact decomposition** beside the simulated one, from the smoother matrix of each model, and the same
  trade-off along the penalty of Ridge: `run tradeoff --alpha 0.1`, and `tradeoff.svg`.
- **The flattery of the winner** measured apart from the leak of a step: the second part of `run leakage`.
- **Curves in the terminal**, with a small chart of letters, and six charts as SVG files that are the same,
  byte for byte, each time: `run plot`.
- **A scripted demo** of seven scenes, each checked: `demo`.

## For other works

The splitters have the `split` and `get_n_splits` of scikit-learn, and the functions take any model with `fit`
and `predict`, from this repository or from scikit-learn. A model is given as a function that returns a new,
unfitted one:

```python
import sys

sys.path.insert(0, "/work/self-study/machine-learning/model-validation")
from validation import (
    ACCURACY,
    Candidate,
    Pipeline,
    Standardise,
    StratifiedKFold,
    nested,
)

# make_model(k): a new model with the setting k; X, y: the development part
options = [
    Candidate(f"k={k}", lambda k=k: Pipeline(Standardise(), make_model(k)), "knn")
    for k in (1, 5, 15)
]
table = nested(options, X, y, StratifiedKFold(5, 1), StratifiedKFold(5, 2), ACCURACY)
table.estimate().outer.mean()
```

The study of [k-NN, decision trees and random forests](https://github.com/ruanpato/computer-science-studies/issues/111)
can be validated this way. The [Titanic competition](../../../machine-learning/titanic-competition/README.md)
applies the same practice with the tools of scikit-learn: stratified folds, every step in the pipeline, a
nested estimate for a tuned model, and the score of a part held out by Kaggle that came out lower than the
cross-validation.

## References

- HASTIE, T.; TIBSHIRANI, R.; FRIEDMAN, J. The Elements of Statistical Learning. 2. ed. Springer, 2009.
- STONE, M. Cross-validatory choice and assessment of statistical predictions. Journal of the Royal
  Statistical Society, Series B, 36(2), 111–133, 1974.
- GEMAN, S.; BIENENSTOCK, E.; DOURSAT, R. Neural networks and the bias/variance dilemma. Neural Computation,
  4(1), 1–58, 1992.
- AMBROISE, C.; MCLACHLAN, G. J. Selection bias in gene extraction on the basis of microarray gene-expression
  data. Proceedings of the National Academy of Sciences, 99(10), 6562–6566, 2002.
- VARMA, S.; SIMON, R. Bias in error estimation when using cross-validation for model selection. BMC
  Bioinformatics, 7, 91, 2006.
- KAUFMAN, S.; ROSSET, S.; PERLICH, C.; STITELMAN, O. Leakage in data mining. ACM Transactions on Knowledge
  Discovery from Data, 6(4), 1–21, 2012.
- EFRON, B. Bootstrap methods: another look at the jackknife. The Annals of Statistics, 7(1), 1–26, 1979.
- BATES, S.; HASTIE, T.; TIBSHIRANI, R. Cross-validation: what does it estimate and how well does it do it?
  Journal of the American Statistical Association, 119(546), 1434–1445, 2024.
- WILSON, E. B. Probable inference, the law of succession, and statistical inference. Journal of the American
  Statistical Association, 22(158), 209–212, 1927.
- scikit-learn 1.9.1, the reference tools and the public dataset.

Where and when each entry was checked is in the [self-study references](../../../docs/references/self-study.md).
