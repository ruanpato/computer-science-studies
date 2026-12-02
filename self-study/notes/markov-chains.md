**English** · [Português](markov-chains.pt-BR.md)

# Markov chains and random walks

Many things change step by step and forget how they got where they are: the weather from one day to the next, a
reader who follows links, a gambler's purse. A Markov chain is the model of such a thing. It answers three kinds of
question: where the chain spends its time in the long run, where it ends and when, and how often it comes back. This
note also covers the Poisson process, the forgetful model of things that happen at random instants.

**Before reading:** conditional probability, matrix products and [eigenvectors by the power
method](../../mathematics-for-computing/notes/linear-algebra.md).
**In this repository:** [Markov chains](../bayesian-and-stochastic/markov-chains/README.md) computes every number
below; [Markov chain Monte Carlo](markov-chain-monte-carlo.md) builds a chain for a given stationary distribution;
[hidden Markov models](hidden-markov-models.md) put a chain behind a curtain; the [retrieval
models](../../information-retrieval/notes/ranking-and-measuring.md) rank documents, and PageRank adds a signal to them.

## The chain

A **finite Markov chain** has $n$ states and moves once per step. The next state depends on the current one and on
nothing before it:

$$
P(X_{t+1} = j \mid X_t = i,\ X_{t-1}, \dots, X_0) = P(X_{t+1} = j \mid X_t = i) = P_{ij}.
$$

The numbers $P_{ij}$ form the **transition matrix** $P$. Its row $i$ says what happens after state $i$, so every row
adds up to 1.

### How it works

A distribution over the states is a row vector $\mu$. One step later it is $\mu P$, because
$P(X_{t+1} = j) = \sum_i \mu_i P_{ij}$, and after $t$ steps it is $\mu P^t$.

To **simulate** the chain, cut the interval from 0 to 1 into pieces as long as the probabilities of the current row,
draw a uniform number, and move to the state whose piece it falls in.

### Worked example

After a sunny day, the next one is sunny with probability 0.8. After a rainy day, 0.4.

```mermaid
flowchart LR
    s0((sunny))
    s1((rainy))
    s0 -->|0.8| s0
    s0 -->|0.2| s1
    s1 -->|0.4| s0
    s1 -->|0.6| s1
```

Today is sunny, $\mu = (1, 0)$. Tomorrow is $(0.8,\ 0.2)$. The day after is
$0.8 \cdot 0.8 + 0.2 \cdot 0.4 = 0.72$ sunny, and then $0.72 \cdot 0.8 + 0.28 \cdot 0.4 = 0.688$.

### Cost

One step of a distribution costs $n^2$ products, or one per arrow when the zeros are skipped. One step of a
simulation costs a search in one row, $O(\log n)$ by bisection.

### In the code

`markov/chain.py`: `Chain.simulate` draws a trajectory and `Chain.after` gives $\mu P^t$. `run chains weather --mermaid`
prints the diagram above.

## The long run

The numbers $1, 0.8, 0.72, 0.688, \dots$ settle. A distribution that one more step does not change is **stationary**:

$$
\pi = \pi P, \qquad \sum_i \pi_i = 1.
$$

### Does it exist, and is it one?

State $j$ is **reachable** from $i$ when some path of arrows goes from $i$ to $j$. States that reach each other form a
**class**, and a class that no arrow leaves is **closed**.

- With one closed class there is exactly one stationary distribution. States outside the class get 0.
- With several closed classes, the end depends on the start, and there are infinitely many.
- The **period** of a class is the greatest common divisor of the lengths of its loops. With period 1, $\mu P^t$ tends
  to $\pi$ from any start. With a larger period it goes round forever, though $\pi$ still exists.

The elevator of the town hall of Brejo has period 2. It moves one floor at each stop, so every loop has an even length:

```mermaid
flowchart LR
    s0((ground))
    s1((first))
    s2((second))
    s3((third))
    s0 -->|1| s1
    s1 -->|0.5| s0
    s1 -->|0.5| s2
    s2 -->|0.5| s1
    s2 -->|0.5| s3
    s3 -->|1| s2
```

From the ground floor, it is on an even floor at every even stop. Its stationary distribution is
$(\frac16, \frac13, \frac13, \frac16)$.

### How to find it

- **Linear solve.** $\pi(I - P) = 0$ is $n$ equations, and they add up to $0 = 0$, so one of them is redundant. Put
  $\sum_i \pi_i = 1$ in its place and solve. It costs $O(n^3)$ and does not care about the period.
- **Power iteration.** Multiply by $P$ until nothing changes. The distance to $\pi$ shrinks by about $|\lambda_2|$ per
  step, the second largest modulus of an eigenvalue. A periodic chain has $|\lambda_2| = 1$ and never settles. The
  **lazy** chain $\frac12(I + P)$ stays where it is half of the time: it has the same $\pi$ and no period.
- **Simulation.** Follow one trajectory and count the time in each state.

### Worked example

For the weather, the flow from sunny to rainy must equal the flow back: $`0.2\,\pi_s = 0.4\,\pi_r`$, so
$\pi = (\frac23, \frac13)$. The eigenvalues are 1 and 0.4, and from a sunny day

```math
P(\text{sunny after } t \text{ days}) = \tfrac23 + \tfrac13\, 0.4^t,
```

which gives back $1, 0.8, 0.72, 0.688$. After ten days the difference is 0.000035: the weather forgot today.

### How far may a simulation be?

A chain followed for $n$ steps spends a share $\hat\pi_i$ of them in state $i$. The steps are not independent, so the
standard error $\sqrt{\pi_i(1 - \pi_i)/n}$ of independent draws is wrong. Let $f$ be a function of the state and
$g = f - \pi f$ the same function with mean zero. Adding the covariances of every pair of steps,

```math
n \mathrm{Var}(\bar f) \to \sum_i \pi_i g_i^2 + 2 \sum_{k \ge 1} \sum_i \pi_i\, g_i\, (P^k g)_i
= 2 \sum_i \pi_i\, g_i\, (Z g)_i - \sum_i \pi_i\, g_i^2,
\qquad Z = (I - P + \mathbf{1}\pi)^{-1},
```

because $Z g = g + Pg + P^2 g + \dots$ when $\pi g = 0$. For the share of one state, $f$ is 1 there and 0 elsewhere.

With two states, $P^k g = \lambda^k g$, and the variance is the one of independent draws times
$\frac{1 + \lambda}{1 - \lambda}$. For the weather, $\frac{1.4}{0.6} = \frac73$: sunny days come in runs, and 7 days
of weather say as much as 3 independent days. In 100,000 days the standard error of the share of sun is
$\sqrt{\frac73 \cdot \frac29 / 100{,}000} = 0.00228$.

### Detailed balance

A chain satisfies **detailed balance** when the flow between every two states is the same in both directions,
$\pi_i P_{ij} = \pi_j P_{ji}$. Adding over $i$ gives $\sum_i \pi_i P_{ij} = \pi_j$, so such a $\pi$ is stationary. Every
two-state chain satisfies it, and so does the elevator. The cat of `chains/cat.json` does not: he goes from the hunt to
the mug and never back, and a film of his day played backwards looks wrong.

### In the code

`markov/stationary.py`: `by_linear_solve`, `by_power_iteration` and `frequency_errors`, the formula above:

```python
z = np.linalg.inv(np.eye(n) - transition + np.outer(np.ones(n), pi))
variance = 2 * pi @ (centred * (z @ centred)) - pi @ centred**2
```

## PageRank

Which page of a set matters most, before anybody asks anything? One answer: the page where a reader who clicks at
random spends the most time. That reader is a Markov chain, and the time is its stationary distribution.

### How it works

From page $i$, with $L_i$ links, the surfer follows each one with probability $1/L_i$. Two things go wrong. A page
without links has no next step, and a group of pages that only link to each other never lets the surfer out. So with
probability $d$, the **damping factor**, the surfer follows a link, and with probability $1 - d$ opens any of the $N$
pages. From a page without links, the surfer always opens any page:

```math
x_j = \frac{1 - d}{N} + d \left( \sum_{i \to j} \frac{x_i}{L_i} + \frac1N \sum_{i:\, L_i = 0} x_i \right).
```

With $d < 1$ every page reaches every other one in one step, so there is one closed class with period 1, and the power
iteration always settles. It shrinks the distance by at least $d$ per round: with $d = 0.85$, a distance of $10^{-12}$
takes at most $\ln 10^{-12} / \ln 0.85 \approx 170$ rounds, whatever the size of the graph. A round costs one sum per
link, and the matrix, which has no zeros, is never written down.

### Worked example

Pages $a$ and $c$ link to $b$, and $b$ links to both. Take $d = \frac12$.

```mermaid
flowchart LR
    a((a)) --> b((b))
    b --> a
    b --> c((c))
    c --> b
```

By symmetry $x_a = x_c = x$, and $x_b = 1 - 2x$. Page $a$ gets half of what $b$ gives:

$$
x = \frac16 + \frac12 \cdot \frac{1 - 2x}{2} \quad\Rightarrow\quad x = \frac{5}{18}, \qquad x_b = \frac{8}{18}.
$$

The iteration from $\frac13$ each gets there in a few rounds:

| round | $x_a = x_c$ | $x_b$ |
|---|---|---|
| 0 | 0.3333 | 0.3333 |
| 1 | $\frac16 + \frac12 \cdot \frac{0.3333}{2} = 0.2500$ | $\frac16 + \frac12 (0.3333 + 0.3333) = 0.5000$ |
| 2 | 0.2917 | 0.4167 |
| 3 | 0.2708 | 0.4583 |
| limit | 0.2778 | 0.4444 |

### From another point of view

The surfer may open pages of a chosen set instead of any page. The scores then say what is close to that set. In the
code this is the argument `teleport`, and `run pagerank --to` in the terminal.

### PageRank in a search

[BM25](../../information-retrieval/notes/ranking-and-measuring.md#bm25) says how well a document answers a query.
PageRank does not know the query. One way to use both is to add them in a common scale:

$$
\text{score}(q, d) = \text{BM25}(q, d) + w \ln(N x_d).
$$

A page with the average score has $N x_d = 1$ and keeps its BM25. The logarithm matters, because a few pages have most
of the links. The weight $w$ has to be chosen on queries with judgements, as the parameters of BM25 are.

The acts of the invented gazette of Brejo cite each other. For *capivaras no lago*, BM25 prefers act B-11, about the
water of the lake, with 4.539 against the 3.954 of B-01, the decree that gives way to capybaras. Act B-01 has the
highest PageRank, 0.1724 against 0.0886. With $w = 1$ it gains $\ln(14 \cdot 0.1724) = 0.881$, B-11 gains 0.215, and
B-01 comes first with 4.835 against 4.754.

### In the code

`markov/pagerank.py`, `pagerank`, one round:

```python
following = np.bincount(graph.targets, weights=scores[graph.sources] * share, minlength=len(graph))
following = damping * following
following += (damping * scores[dangling].sum() + 1 - damping) * jump
```

`surfer` writes the whole matrix, so that the linear solve and a simulated surfer can check the result.

## Chains that end

Some states are never left: an approved form, an empty purse. They are **absorbing**, and the questions are where the
chain ends and after how many steps.

### How it works

Cut $P$ into $Q$, the moves between states that are not absorbing, and $R$, the moves into absorbing ones. The entry
$(Q^k)_{ij}$ is the probability of being in $j$ after $k$ steps without having ended. Adding over $k$ gives the
expected number of visits, the **fundamental matrix**:

$$
N = I + Q + Q^2 + \dots = (I - Q)^{-1}.
$$

From it, with $\mathbf 1$ a column of ones:

- $t = N \mathbf{1}$, the expected steps before the end, because the steps are the visits to all states;
- $`(2N - I)\,t - t^2`$, the variance of those steps, with the square taken entry by entry;
- $B = N R$, the probability of each end.

### Worked example: the gambler's ruin

Captain Quindim has $i$ coins and bets one at a time, winning with probability $p$ and losing with $q = 1 - p$, until
he has $N$ coins or none.

```mermaid
flowchart LR
    0((0)) -->|1| 0
    1((1)) -->|q| 0
    1 -->|p| 2((2))
    2 -->|q| 1
    2 -->|p| 3((3))
    3 -->|q| 2
    3 -->|p| 4((4))
    4 -->|1| 4
```

For a goal of 4 coins and a fair game, the states 1, 2 and 3 give

```math
Q = \begin{bmatrix} 0 & \frac12 & 0 \\ \frac12 & 0 & \frac12 \\ 0 & \frac12 & 0 \end{bmatrix}, \qquad
N = \begin{bmatrix} \frac32 & 1 & \frac12 \\ 1 & 2 & 1 \\ \frac12 & 1 & \frac32 \end{bmatrix}, \qquad
t = \begin{bmatrix} 3 \\ 4 \\ 3 \end{bmatrix},
```

and the probabilities of ruin are $\frac34, \frac12, \frac14$. In general the probability of ruin $h_i$ satisfies
$`h_i = p\,h_{i+1} + q\,h_{i-1}`$ with $h_0 = 1$ and $h_N = 0$. Trying $h_i = r^i$ gives $r = 1$ and $r = q/p$, and the
ends fix the combination:

$$
h_i = \frac{r^i - r^N}{1 - r^N} \quad (p \ne q), \qquad h_i = 1 - \frac{i}{N} \quad (p = q).
$$

The expected number of bets follows from a balance. Each bet changes the purse by $p - q$ on average, and at the end
the purse is $N$ with probability $1 - h_i$ and 0 otherwise, so

$$
t_i = \frac{N(1 - h_i) - i}{p - q} \quad (p \ne q), \qquad t_i = i(N - i) \quad (p = q).
$$

With 3 coins, a goal of 10 and a fair game, he loses everything with probability 0.7 after 21 bets on average. A small
disadvantage grows with the number of bets: with 8 coins, a goal of 20 and $p = 0.47$, the ruin goes from 0.6 to
0.8394, in 79.8 bets on average.

### Cost

The inverse costs $O(m^3)$ for $m$ states that are not absorbing. The formulas of the ruin cost nothing, and
`markov/ruin.py` writes them with $e^x - 1$ and $\ln(1 + x)$, since $r^N$ may not fit in a double and $1 - r^N$ loses
its digits when $p$ is close to $\frac12$.

### In the code

`markov/absorbing.py`, `absorption`, for any chain, such as the form of `chains/paperwork.json`, which is approved with
probability $\frac{36}{61}$ after $\frac{250}{61} \approx 4.1$ desks; `markov/ruin.py`, for the formulas and the games.

## Coming back

A walker starts at the origin of a grid and takes one step along one axis at a time, each direction with the same
probability. Will the walker ever be at the origin again?

### How it works

It takes an even number of steps. Let $u_k$ be the probability of being at the origin after $2k$ steps. On a line, half
of them must go each way:

$$
u_k = \binom{2k}{k} \frac{1}{4^k} \approx \frac{1}{\sqrt{\pi k}}.
$$

On a plane, turn the axes by 45 degrees: each step is then one step of two independent walks on a line, and $u_k$ is
the square of the one above, about $\frac{1}{\pi k}$. In three dimensions $u_k$ falls like $k^{-3/2}$.

Let $f_k$ be the probability that the **first** return happens at step $2k$. Whoever is at the origin at step $2k$ came
back first at some step $2j$, and was there again $2(k - j)$ steps later:

```math
u_k = \sum_{j=1}^{k} f_j\, u_{k-j} \quad\Rightarrow\quad f_k = u_k - \sum_{j=1}^{k-1} f_j\, u_{k-j}.
```

Adding over all $k$ gives $\sum u = 1 + \sum f \cdot \sum u$, so the probability of ever coming back is
$1 - 1/\sum_k u_k$. If the sum is infinite, the return is certain. The sums of $\frac{1}{\sqrt k}$ and of
$\frac1k$ are infinite, and the one of $k^{-3/2}$ is not. This is **Pólya's theorem**: the walk comes back with
certainty in one and two dimensions. In three, the sum is 1.5164, and the walk comes back with probability 0.3405.

### Worked example

On a line, $u = 1, \frac12, \frac38, \frac5{16}, \dots$ and then
$f_1 = \frac12$, $f_2 = \frac38 - \frac12 \cdot \frac12 = \frac18$, and
$f_3 = \frac5{16} - \frac12 \cdot \frac38 - \frac18 \cdot \frac12 = \frac1{16}$.

Certain does not mean soon. By step 1,000, the share of walks that came back is 0.9748 on a line, 0.6782 on a plane
and 0.3315 in space. On a plane it grows with the logarithm of the time.

### Cost

The convolution costs $O(k^2)$. A simulation costs one draw per walk and step.

### In the code

`markov/walks.py`: `origin_probabilities`, `first_return_probabilities` and `simulate`.

## Arrivals at random instants

Capybaras cross Central Avenue, four an hour on average, and none of them looks at the others. When is the next one?

### How it works

In a **Poisson process** of rate $\lambda$, arrivals in separate intervals are independent, and a short interval $h$
has one arrival with probability about $\lambda h$. Cut a time $t$ into $m$ pieces. The number of arrivals is nearly
binomial, with $m$ trials of probability $\lambda t / m$, and as $m$ grows

$$
P(N_t = k) = e^{-\lambda t} \frac{(\lambda t)^k}{k!},
$$

with mean and variance both equal to $\lambda t$. The gap $G$ until the next arrival is longer than $g$ when there is
none in a time $g$, so it is **exponential**:

$$
P(G > g) = P(N_g = 0) = e^{-\lambda g}, \qquad \mathrm{E} G = \frac1\lambda, \qquad
\mathrm{Var} G = \frac1{\lambda^2}.
$$

To simulate it, draw independent gaps $-\ln(1 - U)/\lambda$ with $U$ uniform, and add them up. Another way gives the
same process: draw a Poisson number of arrivals for the whole time, and throw them uniformly on it.

### No memory, and the longer wait

$P(G > s + g \mid G > s) = e^{-\lambda(s + g)} / e^{-\lambda s} = e^{-\lambda g}$: having waited does not bring the
next arrival any closer. So whoever arrives at a random instant waits $1/\lambda$ on average, a whole average gap and
not half of one. The gap around that instant is $2/\lambda$ long on average: by symmetry it stretches $1/\lambda$ to
each side. There is no contradiction, because a random instant falls in a long gap more often than in a short one.

### Worked example

With $\lambda = 4$ an hour, an hour without capybaras has probability $e^{-4} = 0.0183$, and 3 and 4 are the likeliest
counts, with 0.1954 each. The average gap is 15 minutes. Somebody who shows up at a random moment waits 15 minutes on
average, and the gap they fell in lasts 30.

### Testing a sample

- **The gaps**: the Kolmogorov-Smirnov distance $D$ is the largest vertical gap between the share of gaps up to $x$
  and $1 - e^{-\lambda x}$. For $n$ gaps from the right distribution,
  $`P(\sqrt n\, D > x) \to 2 \sum_{k \ge 1} (-1)^{k-1} e^{-2 k^2 x^2}`$.
- **The counts**: with $O_k$ windows that had $k$ arrivals and $E_k$ expected, $\sum_k (O_k - E_k)^2 / E_k$ follows
  nearly a chi-square distribution with one degree of freedom less than the groups, if every group expects at least 5.

Arrivals at regular intervals have the right rate and fail both.

### In the code

`markov/poisson.py`: `arrivals`, `scattered`, `waits`, and the two tests with their tails computed from scratch.

## Simulated against exact

How close is close enough? An average of $n$ independent draws misses the expected value by about one **standard
error**, $\sigma/\sqrt n$, and four times as many draws only halve it. A fixed tolerance such as 0.01 is too loose for
one quantity and too strict for another. Here the tolerance is always 4.5 standard errors, with the $\sigma$ that theory
gives: a correct program goes beyond it about 7 times in a million for each number.

A wrong $\sigma$ would spoil this, so the errors are checked too. Over hundreds of repetitions, the squared distance in
standard errors must average 1.

## Common mistakes

- Multiplying on the wrong side. Distributions are rows and go on the left, $\mu P$. In $P f$, with $f$ a column, the
  result is the expected value of $f$ after one step.
- Taking the steps of a chain as independent draws. The error of a frequency can be many times larger than
  $\sqrt{\pi(1 - \pi)/n}$, or smaller when the chain alternates.
- Running the power iteration on a periodic chain, or stopping it because the last change was small when $|\lambda_2|$
  is close to 1. The change per step is not the distance to the limit.
- Forgetting the pages without links in PageRank: the total leaks, and the scores no longer add up to 1.
- Reading "certain to return" as "returns soon". On a plane the expected time of the return is infinite.
- Expecting to wait half of the average gap of a Poisson process.

## Check yourself

1. What share of the days is rainy if a rainy day is followed by another with probability 0.9, and a sunny day by a
   rainy one with probability 0.2? (Answer: $`0.2\,\pi_s = 0.1\,\pi_r`$, so $\frac23$.)
2. A gambler with 1 coin wants 3 in a fair game. What is the probability of ruin and how many bets are expected?
   (Answer: $\frac23$ and 2.)
3. Run `./run self-study/bayesian-and-stochastic/markov-chains run pagerank trap` with `--damping 0.5` and `0.99`.
   Where does the importance of `home` go, and why?
4. Run `run stationary elevator --steps 1000` and then with 4,000 and 16,000 steps. What happens to the standard errors?
5. How many runs of sunny days do you expect in 100,000 days of weather? (Answer: a run ends at each move from
   sunny to rainy, $100{,}000 \cdot \frac23 \cdot 0.2 \approx 13{,}333$.)

## References

- NORRIS, J. R. Markov Chains. Cambridge University Press, 1998. Classes, hitting times, the long run and Poisson
  processes.
- LEVIN, D. A.; PERES, Y. Markov Chains and Mixing Times. 2. ed. American Mathematical Society, 2017. Total variation,
  laziness and how fast a chain forgets its start.
- KEMENY, J. G.; SNELL, J. L. Finite Markov Chains. Springer, 1983. The fundamental matrix, and the variance of the
  steps and of the frequencies.
- FELLER, W. An Introduction to Probability Theory and Its Applications. 3. ed. New York: Wiley, 1968. v. 1. The
  gambler's ruin, and returns by the renewal equation.
- KINGMAN, J. F. C. Poisson Processes. Oxford: Clarendon Press, 1993. The process from its properties.
- BRIN, S.; PAGE, L. The anatomy of a large-scale hypertextual Web search engine. Computer Networks and ISDN Systems,
  30(1–7), 107–117, 1998. PageRank and the random surfer.
- LANGVILLE, A.; MEYER, C. Deeper Inside PageRank. Internet Mathematics, 1(3), 335–380, 2004. Pages without links, the
  damping factor and the convergence.
- CRASWELL, N. et al. Relevance weighting for query independent evidence. In: SIGIR '05, 416–423. ACM, 2005. How to add
  a signal such as PageRank to BM25.
- PÓLYA, G. Über eine Aufgabe der Wahrscheinlichkeitsrechnung betreffend die Irrfahrt im Straßennetz. Mathematische
  Annalen, 84(1–2), 149–160, 1921. Returns in one, two and more dimensions.

Where and when each entry was checked is in the [self-study references](../../docs/references/self-study.md).
