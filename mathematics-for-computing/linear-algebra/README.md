**English** · [Português](README.pt-BR.md)

# Computational linear algebra

Gaussian elimination, LU, QR, Cholesky, least squares and eigenvalues by the power method, written from
scratch in Python on NumPy arrays and compared with NumPy at every step. A terminal tool solves the systems
of the `examples/` folder, prints the elimination stage by stage, shows how conditioning eats digits, and
times the code against LAPACK; the package `linear_algebra` is built to be imported by other works.

| | |
|---|---|
| Area | [Mathematics for computing](../README.md) |
| Language and tools | Python 3.12 or newer with NumPy; SciPy and matplotlib for one reference test and the charts; ruff; unittest |
| Runs in | `python` |

NumPy holds the arrays and does the vector arithmetic (slices, `@`, `outer`); every algorithm that
`numpy.linalg` offers for these problems is written here instead, and `numpy.linalg` serves only as the
reference the tests and the tool compare with. Python with NumPy keeps each algorithm short enough to read
next to its formula, and it is the language of the machine-learning works meant to import this package.

## What it asks

Implementations, from scratch, of the classic direct and iterative methods of numerical linear algebra,
each checked against a reference library.

- Gaussian elimination with partial pivoting, followed by back substitution;
- an LU factorisation with pivoting, used to solve systems and to compute determinants and inverses;
- least squares by the normal equations and by a QR factorisation;
- the dominant eigenvalue and its eigenvector by the power method;
- a comparison of every result with NumPy on random matrices, with the error reported;
- the effect of conditioning, shown on an ill-conditioned matrix;
- each method explained with its formulas.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run mathematics-for-computing/linear-algebra test                                          # ruff and the 103 tests
./run mathematics-for-computing/linear-algebra run solve examples/potion-shop.txt --steps     # the elimination, stage by stage
./run mathematics-for-computing/linear-algebra run lu examples/goblin-vault.txt              # P A = L U, det A and A^-1
./run mathematics-for-computing/linear-algebra run fit examples/snail-race.txt --degree 1    # a line by least squares
./run mathematics-for-computing/linear-algebra run eigen examples/cat-gossip.txt             # the power method
./run mathematics-for-computing/linear-algebra run eigen examples/dragon-measurements.txt --count 3   # deflation
./run mathematics-for-computing/linear-algebra run eigen examples/dragon-measurements.txt --shift 1.3 # inverse iteration
./run mathematics-for-computing/linear-algebra run conditioning --plot build/plots            # Hilbert and Lauchli matrices
./run mathematics-for-computing/linear-algebra run compare                                    # every routine against NumPy
./run mathematics-for-computing/linear-algebra run timing --plot build/plots                  # seconds against NumPy as n grows
./run mathematics-for-computing/linear-algebra demo                                           # nine scenes, each checked
./run mathematics-for-computing/linear-algebra shell                                          # a shell in the python image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. `solve` also takes `--method lu` and
`--no-pivoting`; `--no-color` (before the command) or the `NO_COLOR` variable turns the colours off, and
`python -m linear_algebra --help` lists the options. The charts are written to `build/plots/` inside the
work.

A matrix file has one row per line, numbers separated by spaces, and the right side after a `|`; the comment
lines at the top describe it:

```text
# Madame Grizelda's potion shop brewed sleeping, giggling and levitation potions this week.
0 1 4 | 13    # dragon pepper
2 1 3 | 19    # moonwort
1 3 1 | 21    # toadstool
```

### Natively

| System | Requirements | Commands, from this folder |
|---|---|---|
| Linux | Python 3.12 or newer and `pip install numpy`; `scipy` for `tests/test_reference.py`, `matplotlib` for `--plot`, ruff for the format and lint checks | `python3 -m linear_algebra demo`, `python3 -m linear_algebra solve examples/potion-shop.txt --steps`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | the same | the same |
| Windows | the same, in PowerShell | `python -m linear_algebra demo` and `python -m unittest discover -s tests -v` |

Everything was run in the container only (Python 3.14.10, NumPy 2.5.5, SciPy 1.18.1, matplotlib 3.11.2,
ruff 0.17.6); the native commands were not tried on Linux, macOS or Windows.

### Using it from another work

Put this folder on the Python path and import from `linear_algebra`. A work elsewhere in the repository can
do it in its `work.toml`, since the repository is mounted at `/work` in the container:

```toml
test = "PYTHONPATH=/work/mathematics-for-computing/linear-algebra python -m unittest discover -s tests"
```

```python
from linear_algebra import lstsq_qr, lstsq_normal, cholesky_solve, symmetric_eigenpairs

# regression coefficients, without forming X^T X
beta = lstsq_qr(X, y)
# the first two principal components
components = symmetric_eigenpairs(covariance, 2)
```

| Function | What it returns |
|---|---|
| `gaussian_elimination(A, b, pivoting="partial", trace=None)` | x with A x = b; `trace` collects each stage |
| `lu_decompose(A)` | an `LU` with `lower`, `upper`, `perm`, `permutation`, `solve(b)`, `determinant()`, `inverse()` |
| `solve(A, b)`, `determinant(A)`, `inverse(A)` | the same, through LU; `b` may hold several right sides as columns |
| `qr_decompose(A, mode="reduced")` | a `QR` with `q` and `r`, by Householder reflections |
| `cholesky(A)`, `cholesky_solve(L, b)` | L with A = L L^T, and the solve that uses it |
| `lstsq_normal(A, b)`, `lstsq_qr(A, b)` | the least-squares x, by the normal equations or by QR |
| `vandermonde(t, d)`, `fit_polynomial(t, y, d)`, `evaluate_polynomial(c, t)` | polynomial fits, coefficients lowest first |
| `power_method(A)`, `inverse_iteration(A, shift)` | an `EigenPair` with `value`, `vector`, `iterations`, `residual`, `history` |
| `symmetric_eigenpairs(A, k)` | the k eigenpairs of largest \|lambda\| of a symmetric matrix, by deflation |
| `condition_number(A, norm="1")`, `norm_1`, `norm_inf`, `hilbert(n)`, `lauchli(e)` | conditioning tools |

Every routine works on a float64 copy of its input and raises a `LinearAlgebraError` (a `ValueError`) that
says what was wrong: `SingularMatrixError`, `NotPositiveDefiniteError`, `RankDeficientError`,
`NotConvergedError` (which carries the last estimate) or `ShapeError`.

[Linear regression three ways](../../self-study/machine-learning/linear-regression/README.md) imports it this
way: `lstsq_normal` and `lstsq_qr` for the normal equation, `cholesky` and `cholesky_solve` for Ridge,
`power_method` for the step of gradient descent and `inverse_iteration` for the condition number.
[k-means, PCA and Gaussian mixtures](../../self-study/machine-learning/clustering-and-mixtures/README.md) takes
`symmetric_eigenpairs` for the principal components, `qr_decompose` for its SVD and `cholesky` for the densities.
[Numerical methods](../numerical-methods/README.md) solves systems by Gauss-Seidel and checks them with `solve`, recognises
positive definite matrices with `cholesky`, and reads the same matrix files.
[Parallel programs and their speedup](../../distributed-systems/parallel-speedup/README.md) multiplies matrices with threads and
with processes, and shows what the order of the loops does to the time.

### Example

```text
$ ./run mathematics-for-computing/linear-algebra run lu examples/goblin-vault.txt
...
P A = L U, with 2 row swaps; the rows of A in the order 4 2 1 3
L
   1.0000  0.0000  0.0000  0.0000
   0.5000  1.0000  0.0000  0.0000
   0.2500  0.5000  1.0000  0.0000
  -0.7500 -0.0714 -0.8857  1.0000
U
   4.0000  1.0000  0.0000 -2.0000
   0.0000  3.5000  3.0000  2.0000
   0.0000  0.0000 -2.5000  3.5000
   0.0000  0.0000  0.0000  6.7429

det A = (-1)^2 * (product of the diagonal of U) = -236.000000
...
ok  L U against P A: below 1e-12
ok  determinant against numpy.linalg.det: below 1e-12
ok  inverse against numpy.linalg.inv: below 1e-12
ok  A A^-1 against I: below 1e-12
kappa_1(A) = 11.6: up to about 1.1 of the 16 significant digits can be lost.
```

The examples are invented: Madame Grizelda's potions, the key matrix of a goblin vault, two surveyors on a
wobbly bridge, Sir Slimesalot the racing snail, the gossip of four cats and the measurements of the dragons
of the Smoky Valley. The demo plays them all, and checks each scene against NumPy or a known answer.

## Concepts

- **Gaussian elimination.** Row operations $R_i \leftarrow R_i - m_{ik} R_k$ with
  $m_{ik} = a_{ik}/a_{kk}$ turn $[A \mid b]$ into an upper triangular system, solved from the last row up.
  Partial pivoting swaps in the row with the largest $|a_{ik}|$, so $|m_{ik}| \le 1$. It costs about
  $\tfrac{2}{3} n^3$ operations.
- **LU.** Keeping the multipliers gives $PA = LU$; then $Ax = b$ is $Ly = Pb$ and $Ux = y$, at $O(n^2)$ per
  right side, $\det A = (-1)^s \prod u_{ii}$, and $A^{-1}$ comes from the $n$ columns of $I$.
- **Conditioning.** $\kappa(A) = \lVert A \rVert \lVert A^{-1} \rVert$ bounds how much a relative change in
  $b$ is amplified in $x$; a backward stable solver loses about $\log_{10} \kappa$ digits.
- **Least squares.** The normal equations $A^\top A x = A^\top b$, solved by Cholesky, square the condition
  number; $A = QR$ by Householder reflections gives $Rx = Q^\top b$ without that loss.
- **Power method.** $x_{k+1} = Ax_k / \lVert Ax_k \rVert$ converges to the dominant eigenvector at the rate
  $|\lambda_2/\lambda_1|$; inverse iteration applies it to $(A - sI)^{-1}$, and deflation
  $A - \lambda_1 v_1 v_1^\top$ uncovers the next eigenpair of a symmetric matrix.

The full explanation, with worked examples, is in [Linear algebra on a computer](../notes/linear-algebra.md).

## Tests

`tests/run-tests.sh` runs three checks: `ruff format --check`, `ruff check` with the rules of `ruff.toml`,
and the 103 tests of `tests/` with unittest, each named after what it shows:

- `test_elimination.py`: the substitutions, integer systems against Gauss-Jordan in exact fractions, several
  right sides, the $10^{-20}$ pivot that ruins elimination without swaps, singular matrices, the trace and
  multipliers within $[-1, 1]$;
- `test_lu.py`: the factors of the vault key, determinants against the Leibniz formula in integers, the
  sign of each swap, a cofactor of the inverse, and singular matrices;
- `test_least_squares.py`: the Householder reflection, $QR$ in both forms, Cholesky, exact lines, the
  residual orthogonal to the columns, the closed form of a line fit, the Läuchli matrix and dependent columns;
- `test_eigen.py`: diagonal and $2 \times 2$ matrices, the column-stochastic gossip matrix, the error ratio
  $(\lambda_2/\lambda_1)^2$ for a symmetric matrix, eigenvalues of equal size that never converge, inverse
  iteration on an exact eigenvalue, and deflation;
- `test_conditioning.py`: the norms, the condition numbers of the Hilbert matrices against their exact
  integer inverses, and the errors of the Hilbert experiment below $n \kappa \varepsilon$;
- `test_properties.py`: on 50 to 200 random matrices of random sizes per property, $PA = LU$ with $|l_{ij}| \le 1$,
  $Q^\top Q = I$ and $QR = A$, a small residual, $\det(AB) = \det A \det B$, $(A^{-1})^{-1} = A$,
  $A^\top(b - Ax) = 0$, $LL^\top = A$, $Av = \lambda v$ and inverse iteration finding the eigenvalue nearest the
  shift;
- `test_reference.py`: every routine against `numpy.linalg` (`solve`, `det`, `inv`, `qr`, `lstsq`,
  `cholesky`, `eigh`, `eigvals`, `cond`) and `polyfit` on seeded matrices of sizes 1 to 40, and the LU factors
  against `scipy.linalg.lu`;
- `test_matrix_file.py`: the file format and each message for a file that does not follow it;
- `test_cli.py`: the interface from end to end, five reports against `tests/expected/`, the messages for
  wrong input, the charts, the demo, and output in ASCII only.

```sh
./run mathematics-for-computing/linear-algebra test
```

## Limitations

- Dense matrices only, held in memory; no sparse or banded storage, and no complex numbers.
- The power method finds real eigenvalues; when the two largest have the same size (such as $2$ and $-2$, or a
  complex pair) it does not converge and says so. Deflation is for symmetric matrices only, and the full
  set of eigenvalues (the QR algorithm, the SVD) is not here.
- A matrix is called singular only when a pivot is exactly zero, as LAPACK does; a nearly singular matrix is
  solved, and the tool warns through its condition number instead.
- Least squares needs independent columns: QR refuses a rank-deficient matrix instead of returning the
  minimum-norm solution that `numpy.linalg.lstsq` gives.
- The condition number comes from $A^{-1}$, which costs $O(n^3)$, where LAPACK estimates it in $O(n^2)$.
- The code is Python loops over NumPy rows: in one run with $n = 400$, the LU of this package took about 27 times as long
  as `numpy.linalg.solve` on one BLAS thread, and elimination row by row about 180 times.

## Beyond the assignment

- **The elimination stage by stage**, with each swap and row operation:
  `./run ... run solve examples/potion-shop.txt --steps`.
- **Inverse iteration and deflation** for the eigenvalue nearest a shift and for several eigenpairs, the
  latter ready for principal components: `run eigen examples/dragon-measurements.txt --count 3`.
- **Cholesky**, which the normal equations use, and the **Läuchli matrix**, where they break down and QR does
  not: `run conditioning`.
- **Timing against NumPy** as $n$ grows, with all three solvers on one BLAS thread, and an SVG chart:
  `run timing --plot build/plots`.
- **Polynomial fits** of any degree, with the residuals: `run fit examples/snail-race.txt --degree 2`.
- **A scripted demo** of nine scenes, each checked: `./run ... demo`.

## References

- TREFETHEN, L. N.; BAU, D. Numerical Linear Algebra. SIAM, 1997.
- GOLUB, G. H.; VAN LOAN, C. F. Matrix Computations. 4. ed. Johns Hopkins University Press, 2013.
- HIGHAM, N. J. Accuracy and Stability of Numerical Algorithms. 2. ed. SIAM, 2002.
- ANTON, H.; RORRES, C. Álgebra linear com aplicações. 8. ed. Bookman, 2001.
- HOUSEHOLDER, A. S. Unitary Triangularization of a Nonsymmetric Matrix. Journal of the ACM, 5(4), 339–342,
  1958.
- VON MISES, R.; POLLACZEK-GEIRINGER, H. Praktische Verfahren der Gleichungsauflösung. ZAMM, 9(1), 58–77, 1929.
- LÄUCHLI, P. Jordan-Elimination und Ausgleichung nach kleinsten Quadraten. Numerische Mathematik, 3(1),
  226–240, 1961.

Where and when each entry was checked is in the
[mathematics for computing references](../../docs/references/mathematics-for-computing.md).
