**English** · [Português](README.pt-BR.md)

# Probability distributions and Monte Carlo simulation

The Poisson, the normal and the exponential drawn from uniform numbers, the central limit theorem, a number found by throwing
crumbs at a pastel, confidence intervals, and the z and the t test. In a simulation the truth is known, so every promise can be
checked: how often a 95% interval holds the mean, how often a test is wrong, and where the usual recipes fail.

| | |
|---|---|
| Area | [Probability and statistics](../README.md) |
| Language and tools | Python 3.12 or newer with NumPy; the [Beta-Binomial](../../self-study/bayesian-and-stochastic/beta-binomial/README.md) and [Markov chains](../../self-study/bayesian-and-stochastic/markov-chains/README.md) works of this repository; SciPy in the tests and matplotlib for the charts; ruff; unittest |
| Runs in | `python` |

It is written in Python with NumPy, because a simulation is twenty thousand samples at once, one row of an array for each. It is a
package with a command line and not a notebook, so that the tests run all of it.

## What it asks

- implement the draws and the mass or density of the Poisson, the normal and the exponential, and compare histograms with theory;
- show the central limit theorem with the means of samples of several sizes;
- estimate a quantity by Monte Carlo, and show the error shrinking with the number of samples;
- build confidence intervals for a mean and for a proportion, and measure their coverage;
- implement a z test and a t test, and measure their type I error and their power;
- explain each idea with its formulas, next to the charts.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run probability-and-statistics/monte-carlo test                       # ruff and the 72 tests
./run probability-and-statistics/monte-carlo run draw poisson           # draws beside the formula; also normal and exponential
./run probability-and-statistics/monte-carlo run limit exponential      # the means of larger and larger samples
./run probability-and-statistics/monte-carlo run estimate pastel        # an area found by throwing crumbs
./run probability-and-statistics/monte-carlo run race                   # four ways to spend the same points
./run probability-and-statistics/monte-carlo run mean exponential       # the coverage of three intervals for a mean
./run probability-and-statistics/monte-carlo run proportion             # and of three for a proportion
./run probability-and-statistics/monte-carlo run fan                    # thirty intervals, drawn
./run probability-and-statistics/monte-carlo run bootstrap exponential  # intervals that resample the data
./run probability-and-statistics/monte-carlo run sample 112 118 109 121 115 --claim 120   # your own numbers
./run probability-and-statistics/monte-carlo run errors                 # how often a true claim is rejected
./run probability-and-statistics/monte-carlo run power                  # and a false one
./run probability-and-statistics/monte-carlo run peek                   # testing until it works
./run probability-and-statistics/monte-carlo run page                   # an interactive page, in build/plots/limit.html
./run probability-and-statistics/monte-carlo run plot                   # five SVG charts in build/plots
./run probability-and-statistics/monte-carlo demo                       # ten scenes, each one checked
./run probability-and-statistics/monte-carlo shell                      # a shell in the python image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. `--repeats`, `--sizes` and `--seed` set the size of a simulation,
`--level` the level of an interval, and `--alpha` the one of a test. `--no-color` (before the command) or the `NO_COLOR` variable
turns the colours off, and `python -m montecarlo --help` lists the commands.

### Natively

| System | Requirements | Commands, from this folder |
|---|---|---|
| Linux | Python 3.12 or newer and `pip install numpy`; `pip install scipy` for the tests and `matplotlib` for `plot`; ruff for the format and lint checks | `python3 -m montecarlo limit`, `python3 -m montecarlo demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | the same | the same |
| Windows | the same, in PowerShell, or `uv` | `uv run --no-project --with numpy python -m montecarlo demo` and `uv run --no-project --with numpy --with scipy --with matplotlib python -m unittest discover -s tests -v` |

The tests and every command of this README ran in the container (Python 3.14.10, NumPy 2.5.5, SciPy 1.18.1, matplotlib 3.11.2, ruff
0.17.6). Nothing was run natively: the Windows machine of this work has Python only through `uv`, without NumPy.

### Example

Ten pastéis of a stall that promises 120 grams (`run sample --sigma 5`):

```text
10 values, mean 115.4, standard deviation 4.99333
t interval at 95%: 111.828 to 118.972
z interval at 95%: 112.301 to 118.499, with sigma 5

claim: the mean is 120; alternative: it is not 120
test  statistic    p-value  at 0.05
t       -2.9132   0.017222   reject
z       -2.9093  0.0036224   reject
```

The means of $n$ exponential waits, in standard errors from the true mean (`run limit`). The last line is the normal:

```text
     1 |                        @@@@@@@@%##*++=----:::::::..............|
     2 |                    .+%@@@@@@@@@%%%#*++===--:::::...............|
     5 |              . ..:-=+#%%@@@@@@@@%%##**===----::::..............|
    30 |       .........::--=+**#%%@@@@@@@%%###++==--::::...............|
   200 |   ............:::-===+*##%%@@@@@@@%%##*++==-::::...............|
normal |...............:::--==+**#%%@@@@@@@@%%#**+==--:::...............|
      -4                                0                               4
```

## Concepts

- **Inversion.** The smallest $x$ with $P(X \le x) > U$ has the distribution of $X$: a formula for the exponential, and a search in a
  table for the Poisson. Box and Muller turn two uniforms into two normals.
- **Central limit theorem.** The mean of $n$ draws has standard deviation $\sigma/\sqrt n$, and its distribution tends to the normal, at a
  pace that depends on how lopsided the source is. Without a variance there is no theorem.
- **Monte Carlo.** $\frac1n \sum g(X_i)$ estimates $`\mathrm{E}\,g(X)`$ with standard error $\sigma_g/\sqrt n$, in any number of dimensions.
- **Confidence interval.** A recipe that holds the truth in 95% of the samples. The t replaces 1.96 when $\sigma$ comes from the sample.
- **Proportion.** Wald, $\hat p \pm z\sqrt{\hat p(1 - \hat p)/n}$, fails when few successes are expected. Wilson inverts the test, and
  Clopper-Pearson the exact tails.
- **Bootstrap.** The sample stands for the population, and is sampled again with repetition.
- **Tests.** The p-value, the type I error, which is chosen, and the power, which depends on the truth and on $n$.

The full explanation, with the charts beside the formulas, is in two notes:
[Distributions, the central limit theorem and Monte Carlo](../notes/monte-carlo-simulation.md) and
[Confidence intervals and tests](../notes/intervals-and-tests.md).

## Results

Where the usual recipes fail, each number from 20,000 samples, with standard errors of 0.15 to 0.33 of a percentage point, and beside
the exact value where there is one:

| What was promised | What was measured | Exact |
|---|---:|---:|
| 95%: $`\bar x \pm 1.96\, s/\sqrt n`$, five normal values | 87.92% | 87.84% |
| 95%: the t interval, five normal values | 95.19% | 95.00% |
| 95%: the t interval, five exponential values | 87.93% | |
| 95%: the Wald interval, 20 trials, $p = 0.02$ | 33.25% | 33.18% |
| 95%: the Wald interval, 1,000 trials, $p = 0.002$ | 86.04% | 86.39% |
| 95%: the Wilson interval, 20 trials, $p = 0.02$ | 94.01% | 94.01% |
| 5% of true claims rejected: the t test, ten normal values | 4.96% | 5.00% |
| 5%: the z test with the $s$ of the sample, five normal values | 12.08% | 12.16% |
| 5%: the z test, done again after every ten values, ten times | 19.75% | 19.34% |

The [Beta-Binomial model](../../self-study/bayesian-and-stochastic/beta-binomial/README.md) sets Wald, Wilson and Clopper-Pearson beside
Bayesian credible intervals, for small samples and every $p$.

## Tests

`tests/run-tests.sh` runs three checks: `ruff format --check`, `ruff check` with the rules of `ruff.toml`, and the 72 tests of `tests/`
with unittest, each named after what it shows:

- `test_distributions.py`: mass, density, distribution function and moments of eleven distributions against SciPy; the mean, the
  variance and the largest gap of 40,000 draws of each; the Poisson drawn in two ways; the smallest and the largest uniform number;
- `test_limit.py`: the spread, the skewness and the distance to the normal of the means, against the exact ones and the gamma of SciPy;
  the Cauchy; the area of the pastel against an integral; the error of the estimates over 400 runs, and its slope of $-1/2$;
- `test_intervals.py`: every interval against SciPy or against the Beta-Binomial work; the coverage of 40,000 samples against the exact
  one, for nine pairs of $n$ and $p$; the bootstrap against the 27 copies of three values and against `scipy.stats.bootstrap`;
- `test_testing.py`: statistics and p-values against SciPy, the test that agrees with its interval, the type I error and the power
  against the formulas, the power of the t against the noncentral t, and the looks against a normal in two dimensions;
- `test_note.py`: the numbers and the charts of the two concept notes, and the tables of this README, in both languages;
- `test_cli.py`: the interface from end to end, the reports against `tests/expected/`, the messages for wrong values, the colours, the
  demo, the page and the charts.

A simulated number is accepted within 4.5 of its standard errors, which come from the exact distribution and from the number of samples.
A right program passes with practically any seed, and the seeds are fixed.

```sh
./run probability-and-statistics/monte-carlo test
```

## Limitations

- One sample at a time: there is no test of two means, of a variance or of more than two groups.
- The draws start from the uniform numbers of NumPy, and nothing here tests that generator.
- The Poisson uses a table, so its mean goes up to 1,000,000. A rejection method would need no table.
- A uniform number is a multiple of $2^{-53}$, so no exponential draw with rate 1 is above 36.7, and no normal one is beyond 8.6 standard
  deviations. Probabilities below $10^{-16}$ cannot be simulated.
- The t quantile comes from a bisection in the Beta-Binomial work, which is slow next to SciPy. It is computed once for each size.
- The bootstrap is shown for the mean only, with two intervals. The BCa interval is not here.
- For exponential data there is no exact coverage beside the simulated one, except in a test, where the chi-square interval gives it.
- The interactive page shows means that were drawn when it was written. It does not draw new ones. It was seen in a browser in the light
  theme only, at the width of a desktop and of a phone.
- The tests recompute draws from seeds and compare them with saved reports. NumPy does not promise the same draws in every future version;
  if they change, `tests/expected/` and some numbers of the notes have to be made again.

## Beyond the assignment

- **An interactive page** of the distribution of the sample mean, with a slider for $n$ and five sources, in one HTML file without
  libraries: `run page`.
- **Bootstrap intervals** beside the analytic ones: `run bootstrap`.
- **The exact values beside the simulated ones**: the distance to the normal, the coverage, the power of the t test by an integral, and
  the error of a test that is repeated.
- **A source without a variance**, where the theorem does not apply: `run limit cauchy`.
- **Four ways to spend the same points**, with the variance of each one: `run race`.
- **Peeking** at the data until the test rejects: `run peek`.
- **Your own numbers**, with their interval and their tests: `run sample`.
- **The pastel drawn with its crumbs**, and thirty intervals with the ones that miss: `run estimate pastel` and `run fan`.
- **A scripted demo** in ten scenes, each one checked: `demo`.

## References

- BARBETTA, P. A.; REIS, M. M.; BORNIA, A. C. Estatística para cursos de engenharia e informática. 2. ed. Atlas, 2008.
- BUSSAB, W. O.; MORETTIN, P. A. Estatística básica. 5. ed. Saraiva, 2002.
- FELLER, W. An introduction to probability theory and its applications. 3. ed. Wiley, 1968. v. 1.
- MAGALHÃES, M. N.; LIMA, A. C. P. Noções de probabilidade e estatística. 7. ed. Edusp, 2011.
- STUDENT. The probable error of a mean. Biometrika, 6(1), 1, 1908.
- METROPOLIS, N.; ULAM, S. The Monte Carlo method. Journal of the American Statistical Association, 44(247), 335-341, 1949.
- BOX, G. E. P.; MULLER, M. E. A note on the generation of random normal deviates. The Annals of Mathematical Statistics, 29(2),
  610-611, 1958.
- ARMITAGE, P.; MCPHERSON, C. K.; ROWE, B. C. Repeated significance tests on accumulating data. Journal of the Royal Statistical
  Society, Series A, 132(2), 235, 1969.

Where and when each entry was checked is in the
[probability and statistics references](../../docs/references/probability-and-statistics.md). The papers on the intervals for a
proportion and on the bootstrap are in the [self-study references](../../docs/references/self-study.md).
