**English** · [Português](linear-regression.pt-BR.md)

# Linear regression three ways

Linear regression fits a plane $\hat y = Xw + b$ through points by making the squared errors small. It is the
simplest model of machine learning and the one where every road can be followed to the end: the minimum has
a closed form, gradient descent reaches the same point step by step, and its penalised versions, Ridge and
Lasso, show what regularisation does to the coefficients. This note derives each solution and explains why
they agree, and when they do not.

**Before reading:** matrices, the transpose and the derivative of a function of several variables; the
factorisations of [computational linear algebra](../../mathematics-for-computing/notes/linear-algebra.md)
(Cholesky, QR, the power method and the condition number).
**In this repository:** [linear regression three ways](../machine-learning/linear-regression/README.md); the
next step, classification, is in [Logistic regression and Naive Bayes](logistic-regression-and-naive-bayes.md).

```mermaid
flowchart LR
    P[min squared error] --> OLS[least squares]
    P --> R[Ridge: + alpha ||w||^2]
    P --> L[Lasso: + alpha ||w||_1]
    OLS --> NE[normal equations, Cholesky]
    OLS --> QR[QR of X]
    OLS --> GD[batch, mini-batch, stochastic descent]
    R --> NE
    R --> QR
    R --> GD
    L --> CD[coordinate descent]
```

## Least squares

There are $n$ samples, each a row $x_i^\top$ of $d$ features in the matrix $X$, and a target $y_i$. The model
predicts $\hat y_i = x_i^\top w + b$ and pays the squared residual $r_i = \hat y_i - y_i$:

```math
\min_{w, b} \; \lVert X w + b\mathbf 1 - y \rVert^2 = \sum_{i=1}^{n} (x_i^\top w + b - y_i)^2 .
```

### The intercept by centring

The derivative in $b$ is $2\sum_i r_i$, so at the minimum the residuals add up to zero, which gives
$b = \bar y - \bar x^\top w$ with $\bar x$ and $\bar y$ the means. Putting that $b$ back, the problem in $w$ is
the same one on centred data, $X_c = X - \mathbf 1 \bar x^\top$ and $y_c = y - \bar y$, without an intercept.
The work solves for $w$ on centred data and then sets $b$; that is also how a penalty on $w$ can leave $b$
alone.

### The normal equations

The objective $\lVert X_c w - y_c \rVert^2 = w^\top X_c^\top X_c w - 2 w^\top X_c^\top y_c + y_c^\top y_c$ is a
quadratic in $w$. Its gradient $2X_c^\top X_c w - 2X_c^\top y_c$ is zero at

```math
X_c^\top X_c \, w = X_c^\top y_c ,
```

the **normal equations**: the residual is orthogonal (normal) to every column of $X$. When the columns are
independent, $A = X_c^\top X_c$ is symmetric positive definite, so it factors as $A = LL^\top$ (Cholesky), and
two triangular solves, $Lz = X_c^\top y_c$ then $L^\top w = z$, give $w$.

### Worked example

Four points: $x = (0, 1, 2, 3)$, $y = (1, 2, 2, 4)$. The means are $\bar x = 1.5$ and $\bar y = 2.25$, so
$x_c = (-1.5, -0.5, 0.5, 1.5)$ and $y_c = (-1.25, -0.25, -0.25, 1.75)$. With one feature the normal equation
is a division:

$$
w = \frac{\sum x_c y_c}{\sum x_c^2} = \frac{1.875 + 0.125 - 0.125 + 2.625}{2.25 + 0.25 + 0.25 + 2.25} = \frac{4.5}{5} = 0.9,
\qquad b = 2.25 - 0.9 \cdot 1.5 = 0.9 .
$$

The fitted line is $\hat y = 0.9x + 0.9$, the residuals are $(-0.1, -0.2, 0.7, -0.4)$, and they add up to 0.

### QR, and why it keeps more digits

Forming $X^\top X$ squares the condition number: $\kappa(X^\top X) = \kappa(X)^2$. With $\kappa(X) = 10^9$
the normal equations work with $\kappa = 10^{18}$, beyond the $10^{16}$ that doubles can tell apart, and
Cholesky meets a pivot that rounds to zero or below. The **QR** route never forms $X^\top X$: with
$X_c = QR$, $Q$ keeps lengths, so

$$
\lVert X_c w - y_c \rVert^2 = \lVert R w - Q^\top y_c \rVert^2 + \lVert (I - QQ^\top) y_c \rVert^2 ,
$$

and only the first term depends on $w$: solve the triangular $Rw = Q^\top y_c$. It costs about twice as much
as Cholesky, $2nd^2$ against $nd^2$ operations for $n \gg d$, and works with $\kappa(X)$ itself.

### Cost

Building $X^\top X$ costs $O(nd^2)$ and Cholesky $O(d^3/3)$; Householder QR costs $O(2nd^2)$. For a few
features and many rows, both are a handful of passes over the data, which is why the closed form is the
first choice when $d$ is small.

### In the code

`regression/closed_form.py`: `normal_equation(X, y, "cholesky")` calls `lstsq_normal` of
`mathematics-for-computing/linear-algebra`, and `"qr"` calls `lstsq_qr`. The test
`test_qr_survives_nearly_equal_columns_where_cholesky_breaks` builds two columns that differ by $10^{-9}$.

## Ridge

When features are correlated or many, least squares lets coefficients grow large with opposite signs to
fit noise. **Ridge** charges for size:

```math
\min_{w, b} \; \lVert X w + b\mathbf 1 - y \rVert^2 + \alpha \lVert w \rVert^2 ,
```

the objective of scikit-learn's `Ridge`. Setting the gradient $2X_c^\top(X_c w - y_c) + 2\alpha w$ to zero,

```math
(X_c^\top X_c + \alpha I)\, w = X_c^\top y_c .
```

The matrix is positive definite for every $\alpha > 0$, even when $X_c^\top X_c$ is singular, so Cholesky
always succeeds. The same $w$ is the least-squares solution of a taller system, because its residual is
exactly the Ridge objective:

```math
\begin{pmatrix} X_c \\ \sqrt{\alpha}\, I \end{pmatrix} w \approx \begin{pmatrix} y_c \\ 0 \end{pmatrix},
\qquad \left\lVert \begin{pmatrix} X_c w - y_c \\ \sqrt{\alpha}\, w \end{pmatrix} \right\rVert^2 = \lVert X_c w - y_c \rVert^2 + \alpha\lVert w \rVert^2 ,
```

which QR solves without squaring the condition number.

### Shrinkage

With the singular value decomposition $X_c = U D V^\top$, the solution is

```math
w_{\text{ridge}} = \sum_{j} \frac{d_j}{d_j^2 + \alpha}\, (u_j^\top y_c)\, v_j ,
```

while least squares has $1/d_j$ in place of $d_j/(d_j^2 + \alpha)$. Each direction is shrunk by
$d_j^2/(d_j^2 + \alpha)$: directions where the data varies little (small $d_j$), the ones that amplify noise,
are shrunk the most. No coefficient reaches zero for a finite $\alpha$.

### Worked example

The four points with $\alpha = 1$: $w = 4.5/(5 + 1) = 0.75$ and $b = 2.25 - 0.75 \cdot 1.5 = 1.125$. The
slope moved from 0.9 towards 0, and the intercept took up the difference, since it is not penalised.

## Gradient descent

For a large or streaming problem, or as the first step towards models with no closed form, the minimum is
approached by steps against the gradient. The work divides the objective by $2n$, which keeps the minimum
and makes the gradient a mean over samples:

$$
J(w, b) = \frac{1}{2n}\lVert X w + b\mathbf 1 - y \rVert^2 + \frac{\alpha}{2n}\lVert w \rVert^2,
\qquad \nabla_w J = \frac{1}{n} X^\top r + \frac{\alpha}{n} w, \qquad \frac{\partial J}{\partial b} = \frac{1}{n}\sum_i r_i .
$$

### How it works

```text
w <- 0, b <- 0
repeat until ||gradient|| <= tol:
    r <- X w + b - y
    w <- w - eta * (X^T r / n + alpha w / n)
    b <- b - eta * mean(r)
```

### The step size and the condition number

$J$ is a quadratic whose Hessian is $H = \tilde X^\top \tilde X / n$ (plus $\alpha/n$ on $w$), with
$`\tilde X = [X \; \mathbf 1]`$. With $L$ its largest eigenvalue and $\mu$ its smallest, a step $\eta = 1/L$
never raises $J$, and the error shrinks at each step by at least the factor

$$
1 - \frac{\mu}{L} = 1 - \frac{1}{\kappa(H)} .
$$

So the number of steps grows with $\kappa(H)$: about $\tfrac{\kappa}{2}\ln(1/\varepsilon)$ to bring
$J - J^\ast$ down by a factor $\varepsilon$. A step above $2/L$ makes the direction of $L$ grow and the run
diverge. The work finds $L$ with the power method and $\mu$ with inverse iteration at shift 0.
[Numerical methods](../../mathematics-for-computing/notes/numerical-methods.md#gradient-descent-is-euler) explains the
limit $2/L$ as the stability of Euler's method.

### Worked example

The four points. $`\tilde X^\top \tilde X / 4 = \begin{pmatrix} 3.5 & 1.5 \\ 1.5 & 1 \end{pmatrix}`$ has
eigenvalues $4.2026$ and $0.2974$, so $\eta = 1/L = 0.2380$ and $\kappa = 14.1$. At $w = b = 0$, $r = -y$ and

$$
J = \frac{1 + 4 + 4 + 16}{8} = 3.125, \qquad \frac{\partial J}{\partial w} = \frac{0 - 2 - 4 - 12}{4} = -4.5, \qquad \frac{\partial J}{\partial b} = -\frac{9}{4} .
$$

One step gives $w = 1.0708$, $b = 0.5354$ and $J = 0.1116$; the minimum is $J^\ast = 0.0875$ at
$w = b = 0.9$.

### Feature scaling

$\kappa(H)$ depends on the units of the features. On Airfoil Self-Noise the frequency reaches 20000 Hz and
the suction thickness 0.06 m, and the Hessian of the raw features has $\kappa \approx 2.7 \times 10^{11}$:
descent with $\eta = 1/L$ crawls along the thickness and has not converged after thousands of steps.

| scaling | $\kappa(H)$ | steps until $J - J^\ast \le 10^{-6} J^\ast$ |
|---|---|---|
| none | $2.68 \times 10^{11}$ | more than 5000 |
| min-max, to $[0, 1]$ | 153 | 1014 |
| standardised, mean 0 and standard deviation 1 | 12.1 | 62 |

The scaler learns its shift and scale on the training rows only. The closed form does not care about units:
it gives the same predictions with any scaling.

### Mini-batches and single rows

A **mini-batch** $B$ of $m$ rows estimates the gradient with $\frac{1}{m}X_B^\top r_B + \frac{\alpha}{n}w$.
Over a pass that covers every row once, the mean of these estimates is the full gradient: each step is
unbiased, but noisy, and the noise does not vanish at the minimum. With a constant rate the iterates end up
wandering around $w^\ast$. Two remedies:

- **A decreasing rate.** Robbins and Monro showed that the iterates converge when
  $\sum_t \eta_t = \infty$ (the steps can reach anywhere) and $\sum_t \eta_t^2 < \infty$ (the noise adds up
  to something finite). The **inverse** schedule $\eta_t = \eta_0/(1 + t/\tau)$, with $t$ counted in epochs,
  meets both. The **exponential** one, $\eta_0 \gamma^t$, has $\sum_t \eta_t < \infty$: it stops moving after
  a while, wherever it is.
- **Averaging.** Polyak and Juditsky showed that the mean of the iterates converges at the best rate even
  when each iterate wanders. The work averages the iterates of the last half of the epochs.

The first rate is $1/L$ for the whole batch and $`\min(1/L, \; m/\max_i \lVert(x_i, 1)\rVert^2)`$ for $m$ rows,
since one row alone can bend $J$ by up to $\lVert(x_i, 1)\rVert^2$.

| batch | updates per epoch | each update | noise |
|---|---|---|---|
| all $n$ rows | 1 | $O(nd)$ | none |
| $m$ rows | $\lceil n/m \rceil$ | $O(md)$ | falls like $1/m$ |
| 1 row | $n$ | $O(d)$ | largest |

### Checking the gradient

A gradient with a wrong sign or a missing $1/n$ still lets descent run, to the wrong place. Each component is
compared with the central difference $\big(J(w + h e_j) - J(w - h e_j)\big)/2h$, whose error is $O(h^2)$;
for a quadratic like $J$ it is exact up to rounding. The work checks the plain, the Ridge and the mini-batch
gradients at random points, with errors below $10^{-7}$.

### In the code

`regression/descent.py`: `loss_and_gradient`, `smoothness` (the power method on $H$), `Schedule` and
`descend(X, y, alpha, batch_size, epochs, schedule, average=...)`. `regression/gradient_check.py` holds the
finite differences.

## Lasso

Ridge shrinks but keeps every feature. **Lasso** charges the absolute values,

$$
P(w) = \frac{1}{2n}\lVert y_c - X_c w \rVert^2 + \alpha \lVert w \rVert_1 ,
$$

the objective of scikit-learn's `Lasso`, and its minimum has coefficients that are **exactly zero**: it
selects features. $\lvert w_j \rvert$ has no derivative at 0, so there is no closed form, and plain gradient
descent does not land on zeros.

### The soft threshold

Fix every coordinate but $w_j$. With $r$ the residual of the current $w$, define

$$
\rho_j = \frac{1}{n} x_j^\top (r + x_j w_j), \qquad z_j = \frac{1}{n}\lVert x_j \rVert^2 .
$$

Then $P$, as a function of $w_j$ alone, is $\tfrac{z_j}{2} w_j^2 - \rho_j w_j + \alpha\lvert w_j \rvert$ plus a
constant. For $w_j > 0$ the minimum is at $(\rho_j - \alpha)/z_j$, which is valid only if $\rho_j > \alpha$;
symmetrically for $w_j < 0$; and when $\lvert\rho_j\rvert \le \alpha$ the best is $w_j = 0$. Together:

```math
w_j = \frac{S(\rho_j, \alpha)}{z_j}, \qquad S(\rho, \alpha) = \mathrm{sign}(\rho)\,\max(\lvert\rho\rvert - \alpha, 0).
```

**Coordinate descent** sweeps $j = 1, \dots, d$ and repeats, updating $r$ after each change. Each sweep
costs $O(nd)$, and $P$ never rises.

### Worked example

The four points have $\rho = 4.5/4 = 1.125$ and $z = 5/4 = 1.25$. With $\alpha = 0.5$,
$w = (1.125 - 0.5)/1.25 = 0.5$; with $\alpha \ge 1.125$, $w = 0$. In general every coefficient is zero once

$$
\alpha \ge \alpha_{\max} = \frac{1}{n}\lVert X_c^\top y_c \rVert_\infty ,
$$

since at $w = 0$ every $\lvert\rho_j\rvert \le \alpha$.

### When to stop: the duality gap

The Lasso has a dual problem, $D(\nu) = \frac{1}{n}\nu^\top y_c - \frac{1}{2n}\lVert\nu\rVert^2$ over
$\lVert X_c^\top \nu \rVert_\infty \le n\alpha$, whose maximum equals the minimum of $P$. The residual scaled
to be feasible, $`\nu = s\,r`$ with $s = \min(1, n\alpha/\lVert X_c^\top r\rVert_\infty)$, gives a gap
$P(w) - D(\nu) \ge P(w) - P(w^\ast) \ge 0$. When the gap is tiny, $w$ is as good as the minimum, whatever the
steps were. The work stops when the gap is below $10^{-12}$ times $P(0)$.

### The optimality conditions

At the minimum, $`\frac{1}{n}x_j^\top r = \alpha\,\mathrm{sign}(w_j)`$ for every $w_j \neq 0$, and
$\lvert\frac{1}{n}x_j^\top r\rvert \le \alpha$ for every $w_j = 0$: a feature stays out as long as its
correlation with the residual is below $\alpha$. With orthonormal columns ($X_c^\top X_c / n = I$) the
coordinates do not interact, and Lasso is the soft threshold of least squares, $w_j = S(w_j^{\text{ols}}, \alpha)$.

### In the code

`regression/lasso.py`: `soft_threshold`, `duality_gap`, `alpha_max`, `lasso` and `lasso_path`.

## Regularisation paths

The **path** is the curve of the coefficients as $\alpha$ moves. For Ridge it is smooth, and every
coefficient approaches zero together. For Lasso it is piecewise linear: starting at $\alpha_{\max}$ with all
zeros, features enter one by one as $\alpha$ falls, in the order of their correlation with what is left to
explain. Each point of the Lasso path starts from the one before (a **warm start**), so a few sweeps suffice.

On the invented pumpkin fair of the work, twelve measurements of which four matter (water, rain, compost
and days on the vine), Lasso keeps exactly those four at $\alpha = 1.5$; the first piece of folklore, the
songs sung to the pumpkin, enters near $\alpha = 1$, and the gnomes only below about $\alpha = 0.3$.

## Common mistakes

- **Penalising the intercept.** Centring first, or leaving $b$ out of the penalty, keeps predictions
  independent of the origin of $y$.
- **Scaling with the test rows.** The mean and standard deviation come from the training part only;
  otherwise the test leaks into the model.
- **Comparing penalties across libraries without their scale.** `Ridge` penalises $\alpha\lVert w\rVert^2$
  against a sum of squares, `Lasso` $\alpha\lVert w\rVert_1$ against a mean divided by 2. The same number means
  different strengths.
- **Judging stochastic descent by its last iterate.** With a constant rate it wanders around the minimum;
  average the iterates or decrease the rate.
- **Expecting Ridge to select features.** Only the $\ell_1$ penalty gives exact zeros.

## Check yourself

1. Why does the residual of least squares add up to zero when there is an intercept?
2. With $\kappa(X) = 10^7$, how many significant digits can the normal equations lose? And QR?
3. Run `./run self-study/machine-learning/linear-regression run scaling --dataset ice-cream`. Which scaling
   converges first, and how does the number of steps relate to $\kappa$?
4. For the four points, at which $\alpha$ does Lasso set $w$ to zero? Check it with the formula for
   $\alpha_{\max}$.
5. Run `descent --schedule exponential --decay 0.5` and explain where the stochastic run stops.

## References

- HASTIE, T.; TIBSHIRANI, R.; FRIEDMAN, J. The Elements of Statistical Learning. 2. ed. Springer, 2009.
  Chapter 3: least squares, Ridge with the singular values, the Lasso and its path.
- BISHOP, C. M. Pattern Recognition and Machine Learning. Springer, 2006. Chapter 3: linear models for
  regression, regularised least squares and sequential (stochastic) learning.
- MURPHY, K. P. Machine Learning: A Probabilistic Perspective. MIT Press, 2012. Chapter 7 (linear
  regression) and chapter 13 (sparse models and coordinate descent for the Lasso).
- BOYD, S.; VANDENBERGHE, L. Convex Optimization. Cambridge University Press, 2004. Section 9.3: gradient
  descent and its dependence on the condition number.
- HOERL, A. E.; KENNARD, R. W. Ridge regression, 1970; TIBSHIRANI, R. Regression shrinkage and selection via
  the lasso, 1996; FRIEDMAN, J.; HASTIE, T.; TIBSHIRANI, R. Regularization paths via coordinate descent,
  2010; ROBBINS, H.; MONRO, S. A stochastic approximation method, 1951; POLYAK, B. T.; JUDITSKY, A. B.
  Acceleration of stochastic approximation by averaging, 1992.

The DOIs and ISBNs, and where they were checked, are in the [self-study references](../../docs/references/self-study.md).
