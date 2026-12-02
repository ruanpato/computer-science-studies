**English** · [Português](bayesian-networks.pt-BR.md)

# Bayesian networks

A table with the probability of every combination of 20 yes-or-no facts has more than a million numbers, and nobody knows
them. A Bayesian network replaces it with one small table for each fact, which says how it depends on a few others. This
note explains what the arrows of such a network promise, how to answer a question exactly, and how to answer it by drawing
random worlds when the exact way is too expensive.

**Before reading:** conditional probability and Bayes' rule, with examples in
[Bayesian updating](../../self-study/notes/bayesian-updating.md).
**In this repository:** [bayesian-networks](../bayesian-networks/README.md) computes every number below.

## A joint distribution in pieces

A **Bayesian network** is a directed graph without cycles. Each node is a variable with a few states, and each node $X_i$
has a **conditional probability table** $P(X_i \mid \text{parents}(X_i))$: one distribution for each combination of states of
its parents. The probability of a complete world is one number from each table, multiplied:

$$
P(x_1, \dots, x_n) = \prod_{i=1}^{n} P\big(x_i \mid \text{parents}(X_i)\big).
$$

There can be no cycle, because then no variable could be drawn before the others and the products would not have to add up
to 1. The program finds the cycle and shows it.

### Worked example

The classic example of Russell and Norvig is an alarm that burglars set off, and sometimes earthquakes. Two neighbours, John
and Mary, may call when they hear it.

```mermaid
flowchart TD
    Burglary(Burglary)
    Earthquake(Earthquake)
    Alarm(Alarm)
    JohnCalls(JohnCalls)
    MaryCalls(MaryCalls)
    Burglary --> Alarm
    Earthquake --> Alarm
    Alarm --> JohnCalls
    Alarm --> MaryCalls
```

| $P(b)$ | $P(e)$ | | $B, E$ | $P(a \mid B, E)$ | | $A$ | $P(j \mid A)$ | $P(m \mid A)$ |
|---:|---:|---|---|---:|---|---|---:|---:|
| 0.001 | 0.002 | | yes, yes | 0.95 | | yes | 0.90 | 0.70 |
| | | | yes, no | 0.94 | | no | 0.05 | 0.01 |
| | | | no, yes | 0.29 | | | | |
| | | | no, no | 0.001 | | | | |

A small letter means yes. These are 10 numbers, and the table of all the worlds would need 31. The probability that both
neighbours call and the alarm rang without a burglar or an earthquake is

$$
P(j, m, a, \lnot b, \lnot e) = 0.90 \cdot 0.70 \cdot 0.001 \cdot 0.999 \cdot 0.998 = 0.000628.
$$

### Cost

With $n$ variables of $d$ states and at most $k$ parents each, the tables have at most $`n\, d^{k+1}`$ numbers instead of
$d^n$. The saving comes only from the arrows that are **not** there.

## Conditional independence

A missing arrow is a promise: given its parents, a variable does not depend on anything that is not below it. John does not
look at Mary before calling. He depends on the burglar only through the alarm.

Follow a **trail**, a path that ignores the direction of the arrows, and look at each variable in its middle:

| Shape | Example | Open when |
|---|---|---|
| chain $A \to M \to B$ | Burglary → Alarm → JohnCalls | $M$ is not observed |
| fork $A \leftarrow M \to B$ | JohnCalls ← Alarm → MaryCalls | $M$ is not observed |
| collider $A \to M \leftarrow B$ | Burglary → Alarm ← Earthquake | $M$, or something below it, **is** observed |

When every trail between two variables is closed somewhere, they are **d-separated**, and then they are independent given
what was observed, whatever the numbers in the tables are. When some trail is open they may depend on each other, and with
nearly all tables they do.

### Worked example: explaining away

The collider is the strange one. Burglars and earthquakes know nothing of each other, and $P(b) = 0.001$ with or without an
earthquake. Once the alarm rings, something must explain it: $P(b \mid a) = 0.3736$. If the radio then says that there was an
earthquake, the alarm is already explained, and $P(b \mid a, e) = 0.0033$. Two independent causes became dependent because
their common effect was seen. A call from John has the same effect, weaker, because it is below the alarm.

### The Markov blanket

The parents of a variable, its children and the other parents of its children close every trail that leaves it. Given this
**Markov blanket**, nothing else in the network matters to the variable. For Burglary it is Earthquake and Alarm.

### How it works

A search goes through pairs (variable, direction of arrival). Arriving from a child, every neighbour is open unless the
variable is observed. Arriving from a parent, the children are open unless the variable is observed, and the other parents
are open if it, or something below it, is. Each arrow is crossed at most once in each direction, so it is linear in the size
of the network. Listing the trails one by one, as the definition says, can be exponential. The tests compare both on random
networks, and both with the numbers.

## Inference by enumeration

The question is $P(X \mid \mathbf{e})$: the distribution of one variable given the observed ones. With $\mathbf{h}$ for the
hidden variables, which are neither asked nor observed,

$$
P(X \mid \mathbf{e}) = \frac{P(X, \mathbf{e})}{P(\mathbf{e})}, \qquad
P(X, \mathbf{e}) = \sum_{\mathbf{h}} P(X, \mathbf{e}, \mathbf{h}) .
$$

Enumeration does just that. It goes through the variables with parents first, multiplies by one number when the variable is
known and adds over its states when it is hidden. The divisor is the sum of the results, so it needs no work of its own. When
that sum is 0 the evidence cannot happen, and there is no answer to give.

### Worked example

Both neighbours call. The hidden variables are the earthquake and the alarm:

```math
P(b, j, m) = P(b) \sum_{e} P(e) \sum_{a} P(a \mid b, e)\, P(j \mid a)\, P(m \mid a).
```

With a burglar this is $0.001 \cdot 0.592243 = 0.000592243$, and without one $0.999 \cdot 0.00149335 = 0.00149186$. They add
up to $P(j, m) = 0.0020841$, so $P(b \mid j, m) = 0.000592243 / 0.0020841 = 0.2842$. Two calls, and it is still more
probable that there is no burglar: false alarms are rare, and burglars are rarer.

### Cost

Every combination of the hidden variables is visited: $O(d^{h})$ time for $h$ of them, and $O(n)$ space.

## Variable elimination

Enumeration computes the same products again and again: $`P(j \mid a)\, P(m \mid a)`$ does not depend on the earthquake, and it
is multiplied once for each of its states. Variable elimination computes each piece once and keeps it.

### How it works

A **factor** is a table of numbers over some variables. Each conditional table is a factor, with the observed variables fixed.
Then, for each hidden variable $H$ in some order:

1. multiply all the factors that mention $H$ into one;
2. add over the states of $H$, which leaves a factor without it;
3. put that factor back with the others.

In the end the factors mention only $X$. Their product, divided by its sum, is the answer, and the sum is $P(\mathbf{e})$. A
variable that is not above the question or the evidence adds up to 1, and it is left aside from the start.

### Worked example

The same question, from `python -m bayesnet steps`. First the earthquake:

```math
f_1(B, A) = \sum_{E} P(E)\, P(A \mid B, E), \qquad f_1(b, a) = 0.002 \cdot 0.95 + 0.998 \cdot 0.94 = 0.94002 .
```

The other three numbers are $f_1(b, \lnot a) = 0.05998$, $f_1(\lnot b, a) = 0.001578$ and $f_1(\lnot b, \lnot a) = 0.998422$.
Then the alarm, with the two calls fixed:

$$
f_2(b) = 0.90 \cdot 0.70 \cdot 0.94002 + 0.05 \cdot 0.01 \cdot 0.05998 = 0.592243,
$$

and $f_2(\lnot b) = 0.00149335$. What is left is $`P(B)\, f_2(B)`$, the two products of the previous section. It took 18
multiplications, and enumeration takes 30. On a network with 13 variables they are 170 and 19,566.

### The order

The answer is the same in every order, and the cost is not. Everybody in an office whispers by the coffee machine, and a
secret of the boss is the only thing that ties them:

```mermaid
flowchart TD
    Secret(Secret) --> Heard01(Heard01)
    Secret --> Heard02(Heard02)
    Secret --> Heard03(Heard03)
    Heard01 --> Whispers01[[Whispers01]]
    Heard02 --> Whispers02[[Whispers02]]
    Heard03 --> Whispers03[[Whispers03]]
```

What did the first colleague hear? Eliminating the secret first multiplies all the tables that mention it, and the result has
one cell for each combination of what everybody heard. Eliminating the secret last leaves a factor over the secret alone for
each colleague. With $c$ colleagues, the largest product has $2^{c+1}$ numbers or 4:

| Colleagues | Secret first: largest product | multiplications | Secret last: largest product | multiplications |
|---:|---:|---:|---:|---:|
| 4 | 32 | 92 | 4 | 32 |
| 8 | 512 | 1,532 | 4 | 64 |
| 16 | 131,072 | 393,212 | 4 | 128 |

Finding the best order is NP-hard. A greedy rule does well: eliminate next the variable that costs least now, by the number of
its neighbours (**min-neighbours**), by the size of the factor that it creates (**min-size**), or by how many pairs of
variables would meet for the first time (**min-fill**). The cost of an order can be known before any multiplication, only with
the names of the variables in each factor.

### Cost

$`O(n\, d^{w+1})`$, where $w$ is the number of variables in the largest factor that the order creates. In a network where
at most one trail joins any two variables, a good order keeps $w$ as small as the largest number of parents. In general,
exact inference is NP-hard, whatever the algorithm is, and some networks need a huge factor in every order. The next
sections are for them.

## Drawing worlds

It is easy to draw a random world from a network: take the variables with parents first, and draw each one from the row of
its table that the parents chose. The share of the worlds where something happens is an estimate of its probability. The
difficulty is the evidence.

### Rejection sampling

Draw worlds as if nothing was known, throw away the ones that disagree with the evidence, and count among the rest. The kept
worlds have exactly the distribution $P(\cdot \mid \mathbf{e})$. With $n$ draws, $n P(\mathbf{e})$ are kept on average, so the
standard error of an estimate of $p$ is

```math
\sqrt{\frac{p\,(1 - p)}{n\, P(\mathbf{e})}} .
```

Both neighbours call in 2 worlds out of 1,000. Of 20,000 worlds about 42 are kept, and the error is 0.0699.

### Likelihood weighting

Never draw an observed variable. Fix it, and multiply the weight of the world by the probability of what was observed, given
the parents that came out:

$$
w = \prod_{i \in \mathbf{e}} P\big(e_i \mid \text{parents}(E_i)\big), \qquad
P(x \mid \mathbf{e}) \approx \frac{\sum_{\text{worlds with } x} w}{\sum_{\text{worlds}} w} .
$$

It works because a world is drawn with the product of the other tables, and times $w$ this is its joint probability. No
world is wasted, but they do not all count the same. With both calls, a world where the alarm rang weighs
$0.90 \cdot 0.70 = 0.63$ and one where it did not weighs $0.05 \cdot 0.01 = 0.0005$. The alarm rings in 1 world out of 400, so
20,000 worlds are worth about as much as 73 good ones, and the error is 0.0528. The evidence influences only the variables
below it: when it is at the bottom, the rest is drawn as if it was not there.

### Gibbs sampling

Start from any world that agrees with the evidence. Then take one hidden variable at a time and draw it again given
**all** the others, for many rounds. Only the Markov blanket matters, so the distribution is a product of a few numbers:

$$
P(x_i \mid \text{all the others}) \propto P\big(x_i \mid \text{parents}(X_i)\big)
\prod_{C \in \text{children}(X_i)} P\big(c \mid \text{parents}(C)\big).
$$

With the alarm ringing and no earthquake, the two weights of the burglar are $0.001 \cdot 0.94 = 0.00094$ and
$0.999 \cdot 0.001 = 0.000999$, so the next state is a burglar with probability $0.4848$.

The worlds form a Markov chain, and each update leaves $P(\cdot \mid \mathbf{e})$ as it is. Why, and how the diagnostics
R-hat and effective sample size work, is in [Markov chain Monte Carlo](../../self-study/notes/markov-chain-monte-carlo.md). On
the alarm, 20,000 consecutive worlds are worth 12,010 independent ones, and the error is 0.0041. The evidence influences every
variable, wherever it is.

### Where Gibbs sampling gets stuck

A corridor lamp has a switch at each end, and it is on when the switches disagree. The lamp is on. The possible worlds are
(up, down) and (down, up), and the first has probability

$$
P(\text{up} \mid \text{on}) = \frac{0.7 \cdot 0.6}{0.7 \cdot 0.6 + 0.3 \cdot 0.4} = \frac79 .
$$

Gibbs sampling changes one switch at a time, and either switch alone would turn the lamp off. A chain stays forever in the
world where it starts. Its updates leave the right distribution as it is, and yet it never finds it, because it cannot go from
one **island** of worlds to the other. This needs a 0 in some table. A very small number is nearly as bad. With a bad contact
that makes the lamp disobey now and then, 20,000 draws are worth:

| Share of disobedience | Effective draws | Drawing both switches together |
|---:|---:|---:|
| 0.1 | 5,156 | 20,000 |
| 0.01 | 496 | 20,000 |
| 0.001 | 49 | 20,000 |
| 0.0001 | 5 | 20,000 |

Three things help:

- several chains that start far apart. When they sit on different islands they disagree, and R-hat is infinite. When all of
  them start on the same one, R-hat is 1 and the answer is wrong: the diagnostics only see the chains;
- looking for the islands in the tables, which is possible when the worlds are few. Two worlds are joined when they differ in
  one variable and both can happen;
- drawing variables that depend strongly on each other **together**, as one block. With both switches in a block there is one
  island.

### How the error shrinks

Each of the three errors is a constant over $\sqrt n$. For one more digit, a hundred times the samples. The samplers differ in
the constant, and which one is better depends on the question:

| Question | Rejection | Weighting | Gibbs |
|---|---:|---:|---:|
| `alarm`: a burglar, given both calls | 0.0699 | 0.0528 | 0.0041 |
| `cat`: the mood of the cat, given the rug and the memo | 0.0105 | 0.0057 | 0.0057 |
| `lamp`: the switch upstairs, given the light | 0.0040 | 0.0040 | $\infty$ |

These are the standard errors for 20,000 samples. They were not measured: on a network this small they are sums over the
worlds, and for Gibbs sampling they come from the transition matrix of one round, with the formula of
[Markov chains](../../self-study/notes/markov-chains.md). The tests measure the errors of 400 runs against them.

### In the code

`bayesnet/sampling.py`, `forward_samples`, for all the worlds at once:

```python
rows = one.table[tuple(worlds[:, place[p]] for p in one.parents)]
if one.name in evidence:
    weights += np.log(rows[:, evidence[one.name]])
else:
    worlds[:, k] = pick(rows, rng)
```

The weights are kept as logarithms, because the product of thousands of observations is smaller than the smallest double.

## Common mistakes

- **Reading an arrow as a cause.** The arrows say which tables multiply. Burglary → Alarm and Alarm → Burglary can represent the
  same distribution, with different tables. The causal direction usually needs fewer arrows.
- **Believing that a closed collider is always closed.** Observing something far below it opens it.
- **Repairing a row that does not add up to 1 by dividing it.** The mistake may be in any of its numbers. The program refuses the
  row and says which one it is.
- **Counting the draws of likelihood weighting as if they were equal.** 20,000 draws with an effective size of 91 are 91 draws.
- **Trusting one chain.** A stuck chain looks calm.
- **Concluding that the evidence is impossible because no sample agreed with it.** Only an exact method can tell impossible from
  rare.

## Check yourself

1. In the alarm, are JohnCalls and MaryCalls independent? And given Alarm? And given Burglary? Check with
   `python -m bayesnet separated alarm JohnCalls MaryCalls --given Burglary`.
2. Eliminate Alarm before Earthquake by hand in the worked example. How many multiplications does it take? Compare with
   `python -m bayesnet steps --order backward`.
3. Ask `alarm` for JohnCalls given Burglary=yes, with `python -m bayesnet query alarm JohnCalls --given Burglary=yes`. Why is
   likelihood weighting now as good as it can be?
4. The moth of `lamp` dances when the light is on, and sometimes when it is off. If only the moth is observed, how many islands
   are there? Check with `python -m bayesnet query lamp Upstairs --given Moth=dancing`, and find the blocks that join them.

## References

- RUSSELL, S.; NORVIG, P. Artificial intelligence: a modern approach. 3. ed. Prentice Hall, 2010. Chapter 14: the alarm
  network, enumeration, variable elimination and the three samplers.
- KOLLER, D.; FRIEDMAN, N. Probabilistic graphical models: principles and techniques. MIT Press, 2009. Read it for d-separation,
  for the orders of elimination and for the theory of the samplers.
- DECHTER, R. Bucket elimination: a unifying framework for reasoning. Artificial Intelligence, 113(1-2), 41-85, 1999. Variable
  elimination and its cost.
- COOPER, G. F. The computational complexity of probabilistic inference using Bayesian belief networks. Artificial
  Intelligence, 42(2-3), 393-405, 1990. Why exact inference is NP-hard.
- GEIGER, D.; VERMA, T.; PEARL, J. Identifying independence in Bayesian networks. Networks, 20(5), 507-534, 1990. D-separation in
  linear time.
- FUNG, R.; CHANG, K.-C. Weighing and integrating evidence for stochastic simulation in Bayesian networks. Uncertainty in
  Artificial Intelligence, 209-219, 1990. Likelihood weighting.
- SHACHTER, R. D.; PEOT, M. A. Simulation approaches to general probabilistic inference on belief networks. Uncertainty in
  Artificial Intelligence, 221-231, 1990. A family of samplers that draw with parents first, and ways to reduce their variance.
- PEARL, J. Evidential reasoning using stochastic simulation of causal models. Artificial Intelligence, 32(2), 245-257, 1987.
  Drawing each variable again given its blanket.

Where and when each entry was checked is in the
[artificial intelligence references](../../docs/references/artificial-intelligence.md).
