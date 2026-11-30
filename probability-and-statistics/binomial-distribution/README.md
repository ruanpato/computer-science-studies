**English** · [Português](README.pt-BR.md)

# Binomial distribution

A calculator of the binomial distribution in three versions. Given the number of trials $n$, the number of
successes $x$ and the probability of success $p$, it gives

$$
P(X = x) = \binom{n}{x}\, p^x\, (1 - p)^{n - x} = \frac{n!}{x!\,(n - x)!}\, p^x\, q^{n - x}, \qquad q = 1 - p,
$$

and the sums of it for at most and at least $x$ successes.

| Version | Folder | Status |
|---|---|---|
| C, in the terminal | [cli](cli/README.md) | works, with 22 checks |
| Fortran, in the terminal | [cli](cli/README.md), `binomial_distribution.f90` | does not compile yet |
| React, in the browser | [web](web/README.md) | shows only its title |

The Fortran and web versions are finished in
[#68](https://github.com/ruanpato/computer-science-studies/issues/68).

```sh
./run probability-and-statistics/binomial-distribution/cli test    # build the C version and run its checks
./run probability-and-statistics/binomial-distribution/cli run     # run the calculator in C
./run probability-and-statistics/binomial-distribution/web test    # check the sources of the web version
```

The formula, the cumulative probabilities, the mean and the variance are explained, with examples worked
from the test cases, in [binomial distribution](../notes/binomial-distribution.md).
