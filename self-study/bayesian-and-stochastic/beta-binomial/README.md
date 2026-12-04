**English** · [Português](README.pt-BR.md)

# From the binomial to the Beta-Binomial model

The binomial model of the [binomial calculator](../../../probability-and-statistics/binomial-distribution/README.md)
with $p$ unknown: a Beta prior on $p$, updated by $x$ successes in $n$ trials into a Beta posterior, with its
credible intervals set beside the Wald, Wilson and Clopper-Pearson confidence intervals, the coverage of
each interval for small samples, and the posterior predictive distribution of future trials.

| | |
|---|---|
| Area | [Self-study](../../README.md), Bayesian statistics and stochastic processes |
| Language and tools | Python 3.12 or newer with the standard library; NumPy, SciPy and matplotlib for the reference tests and the charts; ruff; unittest |
| Runs in | `python` |

The model is Python with the standard library only, so every formula stays visible in the code, and SciPy
serves only as the reference the tests compare it with.

## What it asks

A study of Bayesian updating for a binomial proportion, compared with frequentist intervals.

- derive the conjugate update of a Beta prior by binomial data, in LaTeX;
- compute the posterior for a Beta prior, given successes and trials;
- compute equal-tailed and highest-density credible intervals;
- compute Wald, Wilson and Clopper-Pearson confidence intervals for the same data;
- plot the prior, the likelihood and the posterior, and the intervals side by side;
- compare the coverage of the intervals by simulation for small samples;
- give the posterior predictive distribution of future trials;
- check the posterior and the intervals against closed forms and SciPy, with a simulation reproducible
  from a seed.

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run self-study/bayesian-and-stochastic/beta-binomial test                                            # ruff and the 42 tests
./run self-study/bayesian-and-stochastic/beta-binomial run update --prior 4 6 -x 13 -n 20 --future 5   # posterior, intervals, predictive
./run self-study/bayesian-and-stochastic/beta-binomial run coverage -n 10 --seed 2026                  # coverage for n = 10
./run self-study/bayesian-and-stochastic/beta-binomial run plot --prior 4 6 -x 13 -n 20                # three SVG charts in build/plots
./run self-study/bayesian-and-stochastic/beta-binomial demo                                            # five scenes, each checked
./run self-study/bayesian-and-stochastic/beta-binomial shell                                           # a shell in the python image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. `--level 0.9` changes the level of the
intervals, `--no-color` (before the command) or the `NO_COLOR` variable turns the colours off, and
`python -m beta_binomial --help` lists the options.

### Natively

| System | Requirements | Commands, from this folder |
|---|---|---|
| Linux | Python 3.12 or newer; `pip install numpy scipy matplotlib` for the reference tests and `plot`; ruff for the format and lint checks | `python3 -m beta_binomial update --prior 4 6 -x 13 -n 20`, `python3 -m beta_binomial demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | the same | the same |
| Windows | the same, in PowerShell | `uv run --no-project python -m beta_binomial ...` and `uv run --no-project python -m unittest discover -s tests -v` |

The whole test ran in the container (Python 3.14.10, NumPy 2.5.5, SciPy 1.18.1, matplotlib 3.11.2, ruff
0.17.6). On Windows, with Python 3.12.15 and no NumPy, SciPy or matplotlib, `update`, `coverage` and `demo`
ran and printed the same numbers, and the tests of `test_special`, `test_beta`, `test_intervals` and
`test_coverage` passed; `plot` says that it needs matplotlib. Nothing was run on Linux or macOS outside the
container.

### Example

```text
$ ./run self-study/bayesian-and-stochastic/beta-binomial run update --prior 4 6 -x 13 -n 20 --future 5
Prior      Beta(4, 6)          mean 0.400000
Data       13 successes in 20 trials
Posterior  Beta(17, 13)        mean 0.566667  mode 0.571429  sd 0.089001

Interval (95%)                  lower      upper      width
equal-tailed credible        0.389363   0.735545   0.346182
highest-density credible     0.392475   0.738453   0.345978
Wald confidence              0.440963   0.859037   0.418075
Wilson confidence            0.432854   0.818808   0.385954
Clopper-Pearson confidence   0.407811   0.846091   0.438279

Successes in the next 5 trials (posterior predictive, Beta-Binomial)
mean 2.8333, variance 1.3862
0  0.022239 ##
1  0.111193 ###########
2  0.250183 ########################
3  0.316899 ##############################
4  0.226356 #####################
5  0.073130 #######
```

Sir Pounce, the office cat, was thought to break a mug on 4 of 10 walks, the prior $\mathrm{Beta}(4, 6)$, and
broke 13 in 20. The demo plays this scene and four more: a goalkeeper who stops none of five penalties, a
rooster who crowed on 30 mornings in a row, the cat's next 10 walks, and the coverage of each interval for
$n = 10$.

## Concepts

- **Conjugate update.** A $\mathrm{Beta}(a, b)$ prior and $x$ successes in $n$ trials give the posterior
  $\mathrm{Beta}(a + x, b + n - x)$; the prior counts as $a + b$ imagined trials.
- **Credible intervals.** The equal-tailed interval cuts $\alpha/2$ from each tail; the highest-density
  interval is the shortest with mass $1 - \alpha$, found by golden-section search over the lower tail.
- **Confidence intervals.** Wald inverts the normal approximation at $\hat p$, Wilson at $p$, and
  Clopper-Pearson the exact binomial tails, whose ends are Beta quantiles.
- **Coverage.** For $n$ trials the coverage at $p$ is an exact sum over the $n + 1$ outcomes; the simulation
  estimates it from a seed, with standard error $\sqrt{C(1 - C)/D}$. The work on
  [Monte Carlo simulation](../../../probability-and-statistics/monte-carlo/README.md) does the same for
  means and for tests.
- **Posterior predictive.** The next $m$ trials follow a Beta-Binomial distribution,
  $\binom{m}{k} B(a' + k, b' + m - k)/B(a', b')$.
- **The Beta function from scratch.** `special.py` computes $I_x(a, b)$ from its continued fraction with the
  modified Lentz method, and its inverse by bisection.

The full explanation, with the derivation in LaTeX and these examples worked, is in
[Bayesian updating of a proportion](../../notes/bayesian-updating.md).

## Tests

`tests/run-tests.sh` runs three checks: `ruff format --check`, `ruff check` with the rules of `ruff.toml`,
and the 42 tests of `tests/` with unittest, each named after what it shows:

- `test_special.py`: $I_x(a, b)$ for whole $a, b$ against the binomial tail in exact fractions, for
  $a = b = 1/2$ against the arcsine law, its symmetry, its inverse to the last double, and the binomial
  likelihood against the 13 [shared cases](../../../probability-and-statistics/binomial-distribution/README.md#shared-cases)
  of the C, Fortran and web calculators;
- `test_beta.py`: the update, the mean, variance and mode, the density integrated by Simpson's rule, the
  closed form of $\mathrm{Beta}(1, b)$, the predictive (uniform for a uniform prior, Laplace's rule, its mean
  and variance) and the evidence $1/(n + 1)$ of a uniform prior;
- `test_intervals.py`: each interval checked by its definition, such as the mass of the highest-density
  interval with equal density at its ends, the Wilson ends solving the score equation and the
  Clopper-Pearson ends leaving 0.025 in each binomial tail;
- `test_coverage.py`: Clopper-Pearson never below its level, Wald far below it near the ends, the same seed
  giving the same simulation, and the simulation within 4.5 standard errors of the exact coverage;
- `test_reference.py`: the comparison with SciPy on the same data, `stats.beta.cdf`, `ppf` and `interval`,
  `stats.binom.pmf`, `stats.betabinom.pmf`, `stats.binomtest(...).proportion_ci` with `exact` and `wilson`,
  and the highest-density interval against a minimisation with `optimize.minimize_scalar`;
- `test_cli.py`: the interface from end to end, the report and the coverage table against
  `tests/expected/`, the messages for wrong values, the demo, the three charts, and output in ASCII only.

```sh
./run self-study/bayesian-and-stochastic/beta-binomial test
```

## Limitations

- One proportion only ([Bayesian A/B testing](../ab-testing/README.md) compares two): no hierarchical model, no prior other than the Beta, and no model without a closed
  form posterior. [Markov chain Monte Carlo](../mcmc/README.md) starts from this same posterior and goes on to
  one without a closed form. Cut in 200 values of the rate, the model is also a
  [Bayesian network](../../../artificial-intelligence/bayesian-networks/README.md), which finds the same mean.
- The highest-density interval is refused for a U-shaped prior or posterior, $a, b < 1$, whose densest set is
  two pieces.
- The inverse of $I_x(a, b)$ is found by bisection, a few hundred evaluations of the continued fraction, which
  is slow next to SciPy: the coverage table for $n = 200$ took 1.6 s natively on Windows.
- The Wald interval is not clipped to $[0, 1]$, to show its behaviour as it is.
- The coverage simulation uses `random.Random(seed).binomialvariate`; the same seed gives the same draws on the
  Python versions tried, 3.12 and 3.14, but Python does not promise it across versions.
- The charts are files, not an interactive view, and the web calculator does not have the update yet.

## Beyond the assignment

- **Exact coverage beside the simulation**, from the sum over the $n + 1$ outcomes, so that the simulation is
  itself checked: `./run ... run coverage -n 20`.
- **Two Bayesian intervals in the coverage study**, the uniform prior and the Jeffreys prior, read as
  frequentist rules.
- **The evidence** $P(x)$ of a prior, in `beta.log_marginal_likelihood`.
- **A scripted demo**, each scene checked against a closed form: `./run ... demo`.
- **The likelihood checked against the shared cases** of the binomial calculator in C, Fortran and
  TypeScript.

## References

- GELMAN, A. et al. Bayesian Data Analysis. 3. ed. CRC Press, 2013.
- BROWN, L. D.; CAI, T. T.; DASGUPTA, A. Interval Estimation for a Binomial Proportion. Statistical Science,
  16(2), 101–133, 2001.
- WILSON, E. B. Probable Inference, the Law of Succession, and Statistical Inference. Journal of the
  American Statistical Association, 22(158), 209–212, 1927.
- CLOPPER, C. J.; PEARSON, E. S. The Use of Confidence or Fiducial Limits Illustrated in the Case of the
  Binomial. Biometrika, 26(4), 404–413, 1934.
- NIST Digital Library of Mathematical Functions, §8.17; SciPy 1.18, `scipy.stats`.

Where and when each entry was checked is in the [self-study references](../../../docs/references/self-study.md).
