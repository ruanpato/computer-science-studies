**English** · [Português](intervals-and-tests.pt-BR.md)

# Confidence intervals and tests

Ten pastéis were weighed, and something has to be said about all of them. A confidence interval says where the true mean
probably is, and a test says whether a claim about it can stand. Both are recipes that promise to be right in a certain share of
the cases. This note explains the promises, and then keeps the accounts: in a simulation the truth is known, so one can count.

**Before reading:** the normal distribution, the standard error and the central limit theorem, in
[Distributions, the central limit theorem and Monte Carlo](monte-carlo-simulation.md).
**In this repository:** [monte-carlo](../monte-carlo/README.md) computes every number below. Intervals with the other meaning,
the one of a probability about the unknown, are in [Bayesian updating](../../self-study/notes/bayesian-updating.md).

## An interval for a mean

### How it works

The mean $\bar x$ of $n$ normal values is within $`1.96\,\sigma/\sqrt n`$ of the true mean $\mu$ in 95 samples out of 100. Seen from
the other side, $\mu$ is within that distance of $\bar x$ in 95 samples out of 100:

```math
\bar x \pm z\, \frac{\sigma}{\sqrt n}, \qquad z = 1.960 .
```

Nobody knows $\sigma$, though. The sample has its own standard deviation $s$, which is a guess and is wrong too, the more so the
smaller the sample. The statistic

$$
T = \frac{\bar x - \mu}{s / \sqrt n}
$$

is then more spread than a normal. It follows the **Student t** with $n - 1$ degrees of freedom, and the interval needs a larger
factor, $`\bar x \pm t\, s/\sqrt n`$:

| $n$ | 2 | 5 | 10 | 30 | 100 |
|---|---:|---:|---:|---:|---:|
| $t$ for 95% | 12.706 | 2.776 | 2.262 | 2.045 | 1.984 |
| share of the samples where $`\bar x \pm 1.96\, s/\sqrt n`$ holds $\mu$ | 69.97% | 87.84% | 91.84% | 94.03% | 94.72% |

The second line is what happens to those who use $s$ and keep the 1.96.

### Worked example

Ten pastéis of a stall that promises 120 grams: 112, 118, 109, 121, 115, 117, 108, 124, 114 and 116. Their mean is 115.4 and
$s = 4.9933$, so the standard error is $4.9933/\sqrt{10} = 1.5790$. With 9 degrees of freedom $t = 2.262$, and the interval is

$$
115.4 \pm 2.262 \cdot 1.5790 = (111.83,\ 118.97).
$$

`python -m montecarlo sample` does this for any numbers.

### What the 95% means

It is the share of the **samples** whose interval holds the true mean. Here thirty people weigh eight pastéis each, from a stall
where the true mean, the column in the middle, is known (`python -m montecarlo fan`, the first lines):

```text
                -------------|------------
          -------------------|--------------------
                -----------o-|--------
                     --------|--o-----------
               --------------|o---------------
                 ------------|-o--------------
```

The column stays, and the intervals move. One of the thirty misses it. For each person the true mean is in the interval or it is
not, and "95%" describes the recipe. To say "the true mean is in here with probability 95%" one needs a probability for the true
mean, and that is a Bayesian credible interval.

### When the data are not normal

The exact promise of the t needs normal data. For others the central limit theorem helps, at its own pace. With exponential data,
20,000 samples of each size (`python -m montecarlo mean exponential`):

| $n$ | 5 | 10 | 30 | 100 |
|---|---:|---:|---:|---:|
| share of the t intervals that hold the mean | 87.93% | 89.90% | 92.66% | 94.27% |

## An interval for a proportion

In $n$ trials there were $x$ successes, and the share is $\hat p = x/n$. The usual recipe (**Wald**) treats it as a mean, with the
standard deviation that $\hat p$ itself suggests:

```math
\hat p \pm z \sqrt{\frac{\hat p\,(1 - \hat p)}{n}} .
```

### Where it fails

One mug in 50 breaks by itself on the way from the factory. Of 20 mugs, how many broke? None, in a share $0.98^{20} = 0.668$ of the boxes.
Then $\hat p = 0$, the square root is 0, and the recipe says that the true proportion is exactly 0, give or take 0. One broken mug
gives $(-0.046,\ 0.146)$, which holds the truth and also some negative proportions. In all, the "95%" interval holds 0.02 in 33.18%
of the boxes:

```mermaid
xychart-beta
    title "Coverage of 95% intervals, 20 trials"
    x-axis "true proportion" ["0.01", "0.02", "0.05", "0.1", "0.15", "0.2", "0.3", "0.4", "0.5"]
    y-axis "coverage"
    line [0.983, 0.940, 0.925, 0.957, 0.978, 0.956, 0.975, 0.963, 0.959]
    line [0.182, 0.332, 0.639, 0.876, 0.819, 0.921, 0.947, 0.928, 0.959]
```

The lower line is Wald. The other one is the interval of **Wilson**, which asks another question: which proportions $p$ are at most
$z$ of **their own** standard errors from $\hat p$? That is $|\hat p - p| \le z \sqrt{p(1 - p)/n}$, a quadratic inequality, and its
solution is

```math
\frac{x + z^2/2}{n + z^2} \pm \frac{z}{n + z^2} \sqrt{\frac{x\,(n - x)}{n} + \frac{z^2}{4}} .
```

With no broken mug it goes from 0 to $z^2/(n + z^2) = 0.161$. The interval of **Clopper and Pearson** keeps every $p$ that is not
rejected by the exact binomial tails. It never covers less than it promises, and is wider.

### A large sample does not save it

What matters is how many successes are expected, and not only $n$. Exact coverage of the three, with the simulated one always within
its error (`python -m montecarlo proportion`):

| $n$ | $p$ | expected successes | Wald | Wilson | Clopper-Pearson |
|---:|---:|---:|---:|---:|---:|
| 20 | 0.5 | 10 | 95.86% | 95.86% | 95.86% |
| 20 | 0.1 | 2 | 87.60% | 95.68% | 98.87% |
| 20 | 0.02 | 0.4 | 33.18% | 94.01% | 99.29% |
| 100 | 0.02 | 2 | 86.64% | 94.92% | 98.45% |
| 1000 | 0.002 | 2 | 86.39% | 94.75% | 98.35% |
| 1000 | 0.5 | 500 | 94.63% | 94.63% | 95.37% |

The number of successes is a whole one, so no recipe can cover exactly 95% for every $p$. The teeth of the saw are in the chart of
`python -m montecarlo plot`.

## The bootstrap

What if there is no formula at all? Let the sample play the population. Draw a new sample of the same size from it, **with
repetition**, compute its mean, and do it a thousand times. The spread of those means imitates the spread of $\bar x$.

- The **percentile** interval is the middle 95% of them.
- The **bootstrap t** computes $`(\bar x^* - \bar x)/(s^*/\sqrt n)`$ for each copy, and uses the quantiles of these in the place of
  the ones of Student. When the data lean to one side, so does the interval.

2,000 samples of 10 exponential values, with 999 copies of each (`python -m montecarlo bootstrap exponential`):

| Interval | Covered | Average width |
|---|---:|---:|
| t | 91.00% | 2.6363 |
| percentile | 87.20% | 2.1267 |
| bootstrap t | 94.60% | 3.6446 |

The bootstrap is not magic. A small sample knows little about the tail that it did not see, and the percentile interval inherits
that. Its strength is elsewhere: it works in the same way for a median or for a ratio, where nobody remembers a formula.

## Testing a claim

The stall claims that $\mu_0 = 120$. Suppose that this is true. How strange would a sample like this one be?

- The **z test** knows $\sigma$ and uses $z = (\bar x - \mu_0)/(\sigma/\sqrt n)$, a standard normal if the claim is true.
- The **t test** uses $t = (\bar x - \mu_0)/(s/\sqrt n)$, a Student t with $n - 1$ degrees of freedom.

The **p-value** is the probability, if the claim is true, of a statistic at least as far from 0 as this one. The claim is rejected at
the level $\alpha$ when the p-value is at most $\alpha$. The alternative can also have one side, such as "they weigh less", and then
only that tail counts.

### Worked example

For the ten pastéis, $t = (115.4 - 120)/1.5790 = -2.9132$, and the p-value is $0.0172$. At 5% the claim is rejected. The interval had
already said so: 120 is not between 111.83 and 118.97. A two-sided test at $\alpha$ rejects exactly the claims that are outside the
interval at $1 - \alpha$.

### The two errors

| | the claim is true | the claim is false |
|---|---|---|
| rejected | **type I error**, in a share $\alpha$ of the samples | the **power** |
| not rejected | right | **type II error** |

The type I error is chosen. If the claim is true, the p-value is uniform between 0 and 1, so it is below 0.05 in 5% of the samples.
20,000 samples say 4.96% for the t test with $n = 10$, and 8.09% for the z test with a borrowed $s$, where the exact share is 8.16%
(`python -m montecarlo errors`).

The power depends on the truth. If the true mean is $\delta$ standard deviations from the claim, the z statistic is a normal with mean
$\delta \sqrt n$, and

$$
\text{power} = P(Z > z - \delta \sqrt n) + P(Z < -z - \delta \sqrt n) .
$$

For the t test the limit is multiplied by $s/\sigma$, which is random, so the power is the average of that formula over its
distribution. The lines are $n = 30$, $10$ and $5$, from top to bottom:

```mermaid
xychart-beta
    title "Power of the t test at 5%"
    x-axis "distance from the claim, in standard deviations" ["0", "0.1", "0.2", "0.3", "0.4", "0.5", "0.6", "0.7", "0.8", "0.9", "1", "1.1", "1.2", "1.3", "1.4", "1.5"]
    y-axis "share of rejections"
    line [0.050, 0.083, 0.185, 0.355, 0.563, 0.754, 0.888, 0.959, 0.988, 0.997, 1.000, 1.000, 1.000, 1.000, 1.000, 1.000]
    line [0.050, 0.059, 0.088, 0.136, 0.205, 0.293, 0.396, 0.506, 0.616, 0.717, 0.803, 0.871, 0.920, 0.954, 0.975, 0.987]
    line [0.050, 0.054, 0.064, 0.082, 0.108, 0.141, 0.181, 0.228, 0.281, 0.339, 0.401, 0.466, 0.530, 0.594, 0.654, 0.711]
```

With ten pastéis, a stall that cheats by half a standard deviation is caught 29 times in 100. "The test did not reject" is then no
proof of honesty. The formula can be turned around to choose $n$ before weighing anything: for a power of 80%, a z test needs 197
values to see a difference of 0.2 standard deviations, 32 for 0.5, and 8 for 1.

### Peeking

Somebody tests after every ten pastéis and stops at the first p-value below 0.05. Each test alone is wrong 5% of the time, and the
chance that at least one of them is wrong grows (`python -m montecarlo peek`):

| Looks | 1 | 2 | 5 | 10 |
|---|---:|---:|---:|---:|
| true claims rejected | 5.00% | 8.31% | 14.17% | 19.34% |

The promise of 5% was made for one look at a sample whose size was decided before. These numbers are exact, from the density of the
sums that were not stopped yet, carried from one look to the next. 20,000 runs agree with them.

### In the code

`montecarlo/testing.py`, `rejections`: many samples at once, one row for each.

```python
data = one.sample((batch, size), rng)
t = np.abs(t_statistic(data, claim))
count["t"] += int((t > limits["t"]).sum())
```

## Cost

A simulation of a share $c$ with $m$ samples has standard error $\sqrt{c(1 - c)/m}$. For 95% and 20,000 samples this is 0.15 of a
percentage point, enough to tell 95% from 94%. The exact coverage of a proportion is a sum of $n + 1$ terms.

## Common mistakes

- **"The true mean is in this interval with probability 95%."** The 95% is a property of the recipe.
- **Using 1.96 with the $s$ of a small sample.**
- **Reporting $0 \pm 0$** because nothing happened in 20 trials.
- **Reading a large p-value as a proof.** It may only say that the sample was small.
- **Reading a small p-value as a large effect.** With enough data, half a gram is "significant".
- **Looking until it works.**
- **Choosing the side of the alternative after seeing the data.** It cuts the p-value in half, and doubles the type I error.

## Check yourself

1. Why does the Wald interval have width 0 for $x = n$ too, and what does Wilson say there?
2. With $\sigma = 5$ known, what are the z interval and the z test of the ten pastéis? Check with
   `python -m montecarlo sample --sigma 5`.
3. How many samples does a simulation need for a standard error of 0.05 of a percentage point at 95%? (190,000.)
4. The t test of exponential data with $n = 5$ rejects 12% of the true claims. Which side of the alternative is to blame? Think of how
   $\bar x$ and $s$ move together when the large value is missing from the sample.

## References

- BUSSAB, W. O.; MORETTIN, P. A. Estatística básica. 5. ed. Saraiva, 2002. Estimation and tests for a mean and for a proportion, in
  Portuguese.
- BARBETTA, P. A.; REIS, M. M.; BORNIA, A. C. Estatística para cursos de engenharia e informática. 2. ed. Atlas, 2008. The same, with
  examples of engineering, in Portuguese.
- STUDENT. The probable error of a mean. Biometrika, 6(1), 1, 1908. The t distribution, from small samples.
- ARMITAGE, P.; MCPHERSON, C. K.; ROWE, B. C. Repeated significance tests on accumulating data. Journal of the Royal Statistical
  Society, Series A, 132(2), 235, 1969. What repeated looks do to the type I error.
- The papers of Wilson (1927), of Clopper and Pearson (1934), of Brown, Cai and DasGupta (2001) on the intervals for a proportion, and
  of Efron (1979) on the bootstrap are in the [self-study references](../../docs/references/self-study.md).

Where and when the other entries were checked is in the
[probability and statistics references](../../docs/references/probability-and-statistics.md).
