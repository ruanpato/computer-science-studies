**English** · [Português](README.pt-BR.md)

# Binomial distribution

A calculator of the binomial distribution in three versions. Given the number of trials $n$, the number of
successes $x$ and the probability of success $p$, it gives

```math
P(X = x) = \binom{n}{x}\, p^x\, (1 - p)^{n - x} = \frac{n!}{x!\,(n - x)!}\, p^x\, q^{n - x}, \qquad q = 1 - p,
```

and the sums of it for at most, fewer than, at least and more than $x$ successes.

| Version | Folder | What it does |
|---|---|---|
| C, in the terminal | [cli](cli/README.md), `binomial_distribution.c` | asks for $n \le 20$, $x$, $p$ and a condition, and prints the probability asked for or all five |
| Fortran, in the terminal | [cli](cli/README.md), `binomial_distribution.f90` | the same questions, checks and output as the C program, byte for byte |
| TypeScript, in the browser | [web](web/README.md) | a form for $n \le 1000$ that shows the five probabilities, the mean, the variance and a chart of the distribution as they are typed |

## Shared cases

[`tests/cases.tsv`](tests/cases.tsv) holds 13 cases, each with $n$, $x$ and $p$ and the five probabilities
$P(X = x)$, $P(X \le x)$, $P(X < x)$, $P(X \ge x)$ and $P(X > x)$, written as the double nearest to their exact
value. [`tests/compare.py`](tests/compare.py) checks them and the three versions:

1. it computes the five probabilities again with exact rational arithmetic, Python's `math.comb` and
   `Fraction`, and checks that the file holds them;
2. it gives the same $n$, $x$ and $p$ to each version, on the 13 cases and on a sweep of every $x$ of every
   $n$ from 1 to 20 for $p = 0.1$, $0.5$ and $0.73$, 690 inputs;
3. it fails when a value differs from the exact one by more than the tolerance of its version: half of the
   sixth decimal for the C and Fortran programs, which print six decimals, and a relative $10^{-12}$ for the
   web version, which returns doubles.

The C and Fortran programs run in the `c-cpp` image and the web version in the `node` image, so the test of
each work runs the script on its own versions; natively, on Linux or macOS with the three built, one command runs it on all
of them.

```sh
./run probability-and-statistics/binomial-distribution/cli test    # C and Fortran: 38 checks, then the shared cases
./run probability-and-statistics/binomial-distribution/web test    # web: 6 checks, then the shared cases
python3 tests/compare.py                                           # natively, from this folder, the three versions
```

```text
$ python3 tests/compare.py
ok      cases: the 13 cases of cases.tsv hold the exact values
ok      c: 13 shared cases, largest difference 5.0e-07 (tolerance 5e-7, half of the sixth decimal)
ok      c: 690 points of the sweep, every x of every n <= 20 for p = 0.1, 0.5, 0.73, largest difference 5.0e-07 (tolerance 5e-7, half of the sixth decimal)
ok      fortran: 13 shared cases, largest difference 5.0e-07 (tolerance 5e-7, half of the sixth decimal)
ok      fortran: 690 points of the sweep, every x of every n <= 20 for p = 0.1, 0.5, 0.73, largest difference 5.0e-07 (tolerance 5e-7, half of the sixth decimal)
ok      web: 13 shared cases, largest difference 4.7e-15 (tolerance relative 1e-12)
ok      web: 690 points of the sweep, every x of every n <= 20 for p = 0.1, 0.5, 0.73, largest difference 7.5e-15 (tolerance relative 1e-12)
```

`python3 tests/compare.py --write` computes the five columns of `cases.tsv` again from $n$, $x$ and $p$, after a
case is added.

## Running each version

```sh
./run probability-and-statistics/binomial-distribution/cli run              # the calculator in C
./run probability-and-statistics/binomial-distribution/cli run --fortran    # the calculator in Fortran
./run probability-and-statistics/binomial-distribution/cli demo             # four scenes through both programs
./run probability-and-statistics/binomial-distribution/web build            # build web/build/page/index.html, which opens in a browser
./run probability-and-statistics/binomial-distribution/web demo             # the examples of the page, in the terminal
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The README of each version gives the native
commands.

The formula, the cumulative probabilities, the mean, the variance and the computation with logarithms are
explained, with examples worked from the test cases, in [binomial distribution](../notes/binomial-distribution.md).

With $p$ unknown, the same likelihood updates a Beta prior into a Beta posterior in the
[Beta-Binomial model](../../self-study/bayesian-and-stochastic/beta-binomial/README.md), which checks its
likelihood against the shared cases above. How an interval for $p$ behaves, sample after sample, is simulated in
[Monte Carlo simulation](../monte-carlo/README.md).
