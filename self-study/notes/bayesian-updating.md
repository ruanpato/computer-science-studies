**English** · [Português](bayesian-updating.pt-BR.md)

# Bayesian updating of a proportion

A coin, a goalkeeper or a cat succeeds on each trial with an unknown probability $p$. Bayesian statistics
treats $p$ itself as uncertain, describes that uncertainty with a distribution, and updates it with the data
by Bayes' rule. For binomial data and a Beta prior the update has a closed form, which makes it the first
model to learn. This note derives it, compares its credible intervals with the confidence intervals of
frequentist statistics, measures how often each interval holds the true $p$, and predicts future trials.

**Before reading:** the [binomial distribution](../../probability-and-statistics/notes/binomial-distribution.md),
what a density and a cumulative distribution function are, and an integral as an area.
**In this repository:** the [Beta-Binomial model](../bayesian-and-stochastic/beta-binomial/README.md), which
starts from the likelihood of the [binomial calculator](../../probability-and-statistics/binomial-distribution/README.md).

## Bayes' rule for a proportion

Before the data, what is believed about $p$ is a **prior** density $\pi(p)$ on $[0, 1]$. The data, $x$
successes in $n$ trials, have the binomial **likelihood**
$L(p) = P(X = x \mid p) = \binom{n}{x} p^x (1 - p)^{n - x}$. Bayes' rule gives the **posterior**, what is
believed after the data:

```math
\pi(p \mid x) = \frac{L(p)\,\pi(p)}{\int_0^1 L(t)\,\pi(t)\,dt} \;\propto\; L(p)\,\pi(p).
```

The denominator, the **evidence** $P(x)$, does not depend on $p$: it only makes the posterior integrate to 1.

## The conjugate Beta prior

The **Beta distribution** with parameters $a, b > 0$ has the density

```math
\pi(p) = \frac{p^{a - 1} (1 - p)^{b - 1}}{B(a, b)}, \qquad B(a, b) = \int_0^1 t^{a-1} (1 - t)^{b-1}\,dt
= \frac{\Gamma(a)\,\Gamma(b)}{\Gamma(a + b)},
```

with mean $a / (a + b)$, variance $ab / \big((a + b)^2 (a + b + 1)\big)$ and, when $a, b > 1$, mode
$(a - 1)/(a + b - 2)$. $\mathrm{Beta}(1, 1)$ is the uniform density.

### How it works

Multiply the likelihood by a Beta prior and keep only what depends on $p$:

```math
\pi(p \mid x) \;\propto\; p^x (1 - p)^{n - x} \cdot p^{a - 1} (1 - p)^{b - 1}
= p^{(a + x) - 1} (1 - p)^{(b + n - x) - 1}.
```

That is the shape of a Beta density again, so the constant must be $1 / B(a + x, b + n - x)$:

```math
\boxed{\;p \mid x \sim \mathrm{Beta}(a + x,\; b + n - x)\;}
```

A prior whose posterior stays in the same family is **conjugate**. The update only adds the successes to
$a$ and the failures to $b$, so the prior counts as $a$ imagined successes and $b$ imagined failures, and
two batches of data give the same posterior in one step or in two. The posterior mean is a weighted average
of the prior mean and the observed proportion:

$$
\frac{a + x}{a + b + n} = \frac{a + b}{a + b + n} \cdot \frac{a}{a + b} + \frac{n}{a + b + n} \cdot \frac{x}{n},
$$

and the weight of the data grows with $n$.

```mermaid
flowchart LR
    prior["prior Beta(a, b)"] --> update{"multiply by p^x (1-p)^(n-x)"}
    data["x successes in n trials"] --> update
    update --> posterior["posterior Beta(a + x, b + n - x)"]
    posterior -->|next batch of data| update
```

### Worked example

The office guessed that Sir Pounce, the office cat, knocks a mug off the desk on about 4 of 10 walks: a
$\mathrm{Beta}(4, 6)$ prior, with mean $0.4$. He then walks across the desk 20 times and breaks 13 mugs:

```math
\mathrm{Beta}(4 + 13,\; 6 + 7) = \mathrm{Beta}(17, 13), \qquad
E[p \mid x] = \frac{17}{30} \approx 0.566667 = \frac{10}{30} \cdot 0.4 + \frac{20}{30} \cdot 0.65.
```

The posterior has mode $16/28 \approx 0.571429$ and standard deviation
$\sqrt{17 \cdot 13 / (30^2 \cdot 31)} \approx 0.089001$.

### In the code

`beta_binomial/beta.py`, `update`:

```python
return Beta(prior.a + successes, prior.b + trials - successes)
```

## Credible intervals

A **credible interval** at level $1 - \alpha$ holds $1 - \alpha$ of the posterior: given the data and the
prior, $p$ lies in it with that probability. Two choices are common.

- The **equal-tailed** interval leaves $\alpha/2$ on each side: its ends are the quantiles $F^{-1}(\alpha/2)$
  and $F^{-1}(1 - \alpha/2)$ of the posterior.
- The **highest-density** interval is the shortest one with mass $1 - \alpha$; every point inside has a
  higher density than every point outside, so its ends have the same density.

### How it works

Every interval with mass $1 - \alpha$ is $`[F^{-1}(t),\, F^{-1}(t + 1 - \alpha)]`$ for some
$t \in [0, \alpha]$. For a density with a single peak, or a density that only falls or only rises, its width
is a function of $t$ with one minimum, so a **golden-section search** finds it: keep two inner points of the
bracket at the golden ratio, drop the part beyond the wider of the two, and repeat. A U-shaped
$\mathrm{Beta}(a, b)$ with $a, b < 1$ has its highest density at both ends, and its shortest set is two
pieces, not one interval.

### Worked example

For Sir Pounce's $\mathrm{Beta}(17, 13)$, at 95%:

| Interval | Lower | Upper | Width |
|---|---|---|---|
| equal-tailed | 0.389363 | 0.735545 | 0.346182 |
| highest-density | 0.392475 | 0.738453 | 0.345978 |

The posterior leans a little to the left, so the shortest interval moves slightly right of the
equal-tailed one and saves 0.0002 of width. For $\mathrm{Beta}(1, 6)$, whose density only falls, the
highest-density interval starts at 0: $`[0,\, 1 - 0.05^{1/6}] \approx [0, 0.393038]`$, because
$F(t) = 1 - (1 - t)^6$.

### In the code

`beta_binomial/intervals.py`, `equal_tailed` and `highest_density`; the search stops when the bracket is
narrower than $10^{-12}$.

## Confidence intervals

A frequentist **confidence interval** is a rule that turns the data into an interval, and its level is a
property of the rule: over repeated samples with the true $p$ fixed, the interval holds $p$ with
probability $1 - \alpha$. With $\hat p = x / n$ and $z = \Phi^{-1}(1 - \alpha/2) \approx 1.959964$ at 95%:

- **Wald:** $\hat p \pm z \sqrt{\hat p (1 - \hat p) / n}$, from the normal approximation with the variance
  estimated at $\hat p$. For $x = 0$ or $x = n$ its width is 0.
- **Wilson:** the $p$ for which $|\hat p - p| \le z \sqrt{p (1 - p) / n}$, the variance taken at $p$
  itself. Squaring gives a quadratic in $p$, whose roots are

  $`\displaystyle \frac{x + z^2/2}{n + z^2} \;\pm\; \frac{z}{n + z^2} \sqrt{\frac{x (n - x)}{n} + \frac{z^2}{4}}.`$
- **Clopper-Pearson:** the $p$ that a test at level $\alpha/2$ in each tail would not reject: the lower end
  solves $P(X \ge x \mid p) = \alpha/2$ and the upper end $P(X \le x \mid p) = \alpha/2$. Because
  $P(X \ge x \mid p) = I_p(x, n - x + 1)$, the ends are Beta quantiles:

  $`\displaystyle \Big[\,F^{-1}_{\mathrm{Beta}(x,\, n - x + 1)}(\alpha/2),\;\; F^{-1}_{\mathrm{Beta}(x + 1,\, n - x)}(1 - \alpha/2)\,\Big].`$

### Worked example

The goalkeeper of the Sleepy Sloths Football Club stops none of five penalties: $x = 0$, $n = 5$.

| Interval (95%) | Lower | Upper |
|---|---|---|
| Wald | 0 | 0 |
| Wilson | 0 | 0.434482 |
| Clopper-Pearson | 0 | $1 - 0.025^{1/5} \approx 0.521824$ |
| equal-tailed, uniform prior $\to \mathrm{Beta}(1, 6)$ | 0.004211 | $1 - 0.025^{1/6} \approx 0.459258$ |
| highest-density, uniform prior | 0 | 0.393038 |

Wald claims that $p = 0$ for certain after five trials. The other intervals still leave room for a
goalkeeper who stops a third of the penalties.

### In the code

`beta_binomial/intervals.py`: `wald`, `wilson` and `clopper_pearson`, which calls `Beta(...).ppf`. The tests
check each end by its definition: the Wilson ends solve the score equation, and the Clopper-Pearson ends
leave $0.025$ in each tail of the binomial, summed term by term.

## Coverage

The **coverage** of an interval rule at a true $p$ is the probability that it holds $p$. For $n$ trials
there are only $n + 1$ outcomes, so it is an exact finite sum:

```math
C(p) = \sum_{x = 0}^{n} \mathbf{1}\big[p \in I(x)\big]\, \binom{n}{x} p^x (1 - p)^{n - x}.
```

As $p$ moves, outcomes enter and leave the sum, so $C(p)$ jumps; a rule at level 95% should keep it near
0.95. A simulation draws $X \sim \mathrm{B}(n, p)$ many times and counts; with $D$ draws its standard error
is $\sqrt{C (1 - C) / D}$, and a fixed seed makes it reproducible.

### Worked example

For $n = 10$, exact coverage at nine values of $p$ from 0.1 to 0.9, averaged:

| Wald | Wilson | Clopper-Pearson | Jeffreys, $\mathrm{Beta}(\tfrac12, \tfrac12)$ | uniform prior |
|---|---|---|---|---|
| 0.8267 | 0.9539 | 0.9869 | 0.9576 | 0.9539 |

Wald falls to 0.6497 at $p = 0.1$. Clopper-Pearson never falls below 0.95, because each end comes from an
exact tail, but it pays with wider intervals. Wilson and the Jeffreys credible interval, a Bayesian
interval read as a frequentist rule, stay close to 0.95 on average. The simulation with seed 2026 and 2000
draws per $p$ lands within 2.3 standard errors of every exact value.

### In the code

`beta_binomial/coverage.py`: `exact_coverage` sums the binomial terms, and `coverage_curve` draws with
`random.Random(seed).binomialvariate`. `python -m beta_binomial coverage` prints the table, and
`python -m beta_binomial plot` draws $C(p)$ for $p$ from 0.01 to 0.99.

## The posterior predictive

What will the next $m$ trials give? Average the binomial over the posterior:

```math
P(Y = k \mid x) = \int_0^1 \binom{m}{k} p^k (1 - p)^{m - k}\,
\frac{p^{a' - 1} (1 - p)^{b' - 1}}{B(a', b')}\,dp
= \binom{m}{k} \frac{B(a' + k,\, b' + m - k)}{B(a', b')},
```

with $a' = a + x$ and $b' = b + n - x$. This is the **Beta-Binomial** distribution, with mean
$`m\,a'/(a' + b')`$ and variance $`m\,a' b' (a' + b' + m) / \big((a' + b')^2 (a' + b' + 1)\big)`$: wider than
a binomial with $p$ fixed at its mean, because it also carries the doubt about $p$.

### Worked example

Galileu, the rooster, has crowed on each of the 30 mornings so far. With a uniform prior the posterior is
$\mathrm{Beta}(31, 1)$, and for one more morning

$$
P(\text{crow tomorrow}) = \frac{B(32, 1)}{B(31, 1)} = \frac{31}{32} = 0.96875,
$$

which is Laplace's **rule of succession**, $(x + 1)/(n + 2)$. For Sir Pounce's next 5 walks, the
$\mathrm{Beta}(17, 13)$ posterior gives a mean of $5 \cdot 17/30 \approx 2.8333$ broken mugs and the
probabilities 0.022239, 0.111193, 0.250183, 0.316899, 0.226356 and 0.073130 for 0 to 5 of them.

### In the code

`beta_binomial/beta.py`, `predictive_pmf`, in logarithms: `log(comb(m, k)) + log_beta(a + k, b + m - k) - log_beta(a, b)`.

## Computing the Beta distribution

The cumulative distribution function of a Beta is the **regularized incomplete beta function**
$`I_x(a, b) = \frac{1}{B(a, b)} \int_0^x t^{a-1} (1 - t)^{b-1}\,dt`$, which has no elementary closed form. For
whole $a$ and $b$ it is a binomial tail, $I_x(a, b) = P(Y \ge a)$ with $Y \sim \mathrm{B}(a + b - 1, x)$,
which the tests use as an exact check. In general it is computed from a continued fraction, the one of
DLMF §8.17(v), with the coefficients that the code uses; the tests check the result against exact fractions
and against SciPy:

```math
I_x(a, b) = \frac{x^a (1 - x)^b}{a\,B(a, b)} \cdot \cfrac{1}{1 + \cfrac{d_1}{1 + \cfrac{d_2}{1 + \cdots}}},
\quad
d_{2m} = \frac{m (b - m) x}{(a + 2m - 1)(a + 2m)},\;
d_{2m+1} = -\frac{(a + m)(a + b + m) x}{(a + 2m)(a + 2m + 1)},
```

which converges fast for $x < (a + 1)/(a + b + 2)$; above that point, $I_x(a, b) = 1 - I_{1-x}(b, a)$. The
quantile $F^{-1}(q)$ comes from bisection on $[0, 1]$, halving until the two ends are neighbouring doubles.
`beta_binomial/special.py` holds both, and the tests compare them with exact fractions and with SciPy.

## Common mistakes

- **Reading a confidence interval as a credible one.** "95% confidence" is a property of the rule over
  repeated samples, not the probability that $p$ lies in this interval; that reading needs a prior, and
  then it is a credible interval.
- **Trusting Wald for small $n$ or extreme $\hat p$.** For $n = 10$ its coverage averages 0.83, and for
  $x = 0$ it collapses to a single point.
- **Forgetting that the prior counts as data.** $\mathrm{Beta}(4, 6)$ weighs as much as 10 trials; with 20
  real trials it still holds a third of the posterior mean.
- **Predicting with $p$ fixed at its estimate.** A binomial with $p = 17/30$ is narrower than the
  Beta-Binomial predictive, and so overconfident about the next trials.
- **Asking for the highest-density interval of a U-shaped Beta.** With $a, b < 1$ the densest points are
  both ends, and the shortest set is not an interval.

## Check yourself

1. Why does the posterior after two batches of data not depend on their order? Check it with
   `python -m beta_binomial update --prior 1 1 -x 3 -n 4` and then the second batch on the posterior.
2. With a uniform prior, what is the posterior after 0 successes in 5 trials, and why is its
   highest-density interval $[0, 1 - 0.05^{1/6}]$?
3. Run `python -m beta_binomial coverage -n 30`. How does the gap between Wald and the other intervals
   change with $n$?
4. Why is the Beta-Binomial predictive wider than the binomial with $p = E[p \mid x]$? Compare their
   variances for Sir Pounce's next 10 walks.

## References

- GELMAN, A. et al. Bayesian Data Analysis. 3. ed. CRC Press, 2013. Read it for the binomial model with a
  conjugate Beta prior, posterior intervals and the posterior predictive distribution.
- BROWN, L. D.; CAI, T. T.; DASGUPTA, A. Interval Estimation for a Binomial Proportion. Statistical
  Science, 16(2), 101–133, 2001. Read it for the coverage of Wald, Wilson, Clopper-Pearson and Jeffreys
  intervals.
- WILSON, E. B. Probable Inference, the Law of Succession, and Statistical Inference. Journal of the
  American Statistical Association, 22(158), 209–212, 1927. The score interval.
- CLOPPER, C. J.; PEARSON, E. S. The Use of Confidence or Fiducial Limits Illustrated in the Case of the
  Binomial. Biometrika, 26(4), 404–413, 1934. The exact interval.
- NIST Digital Library of Mathematical Functions, §8.17, Incomplete Beta Functions. The continued fraction
  of $I_x(a, b)$.

Where and when each entry was checked is in the [self-study references](../../docs/references/self-study.md).
