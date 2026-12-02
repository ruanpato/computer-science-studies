**English** · [Português](hidden-markov-models.pt-BR.md)

# Hidden Markov models

Something changes from one state to another, and nobody sees the states: only a signal that depends on them.
The weather is hidden and the cat's mood is visible; the die in the cup is hidden and the roll is visible; the
grammatical class of a word is hidden and the word is visible. A hidden Markov model gives that situation a
probability, and three algorithms answer the three questions one can ask about it: how likely is what was
seen, which states explain it best, and how to learn the model from what was seen.

**Before reading:** conditional probability, [Markov chains](markov-chains.md#the-chain), [Bayes' rule](bayesian-updating.md#bayes-rule-for-a-proportion),
and the Markov assumption of the [n-gram models](ngram-language-models.md).
**In this repository:** the [hidden Markov models](../bayesian-and-stochastic/hidden-markov-models/README.md)
work, which computes every number below, and [part-of-speech tagging](part-of-speech-tagging.md), which uses
its Viterbi on sentences.

## The model

There are $N$ **states** and $M$ **symbols**. At each position $t = 1, \dots, T$ the process is in a state
$q_t$, which is hidden, and emits a symbol $o_t$, which is seen. Three tables describe it:

- the **initial** probabilities $\pi_i = P(q_1 = i)$;
- the **transition** probabilities $a_{ij} = P(q_{t+1} = j \mid q_t = i)$;
- the **emission** probabilities $b_i(k) = P(o_t = k \mid q_t = i)$.

Two assumptions make it tractable. The next state depends only on the current one, and each symbol depends
only on the state that emits it:

```mermaid
flowchart LR
    q1((q1)) --> q2((q2)) --> q3((q3)) --> more["..."]
    q1 --> o1["o1"]
    q2 --> o2["o2"]
    q3 --> o3["o3"]
```

So the probability of a path $q = q_1 \dots q_T$ together with the symbols $o = o_1 \dots o_T$ is a plain
product:

```math
P(o, q) = \pi_{q_1}\, b_{q_1}(o_1) \prod_{t=2}^{T} a_{q_{t-1} q_t}\, b_{q_t}(o_t).
```

### Worked example

An office has no windows. The weather outside is sunny (S) or rainy (R), and only the office cat, Sir Pounce,
knows it: he naps by the skylight, hides in a box, or comes in wet and shakes himself over the printer.

| | initial | to S | to R | nap | box | splash |
|---|---|---|---|---|---|---|
| **S** | 0.5 | 0.8 | 0.2 | 0.7 | 0.2 | 0.1 |
| **R** | 0.5 | 0.4 | 0.6 | 0.1 | 0.4 | 0.5 |

In three days he was seen to nap, hide in the box, and splash. The path S, R, R explains it with probability
$0.5 \cdot 0.7 \cdot 0.2 \cdot 0.4 \cdot 0.6 \cdot 0.5 = 0.0084$. There are $2^3 = 8$ paths:

| Path | $P(o, q)$ | Path | $P(o, q)$ |
|---|---|---|---|
| S S S | 0.00448 | R S S | 0.00032 |
| S S R | 0.00560 | R S R | 0.00040 |
| S R S | 0.00112 | R R S | 0.00048 |
| S R R | **0.00840** | R R R | 0.00360 |

This table answers every question of this note for three days. For $T$ days it has $N^T$ rows, which is why
the algorithms below exist.

## First problem: the likelihood

How likely is the sequence that was seen, whatever the weather was? Add up the paths:
$P(o) = \sum_q P(o, q) = 0.0244$.

### How it works

Many paths share their beginning, and the **forward** algorithm adds those beginnings once. Let
$`\alpha_t(i) = P(o_1 \dots o_t,\; q_t = i)`$: the probability of what was seen up to $t$ and of being in state
$i$ now. To be in $j$ at $t$, the process was in some $i$ at $t - 1$, moved to $j$, and emitted $o_t$ there:

```math
\alpha_1(i) = \pi_i\, b_i(o_1), \qquad
\alpha_t(j) = \Big[\sum_{i=1}^{N} \alpha_{t-1}(i)\, a_{ij}\Big]\, b_j(o_t), \qquad
P(o) = \sum_{i=1}^{N} \alpha_T(i).
```

The **backward** algorithm does the same from the end. With
$\beta_t(i) = P(o_{t+1} \dots o_T \mid q_t = i)$, what is still to come given the current state:

```math
\beta_T(i) = 1, \qquad
\beta_t(i) = \sum_{j=1}^{N} a_{ij}\, b_j(o_{t+1})\, \beta_{t+1}(j), \qquad
P(o) = \sum_{i=1}^{N} \pi_i\, b_i(o_1)\, \beta_1(i).
```

### Worked example

The states drawn once for each day form a **trellis**. Every arrow carries a transition, every node the symbol
of its day, and each $\alpha$ adds what arrives:

```mermaid
flowchart LR
    S1(("S day 1<br/>nap<br/>0.35")) -->|0.8| S2(("S day 2<br/>box<br/>0.06"))
    S1 -->|0.2| R2(("R day 2<br/>box<br/>0.04"))
    R1(("R day 1<br/>nap<br/>0.05")) -->|0.4| S2
    R1 -->|0.6| R2
    S2 -->|0.8| S3(("S day 3<br/>splash<br/>0.0064"))
    S2 -->|0.2| R3(("R day 3<br/>splash<br/>0.018"))
    R2 -->|0.4| S3
    R2 -->|0.6| R3
```

- Day 1, nap: $\alpha_1(S) = 0.5 \cdot 0.7 = 0.35$ and $\alpha_1(R) = 0.5 \cdot 0.1 = 0.05$.
- Day 2, box: $\alpha_2(S) = (0.35 \cdot 0.8 + 0.05 \cdot 0.4) \cdot 0.2 = 0.06$ and
  $\alpha_2(R) = (0.35 \cdot 0.2 + 0.05 \cdot 0.6) \cdot 0.4 = 0.04$.
- Day 3, splash: $\alpha_3(S) = (0.06 \cdot 0.8 + 0.04 \cdot 0.4) \cdot 0.1 = 0.0064$ and
  $\alpha_3(R) = (0.06 \cdot 0.2 + 0.04 \cdot 0.6) \cdot 0.5 = 0.018$.

The last day adds up to $0.0064 + 0.018 = 0.0244$, the sum of the eight paths. Backward starts at 1 and goes
left: $\beta_2 = (0.18,\ 0.34)$, $\beta_1 = (0.056,\ 0.096)$, and $0.35 \cdot 0.056 + 0.05 \cdot 0.096 = 0.0244$
again.

### Numbers that get too small

Each step multiplies by numbers below 1. After a few hundred symbols $\alpha$ is smaller than the smallest
double and becomes zero. There are two cures, and they give the same answer.

- **Scaling.** After each step, divide the row by its sum $c_t$, so it adds up to 1. The scaled row is
  $P(q_t = i \mid o_1 \dots o_t)$, the scale is $c_t = P(o_t \mid o_1 \dots o_{t-1})$, and
  $\ln P(o) = \sum_t \ln c_t$. Here $c = (0.4,\ 0.25,\ 0.244)$, whose product is $0.0244$. Backward divides
  by the same scales.
- **Logarithms.** Keep $\ln \alpha$. Products become sums, and the sum over the previous states becomes
  $\ln \sum_i e^{x_i} = m + \ln \sum_i e^{x_i - m}$ with $m = \max_i x_i$, so that the largest term is always
  $e^0 = 1$.

### Cost

Each of the $T$ positions looks at $N^2$ arrows: $O(N^2 T)$ time, and $O(NT)$ memory for the table. Three
states and 100 positions need about 900 products, not $3^{100}$ paths.

### In the code

`hmm/inference.py`, `forward_scaled`; the sum over the previous states is a vector times a matrix:

```python
predicted = initial if t == 0 else alpha[t - 1] @ transition
row = predicted * likelihoods[t]
```

The function receives `likelihoods[t, i]` $= b_i(o_t)$ instead of the symbols, so any emission model can feed
it. `forward_log` and `backward_log` are the versions with logarithms.

## Second problem: the hidden states

Which weather explains the cat? The question has two answers, and they can differ.

### How it works: one state at a time

Forward and backward together give the **posterior** of each state at each position, given the whole
sequence:

```math
\gamma_t(i) = P(q_t = i \mid o) = \frac{\alpha_t(i)\, \beta_t(i)}{P(o)}.
```

For Sir Pounce, $\gamma_1(S) = 0.35 \cdot 0.056 / 0.0244 = 0.8033$, $\gamma_2(S) = 0.4426$ and
$\gamma_3(S) = 0.2623$. **Posterior decoding** takes the best state at each position, here S, R, R. It makes
the expected number of right states as large as possible.

### How it works: the whole path

**Viterbi** looks for the single path with the largest $P(o, q)$. It is the forward algorithm with a maximum
in place of the sum, and a note of where each maximum came from. Let $\delta_t(j)$ be the probability of the
best path that ends in $j$ at $t$:

```math
\delta_1(i) = \pi_i\, b_i(o_1), \qquad
\delta_t(j) = \max_i \big[\delta_{t-1}(i)\, a_{ij}\big]\, b_j(o_t), \qquad
\psi_t(j) = \arg\max_i \big[\delta_{t-1}(i)\, a_{ij}\big].
```

The best path ends at $q_T = \arg\max_i \delta_T(i)$ and is read backwards: $q_{t-1} = \psi_t(q_t)$. It is
right to forget the losers because of the Markov assumption: what comes after $j$ does not depend on how $j$
was reached, so a worse way to reach $j$ can never be part of the best path.

With logarithms the products become sums and nothing else changes, because the logarithm keeps the order. No
sum of probabilities is needed, so Viterbi is simpler than forward in log space.

### Worked example

| | day 1, nap | day 2, box | day 3, splash |
|---|---|---|---|
| S | 0.35 | $\max(0.28,\ 0.02) \cdot 0.2 = 0.056$, from S | $\max(0.0448,\ 0.0112) \cdot 0.1 = 0.00448$, from S |
| R | 0.05 | $\max(0.07,\ 0.03) \cdot 0.4 = 0.028$, from S | $\max(0.0112,\ 0.0168) \cdot 0.5 = 0.0084$, from R |

The largest value of day 3 is 0.0084, in R, which came from R, which came from S: the path S, R, R of the
table. The arrows that survive, as `./run self-study/bayesian-and-stochastic/hidden-markov-models run trellis`
draws them, with the path in brackets:

```text
         t = 1          t = 2          t = 3
          nap            box           splash
sunny    [0.35]  ==---  0.056   ----- 0.00448
                   \
rainy     0.05      == [0.028]  ===== [0.0084]
```

### When the two answers differ

The office coffee machine goes from cold to heating to ready, and back to cold, and never skips a stage.

| | initial | to cold | to heating | to ready | silence | gurgle | beep |
|---|---|---|---|---|---|---|---|
| **cold** | 0.8 | 0.6 | 0.4 | 0 | 0.8 | 0.1 | 0.1 |
| **heating** | 0.2 | 0 | 0.5 | 0.5 | 0.2 | 0.7 | 0.1 |
| **ready** | 0 | 0.3 | 0 | 0.7 | 0.5 | 0.1 | 0.4 |

Somebody behind the door hears silence, silence, beep, beep. At the second moment the posteriors are 0.4952
for cold, 0.4143 for heating and 0.0905 for ready; at the third, ready wins. Posterior decoding says cold,
cold, ready, ready: a jump from cold to ready, which has probability zero. Viterbi says cold, heating, ready,
ready, with probability 0.0028672. Each position of the first answer is the best guess for that position, and
only the second one is a story that can happen.

### In the code

`hmm/decoding.py`, `viterbi`, works on whole columns: `arriving[i, j]` holds $\ln \delta_{t-1}(i) + \ln a_{ij}$.

```python
arriving = log_delta[t - 1][:, None] + log_transition
previous[t] = arriving.argmax(axis=0)
```

It also accepts `log_final`, the probability of ending after each state, for models of sequences that end,
such as sentences.

## Third problem: learning

Only the symbols were seen. Which tables make them most likely?

### How it works

If the states had been seen, learning would be counting: $a_{ij}$ is the share of the times in $i$ that were
followed by $j$. They were not seen, but a model gives each path a posterior probability, so it gives
**expected counts**. **Baum-Welch** repeats two steps from some initial tables:

1. **Expectation.** With the current tables, run forward and backward and compute $\gamma_t(i)$ and the
   posterior of each move,

   $`\displaystyle \xi_t(i, j) = P(q_t = i, q_{t+1} = j \mid o) = \frac{\alpha_t(i)\, a_{ij}\, b_j(o_{t+1})\, \beta_{t+1}(j)}{P(o)}.`$
2. **Maximisation.** Replace each table by the shares of the expected counts:

   $`\displaystyle \pi_i' = \gamma_1(i), \qquad a_{ij}' = \frac{\sum_{t=1}^{T-1} \xi_t(i, j)}{\sum_{t=1}^{T-1} \gamma_t(i)}, \qquad b_i'(k) = \frac{\sum_{t:\, o_t = k} \gamma_t(i)}{\sum_{t=1}^{T} \gamma_t(i)}.`$

With several sequences, the counts of all of them are added before dividing.

### Why the likelihood never goes down

This is the argument of expectation-maximisation. Write $\theta$ for the current tables and $\theta'$ for any
others. The logarithm is concave, so Jensen's inequality gives

```math
\ln \frac{P(o \mid \theta')}{P(o \mid \theta)}
= \ln \sum_q P(q \mid o, \theta)\, \frac{P(o, q \mid \theta')}{P(o, q \mid \theta)}
\;\ge\; \sum_q P(q \mid o, \theta)\, \ln \frac{P(o, q \mid \theta')}{P(o, q \mid \theta)}.
```

The right side is zero for $\theta' = \theta$, so the $\theta'$ that makes it largest makes it at least zero.
And that $\theta'$ is easy to find: $\ln P(o, q \mid \theta')$ is a sum of logarithms of entries of the
tables, each one weighted by its expected count, and the largest value of $\sum_k n_k \ln p_k$ over the
distributions $p$ is at $p_k = n_k / \sum n$. Those are the shares of step 2. So every step satisfies
$P(o \mid \theta') \ge P(o \mid \theta)$, and the tests check it on every iteration.

### Worked example

One step from the tables of Sir Pounce, with nap, box, splash. Count the transitions over the eight paths,
each path with its weight. S S S has two moves from S to S, S S R and R S S have one each:

$$
0.0244 \cdot \textstyle\sum_t \xi_t(S, S) = 2 \cdot 0.00448 + 0.0056 + 0.00032 = 0.01488,
$$

and in the same way $0.01552$ from S to R, $0.00232$ from R to S and $0.01608$ from R to R. The factor
$0.0244$ cancels in the shares:

| | initial | to S | to R | nap | box | splash |
|---|---|---|---|---|---|---|
| **S** | 0.8033 | 0.4895 | 0.5105 | 0.5326 | 0.2935 | 0.1739 |
| **R** | 0.1967 | 0.1261 | 0.8739 | 0.1319 | 0.3736 | 0.4945 |

The likelihood of the three days goes from 0.0244 to 0.0620. Repeating the step takes it to 0.25, with a model
that starts in S, always naps in S, and then stays in R forever, where box and splash are equally likely.
Three symbols were learned by heart: the likelihood is at its largest, and the model says little about the
weather. Learning needs sequences much longer than the number of parameters.

### What it finds, and what it cannot

- **A local maximum.** The result depends on the initial tables. The usual remedy is to start from several
  random tables and keep the best likelihood.
- **The states without their names.** Swapping two states, with their rows and columns, gives the same
  probability to everything. To compare a learned model with a known one, the states must be matched first;
  `hmm/learning.py`, `aligned`, tries every order and keeps the one with the closest emissions.
- **Zeros stay zero.** A transition with probability zero has expected count zero. That is how one imposes a
  shape, such as the stages of the coffee machine.
- **Equal states stay equal.** If every table starts uniform, every state gets the same counts and none ever
  becomes different from the others. The initial tables must be random, not uniform.

On 2,000 rolls drawn from a known fair die and loaded die, the best of four starts reached
$\ln P = -3437.95$, above the $-3443.02$ of the true tables, with the largest error 0.0509 in a transition and
0.0998 in an emission. The learned model beats the true one on its own data because it also fits the chance in
that data.

### Cost

Each iteration is one forward and one backward: $O(N^2 T)$. The expected transitions are also one matrix
product, so they add no more than that.

## Common mistakes

- Multiplying probabilities without scaling or logarithms: everything works on short examples, and long
  sequences give zero.
- Reading the states of the Viterbi path as the most likely state at each position, or the other way round.
- In Baum-Welch, dividing the expected transitions by $\sum_{t=1}^{T} \gamma_t(i)$: the last position has no
  transition, so the sum stops at $T - 1$, while for the emissions it goes to $T$.
- Starting Baum-Welch from uniform tables: after one step every state emits the symbols with their overall
  frequencies, and nothing changes any more.
- Comparing learned tables with known ones row by row without matching the states.

## Check yourself

1. In the example, what is the probability that day 2 was rainy, given only days 1 and 2? (Answer:
   $0.04 / (0.06 + 0.04) = 0.4$. Given the three days it is 0.5574: the splash of day 3 changes what one
   thinks of day 2.)
2. Which path wins for the single day "box"? (Answer: rainy, $0.5 \cdot 0.4 = 0.2$ against $0.1$.)
3. Run `./run self-study/bayesian-and-stochastic/hidden-markov-models run decode box nap splash` and explain,
   from the table, why the two decodings disagree on day 1.
4. Run `run learn --length 200` and `run learn --length 5000` and compare the largest errors.

## References

- RABINER, L. R. A tutorial on hidden Markov models and selected applications in speech recognition.
  Proceedings of the IEEE, 77(2), 257–286, 1989. The three problems, the recurrences and the scaling, in the
  notation of this note.
- BAUM, L. E. et al. A Maximization Technique Occurring in the Statistical Analysis of Probabilistic Functions
  of Markov Chains. The Annals of Mathematical Statistics, 41(1), 164–171, 1970. The learning algorithm and
  why the likelihood grows.
- VITERBI, A. Error bounds for convolutional codes and an asymptotically optimum decoding algorithm. IEEE
  Transactions on Information Theory, 13(2), 260–269, 1967. The decoding algorithm, for codes.
- FORNEY, G. D. The Viterbi algorithm. Proceedings of the IEEE, 61(3), 268–278, 1973. The algorithm as a
  shortest path in a trellis.
- DEMPSTER, A. P.; LAIRD, N. M.; RUBIN, D. B. Maximum Likelihood from Incomplete Data via the EM Algorithm.
  Journal of the Royal Statistical Society, Series B, 39(1), 1–22, 1977. Expectation-maximisation in general.
- JURAFSKY, D.; MARTIN, J. H. Speech and Language Processing. 2. ed. Prentice Hall, 2009. Hidden Markov models
  for speech and for tagging.

Where and when each entry was checked is in the [self-study references](../../docs/references/self-study.md).
