**English** · [Português](numerical-methods.pt-BR.md)

# Numerical methods

Most equations, integrals and differential equations have no formula for their answer. A numerical method gives
a sequence of numbers that gets closer to it, and two questions decide whether it is any good: how fast does the
error shrink, and where does it stop shrinking? This note answers both for the classic methods, with the formula
of each one next to the error it makes in practice.

**Before reading:** derivatives, Taylor's theorem, integrals, matrices, and that a double holds about 16
significant digits ([linear algebra on a computer](linear-algebra.md) says more about rounding).
**In this repository:** [numerical methods](../numerical-methods/README.md), which implements everything here
and draws the charts with `run plot`; the direct methods for $Ax = b$ are in
[computational linear algebra](../linear-algebra/README.md).

```mermaid
flowchart TD
    Q{What is asked?} -->|"f(x) = 0"| R{Is there an interval where f changes sign?}
    R -->|yes, and safety matters| B[bisection]
    R -->|there is a start near the root| D{Is the derivative known?}
    D -->|yes| N[Newton]
    D -->|no| S[secant]
    Q -->|"A x = b"| L{Is A large, sparse and dominant or positive definite?}
    L -->|yes| G[Gauss-Seidel]
    L -->|no| E[LU with pivoting]
    Q -->|"a curve through points"| I[Lagrange or Newton form, at Chebyshev nodes if they can be chosen]
    Q -->|"an area"| A[Simpson, or trapezoids over a whole period]
    Q -->|"y' = f(t, y)"| O{Is the problem stiff?}
    O -->|no| K[Runge-Kutta, with an adaptive step]
    O -->|yes| M[an implicit method]
```

## Order of convergence, and the floor under it

Two kinds of method appear below, and "order" has a meaning for each.

- **Methods with a step $h$** (interpolation, integration, differential equations) have an error of about
  $C h^p$. The order is $p$: with half the step the error is $2^p$ times smaller.
- **Iterations** (root finding, Gauss-Seidel) go from an error $e_k$ to $|e_{k+1}| \approx C |e_k|^p$. With
  $p = 1$ the error is multiplied by the **rate** $C < 1$ each time, which adds the same number of digits per
  iteration. With $p = 2$ the number of right digits doubles.

Both can be measured from errors alone. Take the logarithm, and $p$ is a slope:

$$
p \approx \frac{\ln(e_1/e_2)}{\ln(h_1/h_2)} \quad\text{for two steps,}\qquad
p \approx \frac{\ln(e_{k+1}/e_k)}{\ln(e_k/e_{k-1})} \quad\text{for three iterates.}
$$

A computer rounds every operation, by a relative error of up to about
$\varepsilon = 2^{-52} \approx 2.2 \times 10^{-16}$ in double precision. The error of the method shrinks with
$h$, the one of rounding does not, and may even grow, because a smaller step means more operations:

```math
\text{error} \approx \underbrace{C h^p}_{\text{method}} + \underbrace{c\,\varepsilon / h^q}_{\text{rounding}},
```

with $q = 0$ when the roundings do not pile up, as in a sum of positive numbers, and $q = 1$ when each of the
$1/h$ steps carries the roundings of the ones before. There is a best step, and past it more work gives a worse
answer. `run orders` prints the measured order of every method beside the theoretical one, and the point where
rounding takes over.

## Bisection

If $f$ is continuous and $f(a)$ and $f(b)$ have opposite signs, $f$ is zero somewhere between $a$ and $b$. Look
at the midpoint, keep the half where the sign still changes, and repeat.

### How it works

```text
repeat:
    m <- a + (b - a) / 2
    if f(m) = 0 or (b - a) / 2 <= tol: return m
    if f(m) has the sign of f(a): a <- m
    else:                         b <- m
```

After $k$ iterations the midpoint $m_k$ is within half of an interval that was halved $k - 1$ times:

$$
|m_k - r| \le \frac{b - a}{2^k},
$$

so the number of iterations is known before starting: $\lceil \log_2((b - a)/\text{tol}) \rceil$. The order is 1
and the rate is $1/2$, one digit every $3.3$ iterations, whatever $f$ is.

### Worked example: the rubber duck

A round duck of radius 1, four times lighter than water, sinks until it displaces its own weight. A cap of
height $x$ has volume $\pi x^2 (3 - x)/3$, and a quarter of the sphere is $\pi/3$, so

$$
x^2 (3 - x) = 1 \iff f(x) = x^3 - 3x^2 + 1 = 0 .
$$

With $f(0) = 1$ and $f(1) = -1$ there is a root between them. The midpoints are $0.5$ ($f = 0.375$, go right),
$0.75$ ($f = -0.266$, go left), $0.625$ ($f = 0.072$, go right), $0.6875$... and 40 iterations give 12 digits of
$x = 1 - 2\cos 80^\circ = 0.652703644666139$.

### When it fails

- **No change of sign.** $x^2 + 1$ has no root and $(x - 1)^2$ has one without crossing the axis: on $[0, 3]$
  both are positive at the two ends, and bisection cannot tell them apart.
- **A change of sign without a root.** $1/x$ on $[-1, 2]$ changes sign at a pole, and bisection walks to it. The
  theorem needs $f$ to be continuous. The symptom is that $|f(m)|$ grows instead of shrinking.

### In the code

`numerical_methods/roots.py`: `bisection` compares the signs of $f(a)$ and $f(m)$ instead of testing whether
$f(a) f(m) < 0$, a product that can underflow to zero, and computes the midpoint as `a + (b - a) / 2`.

## Newton's method

Near a point $x_k$, $f$ looks like its tangent. Newton's method takes the root of the tangent as the next point.

### How it works

From $f(x_k) + f'(x_k)(x - x_k) = 0$,

$$
x_{k+1} = x_k - \frac{f(x_k)}{f'(x_k)} .
$$

Let $r$ be the root and $e_k = x_k - r$. Taylor's theorem around $x_k$ gives
$0 = f(r) = f(x_k) - e_k f'(x_k) + \tfrac12 e_k^2 f''(\xi)$. Divide by $f'(x_k)$ and use the formula for
$x_{k+1}$:

```math
e_{k+1} = \frac{f''(\xi)}{2 f'(x_k)} \, e_k^2 .
```

The order is 2, as long as $f'(r) \ne 0$ and the start is close enough for $e_0$ to shrink.

### Worked example

The duck again, from $x_0 = 1$, with $f'(x) = 3x^2 - 6x$:

| $k$ | $x_k$ | error | right digits |
|---|---|---|---|
| 0 | 1.000000000000000 | $3.5 \times 10^{-1}$ | 0 |
| 1 | 0.666666666666667 | $1.4 \times 10^{-2}$ | 1 |
| 2 | 0.652777777777778 | $7.4 \times 10^{-5}$ | 4 |
| 3 | 0.652703646836132 | $2.2 \times 10^{-9}$ | 8 |
| 4 | 0.652703644666139 | $1.1 \times 10^{-16}$ | all |

The constant of the formula is $|f''(r) / 2f'(r)| = 0.395$, and
$0.395 \cdot (7.41 \times 10^{-5})^2 = 2.17 \times 10^{-9}$, the error of $x_3$.

```mermaid
xychart-beta
    title "The depth of the duck: log10 of the error"
    x-axis "iteration" [1, 2, 3, 4, 5]
    y-axis "log10 of the error" -17 --> 0
    line [-0.8, -1.0, -1.6, -1.5, -2.5]
    line [-0.8, -1.8, -2.9, -5.1, -8.4]
    line [-1.9, -4.1, -8.7, -16.0, -15.7]
```

From top to bottom: bisection, the secant method and Newton. A double has room for four steps of Newton, the
last of which is already rounding, so the order is measured with numbers of 600 digits: 2.0000.

### A double root

When $f'(r) = 0$ too, as for $f(x) = (x - 1)^2 = x^2 - 2x + 1$, the step is $f/f' = (x - 1)/2$: each iteration
halves the error, order 1 with rate $1/2$, no faster than bisection. Rounding is worse as well. Near the root
$f(x)$ is $(x - 1)^2$, and the computer adds numbers of size 1 to get it, with an error of about $\varepsilon$;
so $f(x)$ is indistinguishable from 0 when $|x - 1| < \sqrt{\varepsilon} \approx 1.5 \times 10^{-8}$. From $1.9$
the method stops after 27 iterations with $f(x) = 0$ exactly and an error of $5 \times 10^{-9}$. Half of the
digits are lost, and no method that only looks at $f$ can bring them back.

### When it fails

- **A horizontal tangent.** At $x = 0$ and $x = 2$ the duck has $f' = 0$, and there is no next point.
- **A cycle.** For $x^3 - 2x + 2$, Newton goes from 0 to 1 and from 1 to 0, for ever. Starts near 0 are pulled
  into the same cycle, although there is a root at $-1.7693$.
- **Divergence.** For $\arctan x$ the steps overshoot, and beyond $|x_0| = 1.3917$ each one ends farther away
  than the last.

Bisection is slow and cannot fail in these ways; the libraries combine the two, with Newton or the secant inside
an interval that still has a change of sign.

### In the code

`roots.py`: `newton(f, derivative, x0)` stops when a step is small, remembers the points visited to recognise a
cycle, and reports each failure as a different error. `expression.py` applies the rules of calculus to a formula
typed at the terminal, so that `run root "cos(x) - x" --start 1` needs no derivative.

## The secant method

When $f'$ is not known, use the slope of the line through the last two points:

```math
x_{k+1} = x_k - f(x_k) \, \frac{x_k - x_{k-1}}{f(x_k) - f(x_{k-1})} .
```

The errors follow $|e_{k+1}| \approx C |e_k| |e_{k-1}|$. Put $|e_{k+1}| = A |e_k|^p$ in it and the exponents
must satisfy $p^2 = p + 1$, so

$$
p = \frac{1 + \sqrt 5}{2} \approx 1.618 .
$$

Newton computes $f$ and $f'$ in each iteration, the secant method only $f$: two secant steps cost about as much
as one of Newton, and have order $p^2 = 2.618$. For $x^2 - 2$ from 1 and 2 the points are $4/3$ and $7/5$, and
the error is below $10^{-15}$ after six. If two values are equal, as for $x^2 - 2$ at $-1$ and $1$, the secant
is horizontal, and the method stops.

## Gauss-Seidel

Elimination solves $Ax = b$ in about $\tfrac23 n^3$ operations and fills the zeros of a sparse matrix on the
way. An iterative method only multiplies by $A$, improves an approximation, and may stop early.

### How it works

Solve the equation of row $i$ for $x_i$, with the newest value of everything else:

$$
x_i^{(k+1)} = \frac{1}{a_{ii}} \Bigl( b_i - \sum_{j < i} a_{ij} x_j^{(k+1)} - \sum_{j > i} a_{ij} x_j^{(k)} \Bigr),
\qquad i = 1, \dots, n .
$$

One pass over the rows is a *sweep*. With $A = L + D + U$, its strictly lower part, its diagonal and its
strictly upper part, a sweep is $`(L + D)\, x^{(k+1)} = b - U x^{(k)}`$. The solution satisfies the same equation,
and the difference of the two says what happens to the error:

$$
e^{(k+1)} = T e^{(k)}, \qquad T = -(L + D)^{-1} U .
$$

It converges from every start exactly when the **spectral radius** $\rho(T)$, the largest $|\lambda|$ of its
eigenvalues, is below 1, and then $\rho(T)$ is the rate. Computing $\rho(T)$ costs more than solving the system,
so in practice one of two sufficient conditions is checked:

- $A$ is **strictly diagonally dominant**: $|a_{ii}| > \sum_{j \ne i} |a_{ij}|$ in every row;
- $A$ is **symmetric positive definite**, which Cholesky decides.

### Worked example

$2x + y = 3$ and $x + 2y = 3$, from $(0, 0)$. The first sweep gives $x = 3/2$ and, with this new $x$,
$y = (3 - 3/2)/2 = 3/4$; the second, $x = (3 - 3/4)/2 = 9/8$ and $y = 15/16$. Here

```math
T = -\begin{bmatrix} 2 & 0 \\ 1 & 2 \end{bmatrix}^{-1} \begin{bmatrix} 0 & 1 \\ 0 & 0 \end{bmatrix}
= \begin{bmatrix} 0 & -\tfrac12 \\ 0 & \tfrac14 \end{bmatrix},
```

with eigenvalues $0$ and $\tfrac14$, and the errors of $y$ are $1, \tfrac14, \tfrac1{16}, \dots$

### Worked example: a row of llamas

$n$ llamas sleep in a row, each as warm as the mean of its two neighbours, with 10 degrees outside one end and
an oven at 38 by the other. The equations are $-x_{i-1} + 2x_i - x_{i+1} = 0$, the solution is a straight line,
and for this matrix $\rho(T) = \cos^2(\pi/(n + 1))$. With $n = 8$ it is $0.8830$ and with $n = 16$ it is
$0.9662$: the longer the row, the slower the warmth of the oven travels, at about $`0.23\,(n + 1)^2`$ sweeps per
digit.

```mermaid
xychart-beta
    title "Gauss-Seidel on 16 llamas: log10 of the relative error"
    x-axis "sweeps" [0, 100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200]
    y-axis "log10 of the error" -16 --> 0
    line [0.0, -1.5, -3.0, -4.5, -6.0, -7.5, -9.0, -10.5, -12.0, -13.5, -14.7, -14.7, -14.7]
```

The slope of the line is $100 \log_{10} 0.9662 = -1.49$ per hundred sweeps. After about 980 sweeps it goes flat:
the corrections are below the rounding of the numbers they correct.

### When it fails

- **A zero on the diagonal**: the formula divides by $a_{ii}$. Another order of the equations may help.
- **$\rho(T) \ge 1$.** For $x + 3y = 5$, $4x + y = 9$ each sweep multiplies the error by 12. With the two
  equations swapped the matrix is dominant and the same method gains a digit per sweep. With $\rho(T) = 1$, as
  for $x + y = 2$, $x - y = 1$, it swings for ever between the same points.

A small residual $b - Ax$ does not mean a small error: as in [elimination](linear-algebra.md#conditioning), the
error may be $\kappa(A)$ times larger.

### In the code

`linear_systems.py`: `gauss_seidel` runs the sweeps, `convergence` gives the two conditions and $\rho(T)$, found
as the limit of $\lVert T^k \rVert^{1/k}$ by repeated squaring, and `dominant_order` looks for an order of the
rows that makes the matrix dominant. The direct solution and Cholesky come from `linear_algebra`.

## Polynomial interpolation

Through $n$ points with different $x_i$ passes exactly one polynomial of degree at most $n - 1$: the difference
of two such polynomials would have $n$ roots. The two classic forms write the same polynomial in two ways.

### The Lagrange form

Build, for each node, a polynomial that is 1 there and 0 at the others:

```math
\ell_i(t) = \prod_{j \ne i} \frac{t - x_j}{x_i - x_j}, \qquad p(t) = \sum_{i=1}^{n} y_i \, \ell_i(t) .
```

There is nothing to prepare, and each value costs $O(n^2)$.

### The Newton form

Add one node at a time, with a term that is zero at all the earlier ones:

$$
p(t) = c_1 + c_2 (t - x_1) + c_3 (t - x_1)(t - x_2) + \cdots
$$

The coefficients are **divided differences**, $c_k = f[x_1, \dots, x_k]$, with $f[x_i] = y_i$ and

$$
f[x_i, \dots, x_j] = \frac{f[x_{i+1}, \dots, x_j] - f[x_i, \dots, x_{j-1}]}{x_j - x_i} .
$$

The table costs $O(n^2)$ once, and each value $O(n)$, from the inside out:
$p = c_1 + (t - x_1)(c_2 + (t - x_2)(c_3 + \cdots))$. One more point adds one coefficient and leaves the others
alone.

### Worked example

Through $(0, 1)$, $(1, 3)$ and $(3, 13)$. Lagrange, at $t = 2$:

```math
\ell = \Bigl( \tfrac{(2-1)(2-3)}{(0-1)(0-3)},\; \tfrac{(2-0)(2-3)}{(1-0)(1-3)},\; \tfrac{(2-0)(2-1)}{(3-0)(3-1)} \Bigr)
= \bigl( -\tfrac13,\, 1,\, \tfrac13 \bigr), \qquad p(2) = -\tfrac13 + 3 + \tfrac{13}{3} = 7 .
```

Newton: the first differences are $(3 - 1)/1 = 2$ and $(13 - 3)/2 = 5$, the second is $(5 - 2)/3 = 1$, and
$p(t) = 1 + 2t + t(t - 1) = t^2 + t + 1$, which is 7 at 2.

### The error, and Runge's phenomenon

For a smooth $f$, at each $t$ there is a $\xi$ in the interval with

$$
f(t) - p(t) = \frac{f^{(n)}(\xi)}{n!} \prod_{i=1}^{n} (t - x_i) .
$$

On an interval of length $h$ the product is at most $h^n$: **the order is the number of nodes**, as measured for
2, 3, 4 and 5 nodes. That is the order as the interval shrinks. Keeping the interval and adding nodes is another
matter. The derivatives of $f(x) = 1/(1 + 25x^2)$ grow as fast as $n!$, and at the ends of $[-1, 1]$ the product
is much larger than in the middle when the nodes are equally spaced. The polynomial oscillates there, more with
every node. The **Chebyshev nodes**

$$
x_i = \cos\Bigl( \frac{2i - 1}{2n} \pi \Bigr), \qquad i = 1, \dots, n,
$$

crowd towards the ends, and make the largest value of the product as small as it can be.

| nodes | 6 | 10 | 14 | 20 | 30 | 60 |
|---|---|---|---|---|---|---|
| largest error, equally spaced | $0.43$ | $0.30$ | $1.1$ | $8.6$ | $330$ | $3.1 \times 10^{7}$ |
| largest error, Chebyshev | $0.56$ | $0.27$ | $0.12$ | $0.038$ | $0.0052$ | $1.3 \times 10^{-5}$ |

### Where rounding takes over

For $e^x$ the derivatives do not grow, and both kinds of node work, until rounding. If the values $y_i$ have
errors of up to $\delta$, the polynomial has errors of up to $\Lambda_n \delta$, with the **Lebesgue constant**

$$
\Lambda_n = \max_t \sum_{i=1}^{n} |\ell_i(t)| .
$$

It grows like $2^n$ for equally spaced nodes ($5889$ for 20 nodes, $3.4$ million for 30) and like
$\tfrac2\pi \ln n$ for Chebyshev nodes ($2.9$ and $3.1$).

```mermaid
xychart-beta
    title "Interpolating exp on [-1, 1]: log10 of the largest error"
    x-axis "nodes" ["2", "6", "10", "14", "20", "30", "40", "50", "60"]
    y-axis "log10 of the error" -16 --> 0
    line [-0.3, -4.0, -8.4, -13.1, -11.7, -9.0, -6.1, -3.4, -0.4]
    line [-0.4, -4.3, -9.2, -14.4, -14.5, -14.6, -14.4, -14.4, -14.3]
```

Above, the equally spaced nodes: from 14 nodes on, every node adds an amplified rounding, and at 60 nothing is
left. Below, the Chebyshev nodes, which stay at the precision of a double.

### When it fails

Two nodes with the same $x$ make a denominator zero in both forms: no function passes through both points if
their $y$ differ. Measurements that repeat an $x$ ask for least squares, not for interpolation.

### In the code

`interpolation.py`: `lagrange`, `divided_differences`, `newton_polynomial` with its method `add`, `equispaced`,
`chebyshev` and `lebesgue_constant`.

## The trapezoid and Simpson rules

Cut $[a, b]$ into $n$ panels of width $h = (b - a)/n$, replace $f$ by something easy to integrate over each one,
and add.

### How it works

A straight line over each panel gives the composite trapezoid rule, and a parabola over each pair of panels
gives Simpson's, which needs an even $n$:

$$
T_n = h \Bigl( \frac{f_0}{2} + f_1 + \cdots + f_{n-1} + \frac{f_n}{2} \Bigr), \qquad
S_n = \frac h3 \bigl( f_0 + 4f_1 + 2f_2 + 4f_3 + \cdots + 4f_{n-1} + f_n \bigr) .
$$

The error formula of interpolation, integrated over a panel and added up, gives

$$
\int_a^b f - T_n = -\frac{b - a}{12} h^2 f''(\xi), \qquad
\int_a^b f - S_n = -\frac{b - a}{180} h^4 f^{(4)}(\eta) :
$$

orders 2 and 4. Simpson is exact for cubics although it fits parabolas, because the error of $x^3$ on the two
halves of a pair of panels cancels. The two are related: $S_{2n} = (4T_{2n} - T_n)/3$, the combination in which
the $h^2$ of the two trapezoid sums disappears.

### Worked example

$\int_0^1 e^x dx = e - 1 = 1.718281828$:

| panels | $T_n$ | error | $S_n$ | error |
|---|---|---|---|---|
| 2 | 1.753931092 | $3.6 \times 10^{-2}$ | 1.718861152 | $5.8 \times 10^{-4}$ |
| 4 | 1.727221905 | $8.9 \times 10^{-3}$ | 1.718318842 | $3.7 \times 10^{-5}$ |
| 8 | 1.720518592 | $2.2 \times 10^{-3}$ | 1.718284155 | $2.3 \times 10^{-6}$ |

Each doubling divides the first error by 4 and the second by 16. That also gives an estimate without knowing the
answer: what is left in $S_{2n}$ is about $(S_{2n} - S_n)/15$, here $-2.3 \times 10^{-6}$ for $n = 4$.

```mermaid
xychart-beta
    title "The integral of exp over [0, 1]: log10 of the error"
    x-axis "panels" ["2", "8", "32", "128", "512", "2048", "8192", "32768"]
    y-axis "log10 of the error" -16 --> 0
    line [-1.4, -2.7, -3.9, -5.1, -6.3, -7.5, -8.7, -9.9]
    line [-3.2, -5.6, -7.1, -7.1, -6.8, -7.1, -7.1, -7.1]
    line [-3.2, -5.6, -8.0, -10.4, -12.9, -15.2, -16.0, -16.0]
```

The straight line is the trapezoid rule in double precision. The other two are Simpson, with numbers of 32 bits
($\varepsilon \approx 1.2 \times 10^{-7}$), where it is of no use to go past 16 panels, and with 64 bits, where
the limit is at about 4096. The sum has positive terms and is done in halves, so the roundings do not pile up
($q = 0$) and the floor is flat.

### When the order is not the one promised

- **$f$ is not smooth.** $\sqrt x$ has an infinite slope at 0, and both rules fall to order $3/2$ on $[0, 1]$:
  the error of the first panel is what is left. The estimate by 15 is then far too small; the ratio of the
  errors, 2.83 instead of 16, gives it away.
- **$f$ has no value at a node.** $1/\sqrt x$ has the integral 2 over $[0, 1]$, and the rules stop at $f(0)$.
- **$f$ has a pole between the nodes.** $1/(x - 1/3)^2$ has no integral over $[0, 1]$, and with 8 panels a
  number comes out all the same. Doubling the panels shows that it does not settle.
- **A whole period of a smooth function** is the happy exception: the trapezoid error falls faster than any
  power of $h$, and twelve panels give ten digits of $\int_0^{2\pi} e^{\cos x} dx$.

### In the code

`quadrature.py`: `trapezoid` and `simpson` compute in the precision given by `dtype`, and `doubling_estimate` is
the estimate of the error.

## Euler and Runge-Kutta

An initial value problem gives a starting value and a slope for every point: $y' = f(t, y)$, $y(t_0) = y_0$.
Follow the slope for a short time $h$, look again, and repeat.

### How it works

Euler uses the slope at the start of the step. The classic fourth-order Runge-Kutta method (RK4) tries the slope
at the start, twice in the middle and at the end, and follows a weighted mean:

$$
\text{Euler:}\quad y_{k+1} = y_k + h f(t_k, y_k), \qquad
\text{RK4:}\quad y_{k+1} = y_k + \frac h6 (k_1 + 2k_2 + 2k_3 + k_4),
$$

```math
k_1 = f(t_k, y_k),\;
k_2 = f\bigl(t_k + \tfrac h2, y_k + \tfrac h2 k_1\bigr),\;
k_3 = f\bigl(t_k + \tfrac h2, y_k + \tfrac h2 k_2\bigr),\;
k_4 = f(t_k + h, y_k + h k_3) .
```

Euler keeps the first two terms of the Taylor series $y(t + h) = y + hy' + \tfrac{h^2}{2}y'' + \cdots$, so one
step has an error of $O(h^2)$, and the $1/h$ steps of an interval add up to $O(h)$: order 1. RK4 agrees with the
series up to $h^4$: $O(h^5)$ in a step and order 4 in the end. When $f$ does not depend on $y$, RK4 is Simpson's
rule.

### Worked example: a rumour among capybaras

One capybara in twenty knows a rumour, and it spreads when one that knows meets one that does not:
$y' = 2y(1 - y)$, $y(0) = 0.05$, whose solution is $y = 1/(1 + 19e^{-2t})$. Two Euler steps of $h = 0.5$:

$$
y_1 = 0.05 + 0.5 \cdot 2 \cdot 0.05 \cdot 0.95 = 0.0975, \qquad
y_2 = 0.0975 + 0.5 \cdot 2 \cdot 0.0975 \cdot 0.9025 = 0.1855 .
$$

The right values are $0.1252$ and $0.2800$. Two RK4 steps give $0.1249$ and $0.2791$, for four times as many
evaluations of $f$. Euler with eight steps, the same cost, reaches only $0.2475$.

```mermaid
xychart-beta
    title "The rumour up to t = 4: log10 of the largest error"
    x-axis "steps" ["4", "8", "16", "32", "64", "128", "256", "512", "1024", "2048", "4096"]
    y-axis "log10 of the error" -14 --> 0
    line [-0.5, -0.7, -1.0, -1.3, -1.6, -1.9, -2.2, -2.0, -1.6, -1.2, -0.9]
    line [-0.5, -0.7, -1.0, -1.3, -1.6, -1.9, -2.2, -2.5, -2.8, -3.1, -3.4]
    line [-1.6, -2.9, -4.0, -5.1, -6.2, -7.0, -6.8, -6.9, -6.5, -6.4, -6.0]
    line [-1.6, -2.9, -4.0, -5.1, -6.3, -7.5, -8.7, -9.9, -11.1, -12.3, -13.5]
```

From top to bottom at the right end: Euler with 16 bits, Euler with 64, RK4 with 32 and RK4 with 64. Here the
roundings of every step stay in the solution ($q = 1$), so past the best step the error goes up again. The best
$h$ balances $h^p$ with $\varepsilon/h$, which gives $h \approx \varepsilon^{1/(p+1)}$:

| method | $\varepsilon$ | $\varepsilon^{1/(p+1)}$ | best step found |
|---|---|---|---|
| Euler, 16 bits | $9.8 \times 10^{-4}$ | $0.031$ | $4/256 = 0.016$ |
| RK4, 32 bits | $1.2 \times 10^{-7}$ | $0.041$ | $4/128 = 0.031$ |
| RK4, 64 bits | $2.2 \times 10^{-16}$ | $0.00074$ | $4/8192 = 0.00049$ |

### Stiff problems: a step that is too long

A nervous thermostat corrects the temperature fifty times faster than the day changes:
$y' = -50(y - \cos t) - \sin t$, $y(0) = 1$, whose solution is simply $y = \cos t$. To follow a cosine from $0$
to $2$, ten or twenty steps should do. But take an error $\delta$ in $y$. The equation multiplies it by
$e^{-50h}$ in a step, which makes it vanish; Euler multiplies it by

$$
R(z) = 1 + z, \quad z = -50h, \qquad\text{and RK4 by}\qquad R(z) = 1 + z + \frac{z^2}{2} + \frac{z^3}{6} + \frac{z^4}{24} .
$$

If $|R(z)| > 1$ the error grows in every step. For Euler that happens when $50h > 2$, and for RK4 when
$50h > 2.7853$, the root of $R(-x) = 1$ that the work finds by bisection.

| steps | $50h$ | largest error, Euler | largest error, RK4 |
|---|---|---|---|
| 30 | 3.333 | $7.3 \times 10^{7}$ | $2.4 \times 10^{7}$ |
| 37 | 2.703 | $1.9 \times 10^{5}$ | $3.7 \times 10^{-3}$ |
| 45 | 2.222 | $3.7$ | $3.9 \times 10^{-4}$ |
| 51 | 1.961 | $7.7 \times 10^{-4}$ | $1.8 \times 10^{-4}$ |

A problem is **stiff** when the step is limited by stability and not by accuracy, as here. The methods of this
note are explicit, and all of them have such a limit. Implicit methods put $y_{k+1}$ inside $f$ and solve an
equation in every step, and the ones made for stiff problems have no such limit.

### Gradient descent is Euler

Minimise a function $J$ by following its slope downhill: $z' = -\nabla J(z)$. An Euler step of this equation is

$$
z_{k+1} = z_k - h \nabla J(z_k),
$$

gradient descent with the **learning rate** $h$. When $J$ is the loss of a linear regression its Hessian $H$ is
constant, an error in the direction of an eigenvector of $H$ with eigenvalue $\lambda$ is multiplied by
$1 - h\lambda$, and the limit of stability is $h < 2/L$, with $L$ the largest eigenvalue. It is the same 2 as in
the thermostat, and a regression with features of very different scales is a stiff problem.
[Linear regression three ways](../../self-study/notes/linear-regression.md#the-step-size-and-the-condition-number)
continues from here: the step $1/L$, the condition number and the scaling of features. `run stiff` shows both
cases, and a test checks that Euler here and the gradient descent there go through the same losses, step by
step.

Newton's method is related to it too. At a minimum $J' = 0$, and Newton on $J'$ is $x - J'(x)/J''(x)$: a descent
whose step is the inverse of the curvature. On a quadratic it arrives in one step.

### Choosing the step

The adaptive method computes two answers of orders 5 and 4 from the same seven slopes, with the coefficients of
Dormand and Prince. Their difference $E$ estimates the error of the step. If $E$ is within the tolerance, the
step is accepted; either way, as $E \propto h^5$, the next step is

```math
h_{\text{new}} = 0.9 \, h \, \Bigl( \frac{\text{tolerance}}{E} \Bigr)^{1/5},
```

at most five times longer or shorter. The rumour takes 21 steps for a relative tolerance of $10^{-6}$, from
$0.005$ to $0.3$ long. On the thermostat the steps stay near the limit of stability by themselves, because a
longer one shows up as an error.

### When it fails

- **A step past the limit of stability** gives oscillations that grow, and then an overflow.
- **A solution without a bound.** $y' = y^2$, $y(0) = 1$ is $1/(1 - t)$. A fixed step walks over $t = 1$ without
  noticing, and the adaptive one shortens its steps until it stops there.
- **An invariant that is not kept.** A cuckoo on a spring keeps $x^2 + v^2$ constant, and Euler multiplies it by
  $1 + h^2$ in each step: the cuckoo swings wider and wider.

### In the code

`ode.py`: `euler`, `rk4` and `adaptive` take a number or a vector, so a system of equations needs nothing
special; `amplification` is $R(z)$.

## Common mistakes

- **Taking the smallest step possible.** Past the best step, rounding wins, and the time was wasted as well.
- **Believing the order of the book without measuring it.** Halve the step and look at the ratio of the errors.
  A wrong ratio means a bug, a function that is not smooth, or rounding.
- **Stopping Newton because $f(x)$ is small.** At a double root $f$ is zero to all digits with half of the
  digits of $x$ wrong.
- **Adding nodes to fix a polynomial that oscillates.** Choose Chebyshev nodes, or use pieces of low degree.
- **Blaming the precision when a solution explodes.** Try a step a little shorter first: at the limit of
  stability, one step more in fifty changes everything.
- **Iterating on a small dense system.** LU takes less time than a few hundred sweeps, and does not need
  conditions on $A$.

## Check yourself

1. How many bisections give an error of $10^{-9}$ on an interval of length 4?
2. Newton has errors $10^{-2}$ and then $10^{-5}$ in two iterations. About how large will the next one be?
3. Run `solve examples/stubborn-goats.txt`, then swap the two rows in a copy of the file. Compute both spectral
   radii by hand.
4. With $x = u^2$, the integral of $\sqrt x$ over $[0, 1]$ becomes the one of $2u^2$. Run
   `integrate "sqrt(x)" 0 1` and `integrate "2*x**2" 0 1`. Why is Simpson exact in the second?
5. Run `ode "-100*(y - cos(t))" --to 1 --steps 40`. Which errors do you expect for 40, 80 and 160 steps before
   reading them?
6. With numbers of 16 bits, what is the best step of RK4 on the rumour, by $\varepsilon^{1/(p+1)}$? Check it
   with `studies.ode_curve`.

## References

- SÜLI, E.; MAYERS, D. F. An Introduction to Numerical Analysis. Cambridge University Press, 2003. Every method
  of this note, with the proofs of the orders.
- RUGGIERO, M. A. G.; LOPES, V. L. R. Cálculo numérico: aspectos teóricos e computacionais. 2. ed. Makron Books,
  1996. A textbook in Portuguese, with many worked examples.
- FRANCO, N. M. B. Cálculo numérico. Prentice Hall, 2007. A textbook in Portuguese, with applications.
- BARROSO, L. C. et al. Cálculo numérico (com aplicações). 2. ed. Harbra, 1987. A textbook in Portuguese, with
  the methods as algorithms.
- GOLUB, G. H.; VAN LOAN, C. F. Matrix Computations. 4. ed. Johns Hopkins University Press, 2013. Chapter 11:
  Gauss-Seidel and the iterative methods that came after it.
- TREFETHEN, L. N. Approximation Theory and Approximation Practice. SIAM, 2013. Interpolation at Chebyshev
  points, Runge's phenomenon and Lebesgue constants.
- BERRUT, J.-P.; TREFETHEN, L. N. Barycentric Lagrange Interpolation. SIAM Review, 46(3), 501–517, 2004. A way
  to write the Lagrange form that costs as little as Newton's.
- HAIRER, E.; NØRSETT, S. P.; WANNER, G. Solving Ordinary Differential Equations I: Nonstiff Problems. 2. ed.
  Springer, 1993. Runge-Kutta methods, their order conditions and the control of the step.
- HAIRER, E.; WANNER, G. Solving Ordinary Differential Equations II: Stiff and Differential-Algebraic Problems.
  2. ed. Springer, 1996. Stability and implicit methods.
- DORMAND, J. R.; PRINCE, P. J. A family of embedded Runge-Kutta formulae. Journal of Computational and Applied
  Mathematics, 6(1), 19–26, 1980. The coefficients of the adaptive method.
- HIGHAM, N. J. Accuracy and Stability of Numerical Algorithms. 2. ed. SIAM, 2002. Rounding errors, and how sums
  accumulate them.

Where and when each entry was checked is in the
[mathematics for computing references](../../docs/references/mathematics-for-computing.md).
