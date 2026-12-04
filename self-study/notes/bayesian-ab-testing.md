**English** · [Português](bayesian-ab-testing.pt-BR.md)

# Bayesian A/B testing

Two variants of the same thing are shown to different people, and each person says yes or no. Which variant has the
higher rate of yes, and what does it cost to choose now? This note answers with two Beta posteriors, sets the answer
beside the two-proportion z test on the same counts, and shows what both do when somebody looks at the data again and
again.

**Before reading:** the Beta posterior of one rate, in [Bayesian updating of a proportion](bayesian-updating.md), and
what a test and a p-value are, in
[Confidence intervals and tests](../../probability-and-statistics/notes/intervals-and-tests.md).
**In this repository:** [Bayesian A/B testing](../bayesian-and-stochastic/ab-testing/README.md), on top of the
[Beta-Binomial model](../bayesian-and-stochastic/beta-binomial/README.md).

## Two rates, two posteriors

Variant A was seen by $n_A$ people and $x_A$ said yes; the same for B. The people are different and do not influence
each other, so each rate has its own posterior. From the same prior $\mathrm{Beta}(a_0, b_0)$ for both:

```math
A \sim \mathrm{Beta}(a, b) = \mathrm{Beta}(a_0 + x_A,\ b_0 + n_A - x_A),
\qquad
B \sim \mathrm{Beta}(c, d) = \mathrm{Beta}(a_0 + x_B,\ b_0 + n_B - x_B).
```

Here $A$ and $B$ are the unknown rates themselves. Everything below is a question about these two independent
distributions.

### Worked example

Captain Nestor has two signs at the pier. "Ferry, 2 coins" filled 24 seats with 200 passers-by, and "Ferry, 2 coins.
The capybara steers" filled 36 with 200 others. From the uniform prior, $\mathrm{Beta}(1, 1)$:

| | counts | observed rate | posterior | mean | 95% interval |
|---|---|---|---|---|---|
| A | 24/200 | 0.12 | $\mathrm{Beta}(25, 177)$ | 0.1238 | 0.0821 to 0.1724 |
| B | 36/200 | 0.18 | $\mathrm{Beta}(37, 165)$ | 0.1832 | 0.1330 to 0.2392 |

The two intervals overlap. That does not settle the question, because overlapping intervals can still hide a clear
difference. The question is about $B - A$, so it needs the distribution of the difference.

### In the code

`Counts.posterior` in `abtest/counts.py` calls the `update` of the Beta-Binomial model. `Difference` in
`abtest/posterior.py` has the density, the distribution function and the interval of $B - A$.

## The probability that B is better

$P(B > A)$ is the volume of the two posteriors over the half of the square where the rate of B is the larger one.
There are three ways to it.

### By draws

Draw a pair of rates from the posteriors, see whether B is larger, and repeat $D$ times. The share $\hat p$ of the
pairs where it is estimates $P(B > A)$, with standard error $`\sqrt{\hat p\,(1 - \hat p)/D}`$. A hundred times the draws
give one more decimal.

### By an integral

Fix the rate of B at $x$. B is better when A is below $x$, which has the probability $F_A(x)$. Average over B:

```math
P(B > A) = \int_0^1 f_B(x)\, F_A(x)\, dx .
```

The density may be infinite at 0 or at 1 when a parameter is below 1. In the logit $u = \ln\frac{x}{1 - x}$ this
problem is gone: the density of $u$ is

```math
g(u) = \frac{e^{a u}}{(1 + e^{u})^{a + b}\, B(a, b)},
```

smooth on the whole line, with one peak at $\ln(a / b)$ and tails that fall exponentially. For such a function the
plainest rule of all, equal steps and equal weights, has an error that falls exponentially as the step shrinks. About
100 points give ten decimals.

### By a sum

When $c$ is a whole number the integral is a finite sum. Give B one more success, and its distribution function falls
by

```math
F_{c,d}(x) - F_{c+1,d}(x) = \frac{x^{c} (1 - x)^{d}}{c\, B(c, d)} .
```

Multiply by the density of A and integrate. What is left is a beta function:

```math
P(B_{c+1,d} > A) - P(B_{c,d} > A) = \frac{h}{c},
\qquad
h = \frac{B(a + c,\ b + d)}{B(a, b)\, B(c, d)} .
```

Start at $c = 1$, where $P(B > A) = B(a, b + d)/B(a, b)$, and add one step at a time. Every term is positive, so
nothing cancels. The same step, taken along the rows and the columns, fills a table for every pair of counts at once,
which is what makes thousands of simulated experiments cheap.

### Worked example

A was shown to one person, who said no. B was shown to one person, who said yes. From the uniform prior,
$A \sim \mathrm{Beta}(1, 2)$ and $B \sim \mathrm{Beta}(2, 1)$, so $F_A(x) = 2x - x^2$ and $f_B(x) = 2x$:

```math
P(B > A) = \int_0^1 2x\,(2x - x^2)\,dx = \frac{4}{3} - \frac{1}{2} = \frac{5}{6} .
```

By the sum, with $a = 1$, $b = 2$ and $d = 1$: at $c = 1$ it is $B(1, 3)/B(1, 2) = \frac{1/3}{1/2} = \frac{2}{3}$. The
step to $c = 2$ adds $`B(2, 3)/\big(B(1, 2)\,B(1, 1)\big) = \frac{1/12}{1/2} = \frac{1}{6}`$. The sum is $\frac{5}{6}$
again.

For the two signs, $P(B > A) = 0.952654$. A run of 100,000 draws gave 0.952230, with a standard error of 0.000674.

### Cost

The draws cost $\Theta(D)$ for an error of order $D^{-1/2}$. The sum costs $\Theta(c)$. The integral costs one
incomplete beta function per point, and the number of points does not grow with the counts. A table of all the
$(n + 1)^2$ pairs of counts costs $\Theta(n^2)$ in all, a constant for each one.

### In the code

`by_draws`, `by_quadrature`, `by_sum` and `as_fraction` in `abtest/posterior.py`, and `table` in `abtest/tables.py`.
`python -m abtest prob` prints the three side by side.

## The expected loss

A probability says nothing about size. B may be better with probability 0.95 and by next to nothing. The **expected
loss** of a choice is how much of the rate it gives away, on average over the posterior. It counts 0 where the choice
is right:

```math
L_A = E\big[\max(B - A,\ 0)\big],
\qquad
L_B = E\big[\max(A - B,\ 0)\big] .
```

It also has a closed form. With $m_A$ and $m_B$ the two means, $`x\, f_{c,d}(x) = m_B\, f_{c+1,d}(x)`$, so a factor of
$B$ inside the expected value is one more success of B:

```math
E[B\, ; B > A] = m_B\, P(B_{c+1,d} > A) = m_B\, P(B > A) + \frac{h}{c + d} .
```

For A the sign of the step is the opposite one, and the difference of the two is

```math
L_A = (m_B - m_A)\, P(B > A) + h \left( \frac{1}{a + b} + \frac{1}{c + d} \right) .
```

$L_B$ is the same with the two variants exchanged. One check is free: $\max(D, 0) - \max(-D, 0) = D$, so
$L_A - L_B = m_B - m_A$.

### Worked example

In the case with one person each, $m_A = \frac13$, $m_B = \frac23$ and
$`h = B(3, 3)/\big(B(1, 2)\, B(2, 1)\big) = \frac{1/30}{1/4} = \frac{2}{15}`$. Then

```math
L_A = \frac13 \cdot \frac56 + \frac{2}{15} \cdot \frac23 = \frac{11}{30},
\qquad
L_B = -\frac13 \cdot \frac16 + \frac{2}{15} \cdot \frac23 = \frac{1}{30},
```

and the difference is $\frac13$, the difference of the means.

For the two signs, $L_A = 0.0601$ and $L_B = 0.0007$. Keeping the capybara loses 0.7 passengers in every 1000
passers-by on average, and keeping the old sign loses 60.

### In the code

`expected_losses` has the closed form, `losses_by_quadrature` the integral and `loss_by_draws` the mean of the draws.

## The same counts in a z test

The frequentist test asks another question: if the two rates were equal, how often would the counts be at least this
far apart? With one rate for both, the best guess is $q = (x_A + x_B)/(n_A + n_B)$, and

```math
z = \frac{x_B/n_B - x_A/n_A}{\sqrt{q\,(1 - q)\left(\frac{1}{n_A} + \frac{1}{n_B}\right)}}
```

is close to a standard normal when the counts are not small. The p-value with two sides is the probability of
$\lvert z \rvert$ or more. Its square is the chi-squared statistic of the table with two rows and two columns.

### Worked example

For the signs, $q = 60/400 = 0.15$ and the standard error is $\sqrt{0.15 \cdot 0.85 \cdot 0.01} = 0.0357$. So
$z = 0.06/0.0357 = 1.68$, and the p-value is 0.0929. At the level of 5% the test does not reject.

Four questions of the village of Vila Sossego, with three rules. The test asks for $p < 0.05$, the posterior for a
winner with probability 0.975 or more, and the loss for a choice that loses 0.005 or less:

| | A | B | $P(B > A)$ | $L_A$ | $L_B$ | p-value | test | posterior | loss |
|---|---|---|---|---|---|---|---|---|---|
| ferry | 24/200 | 36/200 | 0.9527 | 0.0601 | 0.0007 | 0.0929 | nobody | nobody | B |
| soup | 100/1000 | 103/1000 | 0.5877 | 0.0070 | 0.0040 | 0.8242 | nobody | nobody | B |
| bell | 1/8 | 5/9 | 0.9601 | 0.3489 | 0.0034 | 0.0637 | nobody | nobody | B |
| choir | 90/1000 | 54/1000 | 0.0009 | 0.000003 | 0.0359 | 0.0018 | A | A | A |

The test and the posterior agree on the four, and this is no accident. With a vague prior and many people, $P(B > A)$
is close to $\Phi(z)$, which is 1 minus the p-value of one side. The signs have 0.9527 and 0.9536. With the 17 trials
of the bell the two are farther apart, 0.9601 and 0.9681. A probability of 0.975 therefore plays the part of a p-value
of 0.05 with two sides.

The loss rule disagrees because it asks something else. The two soups are nearly the same, so either one will do, and
the rule takes B with almost no evidence that it is better.

### What each number says

| Number | It says | It does not say |
|---|---|---|
| $P(B > A) = 0.95$ | given the prior and the counts, B has the higher rate with this probability | by how much; or that 95% of such claims are right when the prior is wrong |
| $L_B = 0.0007$ | keeping B loses this much of the rate on average, over the posterior | that B is better: it is small too when the two are equal |
| credible interval | the difference is inside with probability 0.95, given the prior | what happens with another prior |
| p-value 0.09 | with equal rates, 9 experiments in 100 would be at least this far apart | that the rates are equal with probability 0.09, or that B is better with 0.91 |
| confidence interval | the recipe holds the true difference in about 95% of the experiments | that this one holds it with probability 0.95 |

### In the code

`abtest/ztest.py` has the test, and `exact_size` adds up the probability of every pair of counts that it rejects.
`python -m abtest cases` prints the table.

## The prior counts as people

A prior $\mathrm{Beta}(a_0, b_0)$ is worth $a_0 + b_0$ people in each variant, seen before the first one. The same
prior on both sides pulls the two rates to the same place, so a strong one makes every difference look smaller. For
the signs:

| Prior | Worth | Mean of $B - A$ | $P(B > A)$ | $L_B$ |
|---|---|---|---|---|
| $\mathrm{Beta}(0.5, 0.5)$, of Jeffreys | 1 | +0.0597 | 0.9539 | 0.0007 |
| $\mathrm{Beta}(1, 1)$, uniform | 2 | +0.0594 | 0.9527 | 0.0007 |
| $\mathrm{Beta}(6, 44)$ | 50 | +0.0480 | 0.9382 | 0.0008 |
| $\mathrm{Beta}(60, 440)$ | 500 | +0.0171 | 0.8316 | 0.0016 |
| $\mathrm{Beta}(1200, 8800)$ | 10,000 | +0.0012 | 0.6018 | 0.0013 |

The last four rows disagree about the same 400 people. Which one is right depends on what is known about signs. If
dozens of earlier signs all had rates between 0.09 and 0.15, then $\mathrm{Beta}(60, 440)$ describes them, and the
uniform prior, which finds a rate of 0.8 as likely as one of 0.12, does not. The next section shows what that mistake
costs.

## Looking again and again

Nobody waits for the end. Somebody looks at the counts after every 50 people in each variant, and stops when there is
a winner.

```mermaid
flowchart LR
    S[50 more people see each variant] --> L{does the rule<br/>name a winner?}
    L -- yes --> W[stop and declare it]
    L -- no --> M{any people left?}
    M -- yes --> S
    M -- no --> N[end without a winner]
```

### When the two variants are equal

Let both rates be 0.12. Every winner is a false alarm. How often does one appear up to each look?

The answer needs no simulation. Keep a table with the probability of every pair of counts that is still running. A new
group of 50 spreads each cell along the rows and the columns by a binomial. What lands on a pair where the rule stops
is taken out and added to the false alarms. The simulation of 20,000 experiments then has an exact number to agree
with.

| Looks | People each | z test, $p < 0.05$ | posterior, 0.975 sure | loss at most 0.005 |
|---|---|---|---|---|
| 1 | 50 | 0.054 | 0.040 | 0.275 |
| 2 | 100 | 0.087 | 0.075 | 0.484 |
| 5 | 250 | 0.145 | 0.134 | 0.810 |
| 10 | 500 | 0.197 | 0.186 | 0.971 |
| 20 | 1000 | 0.251 | 0.241 | 0.9999 |

With one look at the end, at 1000 people, both the test and the posterior give 0.050. With twenty looks, both are
fooled about one time in four. The numbers of an experiment wander, and every look is another chance to catch them far
from the middle. **The posterior has no immunity here.** The level of 5% was a promise of the test, and the looks
broke it. The posterior never made that promise.

The loss rule declares a winner almost every time. With equal rates the choice costs nothing, so by its own measure it
is never wrong.

### What the posterior does promise

Suppose that the rates really come from the prior: for each experiment, nature draws $A$ and $B$ from it. Let the data
$y$ be everything seen until the rule stopped. The decision to stop was made from the data alone, so, with
$\theta = (A, B)$, its probability given $y$ is the same for every $\theta$. It appears in the numerator and in the
denominator of Bayes' rule, and cancels:

```math
p(\theta \mid y, \text{stopped}) = \frac{p(\theta)\, p(y \mid \theta)\, p(\text{stopped} \mid y)}
{\int p(\theta')\, p(y \mid \theta')\, p(\text{stopped} \mid y)\, d\theta'} = p(\theta \mid y) .
```

So among the experiments that stopped with the claim "the winner is better with probability 0.98", 98% of the winners
are better, however many looks there were. This is **calibration**, and it averages over the prior. It says nothing
about the experiments with two equal rates, which a continuous prior never draws.

### And when the prior is wrong

The promise has a condition: the prior of the analysis has to be the distribution that the rates come from. Break it,
and see. Each row has 20,000 experiments with up to 20 looks, and the rule that asks for 0.975:

| The rates come from | The prior is | Declared | Claimed | Right | Promised loss | Real loss |
|---|---|---|---|---|---|---|
| $\mathrm{Beta}(1, 1)$ | $\mathrm{Beta}(1, 1)$ | 0.951 | 0.996 | 0.996 | 0.00009 | 0.00009 |
| $\mathrm{Beta}(60, 440)$ | $\mathrm{Beta}(1, 1)$ | 0.444 | 0.984 | 0.895 | 0.00016 | 0.00097 |
| $\mathrm{Beta}(60, 440)$ | $\mathrm{Beta}(60, 440)$ | 0.209 | 0.981 | 0.982 | 0.00009 | 0.00008 |

In the second row the true rates are close to each other, and the uniform prior does not know it. It takes the early,
wild differences at face value. It claims 98% and is right in fewer than 90%, and the real loss is about six times the
promised one.

The number of looks matters again. With the same 1000 people and the same wrong prior, one look at the end claims
0.993 and is right in 0.982, and a hundred looks claim 0.981 and are right in 0.845. A wrong prior does little harm
when the data are many, and looking early means deciding when they are few.

### What to do about it

- Decide how many people are needed before starting, and look once. Both approaches then do what they say.
- To look more than once with a test, use a method made for it, which asks for stronger evidence at each look.
- To look more than once with a posterior, choose the prior from earlier experiments, and simulate the rule with rates
  that are plausible, as above, before using it.

### In the code

`abtest/looks.py`: `exact_equal` carries the table, `simulate` plays the experiments with the three rules on the same
people, `exact_drawn` finds the calibrated numbers without draws, and `Runs.calibration` compares what was claimed
with what was true. `python -m abtest looks` and `python -m abtest worlds` print the tables.

## Common mistakes

- **Reading $1 - p$ as the probability that B is better.** The p-value assumes that the rates are equal. With a vague
  prior $P(B > A)$ is close to 1 minus *half* of the p-value with two sides, and with another prior it may be far from
  it.
- **Comparing two intervals by eye.** The intervals of the two rates may overlap when the interval of the difference
  does not hold 0.
- **Taking a small loss for evidence.** The loss is small when the choice is right, and also when the choice does not
  matter.
- **Saying that Bayesian tests may be looked at freely.** They keep their own promise, on average over the prior, if
  the prior is right. They do not keep the rate of false alarms.
- **Integrating over the wide posterior.** Seen from the points of the wide one, the narrow one is a step between two
  points. `abtest` takes the points from the narrower of the two.
- **Trusting the z test with a handful of yes.** With a rate of 0.02 and 20 people each, it rejects 0.0008 of the time
  instead of 0.05.

## Check yourself

1. A was shown to one person, who said yes, and B to one person, who said no. Without any integral, what is $P(B > A)$
   from the uniform prior?
2. Both variants have the posterior $\mathrm{Beta}(1, 1)$. Why is each expected loss $\frac16$?
3. A report says $P(B > A) = 0.96$ and $L_A = 0.0004$. Is it worth changing from A to B?
4. The rule asks for 0.975, the rates are equal, and the looks never end. Can the share of false alarms stay at 0.05?
   Try `python -m abtest looks --step 10 --looks 100`.
5. In which of the three worlds of `python -m abtest worlds` is the z test calibrated, when the claim is read from the
   posterior at the moment it stops? Why?

## References

Where and when each entry was checked is in the [self-study references](../../docs/references/self-study.md).

- GELMAN, A. et al. Bayesian Data Analysis. 3. ed. CRC Press, 2013. Conjugate models, and the role of the data
  collection in an analysis.
- ARMITAGE, P.; MCPHERSON, C. K.; ROWE, B. C. Repeated Significance Tests on Accumulating Data. Journal of the Royal
  Statistical Society, Series A, 132(2), 1969. What repeated looks do to a test.
- WASSERSTEIN, R. L.; LAZAR, N. A. The ASA Statement on p-Values: Context, Process, and Purpose. The American
  Statistician, 70(2), 129–133, 2016. What a p-value is and is not.
- ROUDER, J. N. Optional stopping: No problem for Bayesians. Psychonomic Bulletin & Review, 21(2), 301–308, 2014. The
  calibration of a posterior after any stopping rule.
- DE HEIDE, R.; GRÜNWALD, P. D. Why optional stopping can be a problem for Bayesians. Psychonomic Bulletin & Review,
  28(3), 795–812, 2021. What is left of it when the prior is not the one that the rates come from.
- DENG, A.; LU, J.; CHEN, S. Continuous Monitoring of A/B Tests without Pain: Optional Stopping in Bayesian Testing.
  In: IEEE International Conference on Data Science and Advanced Analytics, 243–252, 2016. The same question in online
  experiments.
- TREFETHEN, L. N.; WEIDEMAN, J. A. C. The Exponentially Convergent Trapezoidal Rule. SIAM Review, 56(3),
  385–458, 2014. Why equal steps are enough for the integral in the logit.
