**English** · [Português](monte-carlo-simulation.pt-BR.md)

# Distributions, the central limit theorem and Monte Carlo

A computer has one kind of chance, a number anywhere between 0 and 1. This note turns that number into the Poisson, the
exponential and the normal, shows that the mean of many draws of nearly anything is nearly normal, and uses draws to compute
numbers that have nothing random about them.

**Before reading:** probability, mean and variance, as in the [binomial distribution](binomial-distribution.md).
**In this repository:** [monte-carlo](../monte-carlo/README.md) computes every number below. The next note is
[Confidence intervals and tests](intervals-and-tests.md).

## Three distributions

Sir Pounce, the office cat, breaks mugs at a constant rate, and forgets each one at once. Three questions have three
distributions.

**How many in a week?** With $\lambda$ on average, the number is **Poisson**:

```math
P(X = k) = e^{-\lambda}\, \frac{\lambda^k}{k!}, \qquad k = 0, 1, 2, \dots, \qquad
\mathrm{E}\,X = \lambda, \quad \mathrm{Var}(X) = \lambda .
```

It is the [binomial](binomial-distribution.md) with many trials and a small probability: $n$ instants, each with a mug in
$\lambda/n$ of the cases, for a huge $n$.

**How long until the next one?** With rate $r$ per minute, the wait is **exponential**:

```math
f(x) = r\, e^{-r x}, \qquad P(X \le x) = 1 - e^{-r x}, \qquad x \ge 0, \qquad
\mathrm{E}\,X = \frac1r, \quad \mathrm{Var}(X) = \frac1{r^2} .
```

It has no memory: after ten quiet minutes the wait is as long as at the start.

**How heavy is a pastel?** Many small causes add up, and the weight is **normal**, with density

```math
f(x) = \frac{1}{\sigma \sqrt{2\pi}}\, e^{-\frac{(x - \mu)^2}{2 \sigma^2}}, \qquad
\mathrm{E}\,X = \mu, \quad \mathrm{Var}(X) = \sigma^2 .
```

Its distribution function has no formula with the usual functions. The program writes it with the error function,
$P(Z \le z) = \frac12 \mathrm{erfc}(-z/\sqrt2)$.

## From a uniform to anything

### How it works

Let $U$ be uniform between 0 and 1, and let $F(x) = P(X \le x)$ be the distribution function that is wanted. The smallest $x$
with $F(x) > U$ has that distribution, because it is at most $x$ exactly when $U < F(x)$, and that happens with probability
$F(x)$.

- **Exponential.** Solve $1 - e^{-rx} = U$: $`\;x = -\ln(1 - U)/r`$.
- **Poisson.** Add $P(X = 0) + P(X = 1) + \dots$ until the sum passes $U$. With the sums in a table, a binary search finds the
  place.
- **Normal.** There is no formula to solve, so Box and Muller use two uniforms and a plane. The point $(Z_1, Z_2)$ with two
  independent standard normals has a uniform angle, and the square of its distance to the centre is exponential with mean 2:

$$
R = \sqrt{-2 \ln (1 - U_1)}, \qquad Z_1 = R \cos(2 \pi U_2), \qquad Z_2 = R \sin(2 \pi U_2).
$$

### Worked example

With $U = 0.4$ and $r = 0.5$, the wait is $-\ln(0.6)/0.5 = 1.0217$ minutes.

With $\lambda = 3.2$ the first probabilities of the Poisson are 0.0408, 0.1304, 0.2087 and 0.2226, and their sums are 0.0408,
0.1712, 0.3799 and 0.6025. The first one above 0.4 is the fourth, so $X = 3$.

With $U_1 = 0.5$ and $U_2 = 0.125$, the distance is $\sqrt{-2 \ln 0.5} = 1.1774$ and the angle is an eighth of a turn. Both
normals are $1.1774 \cdot \cos 45° = 0.8326$.

### The draws and the formula

20,000 draws of the Poisson with mean 3.2. The bars are the draws, and the line is the formula:

```mermaid
xychart-beta
    title "20,000 Poisson numbers with mean 3.2"
    x-axis "k" ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"]
    y-axis "share of the draws, and formula"
    bar [0.039, 0.127, 0.213, 0.223, 0.179, 0.111, 0.062, 0.028, 0.012, 0.004]
    line [0.041, 0.130, 0.209, 0.223, 0.178, 0.114, 0.061, 0.028, 0.011, 0.004]
```

How close is close enough? The average of $n$ draws has standard deviation $\sigma/\sqrt n$, its **standard error**. Here it is
$`\sqrt{3.2/20\,000} = 0.0126`$, and the average came out 3.2098, which is 0.77 of them away. The tests of this work accept 4.5
standard errors, which a right program passes 7 times in a million.

### The same number in two ways

The Poisson counts events, and the exponential is the wait between them. So a Poisson number can also be drawn by adding
exponential waits with rate 1 until they pass $\lambda$, and counting how many fit. This needs one draw for each event, and the
table needs one draw in all. The tests check that both give the same distribution.

### Cost

One uniform for an exponential, one for a normal on average, and one and a binary search for a Poisson. The table has about
$\lambda + 12\sqrt\lambda$ numbers.

## The central limit theorem

Draw $n$ independent values with mean $\mu$ and standard deviation $\sigma$, and take their mean $\bar X$. Then

```math
\mathrm{E}\,\bar X = \mu, \qquad \mathrm{sd}(\bar X) = \frac{\sigma}{\sqrt n}, \qquad
P\!\left(\frac{\bar X - \mu}{\sigma / \sqrt n} \le z\right) \to P(Z \le z) \quad \text{as } n \to \infty .
```

The first two are exact for every $n$. The third is the **central limit theorem**: the shape of what was drawn fades away, and
the normal is what remains. This is why it appears wherever many small independent causes add up.

### Worked example

20,000 means of $n$ exponential waits, in standard errors from the true mean (`python -m montecarlo limit`). Darker is more:

```text
     1 |                        @@@@@@@@%##*++=----:::::::..............|
     2 |                    .+%@@@@@@@@@%%%#*++===--:::::...............|
     5 |              . ..:-=+#%%@@@@@@@@%%##**===----::::..............|
    30 |       .........::--=+**#%%@@@@@@@%%###++==--::::...............|
   200 |   ............:::-===+*##%%@@@@@@@%%##*++==-::::...............|
normal |...............:::--==+**#%%@@@@@@@@%%#**+==--:::...............|
      -4                                0                               4
```

How far is each one from the normal? Take the largest gap between the two distribution functions. For some sources it can be
computed exactly, because the sum has a known distribution:

| $n$ | Exponential waits | Poisson with mean 0.7 | A raffle with 2 prizes in 100 |
|---:|---:|---:|---:|
| 1 | 0.1587 | 0.2952 | 0.5368 |
| 5 | 0.0596 | 0.1420 | 0.5292 |
| 30 | 0.0243 | 0.0577 | 0.3285 |
| 200 | 0.0094 | 0.0225 | 0.1288 |

The gap shrinks as $1/\sqrt n$, from a place that depends on how lopsided the source is. "30 is enough" is true for many
sources and false for the raffle: with 30 tickets, 55 people in 100 win nothing at all, and no bell looks like that.

### Where it fails

A torch spins at a steady pace and lights a straight wall. The places that it lights follow the **Cauchy** distribution, whose
density $1/(\pi(1 + x^2))$ falls so slowly that it has no mean and no variance. The mean of $n$ of them has the same
distribution as one. In 20,000 means, the middle half has width 1.960 for $n = 1$ and 1.958 for $n = 200$ (the exact one is 2).
The theorem asks for a variance, and it means it.

### In the code

`montecarlo/limit.py`, `exact_distance`. The sum of $n$ waits with rate 1 is at most $x$ exactly when at least $n$ events
happened until $x$, so the distribution of the sum comes from the Poisson:

```python
terms = k * np.log(sums[inside])[:, None] - sums[inside][:, None] - logs
found[inside] = 1 - np.exp(terms).sum(axis=1)
```

## Monte Carlo estimates

A number that can be written as an average can be computed by averaging. If $`\theta = \mathrm{E}\,g(X)`$, then

$$
\hat\theta = \frac1n \sum_{i=1}^{n} g(X_i), \qquad
\mathrm{sd}(\hat\theta) = \frac{\sigma_g}{\sqrt n},
$$

and by the central limit theorem the error is nearly normal. Throw darts at a square. The share that lands within a quarter of a
circle is $\pi/4$ on average, so each dart is worth 4 or 0, with average $\pi$ and standard deviation
$\sqrt{\pi(4 - \pi)} = 1.642$.

### Worked example

What is left of a pastel after two bites? It was half a circle of radius 10 cm, and each bite is a circle of 3 cm or 2 cm around
a point of its edge. Throw $n$ crumbs at the tray of 20 cm by 10 cm, and multiply the share that lands on the pastel by 200. This
area has a formula too, with the parts that two circles share, $50\pi - 13.235 - 6.016 = 137.828$, so that the estimate can be
marked (`python -m montecarlo estimate pastel`):

| Crumbs | One run | Error of 40 runs | $\sigma/\sqrt n$ |
|---:|---:|---:|---:|
| 100 | 158.00 | 9.3544 | 9.2569 |
| 1,000 | 139.20 | 2.779 | 2.9273 |
| 10,000 | 138.88 | 0.89722 | 0.92569 |
| 100,000 | 138.19 | 0.34109 | 0.29273 |

The same for the darts and $\pi$, with the measured errors as bars and the expected ones as a line. Each step is ten times the
darts, and half a unit of the logarithm:

```mermaid
xychart-beta
    title "pi from darts, 40 runs"
    x-axis "darts" ["100", "1000", "10000", "100000"]
    y-axis "log10 of the error"
    bar [-0.77, -1.29, -1.76, -2.20]
    line [-0.78, -1.28, -1.78, -2.28]
```

### Cost

One more digit costs a hundred times the points. On a line, a sum over a regular grid is far better. But the error of Monte Carlo
does not depend on the number of dimensions, and a grid with 10 points a side has $10^{20}$ of them in 20 dimensions.

### Spending the points better

The $\sqrt n$ stays, and $\sigma$ can be made smaller. For $`\int_0^1 e^x\,dx = e - 1`$, four ways of spending 100 evaluations
(`python -m montecarlo race`):

| Way | Idea | Standard error | Plain points worth one |
|---|---|---:|---:|
| plain | $e^U$ | 0.049197 | 1 |
| antithetic | $\frac12(e^U + e^{1 - U})$: when one is too large, the other is too small | 0.0088459 | 31 |
| control | $`e^U - 1.6903\,(U - \frac12)`$: what is too large in $U$, whose mean is known, is taken from $e^U$ | 0.0062771 | 61 |
| stratified | one point in each of 100 equal pieces | 0.00051595 | 9,092 |

The last one breaks the $\sqrt n$ itself for a smooth function of one variable: its error falls as $n^{-3/2}$.

## Common mistakes

- **Comparing without a standard error.** "3.21 is close to 3.2" means nothing before one knows that 20,000 draws miss by 0.0126.
- **Using $\ln U$ when $U$ can be 0.** The generator gives numbers from 0 up to just below 1, and $1 - U$ is never 0.
- **Expecting the data to become normal.** More data give a clearer picture of the same lopsided distribution. It is their mean that
  becomes normal.
- **Trusting $n = 30$.** It depends on the source.
- **Averaging what has no mean.** A long run of Cauchy draws looks calm until a draw moves everything.
- **Choosing the seed after seeing the results.**

## Check yourself

1. What does $U = 0.9$ give for the exponential with $r = 0.5$, and for the Poisson with mean 3.2? The sums of the Poisson go on
   with 0.7806 and 0.8946.
2. How many darts are needed for a standard error of 0.001 on $\pi$? (About $1.642^2 \cdot 10^6 = 2.7$ million.)
3. Run `python -m montecarlo limit raffle --sizes 200 1000 5000`. Where do the strips become smooth? How many prizes does a sample
   have on average there?
4. Why does the antithetic idea not help for $\int_0^1 (x - \frac12)^2 dx$?

## References

- MAGALHÃES, M. N.; LIMA, A. C. P. Noções de probabilidade e estatística. 7. ed. Edusp, 2011. The three distributions, in
  Portuguese.
- BUSSAB, W. O.; MORETTIN, P. A. Estatística básica. 5. ed. Saraiva, 2002. The distribution of the sample mean, in Portuguese.
- FELLER, W. An introduction to probability theory and its applications. 3. ed. Wiley, 1968. v. 1. The Poisson as a limit of the
  binomial, and what it describes.
- BOX, G. E. P.; MULLER, M. E. A note on the generation of random normal deviates. The Annals of Mathematical Statistics, 29(2),
  610-611, 1958. Two normals from two uniforms, in two pages.
- METROPOLIS, N.; ULAM, S. The Monte Carlo method. Journal of the American Statistical Association, 44(247), 335-341, 1949. The
  name and the idea.

Where and when each entry was checked is in the
[probability and statistics references](../../docs/references/probability-and-statistics.md).
