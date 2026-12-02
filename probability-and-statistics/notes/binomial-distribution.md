**English** · [Português](binomial-distribution.pt-BR.md)

# Binomial distribution

Count the successes in a fixed number of independent trials that each succeed with the same probability:
heads in ten tosses of a coin, faulty parts in a batch of twenty, sixes in thirty rolls of a die.
That count follows the binomial distribution. This note builds its formula from a tree of trials, shows how
to add it up for "at most" and "at least", derives its mean and variance, and computes it with logarithms
when the factorials grow too large for a computer.

**Before reading:** what a probability is, that the probabilities of disjoint events add up, and that the
probability of independent events happening together is the product of their probabilities.
**In this repository:** the [binomial calculator in C and in Fortran](../binomial-distribution/cli/README.md),
and the [web version](../binomial-distribution/web/README.md), which computes with logarithms.

## Bernoulli trials

A **Bernoulli trial** is an experiment with two outcomes, called success and failure, where success has
probability $p$ and failure has probability $q = 1 - p$. A sequence of Bernoulli trials asks two more things:
the trials are independent, and $p$ is the same in all of them.

Let $X$ be the number of successes in $n$ such trials. $X$ can be any whole number from $0$ to $n$, and it
has the **binomial distribution** with parameters $n$ and $p$, written $X \sim \mathrm{B}(n, p)$.

### How it works

Take $n = 3$ trials and ask for $x = 2$ successes. Each path through the tree below is one sequence of
outcomes, and its probability is the product of the probabilities along it.

```mermaid
flowchart LR
    start((start)) -->|p| S
    start -->|q| F
    S -->|p| SS
    S -->|q| SF
    F -->|p| FS
    F -->|q| FF
    SS -->|p| SSS["SSS: p³"]
    SS -->|q| SSF["SSF: p²q"]
    SF -->|p| SFS["SFS: p²q"]
    SF -->|q| SFF["SFF: pq²"]
    FS -->|p| FSS["FSS: p²q"]
    FS -->|q| FSF["FSF: pq²"]
    FF -->|p| FFS["FFS: pq²"]
    FF -->|q| FFF["FFF: q³"]
```

Three paths have exactly two successes: SSF, SFS and FSS. Each one has probability $p^2 q$, because the
order of the factors does not change the product, and the three are disjoint, so their probabilities add:
$`P(X = 2) = 3\,p^2 q`$.

In general, every sequence with $x$ successes and $n - x$ failures has probability $p^x q^{n-x}$, and there
are as many such sequences as ways of choosing which $x$ of the $n$ trials succeed. That number is the
binomial coefficient:

```math
\binom{n}{x} = \frac{n!}{x!\,(n - x)!}
```

so the **probability mass function** is

```math
P(X = x) = \binom{n}{x}\, p^x\, (1 - p)^{n - x}, \qquad x = 0, 1, \ldots, n.
```

The probabilities add up to 1, because they are the terms of the binomial theorem:
$\sum_{x=0}^{n} \binom{n}{x} p^x q^{n-x} = (p + q)^n = 1^n = 1$.

### Worked example

The test case `exactly-2-of-5` of the calculator asks for $n = 5$, $x = 2$ and $p = 0.1$, so $q = 0.9$:

```math
\binom{5}{2} = \frac{5!}{2!\,3!} = \frac{120}{2 \cdot 6} = 10
```

$$
P(X = 2) = 10 \cdot 0.1^2 \cdot 0.9^3 = 10 \cdot 0.01 \cdot 0.729 = 0.0729
$$

and the program prints `P(x=2.000000) = 0.072900 = 7.29%`. The whole distribution for $n = 5$ and $p = 0.1$:

| $x$ | $\binom{5}{x}$ | $p^x q^{5-x}$ | $P(X = x)$ |
|---|---|---|---|
| 0 | 1 | $0.9^5 = 0.59049$ | 0.59049 |
| 1 | 5 | $0.1 \cdot 0.9^4 = 0.06561$ | 0.32805 |
| 2 | 10 | $0.1^2 \cdot 0.9^3 = 0.00729$ | 0.07290 |
| 3 | 10 | $0.1^3 \cdot 0.9^2 = 0.00081$ | 0.00810 |
| 4 | 5 | $0.1^4 \cdot 0.9 = 0.00009$ | 0.00045 |
| 5 | 1 | $0.1^5 = 0.00001$ | 0.00001 |

```mermaid
xychart-beta
    title "P(X = x) for n = 5 and p = 0.1"
    x-axis "x" [0, 1, 2, 3, 4, 5]
    y-axis "probability" 0 --> 0.6
    bar [0.59049, 0.32805, 0.0729, 0.0081, 0.00045, 0.00001]
```

With a small $p$ the mass sits on the left; with $p = 0.5$ it is symmetric around $n/2$; with a $p$ near 1
it sits on the right.

### In the code

`binomial_distribution.c` computes the formula as written, in `long double`:

```c
return (factorial((long long int)n) / (factorial((long long int)(n - x)) * factorial((long long int)x))) *
       powl(p, x) * powl(q, (n - x));
```

The division of the factorials is a division of integers, which is exact here, because a binomial coefficient
is always a whole number. `binomial_distribution.f90` computes the same in Fortran, with the factorials in
64-bit integers and the rest in `real(16)`:

```fortran
binomial = real(factorial(whole_n)/(factorial(whole_n - whole_x)*factorial(whole_x)), qp)* &
           p**whole_x*q**(whole_n - whole_x)
```

The web version computes the same terms from their logarithms, as the section
[Large n: logarithms](#large-n-logarithms) explains.

## Cumulative probabilities

"At most $x$ successes" and "at least $x$ successes" are unions of disjoint events, so their probabilities
are sums of the mass function:

$$
P(X \le x) = \sum_{k=0}^{x} P(X = k), \qquad P(X \ge x) = \sum_{k=x}^{n} P(X = k).
$$

The strict inequalities leave out the term of $x$ itself, and each one is the complement of another:

$$
P(X < x) = P(X \le x) - P(X = x) = 1 - P(X \ge x), \qquad
P(X > x) = P(X \ge x) - P(X = x) = 1 - P(X \le x).
$$

### Worked example

The test case `at-least-3-of-5` asks for $P(X \ge 3)$ with $n = 5$ and $p = 0.55$, so $q = 0.45$:

$$
\begin{aligned}
P(X = 3) &= 10 \cdot 0.55^3 \cdot 0.45^2 = 10 \cdot 0.166375 \cdot 0.2025 \approx 0.336909 \\
P(X = 4) &= 5 \cdot 0.55^4 \cdot 0.45 = 5 \cdot 0.09150625 \cdot 0.45 \approx 0.205889 \\
P(X = 5) &= 0.55^5 \approx 0.050328 \\
P(X \ge 3) &\approx 0.593127
\end{aligned}
$$

and the program prints `P(x>=3.000000) = 0.593127 = 59.31%`. With the table above, the case
`at-most-2-of-5-without-final-newline` gives $P(X \le 2) = 0.59049 + 0.32805 + 0.0729 = 0.99144$, and
`at-least-2-of-5` gives $P(X \ge 2) = 1 - 0.59049 - 0.32805 = 0.08146$.

The case `every-condition-13-of-20` ($n = 20$, $x = 13$, $p = 0.42$) prints all five, and the relations above
can be checked on its output:

| Line printed | Check |
|---|---|
| `P(x=13.000000) = 0.021660` | |
| `P(x<=13.000000) = 0.989273` | |
| `P(x<13.000000) = 0.967614` | $0.989273 - 0.021660 = 0.967613$, the same up to the rounding of the last digit |
| `P(x>=13.000000) = 0.032386` | $1 - 0.967614 = 0.032386$ |
| `P(x>13.000000) = 0.010727` | $1 - 0.989273 = 0.010727$ |

### In the code

The condition `1` sums the mass function from 0 to $x$, the condition `2` from $x$ to $n$, and the condition
`-1` runs both loops and leaves the term of $x$ out of the strict sums. Each sum costs $x + 1$ or $n - x + 1$
evaluations of the formula, and each evaluation computes three factorials by recursion, so one sum takes
$O(n^2)$ multiplications; with $n \le 20$ that is a few hundred.

## Mean and variance

Write $X$ as a sum of indicators: $I_k = 1$ when trial $k$ succeeds and $0$ when it fails, so
$X = I_1 + I_2 + \cdots + I_n$. Each indicator has mean $E[I_k] = 1 \cdot p + 0 \cdot q = p$, and, since
$I_k^2 = I_k$, variance $`\mathrm{Var}(I_k) = E[I_k^2] - E[I_k]^2 = p - p^2 = p\,q`$. The mean of a sum is the
sum of the means, and the variance of a sum of independent variables is the sum of their variances, so

```math
E[X] = n\,p, \qquad \mathrm{Var}(X) = n\,p\,(1 - p), \qquad \sigma = \sqrt{n\,p\,(1 - p)}.
```

### Worked example

For $n = 5$ and $p = 0.1$, $E[X] = 0.5$ and $\mathrm{Var}(X) = 5 \cdot 0.1 \cdot 0.9 = 0.45$. The table above
agrees: $`\sum x\,P(X = x) = 0.32805 + 2 \cdot 0.0729 + 3 \cdot 0.0081 + 4 \cdot 0.00045 + 5 \cdot 0.00001 = 0.5`$.

For the case `every-condition-13-of-20`, $E[X] = 20 \cdot 0.42 = 8.4$ and
$\sigma = \sqrt{20 \cdot 0.42 \cdot 0.58} = \sqrt{4.872} \approx 2.21$. Thirteen successes lie about two
standard deviations above the mean, which is why $P(X \ge 13)$ is only about 3%.

### In the code

The programs in C and Fortran do not print the mean or the variance; the formulas above give them from $n$
and $p$. The web version shows both, with $\sigma$, under the table of probabilities, and its tests check
that $`\sum k\,P(X = k)`$ and $\sum k^2 P(X = k) - (np)^2$ give $np$ and $np(1-p)$ for $n$ up to 1000.

## Large n: logarithms

The factorials grow faster than any type of number: $20!$ is the last that fits in a 64-bit integer, and
$171! \approx 1.24 \times 10^{309}$ is already above the largest double, about $1.8 \times 10^{308}$. A
probability is never that large, since it is at most 1; the trouble is only in the values along the way,
$n!$ far too large and $p^x$ far too small. Their logarithms are moderate numbers, and turn the products
into sums:

$$
\ln P(X = k) = \ln n! - \ln k! - \ln (n - k)! + k \ln p + (n - k) \ln (1 - p),
\qquad \ln m! = \sum_{i=1}^{m} \ln i.
$$

### How it works

```mermaid
flowchart LR
    T["table of ln m!<br/>for m = 0..n:<br/>n additions"] --> L["ln P(X = k)<br/>for each k:<br/>five terms"]
    P["ln p and ln(1 - p)"] --> L
    L --> E["P(X = k) = exp(ln P(X = k))"]
    E --> S["the five probabilities:<br/>sums of the terms<br/>each one counts"]
```

The table of $\ln m!$ is built once, so the whole distribution costs $O(n)$, against the $O(n^2)$ of
computing the factorials again for each term. $p = 0$ and $p = 1$ are taken apart, because $\ln 0 = -\infty$:
the whole probability is then on $k = 0$ or on $k = n$. A term whose logarithm is below about $-745$ comes
out of the exponential as 0, because its value is below the smallest double.

### Worked example

A fair coin tossed $n = 1000$ times, and $P(X = 500)$. $1000! \approx 4.02 \times 10^{2567}$ fits in no type
of number, but its logarithm does:

$$
\begin{aligned}
\ln 1000! &\approx 5912.128178 \\
\ln 500! &\approx 2611.330458 \\
\ln \tbinom{1000}{500} &\approx 5912.128178 - 2 \cdot 2611.330458 = 689.467262 \\
1000 \ln 0.5 &\approx -693.147181 \\
\ln P(X = 500) &\approx 689.467262 - 693.147181 = -3.679919 \\
P(X = 500) &\approx e^{-3.679919} \approx 0.025225
\end{aligned}
$$

Exact arithmetic gives $0.0252250181783608\ldots$, and the web version gives $0.025225018178380\ldots$: the
two differ in the thirteenth significant digit. That is the price of the logarithms. $\ln 1000!$ is about
5912, and a double keeps about 16 significant digits, so the sum carries an absolute error of about
$10^{-12}$, which the exponential turns into a relative error of the same size. For $n \le 20$ every term
of the web version is within a relative $10^{-12}$ of its exact value, and for $n = 1000$ within $10^{-10}$.

### Checking against exact arithmetic

With $p$ written as a decimal, such as $0.42 = 42/100$, each term is a fraction of whole numbers,
$\binom{n}{k} \cdot 42^k \cdot 58^{n-k} / 100^n$, which integers of any size compute with no rounding at
all. Python has them in `math.comb` and `Fraction`, and JavaScript in `BigInt`. The calculator's shared
cases, `binomial-distribution/tests/cases.tsv`, hold the double nearest to each exact value, and
`tests/compare.py` holds each version to it: within half of the sixth decimal, $5 \times 10^{-7}$, for the
programs in C and Fortran, which print six decimals, and within a relative $10^{-12}$ for the web version.

### In the code

`web/src/binomial.ts` builds the table and takes the exponential of each sum; `Math.log1p(-p)` computes
$\ln(1 - p)$ without losing the digits of a small $p$:

```ts
const logFactorial = logFactorials(n);
const logSuccess = Math.log(p);
const logFailure = Math.log1p(-p);
return Array.from({ length: n + 1 }, (_, k) =>
  Math.exp(
    logFactorial[n] - logFactorial[k] - logFactorial[n - k] +
      k * logSuccess + (n - k) * logFailure,
  ),
);
```

## Common mistakes

- **Leaving out the coefficient.** $p^x q^{n-x}$ is the probability of one particular sequence; the
  probability of $x$ successes in any order needs $\binom{n}{x}$ in front.
- **Mixing up $\le$ and $<$.** "At least 3" includes 3: it is $P(X \ge 3)$, and its complement is
  $P(X \le 2)$, not $P(X \le 3)$.
- **Swapping the exponents.** The exponent of $p$ is the number of successes $x$, and the exponent of $q$ is
  the number of failures $n - x$; for $x > n$ the formula makes no sense, and the calculator rejects it.
- **Overflowing the factorials.** $20! \approx 2.43 \times 10^{18}$ fits in a 64-bit `long long`, whose
  largest value is about $9.22 \times 10^{18}$, but $21! \approx 5.11 \times 10^{19}$ does not. That is why the
  programs in C and Fortran stop at $n = 20$. Computing $\binom{n}{x}$ as a product of $x$ fractions, or
  adding logarithms, as the web version does, goes much further.
- **Subtracting from 1 for a small tail.** For $n = 1000$ and $p = 0.5$, $`P(X \ge 600) \approx 1.364232 \times
  10^{-10}`$. Computed as $1 - P(X < 600)$, with $P(X < 600) \approx 0.99999999986$, the subtraction keeps
  only the last few digits of a double and gives $1.3611 \times 10^{-10}$, 0.2% off. Adding the terms from
  600 to 1000, as the calculator does, gives $1.364232078037 \times 10^{-10}$, within a relative
  $3 \times 10^{-12}$ of the exact value.
- **Reading a rounded 0 as impossible.** The programs in C and Fortran print six decimals, so a probability
  below $5 \times 10^{-7}$ shows as `0.000000` even when it is not zero. The web version writes such values in
  scientific notation, as in `9.537e-27`.

## Check yourself

1. Why do the probabilities of the three sequences SSF, SFS and FSS add up instead of multiplying?
2. For $n = 5$ and $p = 0.1$, what is $P(X < 2)$? Check it with the condition `-1` of the calculator:
   `printf '5\n2\n0.1\n-1\n' | ./run probability-and-statistics/binomial-distribution/cli run`.
3. A fair coin is tossed 10 times. What are the mean and the standard deviation of the number of heads, and
   what is $P(X = 5)$? Compare your answer with the calculator.
4. For $p = 1$, every trial succeeds. What does the formula give for $x = n$ and for $x < n$, and what does
   the test case `all-successes` print?
5. Why can the program in C not compute $P(X = 500)$ for $n = 1000$, when the answer, about 0.025, is an
   ordinary number? Check the answer on the web page with the example "Uncle Pimpão's lucky coin" and $x = 500$.

## References

- MAGALHÃES, M. N.; LIMA, A. C. P. Noções de probabilidade e estatística. 7. ed. Edusp, 2011. A first
  course in Portuguese; read it for the binomial model, its mean and its variance.
- BUSSAB, W. O.; MORETTIN, P. A. Estatística básica. 5. ed. Saraiva, 2002. A first course in Portuguese;
  read it for the binomial model.
- BARBETTA, P. A.; REIS, M. M.; BORNIA, A. C. Estatística para cursos de engenharia e informática. 2. ed.
  Atlas, 2008. A first course in Portuguese for engineering and computing; read it for the binomial
  distribution.
- FELLER, W. An introduction to probability theory and its applications. 3. ed. Wiley, 1968. v. 1. A
  classic text on discrete probability; read it for Bernoulli trials and the binomial distribution, after
  one of the books above.

Where and when each entry was checked is in the
[probability and statistics references](../../docs/references/probability-and-statistics.md).
