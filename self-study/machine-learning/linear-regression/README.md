**English** · [Português](README.pt-BR.md)

# Linear regression three ways

Linear regression written from scratch with NumPy and solved three ways: by the normal equation, with the
Cholesky and QR routines of this repository's [linear algebra](../../../mathematics-for-computing/linear-algebra/README.md);
by gradient descent, in batches, mini-batches and single rows, with a learning-rate schedule; and, for the
Lasso, by coordinate descent. Ridge is solved in closed form and by descent. Every solver is set beside
scikit-learn on two invented datasets and on Airfoil Self-Noise, a public one, and the charts show the loss,
the regularisation paths and what feature scaling does to convergence.

| | |
|---|---|
| Area | [Self-study](../../README.md), [classical machine learning](../README.md) |
| Language and tools | Python 3.12 or newer with NumPy; the [linear algebra](../../../mathematics-for-computing/linear-algebra/README.md) of this repository for the factorisations and the eigenvalues; scikit-learn as the reference; matplotlib for the charts; ruff; unittest |
| Runs in | `python` |

Python with NumPy keeps each update one line of array code, and scikit-learn, which minimises the same
objectives, is the reference the tests compare with. This work is the first of the machine learning track;
the next one, [logistic regression and Naive Bayes](../logistic-and-naive-bayes/README.md), moves from
regression to classification with the same gradient descent.

## What it asks

A study of the least-squares line and its penalised versions, reached by the closed form and by iteration,
and checked against a reference library.

- solve least squares by the normal equation, with the linear algebra routines of this repository;
- solve it by batch and by stochastic gradient descent, with a learning-rate schedule, and plot the loss;
- solve Ridge in closed form and by gradient descent, and Lasso by coordinate descent;
- compare the coefficients and the errors with scikit-learn on synthetic data and on a public dataset whose
  licence was checked, fetched by a script that checks a checksum;
- plot the regularisation paths of Ridge and Lasso;
- derive each solution in LaTeX;
- check the gradient against finite differences.

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup).
The public dataset is fetched once, into `data/`, which Git ignores:

```sh
uv run tools/fetch_dataset.py airfoil-self-noise                         # 60 KB from the UCI repository, checksum checked
./run self-study/machine-learning/linear-regression test                 # ruff and the 63 tests
./run self-study/machine-learning/linear-regression run datasets         # the three datasets
./run self-study/machine-learning/linear-regression run compare --dataset airfoil   # every solver against scikit-learn
./run self-study/machine-learning/linear-regression run descent          # J - J* epoch by epoch, three batch sizes
./run self-study/machine-learning/linear-regression run path --kind lasso   # the Lasso path of the pumpkin fair
./run self-study/machine-learning/linear-regression run scaling          # raw, min-max and standardised features
./run self-study/machine-learning/linear-regression run timing           # the time of each batch size
./run self-study/machine-learning/linear-regression run plot             # seven SVG charts in build/plots
./run self-study/machine-learning/linear-regression demo                 # seven scenes, each checked
./run self-study/machine-learning/linear-regression shell                # a shell in the python image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. `--seed` changes the split, `--ridge-alpha`
and `--lasso-alpha` the penalties of `compare`, and `descent` takes `--batch`, `--schedule`
(`constant`, `inverse` or `exponential`), `--eta0`, `--decay` and `--epochs`. `--no-color` (before the command)
or the `NO_COLOR` variable turns the colours off, and `python -m regression --help` lists the options.
Without the fetched file, everything works on the invented data; the commands on `airfoil` say how to fetch
it, the tests on it are skipped, and the demo skips its scene.

### Natively

The work imports `linear_algebra` from `mathematics-for-computing/linear-algebra`, so that folder goes on
`PYTHONPATH`; the `work.toml` does the same in the container.

| System | Requirements | Commands, from this folder |
|---|---|---|
| Linux | Python 3.12 or newer; `pip install numpy scikit-learn matplotlib`; ruff for the format and lint checks | `export PYTHONPATH=../../../mathematics-for-computing/linear-algebra`, then `python3 -m regression compare`, `python3 -m regression demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | the same | the same |
| Windows | the same, in PowerShell | `$env:PYTHONPATH = "..\..\..\mathematics-for-computing\linear-algebra"`, then `python -m regression compare`, `python -m regression demo`, `python -m unittest discover -s tests -v` |

The whole test ran in the container (Python 3.14.10, NumPy 2.5.5, scikit-learn 1.9.1, matplotlib 3.11.2,
ruff of the image). Nothing was run natively on Linux, macOS or Windows: the Python of the Windows machine
has none of these libraries.

### Example

```text
$ ./run self-study/machine-learning/linear-regression run compare --dataset airfoil
airfoil: 1127 training and 376 test rows (seed 2026), standardised; ridge alpha 10, lasso alpha 1
solver                        reference           coef gap  test RMSE   sklearn      R2  updates       ms
normal equation, Cholesky     LinearRegression     3.0e-15     4.7615    4.7615  0.5178        -      0.4
normal equation, QR           LinearRegression     2.2e-15     4.7615    4.7615  0.5178        -    292.7
batch gradient descent        LinearRegression     1.1e-10     4.7615    4.7615  0.5178      257    108.0
mini-batch descent, 32        LinearRegression     5.3e-03     4.7626    4.7615  0.5175    10800    494.7
stochastic descent            LinearRegression     2.7e-03     4.7623    4.7615  0.5176   112700   3469.5
ridge, Cholesky               Ridge                1.1e-16     4.7614    4.7614  0.5178        -      0.4
ridge, QR of [X; sqrt(a) I]   Ridge                3.0e-15     4.7614    4.7614  0.5178        -    130.8
ridge, gradient descent       Ridge                1.0e-10     4.7614    4.7614  0.5178      245     24.5
lasso, coordinate descent     Lasso                1.5e-12     5.4567    5.4567  0.3666       12      1.1

coef gap: max |w - w_sklearn| / max |w_sklearn|. Green when within the tolerance of its kind:
1e-8 for a closed form and coordinate descent, 1e-6 for batch descent, 1e-2 for the stochastic ones
(100 epochs with one row, 300 with 32, inverse-time schedule and Polyak-Ruppert averaging).
Lasso set 1 of 5 coefficients to exactly 0.
```

The closed forms agree with scikit-learn to rounding, batch descent to $10^{-10}$, and coordinate descent to
$10^{-12}$; the stochastic solvers stop within a few thousandths, and their test error differs in the fourth
digit. The times in the last column change from run to run. The QR rows are slow because the QR of the
linear algebra work builds the full $n \times n$ matrix $Q$ before keeping its first columns.

The demo tells a story with invented data before it reaches the real one: the Gelato Galactico cart wants to
know how many cones it will sell on the beach of Vila Sossego, and whether the seagulls on the sand matter;
the Vila Sossego pumpkin fair measures twelve things about each pumpkin, of which four are facts and eight
are folklore (songs sung to it, gnomes in the patch, full moons seen), and Lasso finds out which.

## Data

| Dataset | What it is | Licence |
|---|---|---|
| `ice-cream` | invented: 200 days of the Gelato Galactico cart; temperature, hours of sun, price of a cone, distance from the water and seagulls on the sand against the cones sold | none, made from a seed |
| `pumpkin-fair` | invented: 120 pumpkins and twelve measurements, four of which set the weight; water and rain are correlated | none, made from a seed |
| `airfoil` | Airfoil Self-Noise: 1503 wind-tunnel measurements of blade sections; frequency, angle of attack, chord length, free-stream velocity and suction-side displacement thickness against the scaled sound pressure level in dB | CC BY 4.0 |

Airfoil Self-Noise comes from the UCI Machine Learning Repository. It is registered in `datasets.toml` as
`airfoil-self-noise`, and `tools/fetch_dataset.py` downloads the zip of the UCI page and checks its SHA-256;
`regression/data.py` checks the zip and the data file inside it again before reading. Its licence and
citation are in the [list of datasets](../../../docs/datasets.md). The invented datasets have known
coefficients, so the tests can say which features Lasso should keep.

## Concepts

- **Least squares.** $\min \lVert Xw + b\mathbf 1 - y\rVert^2$. Centring gives $b = \bar y - \bar x^\top w$,
  and $w$ solves the normal equations $X_c^\top X_c w = X_c^\top y_c$: by Cholesky, $X_c^\top X_c = LL^\top$, or
  by QR, $X_c = QR$ and $Rw = Q^\top y_c$, which keeps $\kappa(X)$ instead of $\kappa(X)^2$.
- **Ridge.** $\min \lVert Xw + b\mathbf 1 - y\rVert^2 + \alpha\lVert w\rVert^2$, solved by
  $(X_c^\top X_c + \alpha I)w = X_c^\top y_c$ or as the least squares of $`[X_c; \sqrt\alpha\, I]\,w \approx [y_c; 0]`$.
- **Gradient descent.** On $J = \frac{1}{2n}\lVert r\rVert^2 + \frac{\alpha}{2n}\lVert w\rVert^2$, with
  $\nabla_w J = \frac1n X^\top r + \frac{\alpha}{n}w$ and $\partial J/\partial b = \bar r$. The step $1/L$, with
  $L$ the largest eigenvalue of the Hessian by the power method, never raises $J$; the error shrinks by
  about $1 - 1/\kappa$ per step.
- **Mini-batches and schedules.** A batch of $m$ rows gives an unbiased, noisy gradient. The rate
  $\eta_0/(1 + t/\tau)$ meets the conditions of Robbins and Monro, and averaging the iterates (Polyak and
  Juditsky) removes most of the noise that is left.
- **Lasso.** $\min \frac{1}{2n}\lVert y_c - X_c w\rVert^2 + \alpha\lVert w\rVert_1$, by coordinate descent with
  the soft threshold $w_j = S(\rho_j, \alpha)/z_j$, stopped by the duality gap. Every coefficient is zero from
  $\alpha_{\max} = \lVert X_c^\top y_c\rVert_\infty / n$ up.
- **Paths.** Ridge shrinks every coefficient smoothly; Lasso lets features in one by one as $\alpha$ falls.

The full explanation, with the derivations and examples worked by hand, is in
[Linear regression three ways](../../notes/linear-regression.md).

## Tests

`tests/run-tests.sh` runs three checks: `ruff format --check`, `ruff check` with the rules of `ruff.toml`,
and the 63 tests of `tests/` with unittest, each named after what it shows:

- `test_closed_form.py`: a line through three points and a fit of four points worked by hand; the residual
  orthogonal to every column; QR surviving two columns that differ by $10^{-9}$ where Cholesky breaks; Ridge
  of one feature by hand, the two Ridge methods agreeing, the intercept not penalised, the path shrinking;
- `test_descent.py`: the gradient against central differences, plain, with Ridge and on a mini-batch; the
  loss by hand; the mean of the mini-batch gradients equal to the full gradient; $L$ against the eigenvalues
  of NumPy; the schedules; the loss never rising with step $1/L$, a step of $2.5/L$ diverging; batch descent
  reaching the normal equation; averaged stochastic descent getting close; the seed fixing the run;
- `test_lasso.py`: the soft threshold; one feature by hand; $\alpha_{\max}$; the optimality conditions; the
  duality gap; no small move lowering the objective; orthogonal columns giving the soft threshold of least
  squares; warm starts equal to cold runs;
- `test_reference.py`: the comparison with scikit-learn on random problems of several shapes and seeds
  (`LinearRegression`, `Ridge` with three penalties and both methods, `Lasso` with the same zeros,
  `lasso_path`, descent on standardised data), and the rows of `compare` on the three datasets;
- `test_cli.py`: the datasets, the split and the scalers, the messages for a missing or a different airfoil
  file, each command from end to end, the messages for wrong requests, the charts and the demo.

```sh
./run self-study/machine-learning/linear-regression test
```

## Limitations

- Stochastic descent is a Python loop with one NumPy call per update: 100 epochs over the 1127 training rows
  of `airfoil` take about 3 seconds, and the whole test about 35 seconds in the container.
- The stochastic solvers agree with scikit-learn to about $10^{-3}$ of the largest coefficient, not to
  rounding; the tests allow $10^{-2}$.
- The QR route goes through the linear algebra work, which forms the full $Q$; it is exact but slow for
  thousands of rows.
- One target at a time, no sample weights, no Elastic Net and no cross-validation: each result comes from one
  split, chosen by `--seed`, and the penalties are given, not tuned.
- Lasso is solved only by coordinate descent; Ridge and least squares are not solved by it.
- The timings of `timing` come from one run each and change with the machine.
- The charts are files, not an interactive view.

## Beyond the assignment

- **Feature scaling and convergence**, with the condition number of the Hessian under three scalings found
  by the power method and inverse iteration of the linear algebra work: `run scaling` and
  `scaling-airfoil.svg`.
- **Mini-batch descent with a timing comparison** of batch sizes 1, 8, 32, 128 and all: `run timing`.
- **Polyak-Ruppert averaging** for the stochastic solvers, and three learning-rate schedules.
- **Ridge two ways in closed form**, by Cholesky and by QR of the augmented system.
- **The duality gap** as the stopping test of Lasso, and Lasso paths with warm starts.
- **A scripted demo** of seven scenes, each checked: `demo`.

## For other works

The solvers do not depend on the interface. Another work of this repository can put this folder and the
linear algebra on its path; inside a container of `./run`, the repository is at `/work`:

```python
import sys

sys.path[:0] = [
    "/work/self-study/machine-learning/linear-regression",
    "/work/mathematics-for-computing/linear-algebra",
]
from regression import descend, lasso, normal_equation, ridge

model = normal_equation(X, y, "qr")  # or ridge(X, y, alpha), lasso(X, y, alpha).model
model.coef_, model.intercept_, model.predict(X_new)
```

[Model validation](../model-validation/README.md) fits its polynomials this way, and shows the bias and the variance
of least squares and Ridge. [Time series](../time-series/README.md) forecasts with a line on past values.

## References

- HASTIE, T.; TIBSHIRANI, R.; FRIEDMAN, J. The Elements of Statistical Learning. 2. ed. Springer, 2009.
- BISHOP, C. M. Pattern Recognition and Machine Learning. Springer, 2006.
- MURPHY, K. P. Machine Learning: A Probabilistic Perspective. MIT Press, 2012.
- BOYD, S.; VANDENBERGHE, L. Convex Optimization. Cambridge University Press, 2004.
- HOERL, A. E.; KENNARD, R. W. Ridge regression: biased estimation for nonorthogonal problems.
  Technometrics, 12(1), 55–67, 1970.
- TIBSHIRANI, R. Regression shrinkage and selection via the lasso. Journal of the Royal Statistical Society,
  Series B, 58(1), 267–288, 1996.
- FRIEDMAN, J.; HASTIE, T.; TIBSHIRANI, R. Regularization paths for generalized linear models via coordinate
  descent. Journal of Statistical Software, 33(1), 2010.
- ROBBINS, H.; MONRO, S. A stochastic approximation method. The Annals of Mathematical Statistics, 22(3),
  400–407, 1951.
- POLYAK, B. T.; JUDITSKY, A. B. Acceleration of stochastic approximation by averaging. SIAM Journal on
  Control and Optimization, 30(4), 838–855, 1992.
- scikit-learn 1.9.1, the reference models.

Where and when each entry was checked is in the [self-study references](../../../docs/references/self-study.md).
