**English** · [Português](markov-chain-monte-carlo.pt-BR.md)

# Markov chain Monte Carlo

Bayes' rule gives a posterior as prior times likelihood, divided by a number that makes it add up to 1. That number is
an integral over every parameter, and for most models nobody can compute it. Markov chain Monte Carlo draws from the
posterior without it: it builds a Markov chain whose stationary distribution is the posterior, and lets it run. This note
explains why that works, three ways of doing it, and how to tell when it went wrong.

**Before reading:** [Bayesian updating](bayesian-updating.md), and the stationary distribution and detailed balance of
[Markov chains](markov-chains.md#the-long-run).
**In this repository:** [MCMC from scratch](../bayesian-and-stochastic/mcmc/README.md) computes every number below.

## Draws instead of integrals

Let $p(x)$ be a density known up to a constant, such as $`p(\theta \mid y) \propto p(y \mid \theta)\, p(\theta)`$. What one
wants from it are averages: a mean, a variance, the probability of an interval. With draws $x_1, \dots, x_n$ from $p$,

```math
\mathrm{E}\, f(x) \approx \frac1n \sum_{t=1}^{n} f(x_t),
```

and this also works when the draws come from a Markov chain with stationary distribution $p$. They are not independent,
so more of them are needed, and the first ones depend on where the chain started, so they are thrown away (the
**warm-up**).

A posterior that is already known makes a good first test. Sir Pounce, the office cat, broke 13 mugs in 20 walks, after
a prior $\mathrm{Beta}(4, 6)$. The posterior is $\mathrm{Beta}(17, 13)$, with mean 0.5667 and standard deviation 0.0890.
The sampler is given the prior times the likelihood and has to find them.

## Metropolis-Hastings

### How it works

From the current state $x$:

1. **propose** a state $y$ from some distribution $q(x, y)$, such as a normal around $x$;
2. compute the ratio $`r = \dfrac{p(y)\, q(y, x)}{p(x)\, q(x, y)}`$;
3. **accept** $y$ with probability $\min(1, r)$. Otherwise stay in $x$, and count $x$ once more.

The constant of $p$ appears above and below, and cancels. A step uphill is always accepted and a step downhill sometimes.
When $q$ is symmetric it cancels too, and the rule is the one of Metropolis, $r = p(y)/p(x)$.

### Why it works

The chain moves from $x$ to another state $y$ with probability $P(x, y) = q(x, y) \min(1, r)$. Multiply by $p(x)$:

```math
p(x)\, P(x, y) = p(x)\, q(x, y) \min\left(1, \frac{p(y)\, q(y, x)}{p(x)\, q(x, y)}\right)
= \min\big(p(x)\, q(x, y),\ p(y)\, q(y, x)\big).
```

The right side does not change when $x$ and $y$ trade places, so $p(x) P(x, y) = p(y) P(y, x)$. This is
[**detailed balance**](markov-chains.md#detailed-balance): as much flows from $x$ to $y$ as back. Adding over $x$,

```math
\sum_x p(x)\, P(x, y) = p(y) \sum_x P(y, x) = p(y),
```

so one more step does not change $p$, which is what stationary means. If the proposals can reach every place where
$p > 0$, the stationary distribution is the only one. With continuous states the sums become integrals, and the argument is
the same.

### Worked example: three states

The cat picks a snack with weights 1 (tuna), 2 (cheese) and 3 (pastel). The proposal is one of the other two snacks,
with probability $\frac12$ each. From cheese to tuna the ratio is $\frac12$, and from pastel to cheese it is $\frac23$:

```mermaid
flowchart LR
    s0((tuna))
    s1((cheese))
    s2((pastel))
    s0 -->|0.5| s1
    s0 -->|0.5| s2
    s1 -->|0.25| s0
    s1 -->|0.25| s1
    s1 -->|0.5| s2
    s2 -->|0.1667| s0
    s2 -->|0.3333| s1
    s2 -->|0.5| s2
```

The target is $(\frac16, \frac13, \frac12)$. The flow from tuna to cheese is $\frac16 \cdot \frac12 = \frac1{12}$, and
the one back is $\frac13 \cdot \frac14 = \frac1{12}$. Between tuna and pastel they are $\frac16 \cdot \frac12$ and
$\frac12 \cdot \frac16$, and between cheese and pastel $\frac13 \cdot \frac12$ and $\frac12 \cdot \frac13$. The rule
compared weights two by two, and never added up $1 + 2 + 3$.

### Worked example: one step on a posterior

For the mugs, $p(x) \propto x^{16}(1 - x)^{12}$. From $x = 0.5$ the proposal is $y = 0.6$:

$$
r = \left(\frac{0.6}{0.5}\right)^{16} \left(\frac{0.4}{0.5}\right)^{12} = 18.488 \cdot 0.06872 = 1.2705,
$$

so the step is accepted. From 0.6 back to 0.5 the ratio is $1/1.2705 = 0.7871$, and it would be accepted 79 times in
100. In code the ratio is a difference of logarithms, because a product of many likelihoods does not fit in a double.

### The correction of Hastings

Suppose that the parameter is positive, and the proposal multiplies it: $y = x e^{s z}$, with $z$ a standard normal. The
density of $y$ is the normal of $\ln y$ divided by $y$, so $q(y, x)/q(x, y) = y/x$, and the ratio needs that factor.
Without it the chain still settles, on $p(x)/x$ instead of $p(x)$. A Gamma with mean 3 comes out with mean 2, and nothing
in the traces looks wrong. The tests run both versions.

### How long should a step be?

Steps that are too small are nearly always accepted and go nowhere. Steps that are too large are nearly always rejected.
For the mugs, with four chains of 5,000 draws for each scale:

| scale | accepted | lag 1 | effective draws |
|---:|---:|---:|---:|
| 0.05 | 98.1% | 0.998 | 16 |
| 0.6 | 81.9% | 0.882 | 1,047 |
| 2.4 | 44.1% | 0.616 | 4,712 |
| 10 | 12.6% | 0.845 | 1,703 |
| 30 | 4.2% | 0.943 | 487 |

The scale is in units of the width of the posterior. For a normal target and normal steps of scale $s$ the share accepted
is exactly $\frac2\pi \arctan\frac2s$, which is 44% for $s = 2.4$. The best share falls with the number of parameters,
towards 23%. The program looks for a share of 44% with one parameter and 35% with two. It changes the scale during the
warm-up and then fixes it: a chain that adapts to its own past is no longer a Markov chain.

### Cost

One evaluation of the density per draw. The distance covered by a random walk grows with the square root of the number of
steps, so a narrow posterior takes many of them.

### In the code

`mcmc/samplers.py`, `metropolis`, for every chain at once:

```python
accept = np.log1p(-rng.random(chains)) < ratio
state[accept] = proposal[accept]
```

A parameter with limits is sampled in a coordinate without them, $\ln\frac{p}{1 - p}$ for a probability and
$\ln \sigma^2$ for a variance. The density then gets the factor of the change of variable, $p(1 - p)$ or $\sigma^2$.

## Gibbs sampling

### How it works

Split the parameters in blocks, and draw one block at a time from its distribution **given all the others**. One round
over every block is a **sweep**. It needs a model whose conditional distributions are known ones.

### Why it works

An update of the block $a$ given the rest $b$ goes from $(a, b)$ to $(a', b)$ with probability $p(a' \mid b)$. Then

```math
p(a, b)\, p(a' \mid b) = p(b)\, p(a \mid b)\, p(a' \mid b),
```

which is the same when $a$ and $a'$ trade places. Each update satisfies detailed balance, so each one leaves $p$ as it
is, and so does one after the other. It is also Metropolis-Hastings with the conditional as the proposal: the ratio is
always 1, and nothing is rejected.

One update alone cannot reach everything, since $b$ never changes. The sweep can, if the blocks do not trap it. Two
parameters that always have to be equal would trap it, because neither can move alone.

### Worked example: a normal with unknown mean and variance

The fair of Brejo sells pastéis of 120 grams, they say. Twelve were weighed:
118, 124, 109, 131, 97, 122, 115, 127, 103, 120, 112 and 126, with mean $\bar y = 117$ and squares around it that add up
to 1,150. The prior is $\sigma^2 \sim \text{Inverse-Gamma}(a, b)$ and $\mu \mid \sigma^2 \sim N(m, \sigma^2/k)$, with
$m = 120$, $k = 1$, $a = 2$ and $b = 200$.

Multiplying the prior by the likelihood and keeping what depends on each parameter gives the two conditionals:

$$
\mu \mid \sigma^2, y \sim N\left(m', \frac{\sigma^2}{k'}\right), \qquad
\sigma^2 \mid \mu, y \sim \text{Inverse-Gamma}\left(a + \frac{n + 1}{2},
b + \frac12 \Big[\sum_i (y_i - \mu)^2 + k(\mu - m)^2\Big]\right),
$$

with $k' = k + n = 13$ and $m' = (km + n\bar y)/k' = 117.23$. A sweep is two lines of code.

This prior is conjugate, so the answer is also known:

$$
a' = a + \frac n2 = 8, \qquad b' = b + \frac{1150}{2} + \frac{k n (\bar y - m)^2}{2k'} = 779.15,
$$

the variance is $\text{Inverse-Gamma}(a', b')$ with mean $b'/(a' - 1) = 111.31$, and the mean weight follows a Student
t with $2a'$ degrees of freedom around 117.23, with standard deviation $\sqrt{b'/(k'(a' - 1))} = 2.926$. The promised 120
grams are inside the 95% interval, from 111.43 to 123.03. Four chains of 5,000 sweeps give 117.23 and 110.81, within their
Monte Carlo errors, and almost every draw counts as an independent one.

### When it is slow

With two normal coordinates of correlation $\rho$, the conditionals are $x \mid y \sim N(\rho y, 1 - \rho^2)$ and the same
for $y$. Put one in the other: after a sweep, $x' = \rho^2 x + \text{noise}$. The autocorrelation at lag $k$ is
$\rho^{2k}$, 0.9025 at lag 1 for $\rho = 0.95$. The steps follow the axes and the hill is diagonal, so they are short.

### Discrete variables

The conditional of a discrete variable is found by trying each of its values. Put each one in the joint probability with
everything else fixed, and draw in proportion to the results. In a Bayesian network, only the factors that mention the
variable matter: its own table and the ones of its children. `categorical` in `mcmc/samplers.py` draws from weights given
as logarithms, and a test samples a network of three variables with it.

### In the code

`mcmc/samplers.py`, `gibbs`, takes a list of updates. Each one writes new values in its own columns:

```python
def mean(state, rng):
    spread = np.sqrt(np.exp(state[:, 1]) / self.k)
    state[:, 0] = self.m + spread * rng.standard_normal(len(state))
```

## Hamiltonian Monte Carlo

A random walk forgets its direction at every step. **Hamiltonian Monte Carlo** keeps it for a while, with the gradient of
$\ln p$.

### How it works

Give the state a momentum $v$, a standard normal, and define the energy $H = -\ln p(x) + \frac12 v^2$. Think of a ball on
a surface of height $-\ln p$. Its motion keeps the energy, and the **leapfrog** follows it in steps of size
$\varepsilon$:

$$
v \leftarrow v + \frac\varepsilon2 \nabla \ln p(x), \qquad x \leftarrow x + \varepsilon v, \qquad
v \leftarrow v + \frac\varepsilon2 \nabla \ln p(x).
$$

After $L$ leaps, accept the end with probability $\min(1, e^{H - H'})$, and draw a new momentum.

### Why it works

The leapfrog can be undone: turn the momentum around, and the same steps go back. It also keeps volumes, since each of its
lines shifts one variable by a function of the other. So it is a symmetric proposal for the pair $(x, v)$, whose density is
$e^{-H}$, and the acceptance is the one of Metropolis. Forgetting $v$ leaves the draws of $x$. With exact motion nothing
would be rejected; the errors of the leapfrog are small, and the acceptance corrects them without leaving any bias.

### Worked example

On the ridge with $\rho = 0.95$, four chains of 5,000 draws:

| sampler | accepted | effective draws | evaluations |
|---|---:|---:|---:|
| Metropolis | 34.0% | 266 | 24,084 |
| Gibbs | 100% | 963 | 48,000 |
| Hamiltonian, 10 leaps | 85.0% | 51,094 | 264,084 |

The draws of Metropolis have an R-hat of 1.011 and would be refused. Each Hamiltonian draw costs eleven evaluations and is
worth far more than eleven draws of the others. The effective draws are more
than the 20,000 made because consecutive ones fall on opposite sides, which makes their average better than the one of
independent draws. On the easy posterior of the pastéis, Gibbs wins: 376 effective draws per thousand evaluations, against
31.

## Did it work?

The theory is about a chain that runs forever. The diagnostics look at the draws of one that stopped.

### The trace

The value against the time, with several chains from distant starts. When all is well the chains overlap and look like
grass. A slow wave is a chain that moves too little, and parallel bands are chains that never met.

### Autocorrelation and effective sample size

With autocorrelations $\rho_k$, the average of $n$ draws has variance

```math
\frac{\sigma^2}{n}\, \tau, \qquad \tau = 1 + 2 \sum_{k \ge 1} \rho_k,
```

as if there were only $n/\tau$ independent draws, the **effective sample size**. For Gibbs on the ridge
$\tau = \frac{1 + \rho^2}{1 - \rho^2} = 19.5$, and 20,000 draws are worth 1,025.

The estimated $\rho_k$ at far lags are only noise. For a reversible chain the sums $\rho_{2j} + \rho_{2j+1}$ are positive
and never grow, so the sum is cut at the first pair that is not positive (Geyer's rule).

### R-hat

Take $M$ chains of $n$ draws. Let $W$ be the average of their variances, and $B/n$ the variance of their means. If the
chains have seen the same distribution, $W$ already is the variance of all. If not, the means add to it:

$$
\hat R = \sqrt{\frac{\frac{n - 1}{n} W + \frac Bn}{W}}.
$$

Each chain is first cut in two halves, so that one that drifts disagrees with itself. The usual advice is to have
$\hat R < 1.01$ for every quantity, and at least 400 effective draws. The version with **ranks** replaces the draws by
the normal quantiles of their ranks, and takes the larger value of two: one for the place of the chains, and another for their
spread. It also works for distributions without a variance.

**Worked example.** Two chains: 0, 2, 0, 2 and 2, 4, 2, 4. The four halves have means 1, 1, 3, 3 and variance 2 each, so
$W = 2$, $B/n = \frac43$ and $n = 2$. Then
$\hat R = \sqrt{(1 + \frac43)/2} = \sqrt{7/6} = 1.0801$.

### What they cannot show

The posterior `hills` has half of its mass around $-6$ and half around 6. With steps of 0.9 no chain crosses the valley,
and each one alone looks perfect: its trace is grass, and its autocorrelation dies after 20 draws. Four chains from distant
starts give $\hat R = 6.5$, because two of them are on each side. If all four had started on the same side, $\hat R$
would be 1. The diagnostics can show that something is wrong, and never that everything is right.

### How close to the exact answer?

The **Monte Carlo standard error** of an average is $\sigma/\sqrt{\text{effective size}}$. Every comparison of the work has a
tolerance of 4.5 of them, as explained in [simulated against exact](markov-chains.md#simulated-against-exact). A variance is
the average of $(x - \mu)^2$, and the probability of an interval the average of a function that is 0 or 1, so each one has
its own error and effective size.

### In the code

`mcmc/diagnostics.py`: `autocorrelation`, by the fast Fourier transform; `effective_size`, `rhat`, `rank_rhat` and
`standard_error`.

## A posterior without a closed form

How far from the edge is a mug safe? Mugs stood at six distances, eight at each one, and Sir Pounce broke 8, 7, 5, 3, 1
and 0 of them. The model is a [logistic regression](logistic-regression-and-naive-bayes.md): the logit of the
probability is $a + bz$, with $z$ the distance from 15 cm in tens of centimetres, and normal priors of standard deviation
2.5. No prior is conjugate to it, and its conditionals are not distributions with a name, so there is no easy Gibbs
sampler. Metropolis does not care.

With two parameters, the exact answer can still be found by adding up the density over a grid of $401 \times 401$ points:
$a$ has mean $-0.632$ and $b$ has mean $-2.871$. With ten parameters the grid would have $401^{10}$ points, and the
sampler would need a few more lines. That is why it exists.

## Common mistakes

- Dropping the rejected steps. Staying is part of the rule: without the repeated states, the chain has another
  distribution.
- Forgetting the proposal in the ratio when it is not symmetric, or the factor of the change of variable when sampling a
  logarithm or a logit.
- Tuning the scale while keeping the draws.
- Running one chain, or several from the same place.
- Taking every tenth draw "to make them independent". It throws away information; the effective size already counts the
  correlation.
- Reporting more digits than the Monte Carlo error allows.

## Check yourself

1. In the example of the snacks, what is the probability of staying with the pastel? (Answer: the two proposals are
   rejected with probability $1 - \frac13$ and $1 - \frac23$, so $\frac12 \cdot \frac23 + \frac12 \cdot \frac13 = \frac12$.)
2. A chain has $\rho_k = 0.5^k$. How many independent draws are 9,000 of its draws worth? (Answer: $\tau = 3$, so 3,000.)
3. Run `./run self-study/bayesian-and-stochastic/mcmc run sample hills --scale 0.3 --seed 1` and then with
   `--scale 4`. Which lines of the report change, and which one would you read first?
4. Why does Gibbs sampling never reject? Write the ratio of Metropolis-Hastings with
   $q = p(a' \mid b)$.

## References

- METROPOLIS, N. et al. Equation of State Calculations by Fast Computing Machines. The Journal of Chemical Physics,
  21(6), 1087–1092, 1953. The rule for symmetric proposals.
- HASTINGS, W. K. Monte Carlo sampling methods using Markov chains and their applications. Biometrika, 57(1), 97–109,
  1970. The ratio with the proposal in it.
- GEMAN, S.; GEMAN, D. Stochastic Relaxation, Gibbs Distributions, and the Bayesian Restoration of Images. IEEE
  Transactions on Pattern Analysis and Machine Intelligence, PAMI-6(6), 721–741, 1984. Gibbs sampling, for images.
- GELFAND, A. E.; SMITH, A. F. M. Sampling-Based Approaches to Calculating Marginal Densities. Journal of the American
  Statistical Association, 85(410), 398–409, 1990. Gibbs sampling for posteriors.
- DUANE, S. et al. Hybrid Monte Carlo. Physics Letters B, 195(2), 216–222, 1987. Motion with conserved energy as a
  proposal.
- GELMAN, A.; RUBIN, D. B. Inference from Iterative Simulation Using Multiple Sequences. Statistical Science, 7(4),
  457–472, 1992. Several chains, and R-hat.
- GEYER, C. J. Practical Markov Chain Monte Carlo. Statistical Science, 7(4), 473–483, 1992. Where to cut the sum of the
  autocorrelations.
- VEHTARI, A. et al. Rank-Normalization, Folding, and Localization: An Improved $\hat R$ for Assessing Convergence of MCMC.
  Bayesian Analysis, 16(2), 667–718, 2021. The ranks, the two halves and the thresholds.
- ROBERTS, G. O.; GELMAN, A.; GILKS, W. R. Weak convergence and optimal scaling of random walk Metropolis algorithms. The
  Annals of Applied Probability, 7(1), 110–120, 1997. The share of accepted proposals in many dimensions.
- GELMAN, A. et al. Bayesian Data Analysis. 3. ed. CRC Press, 2013. The normal model with its conjugate prior, and the
  samplers with examples.

Where and when each entry was checked is in the [self-study references](../../docs/references/self-study.md).
