**English** · [Português](algorithm-analysis.pt-BR.md)

# Analysis of algorithms

How long will a program take on an input a thousand times larger? Analysis answers without running it: it counts
the steps as a function of the size $n$ of the input, and keeps how that function grows. This note explains the
notation for growth, the recurrences of programs that call themselves, and the cost of a whole sequence of
operations. Each prediction is then set against the comparisons that the sorts of this repository made.

**Before reading:** sums, logarithms and proofs by induction, and
[Sorting and searching](sorting-and-searching.md), which explains merge sort, quick sort and binary search.
**In this repository:** [algorithm analysis](../algorithm-analysis/README.md), which computes every number of this
note and draws its charts; and the [sorting bench](../data-structures/sorting-bench/README.md), which measured the
sorts.

In this note, $\lg n$ is the logarithm in base 2, $\ln n$ the natural one, $\lfloor x \rfloor$ and $\lceil x \rceil$
round down and up, and $H_n = 1 + \frac{1}{2} + \cdots + \frac{1}{n}$, which is $\ln n + 0.577$ and a little more.

## Counting steps

The time of a program depends on the machine, on the compiler and on what else is running. The number of times that it
does something does not. So the first step is to choose an operation that stands for the rest, and count it. For a sort,
that is the comparison of two items.

The count depends on the size of the input and also on the input itself:

| Case | What it counts | Insertion sort |
|---|---|---|
| Best | the fewest steps that an input of size $n$ takes | $n - 1$, when the items are already in order |
| Worst | the most | $\frac{n(n-1)}{2}$, when they are in reverse order |
| Average | the mean over all the inputs of size $n$, here every order with the same chance | $\frac{n(n-1)}{4} + n - H_n$ |

The average comes from one item at a time. The item that has $i$ others sorted before it is compared with each larger
one, $\frac{i}{2}$ on average, and with one more that stops it, unless it is the smallest of the $i + 1$, which has a
chance of $\frac{1}{i+1}$:

$$
\sum_{i=1}^{n-1} \left( \frac{i}{2} + 1 - \frac{1}{i+1} \right) = \frac{n(n-1)}{4} + n - H_n .
$$

For 16,384 items it gives 67,121,142, and one shuffled input of the bench took 66,831,193, 0.43% less. The sorted and
the reversed inputs took exactly $n - 1$ and $\frac{n(n-1)}{2}$.

## Growth: O, Omega and Theta

The formula above has three terms, and for 16,384 items the first one alone is 99.98% of it. The constant in front of
it changes with the operation that was counted, and with the machine once it is turned into time. What is left is that
twice the items take four times the steps. The notation says exactly that.

### The definitions

Let $f$ and $g$ be functions of $n$ that are positive from some point on.

```math
\begin{aligned}
f(n) = O(g(n)) &\iff \exists \, c > 0, \; n_0 : \quad f(n) \le c \, g(n) \quad \text{for every } n \ge n_0 \cr
f(n) = \Omega(g(n)) &\iff \exists \, c > 0, \; n_0 : \quad f(n) \ge c \, g(n) \quad \text{for every } n \ge n_0 \cr
f(n) = \Theta(g(n)) &\iff f(n) = O(g(n)) \text{ and } f(n) = \Omega(g(n))
\end{aligned}
```

In words: from some size on, $f$ stays below a multiple of $g$, above one, or between two. The equals sign is a custom,
and means "is one of the functions that". $O$ is a ceiling, $\Omega$ is a floor, and $\Theta$ is both, which is the one
that tells the growth.

None of the three is a synonym of worst, best or average case. Each case is a function of $n$, and has its own ceiling
and floor. The worst case of the insertion sort is $\Theta(n^2)$ and its best case is $\Theta(n)$. About every input at
once, it is right to say that it takes $O(n^2)$ and $\Omega(n)$ comparisons, and no $\Theta$ fits.

### Worked cases

**$3n^2 + 10n + 5 = \Theta(n^2)$.** The floor is immediate: it is at least $3n^2$ from $n_0 = 1$. For the ceiling, take
$c = 4$. Then $3n^2 + 10n + 5 \le 4n^2$ asks for $10n + 5 \le n^2$, which is false at $n = 10$, where the two sides
are 105 and 100, and true from $n_0 = 11$ on, where they are 115 and 121. Any $c > 3$ works, with another $n_0$.

**$\frac{n(n-1)}{2} = \Theta(n^2)$.** It is at most $\frac{1}{2} n^2$. It is at least $\frac{1}{4} n^2$ when
$n - 1 \ge \frac{n}{2}$, from $n_0 = 2$ on.

**$n \lg n$ is not $O(n)$.** Suppose that $n \lg n \le c n$ from some $n_0$ on. Then $\lg n \le c$, which is false for
every $n > 2^c$. No constant is enough, and that is all that the proof has to say.

**$\lg^2 n = O(\sqrt{n})$, but not early.** With $n = 2^k$, the two are $k^2$ and $2^{k/2}$. At $n = 16$ the square of
the logarithm is 16, and the root is 4. They meet again at $n = 65536$, where both are 256, and only from there on is the
root larger. Any power of $n$ ends up above any power of $\lg n$, and $n_0$ can be far.

**The base of a logarithm does not matter.** $\log_b n = \frac{\lg n}{\lg b}$, so two bases differ by a constant. That is
why one writes $\Theta(\log n)$ without a base.

### How fast each one grows

| $n$ | $\lg n$ | $n \lg n$ | $n^2$ | $2^n$ |
|---|---|---|---|---|
| 16 | 4 | 64 | 256 | 65,536 |
| 1,024 | 10 | 10,240 | 1,048,576 | a number of 309 digits |
| 1,048,576 | 20 | 20,971,520 | about $1.1 \times 10^{12}$ | a number of 315,653 digits |

On axes that are both logarithms, a power $n^k$ is a straight line of slope $k$. From the bottom to the top, the lines
are $\lg n$, $n$, $n \lg n$ and $n^2$:

```mermaid
xychart-beta
    title "lg of the number of steps"
    x-axis "lg n" [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
    y-axis "lg of the steps" 0 --> 20
    line [0, 1, 1.58, 2, 2.32, 2.58, 2.81, 3, 3.17, 3.32]
    line [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
    line [1, 3, 4.58, 6, 7.32, 8.58, 9.81, 11, 12.17, 13.32]
    line [2, 4, 6, 8, 10, 12, 14, 16, 18, 20]
```

The line of $2^n$ does not fit: at $\lg n = 10$ it would be at the height 1024.

### Finding the growth of a measurement

Going the other way, which growth do some measurements follow? For each candidate $g$, choose the constant $c$ that makes
$c g(n)$ go closest to the points, and keep the candidate that goes closest. With the points $(n_i, y_i)$ and the distance
in logarithms, so that a factor counts the same at 256 items and at a million, the best constant is a mean:

$$
\ln c = \frac{1}{m} \sum_{i=1}^{m} \ln \frac{y_i}{g(n_i)} .
$$

`run fit` does it with nine candidates. The spread is the typical distance between a point and the curve:

| Random items | Comparisons: best fit | Spread | Time: best fit | Spread |
|---|---|---|---|---|
| Insertion sort | $0.250 n^2$ | 1.9% | $n^2$ | 6.3% |
| Binary insertion sort | $0.871 n \lg n$ | 2.7% | $n^2$ | 8.8% |
| Merge sort | $0.903 n \lg n$ | 3.1% | $n \lg n$ | 16.6% |
| Quick sort | $1.154 n \lg n$ | 8.8% | $n \lg n$ | 16.4% |
| Heap sort | $1.759 n \lg n$ | 4.2% | $n \lg n$ | 16.4% |
| Insertion sort of the list | $0.748 n^2$ | 0.7% | $n^2 \lg n$ | 28.5% |

The comparisons give the right growth in all the 36 series of the bench. The times show two things that the counts do
not. The binary insertion sort saves comparisons and still moves $\Theta(n^2)$ items, so its time is quadratic: the
operation that was counted has to be the one that weighs. And the time of the list sort fits $n^2 \lg n$, although the
program has no logarithm in it: the fit found a curve that bends like the time, which the
[sorting bench](../data-structures/sorting-bench/README.md#how-to-read-the-charts) explains by the memory. A fit describes
the sizes that were measured, and proves nothing about the others.

## Recurrences

A program that calls itself has a cost that is written with itself. Counting comparisons, for $n$ items:

| Algorithm | Recurrence | Solution |
|---|---|---|
| Merge sort, worst case | $M(n) = M(\lfloor n/2 \rfloor) + M(\lceil n/2 \rceil) + n - 1$, with $M(1) = 0$ | $n \lceil \lg n \rceil - 2^{\lceil \lg n \rceil} + 1 = \Theta(n \log n)$ |
| Binary search, worst case | $S(n) = S(\lfloor n/2 \rfloor) + 1$, with $S(0) = 0$ | $\lfloor \lg n \rfloor + 1 = \Theta(\log n)$ |
| Quick sort, worst case | $Q(n) = Q(n - 1) + n - 1$, with $Q(0) = Q(1) = 0$ | $\frac{n(n-1)}{2} = \Theta(n^2)$ |
| Quick sort, average | $A(n) = n - 1 + \frac{2}{n} \sum_{i=0}^{n-1} A(i)$, with $A(0) = 0$ | $2(n + 1)H_n - 4n = \Theta(n \log n)$ |

The merge of $n$ items makes at most $n - 1$ comparisons, because the last item goes to its place without one. The binary
search is the one of the binary insertion sort, which looks for the place of a new item among $n$: it compares once, and
goes on in one of two sides of $\lfloor n/2 \rfloor$ and $\lceil n/2 \rceil - 1$ items. The quick sort compares the pivot
with the other $n - 1$. In the average, the pivot is the smallest item, the second one and so on with the same chance, so
the two sides have $i$ and $n - 1 - i$ items, and each size shows up twice in the sum.

The next three sections solve them in three ways.

## The recursion tree

### How it works

1. Draw the calls as a tree, and write in each node what that call does by itself, without the calls that it makes.
2. Add up each level.
3. Add up the levels.

### Worked example: merge sort

The worst case of 8 items. In each node, the number of items and the comparisons of its merge:

```mermaid
flowchart TB
    a["8 items: 7"] --> b["4 items: 3"] & c["4 items: 3"]
    b --> d["2 items: 1"] & e["2 items: 1"]
    c --> f["2 items: 1"] & g["2 items: 1"]
    d --> h["1: 0"] & i["1: 0"]
    e --> j["1: 0"] & k["1: 0"]
    f --> l["1: 0"] & m["1: 0"]
    g --> q["1: 0"] & p["1: 0"]
```

The levels cost 7, 6, 4 and 0, which is 17. For $n = 2^k$, the level $j$ has $2^j$ calls of $\frac{n}{2^j}$ items and
costs $2^j \left( \frac{n}{2^j} - 1 \right) = n - 2^j$, so

$$
M(n) = \sum_{j=0}^{k-1} (n - 2^j) = n k - (2^k - 1) = n \lg n - n + 1,
$$

and $8 \cdot 3 - 8 + 1 = 17$. In the best case, as on sorted items, one half runs out first and a merge makes
$\frac{n}{2}$ comparisons. Then each of the $k$ levels costs $\frac{n}{2}$, and the total is $\frac{n}{2} \lg n$, 12 for 8
items.

### Worked example: binary search

A search makes only one call, so its tree is a path. In the worst case, among 8 items:

```mermaid
flowchart LR
    a["8 items: 1"] --> b["4 items: 1"] --> c["2 items: 1"] --> d["1 item: 1"] --> e["0 items: 0"]
```

Each level costs 1, and the size is halved until it is 0, which takes $\lfloor \lg n \rfloor + 1$ levels: 4 comparisons.

### Worked example: quick sort

When one side is always empty, the tree is a path too, but it loses one item at a time. For 5 items that are already in
order:

```mermaid
flowchart LR
    a["5 items: 4"] --> b["4 items: 3"] --> c["3 items: 2"] --> d["2 items: 1"] --> e["1 item: 0"]
```

It costs $4 + 3 + 2 + 1 = 10$, and in general $\frac{n(n-1)}{2}$.

What if the pivot is bad and not that bad, with a quarter of the items always on one side? The calls are then of
different sizes, $T(n) = T(\frac{n}{4}) + T(\frac{3n}{4}) + n$:

```mermaid
flowchart TB
    a["n"] --> b["n/4"] & c["3n/4"]
    b --> d["n/16"] & e["3n/16"]
    c --> f["3n/16"] & g["9n/16"]
```

Each of these levels still adds up to $n$. The shortest branch ends at the level $\log_4 n$, and up to there the
levels are whole. The longest one ends at $\log_{4/3} n$, and no level costs more than $n$. So

$$
n \log_4 n \le T(n) \le n \log_{4/3} n + O(n),
$$

and both sides are $\Theta(n \log n)$. A constant share on each side is enough, whatever the share is. The computed
$T(n)$ is $1.24 n \lg n$ for 1,048,576 items.

## Substitution

### How it works

1. Guess the solution, for example from the tree or from a table of small values.
2. Prove it by induction: put the guess in the place of the recursive calls, and arrive at the guess for $n$.

### Worked example: merge sort

The guess is $M(n) = n \lg n - n + 1$ for the powers of two. It holds for $n = 1$, where both sides are 0. If it holds
for $\frac{n}{2}$, then

```math
\begin{aligned}
M(n) &= 2 \left( \frac{n}{2} \lg \frac{n}{2} - \frac{n}{2} + 1 \right) + n - 1 \cr
     &= n (\lg n - 1) - n + 2 + n - 1 = n \lg n - n + 1 .
\end{aligned}
```

A wrong guess fails in the proof. Try $M(n) \le c n$: the calls give $2 \cdot c \frac{n}{2} + n - 1 = cn + n - 1$,
which is not at most $c n$ for any $c$. It is tempting to say that $cn + n - 1$ is also $O(n)$, and it is, but the
induction has to arrive at the same $c$ it started from. Otherwise the constant grows at each level, and there are
$\lg n$ of them.

### Worked example: binary search

The guess is $S(n) = \lfloor \lg n \rfloor + 1$, and it holds for $n = 1$, where $S(1) = S(0) + 1 = 1$. Halving and
rounding down takes 1 from the rounded logarithm,
$\lfloor \lg \lfloor n/2 \rfloor \rfloor = \lfloor \lg n \rfloor - 1$, so

$$
S(n) = S(\lfloor n/2 \rfloor) + 1 = \lfloor \lg n \rfloor - 1 + 1 + 1 = \lfloor \lg n \rfloor + 1 .
$$

### Worked example: quick sort

In the worst case, the guess $\frac{n(n-1)}{2}$ gives $\frac{(n-1)(n-2)}{2} + n - 1 = \frac{(n-1)(n-2+2)}{2}$, which
is the guess again.

For the average, the guess is $A(n) \le 2 n \ln n$. It holds for $n = 1$, and the sum in the recurrence is below an
integral, because $x \ln x$ is increasing:

```math
\sum_{i=1}^{n-1} i \ln i \le \int_1^n x \ln x \, dx = \frac{n^2}{2} \ln n - \frac{n^2}{4} + \frac{1}{4} .
```

Then

$$
A(n) \le n - 1 + \frac{2}{n} \cdot 2 \left( \frac{n^2}{2} \ln n - \frac{n^2}{4} + \frac{1}{4} \right)
     = 2 n \ln n - 1 + \frac{1}{n} \le 2 n \ln n .
$$

As $2 \ln n = 1.386 \lg n$, the quick sort makes, for large $n$ and on average, at most 39% more comparisons than
$n \lg n$.

### The exact average of the quick sort

The sum can be made to go away. Multiply the recurrence by $n$, write it for $n - 1$ as well, and subtract:

$$
n A(n) - (n - 1) A(n - 1) = 2 A(n - 1) + 2(n - 1) .
$$

Divide by $n(n + 1)$, and each side of the recurrence has the same form, one step apart:

$$
\frac{A(n)}{n + 1} = \frac{A(n - 1)}{n} + \frac{2(n - 1)}{n(n + 1)}
= \frac{A(n - 1)}{n} + \frac{4}{n + 1} - \frac{2}{n} .
$$

Adding the steps from 1 to $n$ gives $\frac{A(n)}{n+1} = 4 (H_{n+1} - 1) - 2 H_n = 2 H_n + \frac{4}{n+1} - 4$, and so

$$
A(n) = 2(n + 1) H_n - 4n \approx 1.386 n \lg n - 2.846 n .
$$

## The master theorem

### How it works

Many recurrences are $T(n) = a T(\frac{n}{b}) + f(n)$, with $a \ge 1$ calls of size $\frac{n}{b}$, $b > 1$. In their tree,
the level $j$ has $a^j$ calls and the last one has $a^{\log_b n} = n^{\log_b a}$ leaves. The theorem compares the root,
which costs $f(n)$, with the leaves:

| Case | Condition | Where the cost is | Solution |
|---|---|---|---|
| 1 | $f(n) = O(n^{\log_b a - \varepsilon})$ for some $\varepsilon > 0$ | in the leaves | $T(n) = \Theta(n^{\log_b a})$ |
| 2 | $f(n) = \Theta(n^{\log_b a})$ | the same in each level | $T(n) = \Theta(n^{\log_b a} \log n)$ |
| 3 | $f(n) = \Omega(n^{\log_b a + \varepsilon})$ for some $\varepsilon > 0$, and $a f(\frac{n}{b}) \le c f(n)$ for some $c < 1$ and large $n$ | in the root | $T(n) = \Theta(f(n))$ |

With $f(n) = n^k$, the level $j$ costs $a^j \left( \frac{n}{b^j} \right)^k = n^k \left( \frac{a}{b^k} \right)^j$. That
is a geometric sum, and the three cases are its ratio: above 1 the last term decides, at 1 all the terms are equal,
and below 1 the first one decides. Rounding $\frac{n}{b}$ up or down does not change the answer.

### Worked example

| Recurrence | $n^{\log_b a}$ | Case | Solution |
|---|---|---|---|
| Merge sort: $2 T(\frac{n}{2}) + n$ | $n$ | 2 | $\Theta(n \log n)$ |
| Binary search: $T(\frac{n}{2}) + 1$ | $n^0 = 1$ | 2 | $\Theta(\log n)$ |
| Quick sort with the pivot always in the middle: $2 T(\frac{n}{2}) + n$ | $n$ | 2 | $\Theta(n \log n)$ |
| Building a heap from two smaller ones and a root that sinks: $2 T(\frac{n}{2}) + \lg n$ | $n$ | 1 | $\Theta(n)$ |
| Three calls on halves: $3 T(\frac{n}{2}) + n$ | $n^{1.585}$ | 1 | $\Theta(n^{1.585})$ |
| Two calls on halves and quadratic work: $2 T(\frac{n}{2}) + n^2$ | $n$ | 3 | $\Theta(n^2)$ |

The fourth line is the reason why [building a heap](queues-and-heaps.md) is linear. In the fifth, $\log_2 3 = 1.585$.

### Where it does not apply

**The calls have no common size.** The worst case of the quick sort is $Q(n - 1) + n - 1$, where the size falls by a
subtraction, and its average is a sum over all the sizes. The split in $\frac{n}{4}$ and $\frac{3n}{4}$ has two sizes. The
theorem says nothing about the three, and the tree, the substitution and the subtraction above solve them.

**The root and the leaves are close, and not equal.** Take $T(n) = 2 T(\frac{n}{2}) + n \lg n$ with $T(1) = 1$. The
leaves are $n$, and $n \lg n$ is larger, but not by a power of $n$: $\frac{n \lg n}{n} = \lg n$ is below
$n^\varepsilon$ for every $\varepsilon > 0$. Case 2 fails because $f$ is larger, and case 3 because it is not larger
enough. The tree answers. For $n = 2^k$, the level $j$ has $2^j$ calls of size $2^{k-j}$, and costs $n (k - j)$:

$$
T(n) = n + \sum_{j=0}^{k-1} n (k - j) = n + n \frac{k(k+1)}{2} = \Theta(n \log^2 n) .
$$

On the other side, $T(n) = 2 T(\frac{n}{2}) + \frac{n}{\lg n}$ has levels that cost $\frac{n}{k - j}$. The sum is
$n + n H_k = \Theta(n \log \log n)$, which is neither what case 1 nor what case 2 would give.

| $n$ | $2^5$ | $2^{10}$ | $2^{20}$ | $2^{40}$ |
|---|---|---|---|---|
| $2 T(\frac{n}{2}) + n \lg n$, divided by $n \lg n$ | 3.200 | 5.600 | 10.550 | 20.525 |
| the same, divided by $n \lg^2 n$ | 0.640 | 0.560 | 0.527 | 0.513 |

The first line grows without end, so $n \lg n$ is not the answer. The second settles at $\frac{1}{2}$.

### In the code

`run master A B K P` solves $A T(\frac{n}{B}) + n^K \lg^P n$: it prints the case, the cost of each level and the ratio
above. `master.py` decides the case, and the tests compare each answer with the recurrence computed up to $2^{80}$.

## The predictions next to the measurements

The [sorting bench](../data-structures/sorting-bench/README.md) counted the comparisons of each sort for sizes that double
from 256 to 1,048,576. In the charts below, the bars are what it counted and the lines are the formulas of this note. The
numbers are divided by $n$, which turns $n \lg n$ into a straight line in $\lg n$, and shows a difference that the size of
the numbers would hide.

### Merge sort

The bars are the random input. The line on them is the average, and the one below them is the best case,
$\frac{\lg n}{2}$:

```mermaid
xychart-beta
    title "Merge sort: comparisons per item"
    x-axis "lg n" [8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20]
    y-axis "comparisons / n" 0 --> 20
    bar [6.79, 7.74, 8.77, 9.73, 10.75, 11.74, 12.74, 13.73, 14.73, 15.74, 16.74, 17.73, 18.74]
    line [6.74, 7.74, 8.74, 9.74, 10.74, 11.74, 12.74, 13.74, 14.74, 15.74, 16.74, 17.74, 18.74]
    line [4, 4.5, 5, 5.5, 6, 6.5, 7, 7.5, 8, 8.5, 9, 9.5, 10]
```

The average has a recurrence of its own. When a half of $p$ items merges with one of $q$, all in random order, the
items left over at the end, which need no comparison, are $\frac{p}{q+1} + \frac{q}{p+1}$ on average: an item of the
first half is left over when it is larger than the $q$ of the other, a chance of $\frac{1}{q+1}$, and the same the
other way around. So $M_a(n) = 2 M_a(\frac{n}{2}) + n - \frac{2n}{n+2}$ for a power of two, which is about
$n \lg n - 1.26 n$, between the worst case and the best one and close to the worst. For 1,048,576 items it gives
19,645,598 comparisons, and the bench counted 19,645,476. On sorted and on reversed items it counted exactly
$\frac{n}{2} \lg n$ at every size, 10,485,760 at the last.

### Binary search

The binary insertion sort makes one search for each new item. What it takes for $2n$ items and not for $n$ is $n$
searches, among $n$ to $2n - 1$ items, and dividing by $n$ gives one of them. The bars are the random input, and the
lines are the worst case, $\lfloor \lg n \rfloor + 1$, and the best one, $\lfloor \lg (n + 1) \rfloor$, where the
place is always in the smaller side:

```mermaid
xychart-beta
    title "Binary search among n to 2n - 1 items: comparisons per search"
    x-axis "lg n" [8, 9, 10, 11, 12, 13]
    y-axis "comparisons" 0 --> 15
    bar [8.67, 9.55, 10.65, 11.61, 12.62, 13.6]
    line [9, 10, 11, 12, 13, 14]
    line [8, 9, 10, 11, 12, 13]
```

Twice the items cost one comparison more. On reversed items every place is at the far end of the larger side, and the
sort takes the worst case of all its searches,
$\sum_{i=1}^{n-1} (\lfloor \lg i \rfloor + 1) = n \lceil \lg n \rceil - 2^{\lceil \lg n \rceil} + 1$. It is the same
formula as the worst case of the merge sort, and the bench counted it to the last comparison: 212,993 for 16,384
items.

### Quick sort

The bars are the random input, and the line is the average:

```mermaid
xychart-beta
    title "Quick sort: comparisons per item"
    x-axis "lg n" [8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20]
    y-axis "comparisons / n" 0 --> 28
    bar [8.14, 8.86, 10.39, 12.11, 13.76, 15.32, 16.49, 18.81, 18.3, 20.2, 23, 24.04, 25.67]
    line [8.3, 9.66, 11.03, 12.41, 13.79, 15.18, 16.56, 17.95, 19.34, 20.72, 22.11, 23.49, 24.88]
```

The bars do not sit on the line as those of the merge sort do. An average says nothing about how far one input can be
from it, and for that there is the standard deviation, which is close to $0.65 n$ comparisons here. It has an exact
formula too,

$$
\sigma^2(n) = 7n^2 - 4(n+1)^2 \sum_{i=1}^{n} \frac{1}{i^2} - 2(n+1)H_n + 13n,
$$

which `recurrences.py` checks against the recurrence of the mean of the squares. The 13 random inputs of the bench are
between 1.61 deviations below the average and 1.38 above. The deviation grows like $n$ and
the average like $n \log n$, so for large inputs almost every order takes close to the average.

On sorted items the pivot is always the largest one. With the logarithm of the comparisons, the bars and the line on them
are $\frac{n(n-1)}{2}$, and the lower line is the average of the same sizes:

```mermaid
xychart-beta
    title "Quick sort on sorted items: lg of the comparisons"
    x-axis "lg n" [8, 9, 10, 11, 12, 13, 14]
    y-axis "lg of the comparisons" 0 --> 28
    bar [14.99, 17, 19, 21, 23, 25, 27]
    line [14.99, 17, 19, 21, 23, 25, 27]
    line [11.05, 12.27, 13.46, 14.63, 15.79, 16.92, 18.05]
```

The slopes are 2 and a little over 1. For 16,384 items, it is 134,209,536 comparisons where the random input took 270,173.

## Amortised analysis

Some operations are cheap almost always, and expensive now and then. The worst case of one operation, times the number of
operations, is then a ceiling far above the truth. **Amortised analysis** finds what a whole sequence costs in the worst
case, and divides. There is no chance in it: it is not an average over inputs.

### How it works

A **dynamic array** is an array that grows. It has a capacity, and when it is full, the next append makes an array of
twice the capacity and copies everything to it:

```text
append(array, item):
    if array.size = array.capacity:
        move the items to an array of max(1, 2 * array.capacity) places
    write the item in the first free place; array.size = array.size + 1
```

Count one for each item written, new or copied. An append costs 1, or 1 plus the size when it has to copy:

| Append | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|
| Capacity after it | 1 | 2 | 4 | 4 | 8 | 8 | 8 | 8 | 16 |
| Cost | 1 | 2 | 3 | 1 | 5 | 1 | 1 | 1 | 9 |
| Total | 1 | 3 | 6 | 7 | 12 | 13 | 14 | 15 | 24 |

The worst append of $n$ costs $n$, and that would give $O(n^2)$ for all of them. The three methods below give $3n$.

### The aggregate method

Add everything up. The $n$ new items are $n$ writes, and the copies happen when the size is 1, 2, 4, 8 and so on,
below $n$:

$$
n + \sum_{j=0}^{\lceil \lg n \rceil - 1} 2^j = n + 2^{\lceil \lg n \rceil} - 1 < n + 2n = 3n .
$$

So an append costs less than 3, amortised. For 9 appends it is $9 + 16 - 1 = 24$, as in the table.

### The accounting method

Charge a fixed price for each operation, save what it does not spend, and show that the savings never run out. Each append
pays 3: 1 for writing the item, 1 for the first time that it is copied, and 1 for copying an item that has already been
copied and has nothing left. When the array of capacity $2m$ fills up, the last $m$ items have 2 saved each, which is the
$2m$ that the next copy costs.

The savings after $n$ appends are $3n - (n + 2^{\lceil \lg n \rceil} - 1) = 2n - 2^{\lceil \lg n \rceil} + 1$. Since
$2^{\lceil \lg n \rceil} < 2n$, they are always positive. With a price of 2 they would not be: after 3 appends the
payments are 6 and the costs are 6, and after 5 they are 10 and 12.

### The potential method

Give each state of the structure a number, its **potential** $\Phi$, as if the savings were kept in it. The amortised cost
of an operation is its cost plus the change of the potential:

$$
\hat{c}_i = c_i + \Phi_i - \Phi_{i-1}, \qquad \sum_{i=1}^{n} \hat{c}_i = \sum_{i=1}^{n} c_i + \Phi_n - \Phi_0 .
$$

If $\Phi_n \ge \Phi_0$, the amortised costs are a ceiling for the real ones. The work is in choosing $\Phi$. Here the
array should have $\Phi$ equal to the size when it is full, to pay for the copy, and almost nothing after it:

$$
\Phi = 2 \cdot \text{size} - \text{capacity} .
$$

- **An append without a copy** costs 1, and the size grows by 1: $\hat{c} = 1 + 2 = 3$.
- **An append that copies $m$ items** costs $m + 1$. Before it, size and capacity are $m$ and $\Phi = m$. After it,
  they are $m + 1$ and $2m$, and $\Phi = 2$: $\hat{c} = m + 1 + 2 - m = 3$.

The first append costs 1 and takes $\Phi$ from 0 to 1, so it is 2. In the chart, the bars are the cost of each append
and the line is the potential after it. Each tall bar stands where the line falls, and the fall pays for it:

```mermaid
xychart-beta
    title "33 appends: cost and potential"
    x-axis "append" [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33]
    y-axis "writes" 0 --> 34
    bar [1, 2, 3, 1, 5, 1, 1, 1, 9, 1, 1, 1, 1, 1, 1, 1, 17, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 33]
    line [1, 2, 2, 4, 2, 4, 6, 8, 2, 4, 6, 8, 10, 12, 14, 16, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 28, 30, 32, 2]
```

### Why it has to multiply

An array that grows by $s$ places, instead of doubling, copies $s$, $2s$, $3s$ and so on. The copies of $n$ appends
are about $\frac{n^2}{2s}$, and each append costs $\Theta(n)$, amortised. Writes per append, up to the $n$-th:

| $n$ | 17 | 65 | 257 | 1,025 | 4,097 |
|---|---|---|---|---|---|
| Twice the capacity | 2.82 | 2.95 | 2.99 | 3.00 | 3.00 |
| 16 places more | 1.94 | 3.46 | 9.47 | 33.47 | 129.47 |

Any factor $g > 1$ works: the copies are a geometric sum, and an append costs at most about $1 + \frac{g}{g-1}$, which
is 3 for $g = 2$, 4 for $g = 1.5$ and 6 for $g = 1.25$. A smaller factor copies more and leaves fewer empty places.

### Removing items

To give memory back, the array has to shrink as well, and the obvious rule is wrong. If it halves as soon as it is
half full, it is full again right after halving, so the next append copies everything, and the next removal copies
everything again. In a sequence that alternates the two at that point, each operation costs about the size.

Halving only when **a quarter** is left leaves the array half full after either copy, and far from both limits. The
potential is then

```math
\Phi = \begin{cases}
2 \cdot \text{size} - \text{capacity} & \text{when the array is at least half full} \cr
\frac{1}{2} \, \text{capacity} - \text{size} & \text{when it is less than half full,}
\end{cases}
```

which is 0 when the array is half full, and as much as the next copy needs when it is full or a quarter full. An
append is at most 3 and a removal at most 2, amortised, in any order.

### In the code

`DynamicArray` in `amortized.py` moves the items for real and returns what each operation wrote. `run array 33` prints
the table of the three methods, with `--step` or `--factor` for the other rules. The
[heap](../data-structures/heap/README.md) of this repository grows its array by doubling too.

## Common mistakes

- **Reading $O$ as "grows like".** A sort that takes $\Theta(n \log n)$ is also $O(n^2)$ and $O(2^n)$. Use $\Theta$
  when you know both sides.
- **Using $\Omega$ for the best case and $O$ for the worst.** They are bounds of a function, and any of the cases is a
  function.
- **Choosing by the growth alone.** The growth decides from some size on. Below it the constants decide, and $\lg^2 n$
  is larger than $\sqrt{n}$ up to 65,536.
- **Changing the constant inside an induction.** Arriving at $cn + n$ and calling it $O(n)$ proves that everything is
  linear.
- **Using the master theorem when $f$ is larger by a logarithm.** Check the ratio $\frac{f(n)}{n^{\log_b a}}$: if it
  is not a constant and not at least a power of $n$ away from one, the theorem says nothing.
- **Mixing amortised and average.** The average of the quick sort may fail on an unlucky input. The 3 writes per
  append hold for every sequence, and not for each append of it.
- **Counting an operation that does not weigh.** The binary insertion sort makes $\Theta(n \log n)$ comparisons and is
  quadratic.

## Check yourself

1. Find a $c$ and an $n_0$ that prove $n^2 + 100 n = O(n^2)$. Is there an $n_0$ for $c = 1$?
2. How many comparisons does the merge sort make in the worst case of 5 items? Use the recurrence, and then the
   formula with $\lceil \lg n \rceil$.
3. Solve $T(n) = 4 T(\frac{n}{2}) + n$ and $T(n) = 4 T(\frac{n}{2}) + n^2$ with the master theorem, and check them with
   `run master 4 2 1` and `run master 4 2 2`.
4. Why does the master theorem not solve $T(n) = T(n - 1) + 1$? What is its solution?
5. An array triples its capacity when it is full. What does an append cost, amortised? Compare with
   `run array 1000 --factor 3`.
6. A fit of the time of a program gives $n^{1.5}$ with a spread of 42%, and $n^2$ with 45%. What can you say about its
   growth?

## References

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. The notation, the three ways to solve a recurrence, a proof of the master theorem, and amortised analysis with a table that grows and shrinks.
- DASGUPTA, S.; PAPADIMITRIOU, C.; VAZIRANI, U. Algoritmos. 1. ed. McGraw-Hill Brasil, 2009. Divide and conquer, and the master theorem for $f(n) = n^k$ as a geometric sum.
- GREENE, D. H.; KNUTH, D. E. Mathematics for the analysis of algorithms. 3. ed. Birkhäuser, 2007. Recurrences and sums that the master theorem does not reach, for those who want to go further.
- KNUTH, D. E. Big Omicron and big Omega and big Theta. ACM SIGACT News, 8(2), 1976. The definitions of the three symbols as they are used here.
- BENTLEY, J. L.; HAKEN, D.; SAXE, J. B. A general method for solving divide-and-conquer recurrences. ACM SIGACT News, 12(3), 1980. The master theorem is adapted from the method of this paper.
- AKRA, M.; BAZZI, L. On the solution of linear recurrence equations. Computational Optimization and Applications, 10(2), 1998. Recurrences whose calls have different sizes, such as the split in a quarter and three quarters.
- SEDGEWICK, R. Implementing quicksort programs. Communications of the ACM, 21(10), 1978. The quick sort in practice, with its analysis.
- TARJAN, R. E. Amortized computational complexity. SIAM Journal on Algebraic Discrete Methods, 6(2), 1985. Amortised analysis, with the accounting and the potential.

The ISBN of each book and the DOI of each paper are in the
[references of the area](../../docs/references/algorithms-and-data-structures.md).
