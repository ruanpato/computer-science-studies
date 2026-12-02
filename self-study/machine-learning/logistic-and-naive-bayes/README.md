**English** · [Português](README.pt-BR.md)

# Logistic regression and Naive Bayes from scratch

Two classifiers written with NumPy: logistic regression, binary and multiclass (softmax), fitted by gradient
descent, and Naive Bayes, Gaussian and multinomial, with smoothing. Around them sit the metrics that judge a
classifier (the confusion matrix, precision, recall, F1, the ROC curve and its area), reliability diagrams
and two calibration methods. Every model is set beside scikit-learn's on the same split, on two public
datasets and three invented ones.

| | |
|---|---|
| Area | [Self-study](../../README.md), [classical machine learning](../README.md) |
| Language and tools | Python 3.12 or newer with NumPy; scikit-learn as the reference and for the two public datasets; SciPy for sparse matrices in the tests; matplotlib for the charts; ruff; unittest |
| Runs in | `python` |

Python with NumPy keeps each formula one line of array code, and scikit-learn, which minimises the same
objectives, is the reference the tests compare with. The work before this one in the machine learning track,
[linear regression three ways](../linear-regression/README.md), runs the same gradient descent on least squares.

## What it asks

A study of classification by two models that start from opposite ends: logistic regression models
$P(y \mid x)$ directly, and Naive Bayes models $P(x \mid y)$ and turns it around with Bayes' rule.

- implement binary logistic regression by gradient descent, and its multiclass extension with the softmax;
- implement the Gaussian and the multinomial Naive Bayes, with smoothing;
- implement the confusion matrix, precision, recall, F1, the ROC curve and its area;
- draw reliability diagrams, and calibrate both models;
- compare both models with scikit-learn on the same splits: probabilities and metrics must agree within a
  tolerance on fixed-seed splits, and the metrics must match confusion matrices worked out by hand;
- derive the loss, its gradient and the Naive Bayes decision rule in LaTeX;
- use a public dataset whose licence was checked.

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run self-study/machine-learning/logistic-and-naive-bayes test                          # ruff and the 65 tests
./run self-study/machine-learning/logistic-and-naive-bayes run datasets                  # the five datasets
./run self-study/machine-learning/logistic-and-naive-bayes run compare --dataset digits  # ours against scikit-learn
./run self-study/machine-learning/logistic-and-naive-bayes run report --dataset breast-cancer --model gaussian-nb
./run self-study/machine-learning/logistic-and-naive-bayes run calibrate                 # Platt and isotonic, reliability tables
./run self-study/machine-learning/logistic-and-naive-bayes run plot                      # five SVG charts in build/plots
./run self-study/machine-learning/logistic-and-naive-bayes demo                          # seven scenes, each checked
./run self-study/machine-learning/logistic-and-naive-bayes shell                         # a shell in the python image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. `--seed` changes the split, `--C` the
strength of the L2 penalty and `--alpha` the pseudo-count of the multinomial model; `--no-color` (before the
command) or the `NO_COLOR` variable turns the colours off, and `python -m classifiers --help` lists the
options.

### Natively

| System | Requirements | Commands, from this folder |
|---|---|---|
| Linux | Python 3.12 or newer; `pip install numpy scipy scikit-learn matplotlib`; ruff for the format and lint checks | `python3 -m classifiers compare`, `python3 -m classifiers demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | the same | the same |
| Windows | the same, in PowerShell | `python -m classifiers compare`, `python -m classifiers demo`, `python -m unittest discover -s tests -v` |

The whole test ran in the container (Python 3.14.10, NumPy 2.5.5, SciPy 1.18.1, scikit-learn 1.9.1,
matplotlib 3.11.2, ruff 0.17.6). Nothing was run natively on Linux, macOS or Windows: the Python of the
Windows machine has none of these libraries.

### Example

```text
$ ./run self-study/machine-learning/logistic-and-naive-bayes run report --dataset breast-cancer
logistic on breast-cancer: 142 test samples (seed 2026)

true \ predicted   malignant    benign
malignant                 49         4
benign                     0        89

class              precision    recall        F1  support
malignant             1.0000    0.9245    0.9608       53
benign                0.9570    1.0000    0.9780       89
macro average         0.9785    0.9623    0.9694      142
weighted average      0.9730    0.9718    0.9716      142

accuracy 0.9718   log loss 0.0976   ROC AUC 0.9949 (positive: benign)   Brier 0.0288
```

`compare` sets each model beside scikit-learn's. On the same split of `breast-cancer`, the probabilities of
the logistic regression differ from scikit-learn's by at most $1.1 \times 10^{-6}$ and those of the Gaussian
Naive Bayes by $5 \times 10^{-15}$; on `digits`, with ten classes, by $1.3 \times 10^{-6}$ for the softmax
and $10^{-13}$ for the multinomial model. The accuracies are equal in every row.

The demo tells a story with invented data before it reaches the real one: the Leaven & Forget bakery wants
to know whether its sourdough will rise, the bakery's smoke alarm is scored by hand, Dona Quiteria sorts
moonplums, grumbleberries and fizzpears by weight and fizz, and the Vila Sossego post office sorts letters
about a lost cat, the pie contest and a noise complaint by their words.

## Data

| Dataset | What it is | Licence | Models |
|---|---|---|---|
| `breast-cancer` | Breast Cancer Wisconsin (Diagnostic): 569 cell nuclei, 30 measurements, malignant or benign | CC BY 4.0 | logistic, Gaussian |
| `digits` | Optical Recognition of Handwritten Digits: 1797 digits as 8 by 8 grids of counts from 0 to 16 | CC BY 4.0 | all three |
| `sourdough` | invented: 240 loaves, hours of proofing and kitchen temperature, flat or risen | none, made from a seed | logistic, Gaussian |
| `fruit-stall` | invented: 300 fruits, weight and fizz, three kinds | none, made from a seed | logistic, Gaussian |
| `village-mail` | invented: 180 letters as counts of nine words, three topics | none, made from a seed | all three |

The two public datasets come from the UCI Machine Learning Repository and are part of the scikit-learn
package, as `breast_cancer.csv` and `digits.csv.gz`; nothing is downloaded. `classifiers/data.py` checks the
SHA-256 of each file before it is read, and refuses another file. The `digits` of scikit-learn is the test
part of the UCI dataset, 1797 of its 5620 digits. Their licence and citation are in the
[list of datasets](../../../docs/datasets.md). The tests use only the invented and the synthetic data, apart
from one test that checks the shape and the checksum of the public datasets.

## Concepts

- **Logistic regression.** $P(y = 1 \mid x) = \sigma(w^\top x + b)$ with $\sigma(z) = 1/(1 + e^{-z})$. The
  loss is the negative log-likelihood with an L2 penalty, the objective of scikit-learn divided by $Cn$:
  $J(w, b) = \frac{1}{n}\sum_i \big[\log(1 + e^{z_i}) - y_i z_i\big] + \frac{\lVert w \rVert^2}{2Cn}$.
  Its gradient is $\nabla_w J = \frac{1}{n} X^\top(p - y) + \frac{w}{Cn}$ and
  $\partial J/\partial b = \frac{1}{n}\sum_i (p_i - y_i)$.
- **Softmax.** For $K$ classes, $P(y = k \mid x) = e^{z_k}/\sum_j e^{z_j}$ with $z = W^\top x + b$, and the
  same gradient with one-hot targets: $\frac{1}{n} X^\top(P - Y) + \frac{W}{Cn}$.
- **Gradient descent.** The step is $1/L$, with $L$ the largest eigenvalue of $\tilde X^\top \tilde X / n$
  times $1/4$ (sigmoid) or $1/2$ (softmax), plus $1/(Cn)$; $\tilde X$ is $X$ with a column of ones. Nesterov's
  momentum, restarted when the loss rises, reaches a gradient below $10^{-9}$ on `breast-cancer` in 760
  iterations, where plain steps need 17754.
- **Gradient check.** Each coordinate of the gradient against $(J(w + h e_j) - J(w - h e_j))/2h$.
- **Naive Bayes.** Pick $\arg\max_c \big[\log P(c) + \sum_j \log P(x_j \mid c)\big]$. Gaussian:
  $x_j \mid c \sim \mathcal N(\theta_{cj}, \sigma^2_{cj})$, with a small share of the largest variance added.
  Multinomial: $\hat\theta_{cj} = (N_{cj} + \alpha)/(N_c + \alpha d)$.
- **Metrics.** Precision $TP/(TP + FP)$, recall $TP/(TP + FN)$, $F_1 = 2TP/(2TP + FP + FN)$; the ROC curve
  plots the true positive rate against the false positive rate for each threshold, and its area is
  $P(s^+ > s^-)$.
- **Calibration.** A reliability diagram bins the predictions and sets the observed frequency beside the
  mean prediction. Platt scaling fits $1/(1 + e^{Af + B})$ to the scores; isotonic regression fits a
  non-decreasing step function by pool-adjacent-violators.

The full explanation, with the derivations and examples worked by hand, is in
[Logistic regression and Naive Bayes](../../notes/logistic-regression-and-naive-bayes.md).

## Tests

`tests/run-tests.sh` runs three checks: `ruff format --check`, `ruff check` with the rules of `ruff.toml`,
and the 65 tests of `tests/` with unittest, each named after what it shows:

- `test_metrics.py`: the confusion matrix, precision, recall, F1 and their averages on a three-class example
  worked out in fractions; a ROC curve with tied scores; the trapezoid area against the rank probability;
  log loss, the Brier score, the reliability bins and the expected calibration error by hand;
- `test_logistic.py`: the gradient against central differences for the sigmoid and the softmax; plain
  descent never raising the loss with step $1/L$; plain and Nesterov reaching the same minimum; the softmax
  of two classes equal to the sigmoid with twice the $C$; sparse input giving the dense answer;
- `test_naive_bayes.py`: Laplace smoothing and a posterior of $5/7$ by hand; a class ruled out without
  smoothing; the Gaussian joint log-likelihood at a point; the midpoint boundary of two equal variances;
- `test_calibration.py`: pool-adjacent-violators by hand; Platt scaling recovering a known sigmoid from
  20000 samples; calibrated probabilities rising with the score;
- `test_reference.py`: the comparison with scikit-learn on fixed-seed data: `LogisticRegression` with three
  penalties and three or five classes (coefficients within $10^{-5}$, probabilities within $10^{-6}$),
  `GaussianNB`, `MultinomialNB` on dense and sparse counts, `confusion_matrix`,
  `precision_recall_fscore_support`, `roc_curve`, `roc_auc_score`, `log_loss`, `brier_score_loss`,
  `calibration_curve`, and `CalibratedClassifierCV` with `sigmoid` and `isotonic` on the same scores;
- `test_cli.py`: the interface from end to end: the checksums and shapes of the public datasets, the
  stratified split, each command, the messages for wrong requests, the demo and the five charts.

```sh
./run self-study/machine-learning/logistic-and-naive-bayes test
```

## Limitations

- Gradient descent with a fixed step is slow next to the quasi-Newton method of scikit-learn: the softmax on
  `digits` takes 2530 iterations, and the whole `compare --dataset digits` about 6 seconds in the container.
- Only the L2 penalty; no L1, no class or sample weights, and no cross-validation: each result comes from one
  split, chosen by `--seed`.
- Calibration is done for two classes only, on a calibration part of 113 samples of `breast-cancer`. With so
  few samples the reliability diagrams are noisy, isotonic regression gives probabilities of exactly 0 or 1
  and so a large log loss, and Platt scaling makes the logistic regression, already well calibrated, a little
  worse on this split.
- The Gaussian Naive Bayes takes dense arrays only; the multinomial model and logistic regression also take
  SciPy sparse matrices.
- The public datasets need scikit-learn, and their checksums are those of the files of scikit-learn 1.9.1:
  another version may ship different files, and then the program stops and says so.
- The charts are files, not an interactive view.

## Beyond the assignment

- **Decision boundaries on two features**, straight lines for logistic regression and quadrics for the
  Gaussian Naive Bayes: `boundaries-fruit-stall.svg` and `boundaries-sourdough.svg` of `run plot`.
- **Two calibration methods compared**, Platt scaling and isotonic regression, by log loss, Brier score and
  expected calibration error: `run calibrate`.
- **Nesterov's momentum with restart** beside plain gradient descent, and a chart of the loss of both:
  `loss-breast-cancer.svg`.
- **The ROC area counted twice**, by trapezoids and as the probability that a positive outscores a negative.
- **Sparse input and the most informative features** of the multinomial model, for text: see
  [For other works](#for-other-works).
- **A scripted demo** of seven scenes, each checked: `demo`.

## For other works

The models do not depend on the interface. Another work of this repository can put this folder on its path
and import them; inside a container of `./run`, the repository is at `/work`:

```python
import sys

sys.path.insert(0, "/work/self-study/machine-learning/logistic-and-naive-bayes")
from classifiers import LogisticRegression, MultinomialNB
from classifiers.metrics import class_scores, confusion_matrix

# counts: a NumPy array or a SciPy sparse matrix
model = MultinomialNB(alpha=1.0).fit(counts, labels)
# the words that point most to each class
model.most_informative_features(vocabulary, top=10)
```

`fit`, `predict`, `predict_proba` and `decision_function` follow the names of scikit-learn, so the two can be
swapped in a comparison.

The [text classification](../../nlp/text-classification/README.md) work imports both models this way and trains
them on bag-of-words and TF-IDF features of sentences, beside scikit-learn on the same sparse matrices.
[Model validation](../model-validation/README.md) cross-validates the logistic regression and the Gaussian model,
and takes them through a complete case study on `breast-cancer`.

## References

- BISHOP, C. M. Pattern Recognition and Machine Learning. Springer, 2006.
- MURPHY, K. P. Machine Learning: A Probabilistic Perspective. MIT Press, 2012.
- MANNING, C. D.; RAGHAVAN, P.; SCHÜTZE, H. Introduction to Information Retrieval. Cambridge University
  Press, 2008.
- FAWCETT, T. An introduction to ROC analysis. Pattern Recognition Letters, 27(8), 861–874, 2006.
- BRIER, G. W. Verification of forecasts expressed in terms of probability. Monthly Weather Review, 78(1),
  1–3, 1950.
- ZADROZNY, B.; ELKAN, C. Transforming classifier scores into accurate multiclass probability estimates.
  KDD 2002, 694–699.
- NICULESCU-MIZIL, A.; CARUANA, R. Predicting good probabilities with supervised learning. ICML 2005,
  625–632.
- scikit-learn 1.9.1, the reference models and the toy datasets.

Where and when each entry was checked is in the [self-study references](../../../docs/references/self-study.md).
