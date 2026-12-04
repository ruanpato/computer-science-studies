**English** · [Português](support-vector-machines.pt-BR.md)

# Support vector machines and kernels

Two classes and a line between them: many lines do it, and a support vector machine takes the one with the widest
empty road around it. That choice is a convex problem with a twin, the dual, and the two together prove their own
answer. The twin only needs products of samples, and replacing that product by another one, a kernel, bends the road
without touching the algorithm. This note derives the two problems, two ways to solve them, and the kernel trick.

**Before reading:** lines as $w^\top x + b = 0$, gradients, and the logistic regression as the neighbour with another
loss (see [Logistic regression and Naive Bayes](logistic-regression-and-naive-bayes.md)).
**In this repository:** [support vector machines from scratch](../machine-learning/support-vector-machines/README.md),
where every example below comes from. The [Titanic competition](../../machine-learning/titanic-competition/README.md)
uses the one of scikit-learn.

## The widest road

Vila Sossego wants a road between the geese of Dona Zulmira and the tomatoes of Seu Anselmo. Write the class of
sample $i$ as $`y_i \in \{-1, 1\}`$, goose or tomato, and let the model be

```math
f(x) = w^\top x + b, \qquad \text{answer} = \text{sign of } f(x) .
```

The line $f(x) = 0$ is the middle of the road. A line does not change when $w$ and $b$ are multiplied by the same
number, so the scale is free, and we fix it by asking that the closest samples have $|f(x)| = 1$. The edges of the
road are then the lines $f(x) = -1$ and $f(x) = 1$. Going from $x$ to $`x + t\,w / \lVert w \rVert`$ changes $f$ by
$`t \lVert w \rVert`$, so each edge is at the distance

```math
\frac{1}{\lVert w \rVert} \quad \text{from the middle, and the road is} \quad \frac{2}{\lVert w \rVert} \quad \text{wide.}
```

The widest road is the one with the shortest $w$ that still keeps everybody off it:

```math
\min_{w, b} \ \tfrac12 \lVert w \rVert^2 \qquad \text{with} \quad y_i\, (w^\top x_i + b) \ge 1 \ \text{for every } i .
```

### When nobody can be kept off it

After a windy night geese and tomatoes are mixed, and no line satisfies all of that. Let each sample break its
condition by $\xi_i \ge 0$, at a price $C$ for each unit:

```math
\min_{w, b, \xi} \ \tfrac12 \lVert w \rVert^2 + C \sum_{i=1}^n \xi_i \qquad \text{with} \quad
y_i\, (w^\top x_i + b) \ge 1 - \xi_i, \quad \xi_i \ge 0 .
```

For given $w$ and $b$ the cheapest $\xi_i$ is $\max(0, 1 - y_i f(x_i))$, the **hinge loss** of the sample. So the
problem is the same as one without conditions, the **primal**:

```math
P(w, b) = \tfrac12 \lVert w \rVert^2 + C \sum_{i=1}^n \max\bigl(0,\ 1 - y_i\, (w^\top x_i + b)\bigr) .
```

A squared penalty plus a loss: the skeleton of the logistic regression, with another loss. The difference is the flat
part. From $y_i f(x_i) = 1$ on, a sample costs nothing and pulls nothing. Those that still pull, or that stand exactly
on their edge and hold it, are the **support vectors**.

### Worked example

Six stakes, in metres. Geese at $(2, 0)$, $(0, 2)$ and $(1, 0)$; tomatoes at $(3, 3)$, $(4, 3)$ and $(3, 5)$. The
closest geese are on the line $x + y = 2$ and the closest tomato on $x + y = 6$. Try the road between these two lines:
its middle is $x + y = 4$, and the scale that gives $-1$ and $1$ at the edges is

```math
w = \bigl(\tfrac12, \tfrac12\bigr), \qquad b = -2, \qquad f(x, y) = \tfrac12 x + \tfrac12 y - 2 .
```

| Sample | Class | $f$ | $y_i f(x_i)$ | Where |
|---|---|---:|---:|---|
| $(2, 0)$ and $(0, 2)$ | goose | $-1$ | $1$ | on the edge |
| $(1, 0)$ | goose | $-3/2$ | $3/2$ | beyond it |
| $(3, 3)$ | tomato | $1$ | $1$ | on the edge |
| $(4, 3)$ | tomato | $3/2$ | $3/2$ | beyond it |
| $(3, 5)$ | tomato | $2$ | $2$ | beyond it |

Nobody is on the road, so $P = \tfrac12 \lVert w \rVert^2 = \tfrac14$, and the road is
$`2 / \lVert w \rVert = 2 \sqrt2 \approx 2.83`$ m wide. Is there a wider one? The picture says no. The dual will prove
it.

### What C does

A small $C$ makes it cheap to leave samples on the road, so the road is wide, and many samples have a say. A large $C$
makes each of them expensive, and the road narrows until it only obeys the few around the line. On the 120 samples of
the windy morning (`run knobs`), with 4,000 new ones drawn by the same recipe:

| $C$ | Support vectors | $1 / \lVert w \rVert$, in metres | Right on its samples | Right on new ones |
|---:|---:|---:|---:|---:|
| 0.001 | 63 | 6.24 | 0.933 | 0.914 |
| 0.01 | 35 | 2.85 | 0.967 | 0.925 |
| 0.1 | 22 | 1.45 | 0.975 | 0.923 |
| 1 | 16 | 0.96 | 0.967 | 0.926 |
| 10 | 16 | 0.88 | 0.975 | 0.922 |

## Going down the hinge

### A slope where there is none

$P$ is convex, and it has a corner wherever a sample has $y_i f(x_i) = 1$. At a corner there is no gradient. There are
**subgradients**: any vector $g$ with $P(v) \ge P(u) + g^\top (v - u)$ for all $v$, the slope of a plane that touches
the function at $u$ and never goes above it. For the hinge as a function of the margin $m = y f(x)$, the slope is $-1$
for $m < 1$, $0$ for $m > 1$, and anything between the two at $m = 1$. So, with a share $s_i$ from 0 to 1 that is 1
below the edge and 0 above it,

```math
\partial_w P \ni w - C \sum_i s_i\, y_i\, x_i, \qquad \partial_b P \ni - C \sum_i s_i\, y_i .
```

In words: $w$ shrinks by itself, and each sample that is on the road or on the wrong side pulls it with the force $C$.

### How it works

```text
w = 0
for t = 1, 2, 3, ...
    b = the intercept that minimises the hinge losses, with this w
    s = how much each sample pulls there: 1 below its edge, 0 above it, a share on it
    v = C * sum of s_i y_i x_i
    w = (1 - 2/(t + 1)) w + 2/(t + 1) v
```

Two details make it work well.

**The intercept is not walked, it is solved.** With $w$ fixed, the losses are a convex function of one number $b$,
made of straight pieces with a corner at $b_i = y_i - w^\top x_i$ for each sample. Sort the corners and take the one
where the slope changes sign. The samples on that corner pull with the share that makes $\sum_i s_i y_i = 0$. What is
left, $\min_b P(w, b)$, is a function of $w$ alone.

**The step comes from the curvature.** That function contains $`\tfrac12 \lVert w \rVert^2`$, so it curves upwards at
least as much as a parabola of curvature 1. For such functions the step $2 / (t + 1)$ gives an error that falls like
$1/t$. A constant step would keep jumping from one side of a corner to the other.

### Cost

Each step costs $O(nd)$ for the products and $O(n \log n)$ for the intercept, and no matrix of $n \times n$ is needed.
The price is the $1/t$: each new digit costs ten times more steps. On the windy morning (`run race`), the distance to
the best value, as a share of it, is at most

| Steps | 1 | 10 | 100 | 1,000 | 10,000 |
|---|---:|---:|---:|---:|---:|
| gap / value | 5.97 | 5.97 | 1.49 | 0.038 | 0.00043 |

How can it say "at most" without knowing the best value? That number is the **duality gap**, which comes next.

### In the code

[linear.py](../machine-learning/support-vector-machines/svm/linear.py) is the loop, and `best_intercept` and
`subgradient` are in [objective.py](../machine-learning/support-vector-machines/svm/objective.py). A test compares the
subgradient with finite differences at 200 lines where no sample is near its corner, and checks the definition itself
at a line where three samples are on it.

## The dual

### Derivation

Go back to the problem with $\xi$, and charge for each broken condition instead of forbidding it. With a multiplier
$\alpha_i \ge 0$ for $y_i f(x_i) \ge 1 - \xi_i$ and $\mu_i \ge 0$ for $\xi_i \ge 0$, the **Lagrangian** is

```math
L(w, b, \xi, \alpha, \mu) = \tfrac12 \lVert w \rVert^2 + C \sum_i \xi_i
- \sum_i \alpha_i \bigl( y_i\, (w^\top x_i + b) - 1 + \xi_i \bigr) - \sum_i \mu_i\, \xi_i .
```

At a point that respects the conditions, the last two sums subtract something that is not negative, so
$L \le \tfrac12 \lVert w \rVert^2 + C \sum_i \xi_i$ there, for any multipliers. Then the minimum of $L$ over **all**
$w$, $b$ and $\xi$ is below the value of every allowed point. To find that minimum, set the derivatives to zero:

```math
\begin{aligned}
\frac{\partial L}{\partial w} = 0 &\ \Rightarrow\ w = \sum_i \alpha_i\, y_i\, x_i \cr
\frac{\partial L}{\partial b} = 0 &\ \Rightarrow\ \sum_i \alpha_i\, y_i = 0 \cr
\frac{\partial L}{\partial \xi_i} = 0 &\ \Rightarrow\ \alpha_i + \mu_i = C, \ \text{so} \ 0 \le \alpha_i \le C .
\end{aligned}
```

If the second or the third fails, $L$ is linear in $b$ or in $\xi_i$ with a slope, its minimum is $-\infty$, and the
bound says nothing. Where they hold, the terms with $b$ and $\xi$ vanish, and the first one put into the rest leaves

```math
D(\alpha) = \sum_i \alpha_i - \tfrac12 \sum_i \sum_j \alpha_i\, \alpha_j\, y_i\, y_j\, x_i^\top x_j,
\qquad 0 \le \alpha_i \le C, \quad \sum_i \alpha_i\, y_i = 0 .
```

Maximising $D$ gives the best of these lower bounds: this is the **dual**. We have shown **weak duality**, that
$D(\alpha) \le P(w, b)$ for every allowed $\alpha$ and every line. Because the problem is convex and its conditions
are linear, the best values are also equal: **strong duality** (Boyd and Vandenberghe, chapter 5).

### The answer proves itself

Take any line and any allowed $\alpha$. The best value is between $D(\alpha)$ and $P(w, b)$, so the line is at most
$P - D$ above the best one. When the two meet, both are optimal, and nobody has to trust the program that found them.

This is how the descent above knows where it is. Its $w$ is always a weighted mean of vectors
$`v = \sum_i (C s_i)\, y_i\, x_i`$. The same mean of the numbers $C s_i$ is an $\alpha$ that the dual allows, because
$0 \le C s_i \le C$ and $\sum_i s_i y_i = 0$. The lower bound costs nothing. Seen from the dual, the same loop is the
method of Frank and Wolfe, also called conditional gradient (Bach, 2015).

### Who holds the road

At the best pair of points the Lagrangian subtracts exactly zero, so each product is zero:
$\alpha_i (y_i f(x_i) - 1 + \xi_i) = 0$ and $`(C - \alpha_i)\, \xi_i = 0`$. These are the conditions of Karush, Kuhn
and Tucker, and they sort the samples into three groups:

| $\alpha_i$ | $y_i f(x_i)$ | The sample is | Its say |
|---|---|---|---|
| $0$ | $\ge 1$ | off the road, on its side | none |
| between $0$ and $C$ | $= 1$ | exactly on its edge | as much as it takes |
| $C$ | $\le 1$ | on the road, or on the wrong side | the limit |

Since $w = \sum_i \alpha_i y_i x_i$, only the last two rows build the road. Train again with the support vectors alone
and nothing changes. It also follows that training without one sample that is not a support vector changes nothing,
and that sample is classified correctly. So the error of the validation that takes one sample out at a time is at most
the share of support vectors: 16 of 120 on the windy morning with $C = 1$, 13.3%. It is a loose bound. On 4,000 new
samples the machine is wrong on 7.4%.

### Worked example

The six stakes again. Only the three on the edges can have $\alpha > 0$. The two geese are alike, so call their
multipliers $a$; then $\sum_i \alpha_i y_i = 0$ gives the tomato at $(3, 3)$ the multiplier $2a$, and

```math
w = 2a\,(3, 3) - a\,(2, 0) - a\,(0, 2) = (4a, 4a) .
```

From the edge $f = -1$ at $(2, 0)$ to the edge $f = 1$ at $(3, 3)$, $f$ grows by 2, and $w^\top (1, 3) = 16a$. So
$a = \tfrac18$: the multipliers are $\tfrac18, \tfrac18, 0, \tfrac14, 0, 0$, and $w = (\tfrac12, \tfrac12)$, as
before. Now the proof:

```math
D = \sum_i \alpha_i - \tfrac12 \lVert w \rVert^2 = \tfrac12 - \tfrac14 = \tfrac14 = P .
```

The two meet, so no road is wider. `run hand` prints this table. Note that $\lVert w \rVert^2 = \sum_i \alpha_i$ here:
it is true whenever nobody is at the limit $C$. And with any $C \ge \tfrac14$ the answer is the same, since nobody
asks for more than $\tfrac14$.

## The kernel trick

### The idea

Look at the dual again. The samples appear only in the products $x_i^\top x_j$. The same holds for the answer,
$`f(x) = \sum_i \alpha_i y_i\, x_i^\top x + b`$. So suppose that each sample is first sent somewhere else by a map
$\phi$, with more features, where a flat boundary may be enough. Everything that the dual needs there is

```math
K(x, z) = \phi(x)^\top \phi(z) ,
```

one number for each pair. If $K$ can be computed without computing $\phi$, then neither the training nor the answer
ever goes to that other space. That is the **kernel trick**:

```math
\max_\alpha \ \sum_i \alpha_i - \tfrac12 \sum_i \sum_j \alpha_i\, \alpha_j\, y_i\, y_j\, K(x_i, x_j),
\qquad f(x) = \sum_i \alpha_i\, y_i\, K(x_i, x) + b .
```

There $w$ is $\sum_i \alpha_i y_i \phi(x_i)$, which may have too many entries to be written down. Its length is not a
problem: $\lVert w \rVert^2 = \sum_{ij} \alpha_i \alpha_j y_i y_j K(x_i, x_j)$.

### The polynomial kernel

$K(x, z) = (x^\top z + 1)^2$ in the plane, opened up:

```math
\begin{aligned}
(x_1 z_1 + x_2 z_2 + 1)^2 &= 1 + 2 x_1 z_1 + 2 x_2 z_2 + x_1^2 z_1^2 + 2 x_1 x_2 z_1 z_2 + x_2^2 z_2^2 \cr
&= \phi(x)^\top \phi(z), \quad
\phi(x) = \bigl(1,\ \sqrt2\, x_1,\ \sqrt2\, x_2,\ x_1^2,\ \sqrt2\, x_1 x_2,\ x_2^2\bigr) .
\end{aligned}
```

Six features for the price of one product, one sum and one square. In general $`(\gamma\, x^\top z + c)^p`$ is the
product of all the monomials up to degree $p$, of which there are $\binom{d + p}{p}$. For the 64 pixels of a small
digit and $p = 3$ they are 47,905, and the kernel still costs 64 multiplications and a cube.

### The RBF kernel

$K(x, z) = e^{-\gamma \lVert x - z \rVert^2}$ is 1 for equal samples and fades with the distance, over a length of
about $1 / \sqrt{\gamma}$. Its space has infinitely many features:

```math
e^{-\gamma \lVert x - z \rVert^2} = e^{-\gamma \lVert x \rVert^2}\, e^{-\gamma \lVert z \rVert^2}
\sum_{k=0}^\infty \frac{(2\gamma)^k}{k!}\, (x^\top z)^k ,
```

polynomial kernels of every degree, added up. Each support vector is a bump (or a dent) around itself, and $f$ is
their sum.

### Which functions are kernels?

Those for which some $\phi$ exists: the symmetric ones whose matrix $K_{ij} = K(x_i, x_j)$ never has a negative
eigenvalue, for any set of samples. The matrix of a true kernel gives
$`u^\top K u = \lVert \sum_i u_i \phi(x_i) \rVert^2 \ge 0`$, so the dual is concave and has no false summits. With
another function the program may still stop somewhere, and what it found has no road behind it.

### Worked example

Four corners of a square. Tomatoes at $(1, 1)$ and $(-1, -1)$, geese at $(1, -1)$ and $(-1, 1)$. No line separates
them, and the best linear machine is $w = 0$. With $K(x, z) = (x^\top z + 1)^2$ the matrix of the kernel has 9 on the
diagonal, since $x^\top x = 2$, and 1 everywhere else, since the other products are $-2$ and $0$. By symmetry the four
multipliers are equal, $\alpha$ each, and

```math
D = 4 \alpha - \tfrac12 \alpha^2 \bigl( \underbrace{4 \cdot 9}_{i = j} + \underbrace{4 \cdot 1}_{\text{same class}} - \underbrace{8 \cdot 1}_{\text{other class}} \bigr)
= 4 \alpha - 16 \alpha^2 ,
```

whose summit is at $\alpha = \tfrac18$, with $D = \tfrac14$. Then $w = \sum_i \alpha_i y_i \phi(x_i)$ is zero in all
the features but $`\sqrt2\, x_1 x_2`$, where it is $\tfrac{1}{\sqrt2}$. So

```math
f(x_1, x_2) = \tfrac{1}{\sqrt2} \cdot \sqrt2\, x_1 x_2 = x_1 x_2 .
```

The machine found the sign of the product by itself (`run hand --dataset four-corners`).

### A pond and two ditches

On another day the geese are in a round pond and the tomatoes around it, with one in twenty astray. And then there are
two curved ditches that reach into each other. The same machine with four kernels, $C = 1$, right on 4,000 new samples
(`run kernels`, and the same with `--dataset ditches`):

| Kernel | Pond | Ditches |
|---|---:|---:|
| linear | 0.765 | 0.862 |
| polynomial, degree 2 | 0.911 | 0.861 |
| polynomial, degree 3 | 0.925 | 0.965 |
| RBF | 0.924 | 0.954 |

A circle is a polynomial of degree 2, and that kernel is enough for the pond, where nobody can do better than 0.95.
The border between the ditches is an S, and the degree 2 is no better there than a line.

### What gamma does

With a large $\gamma$ each sample is only heard nearby. The machine learns every one by heart and has no opinion far
from them. With a small $\gamma$ everybody is heard everywhere and $f$ is almost flat. $C$ and $\gamma$ work together:
new samples of the two ditches, by `run knobs --dataset ditches`,

| $\gamma$ | $C = 0.1$ | $C = 1$ | $C = 10$ | $C = 100$ |
|---:|---:|---:|---:|---:|
| 0.001 | 0.799 | 0.840 | 0.865 | 0.873 |
| 0.01 | 0.842 | 0.912 | 0.964 | 0.966 |
| 0.1 | 0.964 | **0.971** | 0.967 | 0.958 |
| 1 | 0.964 | 0.970 | 0.945 | 0.942 |
| 10 | 0.645 | 0.772 | 0.780 | 0.780 |

The good places lie on a diagonal: a smaller $\gamma$ with a larger $C$. So the two are searched together, on a grid
of powers. `run page` writes a page with two sliders that shows the road for each place of such a grid.

### In the code

[kernels.py](../machine-learning/support-vector-machines/svm/kernels.py) has the three kernels, and
`polynomial_features` writes $\phi$ out. A test checks that the two sides agree for 1 to 4 features and degrees 1 to
5.

## Sequential minimal optimisation

The dual is a quadratic problem in $n$ numbers with limits and one equation. Programs for general quadratic problems
store the whole matrix and more. **SMO** solves it with a pencil, two multipliers at a time.

### How it works

Write $\beta_i = \alpha_i y_i$, the multiplier with the sign of its class. Then $\sum_i \beta_i = 0$, and one number
alone cannot move, but two can: $\beta_i$ gains $t$ and $\beta_j$ loses $t$. Along that line the dual is a parabola.
With $F_i = y_i - \sum_j K_{ij} \beta_j$, the slope of $D$ in $\beta_i$,

```math
D(t) - D(0) = t\, (F_i - F_j) - \tfrac12 t^2\, (K_{ii} + K_{jj} - 2 K_{ij}) .
```

Its summit is at $t = (F_i - F_j) / (K_{ii} + K_{jj} - 2 K_{ij})$, or at the limit if that comes first. The
denominator is the squared distance between $\phi(x_i)$ and $\phi(x_j)$.

```text
beta = 0, F = y
repeat
    i = the sample with the largest F among those whose beta can still grow
    if F_i - (the smallest F among those whose beta can still shrink) <= tolerance: stop
    j = the one that can shrink and whose step would raise D the most
    t = the summit of the parabola, or the limit
    beta_i += t,  beta_j -= t,  F -= t (K_i - K_j)
b = the F of the samples between the limits
```

**Why it can stop there.** $F_i$ is also the intercept that would put sample $i$ exactly on its edge, since $b = F_i$
gives $f(x_i) = y_i$. The conditions of the table above say that no sample that can grow has an $F$ above the $b$, and
no sample that can shrink has one below it. If the largest of the first is not above the smallest of the second, there
is a $b$ for everybody, and the conditions hold.

### Worked example

The four corners, from $\beta = 0$ and $F = y = (1, 1, -1, -1)$.

| Step | $i$ | $j$ | $F_i - F_j$ | $K_{ii} + K_{jj} - 2K_{ij}$ | $t$ | $\beta$ after | $F$ after |
|---:|---|---|---:|---:|---:|---|---|
| 1 | $(1, 1)$ | $(1, -1)$ | 2 | $9 + 9 - 2 = 16$ | $\tfrac18$ | $(\tfrac18, 0, -\tfrac18, 0)$ | $(0, 1, 0, -1)$ |
| 2 | $(-1, -1)$ | $(-1, 1)$ | 2 | 16 | $\tfrac18$ | $(\tfrac18, \tfrac18, -\tfrac18, -\tfrac18)$ | $(0, 0, 0, 0)$ |

All the $F$ are equal to 0, so $b = 0$, and it is done in two steps.

### Cost

A step costs $O(n)$ if the row of the kernel is at hand. The number of steps is not known beforehand: 75 for the calm
day, 829 for the windy morning with $C = 1$ and 35,283 with $C = 100$. The matrix of the kernel takes $n^2$ numbers.
This work keeps all of it, and a library keeps the rows used last. An answer costs one kernel for each support vector.
That is why the machines with kernels are for thousands of samples, and the linear ones, by the primal, for millions.

### In the code

[smo.py](../machine-learning/support-vector-machines/svm/smo.py). A test solves 60 small problems exactly, with
fractions, by trying all the ways to put each multiplier at 0, at $C$ or between them, and asks for the same value.

## Which problem does the library solve?

Four names of scikit-learn say "linear support vector machine", and they minimise different things. With the hinge
losses $h_i$:

| In scikit-learn | Minimises |
|---|---|
| `SVC(kernel="linear")` | $\tfrac12 \lVert w \rVert^2 + C \sum h_i$: the problem of this note |
| `LinearSVC(loss="hinge")` | $\tfrac12 \lVert w \rVert^2 + \tfrac12 b^2 + C \sum h_i$: the intercept pays too |
| `LinearSVC()` | $\tfrac12 \lVert w \rVert^2 + \tfrac12 b^2 + C \sum h_i^2$: and the losses are squared |
| `SGDClassifier(loss="hinge")` | $\tfrac{\alpha}{2} \lVert w \rVert^2 + \tfrac1n \sum h_i$: the first one divided by $nC$, if $\alpha = \tfrac{1}{nC}$ |

A penalised intercept means that the answer depends on where the origin is. On the windy morning the slopes
$\lVert w \rVert$ of the first three are 1.046, 0.772 and 0.459 (`run problems`). Before saying that two programs
disagree, ask whether they were given the same problem. The values answer it: each line is the best of its own column,
and of no other.

## Common mistakes

- **Features in different units.** $`\lVert w \rVert`$ and the kernels add them up. Standardise, with the mean and the
  deviation of the training part only.
- **The default $\gamma$ on raw data.** `scale` is $1 / (d \cdot \mathrm{Var}(X))$, which repairs a common factor and
  not features of different sizes.
- **Reading $f(x)$ as a probability.** It is a distance in units of half a road. Turning it into a probability needs a
  calibration on data that the machine has not seen.
- **Comparing $C$ with the $\lambda$ of another penalty.** $C$ multiplies the losses, so a large $C$ is little
  regularisation; and it multiplies their sum, so the same $C$ with more samples is weaker regularisation.
- **Counting support vectors as a measure of quality.** With $\gamma = 10$ on the ditches almost all the samples are
  support vectors because nobody is heard by anybody else.
- **Comparing the multipliers of two programs when samples are repeated.** The copies can share theirs in many ways.
  Compare the value, or $f$.

## Check yourself

1. Move the goose of $(1, 0)$ to $(0, 0)$. What happens to the road? And the goose of $(2, 0)$ to $(3, 0)$? (Nothing:
   it is not a support vector. The second one is now on the road, so the road changes.)
2. For the six stakes, $\alpha = (\tfrac{1}{16}, \tfrac{1}{16}, 0, \tfrac18, 0, 0)$ is allowed. What does it prove?
   ($w = (\tfrac14, \tfrac14)$ and $D = \tfrac14 - \tfrac{1}{16} = \tfrac{3}{16}$, so no line has a value below
   $\tfrac{3}{16}$.)
3. How many features has $(x^\top z + 1)^3$ for 30 measurements? ($\binom{33}{3} = 5456$.)
4. Two equal samples of different classes are chosen as a pair by SMO. What is the curvature, and where does the step
   end? (0; at the limit, since the parabola is a straight line that goes up.)
5. Why does the descent say nothing useful in the first ten steps of the race? (The first gap is $P(0) - D(0)$, and
   the first steps, of size 1, 2/3 and 1/2, jump far beyond the good lines. The best value seen is still that of
   $w = 0$.)
6. Run `./run self-study/machine-learning/support-vector-machines run road --dataset ditches --kernel rbf --gamma 5`.
   Where is the road now, and why is there no width in metres?

## References

- CORTES, C.; VAPNIK, V. Support-vector networks. Machine Learning, 20(3), 1995. The road with a price for who stands
  on it.
- BOSER, B. E.; GUYON, I. M.; VAPNIK, V. N. A training algorithm for optimal margin classifiers. COLT, 1992. The
  widest road, its dual and the kernels.
- BOYD, S.; VANDENBERGHE, L. Convex Optimization. Cambridge University Press, 2004. Chapter 5 on the Lagrangian, weak
  and strong duality and the conditions of Karush, Kuhn and Tucker.
- HASTIE, T.; TIBSHIRANI, R.; FRIEDMAN, J. The Elements of Statistical Learning. 2. ed. Springer, 2009. Chapter 12,
  the machine as a loss with a penalty.
- BISHOP, C. M. Pattern Recognition and Machine Learning. Springer, 2006. Chapter 6 on kernels and chapter 7 on
  machines with few support vectors.
- SHALEV-SHWARTZ, S.; SINGER, Y.; SREBRO, N.; COTTER, A. Pegasos: primal estimated sub-gradient solver for SVM.
  Mathematical Programming, 127(1), 2011. The descent on the primal with steps that fall like $1/t$.
- BACH, F. Duality between subgradient and conditional gradient methods. SIAM Journal on Optimization, 25(1), 2015.
  Why the descent carries a dual point with it.
- KEERTHI, S. S.; SHEVADE, S. K.; BHATTACHARYYA, C.; MURTHY, K. R. K. Improvements to Platt's SMO algorithm for SVM
  classifier design. Neural Computation, 13(3), 2001. The pair that breaks the conditions the most, and the two
  thresholds that say when to stop.
- CHANG, C.-C.; LIN, C.-J. LIBSVM: a library for support vector machines. ACM Transactions on Intelligent Systems and
  Technology, 2(3), 2011. The solver behind `SVC`, with its choice of the pair.

The ISBNs, the DOIs and where each one was checked are in the
[self-study references](../../docs/references/self-study.md).
