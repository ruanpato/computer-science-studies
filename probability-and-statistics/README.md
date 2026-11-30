**English** · [Português](README.pt-BR.md)

# Probability and statistics

A calculator of the binomial distribution: the probability of exactly $x$ successes in $n$ independent
trials, and of at most or at least $x$ of them. It has three versions, of which the C program in the
terminal is the one that works; the Fortran program and the web page are unfinished. Each folder below is a
work of its own, with its README and its tests.

| Work | What it shows | Runs in |
|---|---|---|
| [binomial-distribution/cli](binomial-distribution/cli/README.md) | the calculator in C, which asks for $n$, $x$, $p$ and a condition and prints $P(X = x)$, $P(X \le x)$, $P(X \ge x)$ or all five probabilities around $x$; the Fortran version beside it does not compile yet | `c-cpp` |
| [binomial-distribution/web](binomial-distribution/web/README.md) | the start of the calculator as a React page in TypeScript, which shows its title and has a form that is not finished | `node` |

The [binomial-distribution](binomial-distribution/README.md) folder says what each version does today.

From the root of the repository:

```sh
./run probability-and-statistics/binomial-distribution/cli test    # build, check the format and run the 22 checks
./run probability-and-statistics/binomial-distribution/cli run     # run the calculator in C
./run probability-and-statistics/binomial-distribution/web test    # check the format, the lint and the imports of the page
./run --all test                                                   # test every work of the repository
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The README of each work gives the native
commands.

## Concepts

| Note | What it explains |
|---|---|
| [Binomial distribution](notes/binomial-distribution.md) | Bernoulli trials, the formula of $P(X = x)$, the cumulative probabilities, the mean $np$ and the variance $np(1-p)$, with examples worked from the test cases of the calculator |

The books are in the [probability and statistics references](../docs/references/probability-and-statistics.md).
