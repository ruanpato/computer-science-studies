**English** · [Português](README.pt-BR.md)

# Numerical methods

Root finding, Gauss-Seidel, polynomial interpolation, numerical integration and initial value problems, written
from scratch in Python. The order of convergence of each method is measured and compared with the theoretical
one, the charts show where rounding takes over, and each way a method can fail is an error with its own message.
A terminal tool works on typed formulas and matrix files, and checks itself against SciPy.

| | |
|---|---|
| Area | [Mathematics for computing](../README.md) |
| Language and tools | Python 3.12 or newer with NumPy; the [linear algebra](../linear-algebra/README.md) of this repository for the direct solutions and the matrix files; SciPy as the reference; matplotlib for the charts; ruff; unittest |
| Runs in | `python` |

Python with NumPy keeps each method as short as its formula, and it is the language of the neighbouring works.
NumPy holds the arrays and gives the elementary functions, in 16, 32 and 64 bits; the standard library gives the
decimals of 600 digits in which the order of Newton's method is measured. SciPy has a routine for each of these
methods, and here it only checks them.

## What it asks

Implementations of the classic methods of numerical calculus, each with plots of how it behaves.

- bisection and Newton's method, with the error in each iteration;
- Gauss-Seidel for linear systems, with a check of convergence;
- polynomial interpolation in the Lagrange form and in the Newton form;
- the composite trapezoid and Simpson rules;
- Euler and the fourth-order Runge-Kutta method for initial value problems;
- the order of convergence of each method, measured and compared with theory;
- each method explained with its formulas, next to the plots.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run mathematics-for-computing/numerical-methods test                                        # ruff and the 141 tests
./run mathematics-for-computing/numerical-methods demo                                        # nine scenes, each checked
./run mathematics-for-computing/numerical-methods run root "x**3 - 3*x**2 + 1" --bracket 0 1  # bisection
./run mathematics-for-computing/numerical-methods run root "cos(x) - x" --start 1             # Newton, with an exact derivative
./run mathematics-for-computing/numerical-methods run root "x**2 - 2" --method secant --start 1 2
./run mathematics-for-computing/numerical-methods run root "x**3 - 3*x**2 + 1" --start 0.15 --plot build/plots   # and its tangents
./run mathematics-for-computing/numerical-methods run solve examples/soup-swap.txt            # Gauss-Seidel, sweep by sweep
./run mathematics-for-computing/numerical-methods run interpolate "1/(1 + 25*x**2)" -1 1 --nodes 13 --kind chebyshev
./run mathematics-for-computing/numerical-methods run integrate "sin(x)" 0 pi                 # both rules as the panels double
./run mathematics-for-computing/numerical-methods run ode "-2*t*y" --to 2 --exact "exp(-t**2)"   # y' = f(t, y)
./run mathematics-for-computing/numerical-methods run ode rumour                              # or cuckoo, or thermostat
./run mathematics-for-computing/numerical-methods run orders                                  # every order, and where rounding takes over
./run mathematics-for-computing/numerical-methods run stiff                                   # the longest stable step
./run mathematics-for-computing/numerical-methods run compare                                 # every routine against SciPy
./run mathematics-for-computing/numerical-methods run plot                                    # eight SVG charts in build/plots
./run mathematics-for-computing/numerical-methods shell                                       # a shell in the python image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. Formulas are typed as in Python, between quotes,
with `pi`, `e`, `sin`, `cos`, `tan`, `atan`, `exp`, `log`, `sqrt`, `sinh`, `cosh`, `tanh` and `abs`; they are
read by a small parser and never run as Python. Numbers may be formulas too, such as `pi/2`. `--no-color`
(before the command) or the `NO_COLOR` variable turns the colours off, and `--help` after a command lists its
options. A matrix file has one row per line and the right side after a `|`, as in the
[linear algebra work](../linear-algebra/README.md#how-to-run).

### Natively

The work imports `linear_algebra` from the folder next to it, so that folder goes on `PYTHONPATH`; the
`work.toml` does the same in the container.

| System | Requirements | Commands, from this folder |
|---|---|---|
| Linux | Python 3.12 or newer; `pip install numpy scipy matplotlib`; ruff for the format and lint checks | `export PYTHONPATH=../linear-algebra`, then `python3 -m numerical_methods demo`, `python3 -m numerical_methods orders`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | the same | the same |
| Windows | the same, in PowerShell | `$env:PYTHONPATH = "..\linear-algebra"`, then `python -m numerical_methods demo`, `python -m unittest discover -s tests -v` |

Everything was run in the container only (Python 3.14.10, NumPy 2.5.5, SciPy 1.18.1, matplotlib 3.11.2, ruff
0.17.6); the native commands were not tried on Linux, macOS or Windows.

### Example

```text
$ ./run mathematics-for-computing/numerical-methods run orders
method          problem                        theory  measured
bisection       the depth of the duck   rate   0.5000    0.5028  ok
newton          the depth of the duck   order  2.0000    2.0000  ok
secant          the depth of the duck   order  1.6180    1.6180  ok
newton          a double root           rate   0.5000    0.5000  ok
gauss-seidel    4 llama stalls          rate   0.6545    0.6545  ok
gauss-seidel    8 llama stalls          rate   0.8830    0.8830  ok
gauss-seidel    16 llama stalls         rate   0.9662    0.9662  ok
interpolation   exp, 2 nodes on [0, h]  order  2.0000    2.0341  ok
...
trapezoid       exp over [0, 1]         order  2.0000    2.0000  ok
simpson         exp over [0, 1]         order  4.0000    3.9993  ok
trapezoid       sqrt over [0, 1]        order  1.5000    1.4979  ok
simpson         sqrt over [0, 1]        order  1.5000    1.5000  ok
euler           the rumour              order  1.0000    0.9987  ok
...
rk4             the cuckoo              order  4.0000    3.9989  ok
dormand-prince  the rumour              order  5.0000    5.0716  ok
...
Where rounding takes over from the error of the method:
                              from  error there  error at the end
trapezoid, 32 bits     2048 panels      3.7e-08           3.7e-08
simpson, 32 bits         16 panels      1.6e-07           8.3e-08
simpson, 64 bits       4096 panels            0                 0
euler, 16 bits           256 steps      6.7e-03           1.4e-01
rk4, 32 bits             128 steps      9.2e-08           1.1e-06
rk4, 64 bits            8192 steps      3.2e-15           3.0e-15
exp, equispaced nodes     14 nodes      7.5e-14           4.5e-01
exp, chebyshev nodes      14 nodes      4.0e-15           5.3e-15
```

The problems are invented and have answers in closed form: how deep a rubber duck floats, six llamas sleeping in
a row of stalls, three cooks who swap soup, two stubborn goats for whom Gauss-Seidel diverges, a rumour among
capybaras, a cuckoo on a spring and a nervous thermostat.

### The charts

`run plot` writes them to `build/plots/`, with the formula of each method typeset in the title;
`run plot ode stiff` draws only some. A ring marks where rounding takes over, and an error of exactly 0 is drawn
at $5 \times 10^{-17}$.

| Chart | What it shows |
|---|---|
| `roots` | the error in each iteration of bisection, the secant method and Newton, and Newton on a double root |
| `gauss-seidel` | the error per sweep for 4, 8 and 16 llamas, on the lines $\rho(T)^k$ |
| `interpolation` | the largest error as the nodes grow in number, for Runge's function and for the exponential |
| `runge` | the polynomial of degree 12 that oscillates, and the one through Chebyshev nodes |
| `quadrature` | the error of both rules in 32 and 64 bits |
| `ode` | the error of Euler in 16 and 64 bits and of Runge-Kutta in 32 and 64 |
| `stiff` | the error of the thermostat against the number of steps, and Euler on both sides of the limit |
| `descent` | the loss of a regression under gradient descent, with four learning rates |

### Using it from another work

Put this folder and the linear algebra on the Python path. Inside a container of `./run` the repository is at
`/work`:

```toml
run = "PYTHONPATH=/work/mathematics-for-computing/numerical-methods:/work/mathematics-for-computing/linear-algebra python -m my_work"
```

| Function | What it returns |
|---|---|
| `bisection(f, a, b)`, `newton(f, derivative, x0)`, `secant(f, x0, x1)` | a `Root` with `root`, `residual` and every `Step`; they also run on `decimal.Decimal` |
| `gauss_seidel(A, b, x0=None, tol=1e-12)` | the `Sweeps`: `x`, the iterates in `history` and the `residuals` |
| `convergence(A)`, `dominant_order(A)`, `spectral_radius(M)` | what the matrix says about Gauss-Seidel, and the order of rows that makes it dominant |
| `lagrange(x, y, t)`, `newton_polynomial(x, y)`, `divided_differences(x, y)` | the values at `t`, a polynomial to call and to extend with `add`, the table |
| `equispaced(a, b, n)`, `chebyshev(a, b, n)`, `lebesgue_constant(x, t)` | nodes, and how much they amplify errors |
| `trapezoid(f, a, b, panels)`, `simpson(f, a, b, panels)` | the integral, in the precision of `dtype` |
| `euler`, `rk4`: `(f, t0, y0, t1, steps)`; `adaptive(f, t0, y0, t1, rtol, atol)` | a `Trajectory` with `t` and `y`, for a number or a vector |

Every refusal is a `NumericalError` (a `ValueError`): `NoSignChangeError`, `NotARootError`,
`ZeroDerivativeError`, `CycleError`, `DivergedError`, `NotConvergedError` (which carries where it stopped),
`ZeroDiagonalError`, `RepeatedNodeError`, `UndefinedValueError` or `InvalidInputError`.

## Concepts

- **Order of convergence.** An error $C h^p$ divides by $2^p$ when the step halves; an iteration with
  $|e_{k+1}| \approx C|e_k|^p$ multiplies its digits by $p$, or, with $p = 1$, adds the same number each time.
  Rounding puts a floor under both.
- **Roots.** Bisection halves an interval where the sign changes: rate $1/2$, and no surprises. Newton,
  $x_{k+1} = x_k - f(x_k)/f'(x_k)$, has order 2 at a simple root and can cycle or diverge; the secant method
  replaces the derivative by a difference, with order 1.618.
- **Gauss-Seidel.** Each sweep solves $(L + D)x^{(k+1)} = b - Ux^{(k)}$ and multiplies the error by
  $T = -(L + D)^{-1}U$. It converges exactly when $\rho(T) < 1$, which a dominant diagonal or a positive
  definite matrix guarantees.
- **Interpolation.** One polynomial, as $\sum y_i \ell_i(t)$ or with divided differences. With $n$ nodes the
  order is $n$, but more equally spaced nodes on the same interval can make it worse (Runge), and amplify
  rounding by the Lebesgue constant.
- **Integration.** Lines and parabolas over panels give $O(h^2)$ and $O(h^4)$ for smooth functions, and
  $O(h^{3/2})$ for $\sqrt x$ at 0.
- **Initial value problems.** Euler has order 1 and Runge-Kutta 4. Both need $h\lambda$ below a limit, 2 and
  2.785, however smooth the solution is. Gradient descent is Euler on $z' = -\nabla J(z)$, and its largest
  learning rate $2/L$ is the same limit.

The full explanation, with the derivations, the charts and examples worked by hand, is in
[Numerical methods](../notes/numerical-methods.md).

## Connections

- [Computational linear algebra](../linear-algebra/README.md) solves $Ax = b$ directly. This work uses its LU as
  the answer that Gauss-Seidel must reach, its Cholesky to recognise a positive definite matrix, its forward
  substitution to build $T$, and its matrix files.
- [Linear regression three ways](../../self-study/machine-learning/linear-regression/README.md) descends a
  gradient with the step $1/L$. `run stiff` shows why $2/L$ is the limit, on the four points worked by hand
  there, and a test checks that Euler here and `descend` there go through the same losses.

## Tests

`tests/run-tests.sh` runs three checks: `ruff format --check`, `ruff check` with the rules of `ruff.toml`, and
the 141 tests of `tests/` with unittest, each named after what it shows:

- `test_roots.py`: first steps by hand ($3/2$, $17/12$, $577/408$), the bound of bisection, decimals of 100
  digits, and no change of sign, a pole, a jump, a zero derivative, a cycle, a start too far away and a double
  root;
- `test_linear_systems.py`: sweeps in fractions by hand, the two conditions and a matrix that meets neither,
  divergence, a spectral radius of exactly 1, the radius against the eigenvalues of NumPy on random matrices;
- `test_interpolation.py`: both forms by hand and against exact fractions, repeated nodes, the error formula,
  Runge's phenomenon and the Lebesgue constants;
- `test_quadrature.py`: the degrees each rule is exact for, the bounds of the error, a singularity at a node and
  one between the nodes, a whole period;
- `test_ode.py`: steps by hand, the order conditions of the tableau in fractions, the limits of stability, a
  step too long for a stiff problem, an overflow, a solution without a bound;
- `test_orders.py`: every measured order within its tolerance of the theoretical one, and where rounding takes
  over in 16, 32 and 64 bits;
- `test_reference.py`: ten routines against SciPy and NumPy on random problems, and the gradient descent of the
  linear regression work;
- `test_expression.py`: the formulas, their derivatives against central differences, and what is refused;
- `test_note.py`: every number and every chart of the concept note, in both languages;
- `test_cli.py`: the interface from end to end, two reports against `tests/expected/`, the messages for wrong
  requests, the charts and the demo. The tests check the numbers behind the charts, and that each file is
  well-formed SVG; they do not look at the pixels.

```sh
./run mathematics-for-computing/numerical-methods test
```

## Limitations

- One equation with one unknown for the root finders, and real roots only; no safeguarded method that mixes
  bisection and Newton.
- Gauss-Seidel works on dense NumPy arrays with a Python loop over the rows, so it shows the method and does not
  beat LU. There is no relaxation factor and no sparse storage.
- The interpolation is by one polynomial; there are no splines. The Lagrange form is the textbook one, $O(n^2)$
  per point, and not the barycentric one.
- The integration rules need a finite interval and a finite value at every node, and have a fixed number of
  panels.
- All the methods for differential equations are explicit. The thermostat is followed with short steps, which is
  what an implicit method would avoid.
- The points where rounding takes over depend on the last bits of `exp` and `cos` in the mathematical library;
  the tests allow a range around the ones shown here.
- A typed formula has one variable for roots and integrals, and one equation for `ode`; systems are written in
  Python.
- The charts are files, not an interactive view.

## Beyond the assignment

- **The secant method**, with its order of 1.618 measured with 600 digits:
  `run root "x**2 - 2" --method secant --start 1 2`.
- **An adaptive step** by the pair of Dormand and Prince, whose coefficients a test checks against the order
  conditions: `run ode rumour --rtol 1e-9`.
- **Where rounding takes over**, in 16, 32 and 64 bits: `run orders`, and the rings in the charts.
- **Stability** of Euler, Runge-Kutta and gradient descent: `run stiff`.
- **Any formula**, with its exact derivative, and the tangents that Newton followed:
  `run root "cos(x) - x" --start 1 --plot build/plots`.
- **The spectral radius** by repeated squaring, and the order of the rows that makes a matrix dominant:
  `run solve examples/stubborn-goats.txt`.
- **A comparison with SciPy** on random problems: `run compare`.
- **A scripted demo** of nine scenes, each checked: `demo`.

## References

- SÜLI, E.; MAYERS, D. F. An Introduction to Numerical Analysis. Cambridge University Press, 2003.
- RUGGIERO, M. A. G.; LOPES, V. L. R. Cálculo numérico: aspectos teóricos e computacionais. 2. ed. Makron Books,
  1996.
- FRANCO, N. M. B. Cálculo numérico. Prentice Hall, 2007.
- BARROSO, L. C. et al. Cálculo numérico (com aplicações). 2. ed. Harbra, 1987.
- TREFETHEN, L. N. Approximation Theory and Approximation Practice. SIAM, 2013.
- HAIRER, E.; NØRSETT, S. P.; WANNER, G. Solving Ordinary Differential Equations I: Nonstiff Problems. 2. ed.
  Springer, 1993.
- HAIRER, E.; WANNER, G. Solving Ordinary Differential Equations II: Stiff and Differential-Algebraic Problems.
  2. ed. Springer, 1996.
- DORMAND, J. R.; PRINCE, P. J. A family of embedded Runge-Kutta formulae. Journal of Computational and Applied
  Mathematics, 6(1), 19–26, 1980.

Where and when each entry was checked is in the
[mathematics for computing references](../../docs/references/mathematics-for-computing.md).
