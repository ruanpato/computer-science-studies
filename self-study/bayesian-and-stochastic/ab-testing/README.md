**English** · [Português](README.pt-BR.md)

# Bayesian A/B testing

Two variants, two unknown rates, and the question of which one to keep: the probability that B is better, by draws, by
an integral and by an exact sum, and the expected loss of each choice, beside the two-proportion z test on the same
counts. Then somebody looks at the data after every 50 people, and the work measures what that does to both
approaches, by simulation and without draws. Captain Nestor wants to know which sign fills the ferry.

| | |
|---|---|
| Area | [Self-study](../../README.md), Bayesian statistics and stochastic processes |
| Language and tools | Python 3.12 or newer with NumPy; the [Beta-Binomial model](../beta-binomial/README.md), the [Markov chains](../markov-chains/README.md) and the [Monte Carlo](../../../probability-and-statistics/monte-carlo/README.md) works of this repository; SciPy in the tests and matplotlib for the charts; ruff; unittest |
| Runs in | `python` |

It is written in Python with NumPy because it continues the Beta-Binomial model, from which it takes the Beta
distribution and the incomplete beta function. The normal distribution comes from the Monte Carlo work, and the tables
and the tolerances from the Markov chains.

## What it asks

A comparison of two rates of conversion with Beta posteriors, set against the frequentist test on the same data.

- model each variant with a Beta-Binomial posterior;
- compute the probability that B beats A by simulation and by numerical integration;
- compute the expected loss of choosing each variant;
- run the two-proportion z test on the same data and compare the conclusions;
- simulate repeated looks at the data, and show the effect on both approaches;
- explain how to read each result, with plots of the posteriors and of the difference.

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run self-study/bayesian-and-stochastic/ab-testing test                       # ruff and the 48 tests
./run self-study/bayesian-and-stochastic/ab-testing run report 24/200 36/200   # the full report of your counts
./run self-study/bayesian-and-stochastic/ab-testing run report bell            # or of one of the four cases
./run self-study/bayesian-and-stochastic/ab-testing run cases                  # four cases, three rules
./run self-study/bayesian-and-stochastic/ab-testing run prob                   # P(B > A) and the losses by every road
./run self-study/bayesian-and-stochastic/ab-testing run prior choir            # the same counts with five priors
./run self-study/bayesian-and-stochastic/ab-testing run size                   # false alarms of one look at the z test
./run self-study/bayesian-and-stochastic/ab-testing run looks                  # false alarms of twenty looks
./run self-study/bayesian-and-stochastic/ab-testing run worlds                 # what is claimed at the stop, and what is true
./run self-study/bayesian-and-stochastic/ab-testing run plot                   # five SVG charts in build/plots
./run self-study/bayesian-and-stochastic/ab-testing demo                       # eight scenes, each checked
./run self-study/bayesian-and-stochastic/ab-testing shell                      # a shell in the python image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. `--prior a b` is the Beta prior of both variants.
`--alpha`, `--sure` and `--care` are the level of the test, the least probability of a winner and the largest loss
that does not matter. `--step` and `--looks` say how often somebody looks. `--no-color` (before the command) or the
`NO_COLOR` variable turns the colours off, and `python -m abtest --help` lists the commands.

### Natively

| System | Requirements | Commands, from this folder |
|---|---|---|
| Linux | Python 3.12 or newer and `pip install numpy`; `pip install scipy` for the reference tests and `matplotlib` for `plot`; ruff for the format and lint checks | `python3 -m abtest report 24/200 36/200`, `python3 -m abtest demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | the same | the same |
| Windows | the same, in PowerShell, or `uv` | `uv run --no-project --with numpy python -m abtest demo` and `uv run --no-project --with numpy --with scipy --with matplotlib python -m unittest discover -s tests -v` |

The tests and every command of this README ran in the container (Python 3.14.10, NumPy 2.5.5, SciPy 1.18.1, matplotlib
3.11.2, ruff 0.17.6). Nothing was run natively: the Windows machine of this work has Python only through `uv`, without
NumPy.

### Example

The middle and the end of `run report`, for the two signs of the ferry. The report also prints how to read each
number:

```text
The difference B - A, and which variant it favours
-0.083 to -0.062 A
-0.062 to -0.042 A
-0.042 to -0.021 A  ##
-0.021 to +0.000 A  ######
+0.000 to +0.021 B  ################
+0.021 to +0.042 B  ##############################
+0.042 to +0.062 B  ########################################
+0.062 to +0.083 B  ######################################
+0.083 to +0.104 B  ##########################
+0.104 to +0.125 B  #############
+0.125 to +0.146 B  #####
+0.146 to +0.166 B  #
+0.166 to +0.187 B

                               centre        95% interval
credible, from the posterior  +0.0594  -0.0103 to +0.1296
confidence, from the counts   +0.0600  -0.0097 to +0.1297

Is B better?
P(B > A) by quadrature          0.952654
P(B > A) by 100,000 draws       0.952230, give or take 0.000674
expected loss of keeping A      0.06011
expected loss of keeping B      0.00070412
z of the two-proportion test    +1.6803
p-value, two sides              0.0929

Who wins, after one look
  z test, p < 0.05        nobody
  posterior, 0.975 sure   nobody
  expected loss <= 0.005  B
```

## What it finds

**The same counts, three rules.** On four invented cases the z test at 5% and the posterior that asks for 0.975 say
the same thing. The rule of the expected loss always chooses, even between two soups that nobody can tell apart,
because there the choice does not matter:

| | A | B | $P(B > A)$ | Loss of A | Loss of B | p-value | z test | Posterior | Loss |
|---|---|---|---|---|---|---|---|---|---|
| `ferry` | 24/200 | 36/200 | 0.9527 | 0.0601 | 0.0007 | 0.0929 | nobody | nobody | B |
| `soup` | 100/1000 | 103/1000 | 0.5877 | 0.0070 | 0.0040 | 0.8242 | nobody | nobody | B |
| `bell` | 1/8 | 5/9 | 0.9601 | 0.3489 | 0.0034 | 0.0637 | nobody | nobody | B |
| `choir` | 90/1000 | 54/1000 | 0.0009 | 0.000003 | 0.0359 | 0.0018 | A | A | A |

**One look.** With equal rates and 1000 people in each variant, the z test at 5% rejects 5.0% of the time for a rate
of 0.12 and 5.2% for rates of 0.02 and 0.5. With 20 people and a rate of 0.02 it rejects 0.08% of the time.

**Twenty looks.** Both rates are 0.12, and somebody looks after every 50 people. The z test finds a winner that does
not exist in 25.1% of the experiments, and the posterior in 24.1%. The Bayesian rule is not immune.

**What the posterior keeps.** When the rates come from the prior of the analysis, the probability claimed at the stop
is true for the three rules, whatever the number of looks. When they do not, it is not: with rates from
$\mathrm{Beta}(60, 440)$ and a uniform prior, the posterior claims 98.4% and is right in 89.5%.

## Concepts

- **Posteriors.** $\mathrm{Beta}(a_0 + x,\ b_0 + n - x)$ for each variant, independent of each other.
- **$P(B > A)$.** The integral of the density of one posterior times the distribution function of the other, in the
  logit and with equal steps. For a whole $c$, a sum of positive terms. By draws, a share with its standard error.
- **Expected loss.** The mean of what is given away by a choice, $E[\max(B - A, 0)]$ for keeping A, with a closed
  form.
- **z test.** The difference of the observed rates in standard errors, with one rate for both. Its p-value supposes
  that the rates are equal, and is not the probability that they are.
- **Repeated looks.** The probability of every pair of counts that is still running is carried from look to look, and
  what falls where the rule stops is taken out.
- **Calibration.** A rule for stopping that uses only the data does not change the posterior. So its claims are true
  on average over the prior, and only if the prior is right.

The full explanation, with the formulas derived and the examples worked by hand, is in
[Bayesian A/B testing](../../notes/bayesian-ab-testing.md).

## Tests

`tests/run-tests.sh` runs three checks: `ruff format --check`, `ruff check` with the rules of `ruff.toml`, and the 48
tests of `tests/` with unittest. Each test says in one sentence what it shows:

- `test_posterior.py`: a case by hand with $P(B > A) = 5/6$; the quadrature and the sum against exact fractions; the
  draws within 4.5 standard errors of the quadrature; the closed form of the loss against the integral and against
  draws; the density and the interval of the difference;
- `test_ztest.py`: a test by hand, and the false-positive rate with equal variants, near the nominal level and equal
  in the sum and in the simulation;
- `test_looks.py`: the tables against one integral at a time; two looks with three people each, against the sum of all
  the 256 ways; the simulation against the exact shares at every look; the calibration with the right prior, and the
  lack of it with the wrong one;
- `test_reference.py`: the comparison with SciPy on the same counts, with `stats.beta` and `integrate.quad` for the
  probability, the losses and the interval, and `stats.chi2_contingency` for $z^2$ and its p-value;
- `test_cli.py`: the interface from end to end, three reports against `tests/expected/`, the messages for wrong
  values, the charts, and the demonstration, which stops when a scene fails.

```sh
./run self-study/bayesian-and-stochastic/ab-testing test
```

## Limitations

- Two variants, answers of yes or no, and the same prior for both. There is no model for amounts, for more than two
  variants, or for people who see both.
- The two posteriors are independent. A prior that says "they are probably equal", with some of its probability on
  $A = B$, is not here, and it would change what happens with equal rates.
- The z test is the plain one, without a correction for small counts and without a method for repeated looks. The
  confidence interval of the difference is the one of Wald, which has no width at all when one variant has no yes and
  the other has no no.
- The credible interval of the difference was within 0.00001 of its level for the counts of the tests. With one person
  in each variant and the prior of Jeffreys, its fourth decimal may be wrong.
- The priors go from 0.5 to 100,000 in each parameter, and the tables of the looks up to 2000 people in each variant.
- The looks are equally spaced, and both variants always have the same number of people.
- With posteriors worth hundreds of thousands of people, the logarithms of the gamma function lose digits, and
  $P(B > A)$ keeps about eight decimals.

## Beyond the assignment

- **A command that reads counts** and prints the whole report, with how to read each number:
  `run report 24/200 36/200`.
- **Sensitivity to the prior**, from one that is worth a person to one that is worth 10,000: `run prior`.
- **Repeated looks without draws**, so that the simulation has an exact number to agree with: `run looks`.
- **Worlds where the prior is right, and where it is wrong**, with what was claimed beside what was true:
  `run worlds`.
- **Three roads without draws** to the same probability, one of them in exact fractions.
- **A third rule**, the expected loss, followed through all the experiments.

## References

- GELMAN, A. et al. Bayesian Data Analysis. 3. ed. CRC Press, 2013.
- ARMITAGE, P.; MCPHERSON, C. K.; ROWE, B. C. Repeated Significance Tests on Accumulating Data. Journal of the Royal
  Statistical Society, Series A, 132(2), 1969.
- WASSERSTEIN, R. L.; LAZAR, N. A. The ASA Statement on p-Values: Context, Process, and Purpose. The American
  Statistician, 70(2), 129–133, 2016.
- ROUDER, J. N. Optional stopping: No problem for Bayesians. Psychonomic Bulletin & Review, 21(2), 301–308, 2014.
- DE HEIDE, R.; GRÜNWALD, P. D. Why optional stopping can be a problem for Bayesians. Psychonomic Bulletin & Review,
  28(3), 795–812, 2021.
- DENG, A.; LU, J.; CHEN, S. Continuous Monitoring of A/B Tests without Pain: Optional Stopping in Bayesian Testing.
  In: IEEE International Conference on Data Science and Advanced Analytics, 243–252, 2016.
- TREFETHEN, L. N.; WEIDEMAN, J. A. C. The Exponentially Convergent Trapezoidal Rule. SIAM Review, 56(3), 385–458,
  2014.
- SciPy 1.18, `scipy.stats` and `scipy.integrate`.

Where and when each entry was checked is in the [self-study references](../../../docs/references/self-study.md).
