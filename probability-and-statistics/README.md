**English** · [Português](README.pt-BR.md)

# Probability and statistics

A calculator of the binomial distribution: the probability of exactly $x$ successes in $n$ independent
trials, and of at most, fewer than, at least or more than $x$ of them. It has three versions, in C and in
Fortran in the terminal and in TypeScript in the browser, checked with the same cases and with exact
arithmetic. And simulations: distributions drawn from uniform numbers, the central limit theorem, confidence
intervals and tests, each promise checked by counting. Each folder below is a work of its own, with its README and its tests.

| Work | What it shows | Runs in |
|---|---|---|
| [binomial-distribution/cli](binomial-distribution/cli/README.md) | the calculator in C and in Fortran, which asks for $n \le 20$, $x$, $p$ and a condition and prints $P(X = x)$, $P(X \le x)$, $P(X \ge x)$ or all five probabilities around $x$; both programs print the same lines, byte for byte | `c-cpp` |
| [binomial-distribution/web](binomial-distribution/web/README.md) | the calculator as a page in TypeScript without a framework, for $n \le 1000$, with the five probabilities, the mean, the variance, a chart of the distribution and invented examples | `node` |
| [monte-carlo](monte-carlo/README.md) | the `montecarlo` package in Python and NumPy: the Poisson, the normal and the exponential from uniform numbers, the central limit theorem with five sources and an interactive page, estimates whose error shrinks, intervals for a mean and for a proportion with their coverage, the bootstrap, and the z and t tests with their errors, their power and the cost of peeking | `python` |

The [binomial-distribution](binomial-distribution/README.md) folder gathers the three versions and the shared
cases that check them.

From the root of the repository:

```sh
./run probability-and-statistics/binomial-distribution/cli test              # build both programs and run the 39 checks
./run probability-and-statistics/binomial-distribution/cli run --fortran     # run the calculator in Fortran; without --fortran, the one in C
./run probability-and-statistics/binomial-distribution/web test              # build the page and run the 7 checks
./run probability-and-statistics/binomial-distribution/web demo              # play the examples of the page in the terminal
./run probability-and-statistics/monte-carlo test                            # ruff and the 72 tests
./run probability-and-statistics/monte-carlo demo                            # ten scenes, each one checked
./run --all test                                                             # test every work of the repository
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The README of each work gives the native
commands.

## Concepts

| Note | What it explains |
|---|---|
| [Binomial distribution](notes/binomial-distribution.md) | Bernoulli trials, the formula of $P(X = x)$, the cumulative probabilities, the mean $np$ and the variance $np(1-p)$, and the computation with logarithms for a large $n$, with examples worked from the test cases of the calculator |
| [Distributions, the central limit theorem and Monte Carlo](notes/monte-carlo-simulation.md) | the Poisson, the exponential and the normal, how a uniform number becomes each of them, why the mean of many draws is nearly normal and when it is not, and how to compute a number by averaging |
| [Confidence intervals and tests](notes/intervals-and-tests.md) | what 95% promises, the t, the intervals for a proportion and where the usual one fails, the bootstrap, the p-value, the two errors, the power and peeking |

The books and papers are in the [probability and statistics references](../docs/references/probability-and-statistics.md).
