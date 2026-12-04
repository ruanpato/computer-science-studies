**English** · [Português](README.pt-BR.md)

# Support vector machines and kernels

Two support vector machines written from scratch with NumPy: a linear one that goes down the hinge loss by
subgradients, and one with polynomial and RBF kernels that solves the dual problem two multipliers at a time. Both
say how far their answer can be from the best one. The road between the geese of Dona Zulmira and the tomatoes of Seu
Anselmo shows the margin, and scikit-learn solves the same problems beside them.

| | |
|---|---|
| Area | [Self-study](../../README.md), [classical machine learning](../README.md) |
| Language and tools | Python 3.12 or newer with NumPy; scikit-learn as the reference and for the public datasets; matplotlib for the charts; HTML and JavaScript for the page with sliders; ruff; unittest |
| Runs in | `python` |

Python keeps this work next to its neighbours: the public data comes from
[logistic regression and Naive Bayes](../logistic-and-naive-bayes/README.md), and the folds, the pipeline and the
nested cross-validation from [model validation](../model-validation/README.md).

## What it asks

A study of support vector machines:

- a linear machine with the hinge loss and an L2 penalty, trained by subgradient descent;
- charts of the boundary, the margin and the support vectors in the plane;
- a machine in the dual form, with a simple solver and with polynomial and RBF kernels;
- data that no line separates, solved with a kernel;
- both compared with scikit-learn on the same data;
- the primal, the dual and the kernel trick derived with formulas.

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run self-study/machine-learning/support-vector-machines test             # ruff and the 62 tests
./run self-study/machine-learning/support-vector-machines run datasets     # seven invented datasets and two public ones
./run self-study/machine-learning/support-vector-machines run hand         # a road for paper and pencil, in fractions
./run self-study/machine-learning/support-vector-machines run road         # the widest road, drawn with letters
./run self-study/machine-learning/support-vector-machines run road --dataset pond --kernel rbf --gamma 0.05    # a road that bends
./run self-study/machine-learning/support-vector-machines run knobs        # what C and gamma do
./run self-study/machine-learning/support-vector-machines run kernels      # four kernels on a round pond
./run self-study/machine-learning/support-vector-machines run race         # the descent and SMO, step by step
./run self-study/machine-learning/support-vector-machines run compare      # each kernel against SVC
./run self-study/machine-learning/support-vector-machines run problems     # which problem each linear class solves
./run self-study/machine-learning/support-vector-machines run validate     # nested cross-validation, about 20 seconds
./run self-study/machine-learning/support-vector-machines run page         # build/road.html, a page with sliders
./run self-study/machine-learning/support-vector-machines run plot         # five SVG charts in build/plots
./run self-study/machine-learning/support-vector-machines demo             # eight scenes, each checked
./run self-study/machine-learning/support-vector-machines shell            # a shell in the python image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. `--no-color` (before the command) or the `NO_COLOR`
variable turns the colours off, and `python -m svm <command> --help` lists the options of a command.

### Natively

| System | Requirements | Commands, from this folder |
|---|---|---|
| Linux | Python 3.12 or newer; `pip install numpy scikit-learn matplotlib`; ruff for the format and lint checks | `python3 -m svm road`, `python3 -m svm demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | the same | the same |
| Windows | the same, in PowerShell | `python -m svm road`, `python -m svm demo`, `python -m unittest discover -s tests -v` |

The work finds its neighbours in the repository by itself (`svm/siblings.py`), so it needs the whole clone, not only
this folder. The whole test ran in the container (Python 3.14.10, NumPy 2.5.5, scikit-learn 1.9.1, matplotlib 3.11.2,
ruff 0.17.6). Nothing was run natively on Linux, macOS or Windows.

### Example

Three geese and three tomato plants, small enough to solve by hand, and the widest road of a calm day in Vila
Sossego:

```text
$ ./run self-study/machine-learning/support-vector-machines run hand
six-stakes: 3 geese and 3 tomato plants, for a road by hand. C = 1
kernel: linear

sample     x     y  class     alpha      f
     1     2     0  goose       1/8     -1  support vector
     2     0     2  goose       1/8     -1  support vector
     3     1     0  goose         0   -3/2
     4     3     3  tomato      1/4      1  support vector
     5     4     3  tomato        0    3/2
     6     3     5  tomato        0      2

primal 1/4, dual 1/4: equal, so no other line does better
|w|^2 = 1/2, the sum of the alphas
w = (1/2, 1/2), b = -2; from the middle of the road to its edge, 1 / |w| = 1.4142

$ ./run self-study/machine-learning/support-vector-machines run road
village, C = 1: invented: 60 geese and tomato plants, with a straight road between them
|      ::::::===::::                                                     |
|     g   :::::====::::                           t         t            |
|    g       :::::====::::      t                                        |
|       g      ::::::===::::   tt  t                                t    |
|        g        :::::====::::                                          |
|            g       :::::====::::  t        t    t      t  t            |
|            g      g  ::::::===::::                                     |
|     g                   :::::====::::                                  |
|                    g       :::::====::::             t t  t            |
|                              ::::::===::::     t   t                   |
|                                 :::::====::::                   t      |
|                g                   :::::====::::          t            |
|         g                            ::::::===:::T             t       |
|                                         :::::====::::            t     |
|   g                                 g     G:::::====::::    tt         |
|      g                                     g ::::::===::::             |
|    g                g   g                  g    :::::====::::          |
|                 g                                  :::::====::::       |
|                      g      gg            g          ::::::===:::: t   |
|                                           g             :::::====::::  |
|                                             g              :::::====:::|
|                g                                    g        ::::::===:|
|                                       g      g     gg          G:::::==|
|                                                                    ::::|
g goose, t tomato plant; a capital letter is a support vector. '=' the middle of the road, where f = 0; ':' the
road, where f is between -1 and 1.

linear; SMO, 75 pair steps, 3 support vectors, 0 of them with alpha = C
primal 0.246232, dual 0.246209, largest violation 1.4e-05
right on 1.0000 of its samples
the road is 2.8502 m wide
```

## Data

| Dataset | What it is | Licence | Used for |
|---|---|---|---|
| `six-stakes`, `four-corners` | invented: six and four samples with round numbers | none | two machines by hand, one of them with a kernel |
| `village` | invented: 60 geese and tomato plants, nobody within a metre of a line | none, made from a seed | a road without anybody on it |
| `windy` | invented: 120 of them, each moved by some metres | none, made from a seed | the price $C$, the race of the solvers, the problems of the library |
| `pond` | invented: 160, the geese in a circle of 5 m, and 5% on the wrong side | none, made from a seed | the kernels |
| `ditches` | invented: 120 along two curves that reach into each other | none, made from a seed | $C$ and $\gamma$ together |
| `sourdough` | invented, from the classifiers work | none, made from a seed | one more comparison |
| `breast-cancer` | Breast Cancer Wisconsin (Diagnostic): 569 samples, 30 measurements of cell nuclei, malignant or benign | CC BY 4.0 | the comparison and the nested validation |
| `three-or-eight` | the 357 threes and eights of Optical Recognition of Handwritten Digits, as 8 by 8 counts | CC BY 4.0 | the comparison, with more features |

The datasets of the village are in metres from the well, and 4,000 new samples from the same recipe and another seed
judge each machine. The two public ones come from the UCI Machine Learning Repository and are part of the scikit-learn
package, so nothing is downloaded. The loader of the classifiers work checks the SHA-256 of each file before reading
it and refuses another file. The licences, the checksums and the citations are in the
[list of datasets](../../../docs/datasets.md#datasets-that-come-with-a-library).

## Results

**The same roads as scikit-learn.** On the calm day `SVC`, our solver of the dual and our descent find a road of 2.85
m, with the same three support vectors for the two that have them, and give the same answer for all the 4,000 new
samples. With kernels, on 427 training and 142 test samples of `breast-cancer`, standardised, $C = 1$ (`run compare`):

| Kernel | Value, ours | Value, `SVC` | Largest difference of $f$ | Support vectors, ours and `SVC` | Right on new ones |
|---|---:|---:|---:|---:|---:|
| linear | 15.21982 | 15.21982 | 1.5e−05 | 30, 30 | 0.958 |
| polynomial, degree 2 | 29.17112 | 29.17112 | 3.9e−06 | 55, 55 | 0.965 |
| polynomial, degree 3 | 21.74390 | 21.74390 | 2.7e−06 | 52, 52 | 0.965 |
| RBF | 44.86446 | 44.86446 | 6.1e−07 | 102, 102 | 0.965 |

The value is what the machine minimises, $`\tfrac12 \lVert w \rVert^2 + C \sum h_i`$ with the hinge losses $h_i$. No
answer for a new sample is different.

**What no line separates.** In the village with a round pond, right on new samples with $C = 1$ (`run kernels`): the
linear machine 0.765, the polynomials of degree 2 and 3 0.911 and 0.925, the RBF 0.924. With 5% of the samples on the
wrong side nobody can do better than 0.95.

**Five lines, three problems.** `SVC` and `LinearSVC` of scikit-learn both fit a linear machine, the second one in two
ways, and each one minimises something else. Each line of the windy morning, valued by each problem (`run problems`;
every column also has $`\tfrac12 \lVert w \rVert^2`$):

| Model | $`C \sum h`$ | $`C \sum h + \tfrac12 b^2`$ | $`C \sum h^2 + \tfrac12 b^2`$ |
|---|---:|---:|---:|
| `LinearSVM` | **14.731** | 17.366 | 29.296 |
| `SVC(kernel="linear")` | **14.730** | 17.360 | 29.287 |
| `LinearSVM(intercept="penalised")` | 15.108 | **16.542** | 22.074 |
| `LinearSVC(loss="hinge")` | 15.108 | **16.542** | 22.074 |
| `LinearSVC()` | 18.561 | 19.012 | **18.456** |

**The two solvers.** On the windy morning the descent needs 10,000 steps to be sure of being within 0.04% of the best
value, and each step costs a product with the data. SMO needs 829 pairs to bring the largest violation of the
conditions to 1e−4, and needs the matrix of the kernel (`run race`).

**Beside the logistic regression**, by nested cross-validation on the 427 samples of the development part of the
[case study of model validation](../model-validation/README.md#the-case-study), with its folds (`run validate`):

| Family | Settings searched | Estimate | Spread over the outer folds |
|---|---:|---:|---:|
| support vector machine, linear | 5 | 0.9718 | 0.014 |
| support vector machine, RBF | 12 | 0.9625 | 0.013 |
| logistic regression, from that study | 6 | **0.9766** | 0.008 |

What the numbers support: on these measurements a bent road is not better than a straight one, and the differences
between the three are about the size of the spreads. The part held out in that study is not read here, because it was
made to be read once.

## Concepts

- **Margin.** With $f(x) = w^\top x + b$ and the edges at $f = -1$ and $f = 1$, the road is $`2 / \lVert w \rVert`$
  wide. The widest one has the shortest $w$.
- **Hinge loss.** $h = \max(0, 1 - y f(x))$: what a sample on the road or on the wrong side pays, at the price $C$. It
  has a corner, so the descent follows a subgradient.
- **Dual.** One multiplier $`0 \le \alpha_i \le C`$ per sample, and $w = \sum_i \alpha_i y_i x_i$. Every allowed
  choice gives a value below that of every line, so the distance between the two says how far the answer can be from
  the best one.
- **Support vectors.** The samples with $\alpha_i > 0$: those on the edges, on the road and on the wrong side. Without
  the others the machine would be the same.
- **Kernel trick.** The dual only needs products of samples. $K(x, z)$ in their place works in another space without
  going there: $\binom{d + p}{p}$ features for the polynomial kernel and infinitely many for the RBF.
- **SMO.** Two multipliers at a time along a parabola with a known summit: $O(n)$ per step, no program for quadratic
  problems, and $O(n^2)$ memory for the kernel.

The derivations, with worked examples, are in
[Support vector machines and kernels](../../notes/support-vector-machines.md).

## Tests

`tests/run-tests.sh` runs three checks: `ruff format --check`, `ruff check` with the rules of `ruff.toml`, and the 62
tests of `tests/` with unittest, each with a sentence that says what it shows, in about 40 seconds:

- `test_objective.py`: the subgradient against finite differences away from the hinge, and its definition on it; the
  best intercept against every corner; the certificate by hand, and four wrong answers that it catches; weak duality;
- `test_kernels.py`: each kernel by hand; the polynomial kernel against its features written out; no negative
  eigenvalues;
- `test_linear.py`: the road by hand; both bounds of the descent around the true value at every step; the two
  treatments of the intercept;
- `test_smo.py`: 60 small problems against their exact value in fractions; the best step along a pair; the dual grows
  at every step and stays within its limits; the conditions on nine datasets with four kernels and three prices; equal
  samples of different classes; the machine trained again with its support vectors alone;
- `test_reference.py`: the road of `SVC` on separable data; four kernels on five datasets; the multipliers; which
  problem each linear class solves;
- `test_cli.py`: each command, the messages for wrong requests, the demo, the charts and the numbers of the page.

```sh
./run self-study/machine-learning/support-vector-machines test
```

## Limitations

- Two classes only. There is no one-against-one or one-against-rest, no regression and no probabilities; the
  [classifiers work](../logistic-and-naive-bayes/README.md) has the calibration that would turn $f$ into one.
- The dual solver keeps the whole matrix of the kernel, so it is for some thousands of samples. It has no shrinking
  and no cache, and in NumPy it is much slower than libsvm.
- The descent gains a digit for ten times more steps. `LinearSVM` stops at 0.1% of the value by default, and says in
  `converged_` whether it got there.
- With the linear kernel and the largest $C$ on samples that no line separates, SMO can need tens of thousands of
  steps. The page stops at 50,000, and says so for the three machines that do not settle.
- The comparison is with the same tolerance on both sides. With repeated samples the multipliers are not unique, and
  only $f$ and the value are compared.
- The page was seen in one browser, Chromium. Its check of the numbers runs each time that it opens.
- The nested validation uses one dataset and one set of folds. It says nothing about which family is better elsewhere.

## Beyond the assignment

- **A page with sliders**, `build/road.html` by `run page`: the road, the support vectors and the numbers for four
  days, four kernels, and each place of $C$ and $\gamma$. It is one file that needs no network; the machines inside
  were fitted by this program, and the page computes $f$ from their support vectors.
- **SMO as the solver of the dual**, with two ways to choose the pair: `run race` counts the steps of each.
- **A certificate with every answer**: the gap between the primal and the dual, and the largest violation of the
  conditions. The descent carries a dual point too, so it knows when to stop.
- **Which problem each class of the library solves**, in one table: `run problems`.
- **Exact answers in fractions** for two small problems: `run hand`, and `run hand --dataset four-corners`.
- **Nested cross-validation** of two families beside the logistic regression: `run validate`.
- **A scripted demo** of eight scenes, each checked: `demo`.

## For other works

The models have `fit`, `predict` and `decision_function`, so they go into the pipelines of
[model validation](../model-validation/README.md):

```python
import sys

sys.path.insert(0, "/work/self-study/machine-learning/support-vector-machines")
from svm import KernelSVM, LinearSVM

# X_train, y_train, X_test: arrays, with any two labels; standardise the features first
model = KernelSVM(C=1.0, kernel="rbf").fit(X_train, y_train)
model.predict(X_test)
model.support_, model.certificate_.gap
```

`svm.objective.certificate` judges the multipliers of any other solver. The
[Titanic competition](../../../machine-learning/titanic-competition/README.md) uses the RBF machine of scikit-learn on
passengers, and [supervised learning](../../../machine-learning/notes/supervised-learning.md#support-vector-machines)
puts the hinge beside the other losses.

## References

- CORTES, C.; VAPNIK, V. Support-vector networks. Machine Learning, 20(3), 273–297, 1995.
- BOSER, B. E.; GUYON, I. M.; VAPNIK, V. N. A training algorithm for optimal margin classifiers. In: Proceedings of
  the Fifth Annual Workshop on Computational Learning Theory. ACM, 144–152, 1992.
- BOYD, S.; VANDENBERGHE, L. Convex Optimization. Cambridge University Press, 2004.
- HASTIE, T.; TIBSHIRANI, R.; FRIEDMAN, J. The Elements of Statistical Learning. 2. ed. Springer, 2009.
- SHALEV-SHWARTZ, S.; SINGER, Y.; SREBRO, N.; COTTER, A. Pegasos: primal estimated sub-gradient solver for SVM.
  Mathematical Programming, 127(1), 3–30, 2011.
- BACH, F. Duality between subgradient and conditional gradient methods. SIAM Journal on Optimization, 25(1), 115–129,
  2015.
- KEERTHI, S. S.; SHEVADE, S. K.; BHATTACHARYYA, C.; MURTHY, K. R. K. Improvements to Platt's SMO algorithm for SVM
  classifier design. Neural Computation, 13(3), 637–649, 2001.
- CHANG, C.-C.; LIN, C.-J. LIBSVM: a library for support vector machines. ACM Transactions on Intelligent Systems and
  Technology, 2(3), 1–27, 2011.
- scikit-learn 1.9.1, the reference models and the public datasets.

Where and when each entry was checked is in the [self-study references](../../../docs/references/self-study.md).
