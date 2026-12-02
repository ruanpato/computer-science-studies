**English** · [Português](linear-algebra.pt-BR.md)

# Linear algebra on a computer

How a computer solves $Ax = b$, fits a line to noisy points and finds the largest eigenvalue of a matrix,
and why the answer it prints can be wrong in its last digits, or in all of them. Each method below is a
short algorithm on rows and columns; what makes them interesting is what rounding does to them.

**Before reading:** matrices and vectors, the product $Ax$, the transpose, the identity, what a determinant
and an inverse are, and that a double holds about 16 significant decimal digits.
**In this repository:** [computational linear algebra](../linear-algebra/README.md), which implements every
method here and compares it with NumPy.

```mermaid
flowchart TD
    Q{What is asked?} -->|A x = b, A square| LU[Gaussian elimination / LU with partial pivoting]
    Q -->|more equations than unknowns| LS{Is A well conditioned?}
    LS -->|yes, and speed matters| NE[normal equations with Cholesky]
    LS -->|not sure| QR[QR by Householder reflections]
    Q -->|the largest eigenvalue| PM[power method]
    Q -->|the eigenvalue near s| II[inverse iteration with shift s]
    Q -->|the first k of a symmetric A| DF[power method with deflation]
    LU --> K[check kappa A: how many digits can be trusted]
```

## Gaussian elimination

A system of $n$ equations in $n$ unknowns does not change its solution when one equation is replaced by
itself minus a multiple of another, or when two equations swap places. Elimination uses these two moves to
reach an *upper triangular* system, whose last equation has one unknown, the one before it two, and so on.

### How it works

Write the system as the augmented matrix $[A \mid b]$. For each column $k = 1, \dots, n-1$:

1. **Pivot.** Find the row $p \ge k$ with the largest $|a_{pk}|$ and swap rows $p$ and $k$ (*partial
   pivoting*). If every $a_{pk}$ is zero, the matrix is singular.
2. **Eliminate.** For each row $i > k$, compute the multiplier $m_{ik} = a_{ik} / a_{kk}$ and do
   $R_i \leftarrow R_i - m_{ik} R_k$, which puts a zero in $a_{ik}$.

Then solve $Ux = c$ by *back substitution*, from the last row up:

$$
x_i = \frac{1}{u_{ii}} \Bigl( c_i - \sum_{j > i} u_{ij} x_j \Bigr), \qquad i = n, n-1, \dots, 1.
$$

### Worked example

Madame Grizelda brews $x$ sleeping, $y$ giggling and $z$ levitation potions; three herbs give three equations
(`examples/potion-shop.txt`):

```math
\left[\begin{array}{ccc|c} 0 & 1 & 4 & 13 \\ 2 & 1 & 3 & 19 \\ 1 & 3 & 1 & 21 \end{array}\right]
\xrightarrow{R_1 \leftrightarrow R_2}
\left[\begin{array}{ccc|c} 2 & 1 & 3 & 19 \\ 0 & 1 & 4 & 13 \\ 1 & 3 & 1 & 21 \end{array}\right]
\xrightarrow{R_3 - \frac12 R_1}
\left[\begin{array}{ccc|c} 2 & 1 & 3 & 19 \\ 0 & 1 & 4 & 13 \\ 0 & 2.5 & -0.5 & 11.5 \end{array}\right]
```

In column 2 the largest entry is $2.5$, in row 3, so the rows swap again, and the multiplier is
$1 / 2.5 = 0.4$:

```math
\left[\begin{array}{ccc|c} 2 & 1 & 3 & 19 \\ 0 & 2.5 & -0.5 & 11.5 \\ 0 & 1 & 4 & 13 \end{array}\right]
\xrightarrow{R_3 - 0.4 R_2}
\left[\begin{array}{ccc|c} 2 & 1 & 3 & 19 \\ 0 & 2.5 & -0.5 & 11.5 \\ 0 & 0 & 4.2 & 8.4 \end{array}\right]
```

Back substitution: $z = 8.4 / 4.2 = 2$, then $y = (11.5 + 0.5 \cdot 2) / 2.5 = 5$, then
$x = (19 - 5 - 3 \cdot 2) / 2 = 4$. The program prints these stages with `solve --steps`.

### Why pivot

Without the first swap, elimination would divide by $0$. A pivot that is tiny instead of zero is worse,
because nothing stops it. Take $`A = \begin{bmatrix} 10^{-20} & 1 \\ 1 & 1 \end{bmatrix}`$ and $b = (1, 2)$,
whose solution is very close to $(1, 1)$. The multiplier is $10^{20}$, and the second row becomes
$1 - 10^{20}$, which rounds to $-10^{20}$: the information in the $1$ is gone, and back substitution returns
$x_1 = 0$. With the swap the multiplier is $10^{-20}$ and both unknowns come out right. Partial pivoting keeps
every $|m_{ik}| \le 1$, so no row is multiplied into a much larger one.

### Cost

Column $k$ updates $(n - k)^2$ entries with one multiplication and one subtraction each:

$$
\sum_{k=1}^{n-1} 2 (n-k)^2 \approx \frac{2}{3} n^3 \text{ operations},
$$

and back substitution costs $n^2$. Doubling $n$ multiplies the time by about eight.

### In the code

`linear_algebra/elimination.py`: `gaussian_elimination` builds `[A | b]`, picks the pivot with
`np.argmax(np.abs(augmented[k:, k]))`, and does one row operation per line,
`augmented[i, k:] -= multiplier * augmented[k, k:]`; `back_substitution` is the formula above.
`pivoting="none"` skips the swap, to show the $10^{-20}$ case.

## LU factorisation

Elimination forgets its multipliers once it has used them. Keeping them gives a factorisation
$PA = LU$: $P$ is the permutation of the swaps, $L$ is unit lower triangular with the multipliers below its
diagonal, and $U$ is the triangular matrix elimination ends with. The work is done once, and each new right
side then costs only two triangular solves:

$$
Ax = b \iff LUx = Pb \iff Ly = Pb \text{ and } Ux = y.
$$

### Worked example

The potion matrix swapped rows 1 and 2, then rows 2 and 3, so the rows of $LU$ are rows 2, 3 and 1 of $A$.
The multipliers $\tfrac12$ and $0.4$ go into $L$, moving with their rows when the rows swap:

```math
\underbrace{\begin{bmatrix} 0 & 1 & 0 \\ 0 & 0 & 1 \\ 1 & 0 & 0 \end{bmatrix}}_{P}
\underbrace{\begin{bmatrix} 0 & 1 & 4 \\ 2 & 1 & 3 \\ 1 & 3 & 1 \end{bmatrix}}_{A}
=
\underbrace{\begin{bmatrix} 1 & 0 & 0 \\ 0.5 & 1 & 0 \\ 0 & 0.4 & 1 \end{bmatrix}}_{L}
\underbrace{\begin{bmatrix} 2 & 1 & 3 \\ 0 & 2.5 & -0.5 \\ 0 & 0 & 4.2 \end{bmatrix}}_{U}.
```

Row 2 of $LU$ is $0.5 \cdot (2, 1, 3) + (0, 2.5, -0.5) = (1, 3, 1)$, row 3 of $A$, as it should be.

**Determinant.** $\det P \det A = \det L \det U$, with $\det L = 1$ and $\det P = (-1)^s$ for $s$ swaps:

$$
\det A = (-1)^s \prod_{i=1}^{n} u_{ii} = (-1)^2 \cdot 2 \cdot 2.5 \cdot 4.2 = 21,
$$

the same as the cofactor expansion $0 - 1 \cdot (2 - 3) + 4 \cdot (6 - 1) = 21$, at $O(n^3)$ instead of $O(n!)$.

**Inverse.** $AX = I$ is $n$ systems with the columns of $I$ as right sides: one factorisation and $2n$
triangular solves, about $2n^3$ operations in all. To solve $Ax = b$, the factorisation is cheaper and more
accurate than forming $A^{-1}$ and multiplying.

### In the code

`linear_algebra/lu.py`: `lu_decompose` updates the block below and to the right of each pivot in one
NumPy step, `upper[k + 1 :, k:] -= np.outer(lower[k + 1 :, k], upper[k, k:])`, and `perm` records where each
row came from, so that `A[perm] == L @ U`. `LU.solve`, `LU.determinant` and `LU.inverse` follow the formulas
above.

## Conditioning

Some systems amplify small changes in their data. The **condition number**

```math
\kappa(A) = \lVert A \rVert \, \lVert A^{-1} \rVert \ge 1
```

bounds the amplification: if $b$ changes by $\delta b$, the solution changes by $\delta x$ with

```math
\frac{\lVert \delta x \rVert}{\lVert x \rVert} \le \kappa(A) \, \frac{\lVert \delta b \rVert}{\lVert b \rVert}.
```

It belongs to the problem, not to the algorithm. A good algorithm is *backward stable*: it returns the exact
solution of a nearby problem, $(A + \delta A)\hat{x} = b$ with $\lVert \delta A \rVert / \lVert A \rVert$ a
small multiple of $\varepsilon = 2^{-52} \approx 2.2 \times 10^{-16}$. Elimination with partial pivoting is
backward stable in practice, so its relative error is about $`\kappa(A)\,\varepsilon`$, and
$\log_{10} \kappa(A)$ is roughly the number of digits lost. The code uses the 1-norm, the largest column sum
of $|a_{ij}|$.

### Worked example: the wobbly bridge

Two surveyors give two almost parallel lines (`examples/wobbly-bridge.txt`):

```math
A = \begin{bmatrix} 1 & 1 \\ 1 & 1.0001 \end{bmatrix},\quad
A^{-1} = \begin{bmatrix} 10001 & -10000 \\ -10000 & 10000 \end{bmatrix},\quad
\kappa_1(A) = 2.0001 \cdot 20001 \approx 40004.
```

With $b = (2, 2.0001)$ the solution is $(1, 1)$. Change $b_2$ by $0.0001$ and $`\delta x = A^{-1} \delta b =
(-1, 1)`$: the solution moves to $(0, 2)$. A change of $5 \times 10^{-5}$ in $b$, relative to its size,
became a change of $1$ in $x$, a factor of $20001$, within the bound of $40004$.

### Worked example: Hilbert matrices

The Hilbert matrix $h_{ij} = 1/(i + j - 1)$ is the classic ill-conditioned matrix. Its inverse has integer
entries, known in closed form, so its exact condition number can be computed: $\kappa_1(H_3) = 748$,
$\kappa_1(H_4) = 28375$, and it grows about 30 times with each $n$. Solving $H_n x = H_n \mathbf{1}$, whose
answer is $\mathbf{1} = (1, \dots, 1)$, gave in the container:

| $n$ | $\kappa_1(H_n)$ | digits lost | error of the LU here | error of `numpy.linalg.solve` |
|---|---|---|---|---|
| 4 | $2.8 \times 10^{4}$ | 4.5 | $2.4 \times 10^{-13}$ | $6.6 \times 10^{-14}$ |
| 8 | $3.4 \times 10^{10}$ | 10.5 | $2.3 \times 10^{-7}$ | $1.2 \times 10^{-7}$ |
| 12 | $3.8 \times 10^{16}$ | 16.6 | $8.4 \times 10^{-2}$ | $7.0 \times 10^{-1}$ |

LAPACK does no better than the twenty lines of Python: the digits are lost to the problem, not to the code.
`run conditioning` prints the whole table.

## Least squares

With more equations than unknowns, $Ax = b$ usually has no solution. Least squares asks for the $x$ that
makes the residual $r = b - Ax$ as short as possible, $\min_x \lVert Ax - b \rVert_2$. Geometrically, $Ax$ is
the point of the column space of $A$ closest to $b$, so $r$ is perpendicular to every column:

$$
A^\top (b - Ax) = 0 \iff A^\top A x = A^\top b,
$$

the **normal equations**. The same comes from setting the gradient of $\lVert Ax - b \rVert^2$,
$2A^\top(Ax - b)$, to zero. When the columns of $A$ are independent, $A^\top A$ is symmetric positive
definite, and the Cholesky factorisation solves them.

### Cholesky

A symmetric positive definite matrix factors as $A = LL^\top$ with $L$ lower triangular and a positive
diagonal, column by column:

$$
l_{jj} = \sqrt{a_{jj} - \sum_{k<j} l_{jk}^2}, \qquad
l_{ij} = \frac{1}{l_{jj}} \Bigl( a_{ij} - \sum_{k<j} l_{ik} l_{jk} \Bigr) \quad (i > j).
$$

It needs no pivoting and half the work of LU, $\tfrac13 n^3$. A square root of a number $\le 0$ means the
matrix is not positive definite, at least not in floating point.

### Worked example: a line through three points

Fit $y = c_0 + c_1 t$ to $(0, 1)$, $(1, 2)$, $(2, 4)$:

```math
A = \begin{bmatrix} 1 & 0 \\ 1 & 1 \\ 1 & 2 \end{bmatrix},\;
A^\top A = \begin{bmatrix} 3 & 3 \\ 3 & 5 \end{bmatrix},\;
A^\top y = \begin{bmatrix} 7 \\ 10 \end{bmatrix}
\;\Rightarrow\;
\begin{bmatrix} c_0 \\ c_1 \end{bmatrix} = \frac{1}{6}\begin{bmatrix} 5 & -3 \\ -3 & 3 \end{bmatrix}
\begin{bmatrix} 7 \\ 10 \end{bmatrix} = \begin{bmatrix} 5/6 \\ 3/2 \end{bmatrix}.
```

The fitted values are $(0.833, 2.333, 3.833)$, the residual is $r = (1/6, -1/3, 1/6)$, and indeed
$A^\top r = (0, 0)$. For Sir Slimesalot's eleven readings, `run fit examples/snail-race.txt` gives
$c_1 \approx 3.12$ cm per minute.

### QR, and why the normal equations can fail

$\kappa(A^\top A) = \kappa(A)^2$ in the 2-norm: forming $A^\top A$ squares the condition number before any
solving begins. The **Läuchli matrix** shows the extreme case:

```math
A = \begin{bmatrix} 1 & 1 \\ \epsilon & 0 \\ 0 & \epsilon \end{bmatrix},\qquad
A^\top A = \begin{bmatrix} 1 + \epsilon^2 & 1 \\ 1 & 1 + \epsilon^2 \end{bmatrix}.
```

For $\epsilon = 10^{-8}$, $\epsilon^2 = 10^{-16}$ is below $\varepsilon/2$, so $1 + \epsilon^2$ rounds to $1$
and the computed $A^\top A$ is singular, while $A$ has independent columns and
$\kappa_2(A) \approx \sqrt{2}/\epsilon$. Cholesky meets a zero pivot and stops.

The way around is to factor $A = QR$, with $Q$ ($m \times n$) having orthonormal columns and $R$ ($n \times n$)
upper triangular. Since $Q$ keeps lengths,

$$
\lVert Ax - b \rVert^2 = \lVert Rx - Q^\top b \rVert^2 + \lVert (I - QQ^\top) b \rVert^2,
$$

and only the first term depends on $x$: solve $Rx = Q^\top b$ by back substitution. $R$ has the condition
number of $A$, not its square. For the Läuchli matrix with $`b = A\,(1, 1)`$, QR returned $(1, 1)$ with an
error below $10^{-15}$ in the container.

For the three points above, Gram-Schmidt on the columns gives $q_1 = (1, 1, 1)/\sqrt{3}$, $r_{11} = \sqrt{3}$,
$r_{12} = q_1 \cdot (0, 1, 2) = \sqrt{3}$, then $`(0, 1, 2) - \sqrt{3}\, q_1 = (-1, 0, 1)`$, so $r_{22} = \sqrt{2}$
and $q_2 = (-1, 0, 1)/\sqrt{2}$. Then $`Q^\top y = (7/\sqrt{3},\, 3/\sqrt{2})`$, and $`\sqrt{2}\, c_1 = 3/\sqrt{2}`$
gives $c_1 = 3/2$, and $`\sqrt{3}\, c_0 + \sqrt{3} \cdot 3/2 = 7/\sqrt{3}`$ gives $c_0 = 5/6$, as before.

### Householder reflections

Gram-Schmidt loses orthogonality in floating point. The code builds $Q$ from reflections instead. For a
vector $x$, the reflection

$$
H = I - 2 v v^\top, \qquad v = \frac{x - \alpha e_1}{\lVert x - \alpha e_1 \rVert}, \qquad
\alpha = -\mathrm{sign}(x_1) \lVert x \rVert,
$$

maps $x$ to $\alpha e_1$: a whole column becomes zero below its first entry in one step. The sign of $\alpha$
makes $x_1 - \alpha$ a sum of two numbers of the same sign, which never cancels. Applying $H_1, \dots, H_n$ to
the columns in turn gives $R = H_n \cdots H_1 A$ and $Q = H_1 \cdots H_n$. Each $H_k$ is orthogonal, so the
rounding errors do not grow. For $x = (3, 4, 0)$, $\alpha = -5$, $v \propto (8, 4, 0)$ and $Hx = (-5, 0, 0)$.

| Method | Operations for $A$ of $m \times n$ | Digits lost, about |
|---|---|---|
| normal equations with Cholesky | $mn^2 + \tfrac13 n^3$ | $2 \log_{10} \kappa(A)$ |
| QR by Householder | $2mn^2 - \tfrac23 n^3$ | $\log_{10} \kappa(A)$ |

### In the code

`linear_algebra/cholesky.py` has `cholesky`; `linear_algebra/qr.py` has `householder_vector` and
`qr_decompose`; `linear_algebra/least_squares.py` has `lstsq_normal`, which is
`cholesky_solve(cholesky(A.T @ A), A.T @ b)`, and `lstsq_qr`, which refuses a diagonal entry of $R$ below
$`\max(m, n)\,\varepsilon \max_j |r_{jj}|`$, as dependent columns.

## Eigenvalues by iteration

An eigenvector $v$ of $A$ keeps its direction: $Av = \lambda v$. The eigenvalues are the roots of
$\det(A - \lambda I)$, but finding roots of a polynomial of degree $n$ is itself badly conditioned, so
numerical methods iterate on vectors instead.

### The power method

Multiply a vector by $A$ again and again. If $x_0 = \sum_i c_i v_i$ in a basis of eigenvectors with
$|\lambda_1| > |\lambda_2| \ge \dots$, then

$$
A^k x_0 = \lambda_1^k \Bigl( c_1 v_1 + \sum_{i \ge 2} c_i \Bigl(\frac{\lambda_i}{\lambda_1}\Bigr)^k v_i \Bigr),
$$

and every term but the first fades like $|\lambda_2 / \lambda_1|^k$. Normalising at each step keeps the
numbers in range:

```text
x = random unit vector
repeat:
    y = A x
    lambda = x . y              # the Rayleigh quotient of the unit vector x
    stop when |y - lambda x| <= tol * |lambda|
    x = y / |y|
```

For a symmetric matrix the Rayleigh quotient is twice as accurate as the vector: its error shrinks like
$|\lambda_2/\lambda_1|^{2k}$. If $c_1 = 0$ the method cannot see $v_1$; a random start makes that
unlikely, and rounding brings $v_1$ in anyway. If $|\lambda_1| = |\lambda_2|$, as for $2$ and $-2$, it never
settles.

### Worked example

$`A = \begin{bmatrix} 2 & 1 \\ 1 & 2 \end{bmatrix}`$ has eigenvalues $3$ and $1$. From $x_0 = (1, 0)$:

| $k$ | $x_k$ (up to length) | $\lambda_k = x_k^\top A x_k / x_k^\top x_k$ | error | error ratio |
|---|---|---|---|---|
| 0 | $(1, 0)$ | $2$ | $1$ | |
| 1 | $(2, 1)$ | $14/5 = 2.8$ | $0.2$ | $0.2$ |
| 2 | $(5, 4)$ | $122/41 \approx 2.9756$ | $0.0244$ | $0.122$ |
| 3 | $(14, 13)$ | $1094/365 \approx 2.99726$ | $0.00274$ | $0.112$ |

The ratio approaches $(1/3)^2 \approx 0.111$, and $x_k$ approaches $(1, 1)/\sqrt{2}$.

For the gossip of Mossy Hollow (`examples/cat-gossip.txt`) each column of $A$ adds up to 1, so
$\mathbf{1}^\top A = \mathbf{1}^\top$ and $1$ is an eigenvalue, the largest in size. Its eigenvector, scaled to
add up to 1, is the share of gossip each cat holds in the long run: the stationary distribution of a Markov
chain, the idea behind ranking web pages by links.

### Inverse iteration and deflation

The eigenvalues of $(A - sI)^{-1}$ are $1/(\lambda_i - s)$, and the largest of these belongs to the
$\lambda_i$ nearest $s$. So the power method on $(A - sI)^{-1}$ finds the eigenvalue nearest any **shift**
$s$. The code factors $A - sI$ once by LU and solves with it at each step, never forming the inverse. The
closer $s$ is, the faster it converges: for the dragon matrix the shift $1$ took 77 iterations to reach
$\lambda = 1.441$, and the shift $1.3$ took 13.

For a symmetric $A$ with orthonormal eigenvectors, **Hotelling's deflation** removes a found pair:

$$
B = A - \lambda_1 v_1 v_1^\top \quad\Rightarrow\quad Bv_1 = 0,\quad Bv_i = \lambda_i v_i \ (i \ge 2),
$$

and the power method on $B$ finds $\lambda_2$. For a covariance matrix these are the *principal components*:
the directions in which the data spread the most. The three eigenpairs of the dragon covariance are
$5.66$, $1.44$ and $0.40$, and the first, mostly wingspan and flame length, explains
$5.66 / 7.5 \approx 75$% of the total variance $`\mathrm{tr}\,A = 7.5`$.

### Cost

Each iteration of the power method costs one product, $2n^2$ operations, and the number of iterations
depends on the ratio $|\lambda_2 / \lambda_1|$, not on $n$. Inverse iteration costs $\tfrac23 n^3$ once and
$2n^2$ per step.

### In the code

`linear_algebra/eigen.py`: `power_method` returns an `EigenPair` with the value, the unit vector, the
number of iterations, the residual $\lVert Av - \lambda v \rVert$ and the history of the estimates;
`inverse_iteration` and `symmetric_eigenpairs` build on it. `run eigen` prints the first estimates and
their errors.

## Common mistakes

- **Inverting to solve.** `inv(A) @ b` does about three times the work of a factorisation and is less
  accurate; solve with the factors instead.
- **Trusting a small residual.** A backward stable solver always leaves a small $\lVert Ax - b \rVert$, even
  when $x$ is wrong in every digit: for $H_{12}$ the residual is tiny and the error is $10^{-1}$. Look at
  $\kappa(A)$ as well.
- **Testing for singularity with $\det A = 0$.** $\det(0.1 I_{100}) = 10^{-100}$ for a perfectly conditioned
  matrix; the condition number, not the determinant, says whether a matrix is nearly singular.
- **Using the normal equations on nearly dependent columns.** Polynomial fits of high degree and features on
  very different scales make $\kappa(A)$ large; $\kappa(A)^2$ can then pass $10^{16}$.
- **Comparing eigenvectors without their sign.** If $v$ is an eigenvector, so is $-v$; tests compare them up
  to sign.

## Check yourself

1. Why does partial pivoting keep every multiplier in $[-1, 1]$, and why does that matter?
2. A matrix has $\kappa(A) = 10^{10}$. About how many correct digits can you expect in the solution of
   $Ax = b$ in double precision?
3. Show that $\kappa_2(A^\top A) = \kappa_2(A)^2$ using the singular values of $A$.
4. Run `solve examples/potion-shop.txt --no-pivoting`, and explain the message.
5. With `eigen examples/dragon-measurements.txt --shift s`, find a shift that reaches $\lambda = 0.397$ in
   fewer than ten iterations.
6. Fit `examples/snail-race.txt` with degrees 1 and 2: does the quadratic term say the snail speeds up?

## References

- TREFETHEN, L. N.; BAU, D. Numerical Linear Algebra. SIAM, 1997. Conditioning and stability, Householder QR,
  least squares and the power method, in short lectures.
- GOLUB, G. H.; VAN LOAN, C. F. Matrix Computations. 4. ed. Johns Hopkins University Press, 2013. The
  reference for the algorithms and their costs: LU, Cholesky, QR and the eigenvalue iterations.
- HIGHAM, N. J. Accuracy and Stability of Numerical Algorithms. 2. ed. SIAM, 2002. Rounding error analysis:
  why elimination with partial pivoting is backward stable, and when it is not.
- ANTON, H.; RORRES, C. Álgebra linear com aplicações. 8. ed. Bookman, 2001. An introductory text, in
  Portuguese, on systems, determinants, inverses and eigenvalues.
- BOLDRINI, J. L. et al. Álgebra linear. 3. ed. HARBRA, 1986. An introductory text, in Portuguese, on
  systems, determinants and eigenvalues.
- LEON, S. J. Álgebra linear com aplicações. 4. ed. LTC, 1999. An introductory text, in Portuguese, with
  applications.
- HOUSEHOLDER, A. S. Unitary Triangularization of a Nonsymmetric Matrix. Journal of the ACM, 5(4), 339–342,
  1958. The reflections of QR.
- VON MISES, R.; POLLACZEK-GEIRINGER, H. Praktische Verfahren der Gleichungsauflösung. ZAMM, 9(1), 58–77,
  1929. The power method.
- HILBERT, D. Ein Beitrag zur Theorie des Legendre'schen Polynoms. Acta Mathematica, 18, 155–159, 1894. The
  matrix named after him.
- LÄUCHLI, P. Jordan-Elimination und Ausgleichung nach kleinsten Quadraten. Numerische Mathematik, 3(1),
  226–240, 1961. The matrix named after him.

Where and when each entry was checked is in the
[mathematics for computing references](../../docs/references/mathematics-for-computing.md).
