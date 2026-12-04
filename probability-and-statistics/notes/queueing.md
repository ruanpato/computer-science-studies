**English** · [Português](queueing.pt-BR.md)

# Queues and discrete-event simulation

People arrive, wait, are served and leave. The arrivals and the services have some luck in them, and that luck makes a line even
where there are enough counters. This note has two ways to find out how long the line is: to simulate it, event by event, and to
compute it. Each one checks the other, and the last part is about what goes wrong when a simulation is read without care.

**Before reading:** the exponential distribution and the standard error, in [Distributions, the central limit theorem and Monte
Carlo](monte-carlo-simulation.md), and what an interval promises, in [Confidence intervals and tests](intervals-and-tests.md). The
Poisson process is in [Markov chains](../../self-study/notes/markov-chains.md).
**In this repository:** [queue-simulation](../queue-simulation/README.md) computes every number below. The line of processes in
front of a CPU is in [CPU scheduling](../../operating-systems/notes/cpu-scheduling.md).

## The model

The Department of Lost Umbrellas has one line and $c$ counters. Whoever is at the front goes to the first counter that is free.
Three numbers describe it:

- $\lambda$, the arrivals per minute. The gaps between them are independent and exponential, with mean $1/\lambda$;
- $\mu$, the customers per minute that one counter serves when it never stops. A service takes $1/\mu$ on average;
- $c$, the counters.

Kendall's notation says the same in letters. In **M/M/c** the first M stands for the gaps, the second one for the services, and
both are exponential, or *memoryless*. **M/D/1** has services that always take the same time, and **M/G/1** has any services at
all.

The **load** is $\rho = \lambda / (c\mu)$, the work that arrives over the work that the counters can do. Below 1 the line grows
and shrinks, and its averages settle: that is the **steady state**. From 1 on they do not, and the line grows without end.

Four averages describe the steady state: $W_q$, the wait in the line, and $W$, the time from the door to the door; $L_q$, the
customers in the line, and $L$, all of those inside.

## The event loop

Nothing happens between two events, so there is no reason to look at the clock there. A **discrete-event simulation** keeps the
**event list**, the future events that are already known, and jumps from one to the next:

```text
schedule the first arrival
while the event list is not empty:
    take the event with the smallest time, and move the clock to it
    if it is an arrival:
        if a counter is free, start the service and schedule its departure
        else join the line
        schedule the next arrival
    if it is a departure:
        if somebody is in the line, start that service and schedule its departure
        else the counter is free
```

```mermaid
flowchart LR
    L[(event list)] -->|the smallest time| C[move the clock]
    C --> A{what is it?}
    A -->|arrival| B[counter or line]
    A -->|departure| D[next customer, or a free counter]
    B -->|the next arrival, and maybe a departure| L
    D -->|maybe a departure| L
```

The list is a heap, so that adding an event and taking the first one cost $O(\log n)$. With $c$ counters there are never more than
$c + 1$ events in it: one departure for each busy counter, and the next arrival.

### Worked example

Two counters and six customers, who arrive at the minutes 0, 1, 2, 3, 8 and 8, and need 5, 4, 3, 1, 2 and 2 minutes. A3 is the
arrival of customer 3, and D3 is the departure.

| Clock | Event | Busy | In line | Event list after it |
|---:|---|---:|---:|---|
| 0 | A1 | 1 | 0 | 1 A2, 5 D1 |
| 1 | A2 | 2 | 0 | 2 A3, 5 D1, 5 D2 |
| 2 | A3 | 2 | 1 | 3 A4, 5 D1, 5 D2 |
| 3 | A4 | 2 | 2 | 5 D1, 5 D2, 8 A5 |
| 5 | D1 | 2 | 1 | 5 D2, 8 D3, 8 A5 |
| 5 | D2 | 2 | 0 | 6 D4, 8 D3, 8 A5 |
| 6 | D4 | 1 | 0 | 8 D3, 8 A5 |
| 8 | D3 | 0 | 0 | 8 A5 |
| 8 | A5 | 1 | 0 | 8 A6, 10 D5 |
| 8 | A6 | 2 | 0 | 10 D5, 10 D6 |
| 10 | D5 | 1 | 0 | 10 D6 |
| 10 | D6 | 0 | 0 | (empty) |

Several things happen at the minute 8, and a tie needs a rule, or the result depends on the machine. Here the departures go first.
The customers 5 and 6 find the counters free, and nobody waits for a counter that is becoming free at that instant.

### Two accounts

The waits are 0, 0, 3, 2, 0 and 0 minutes, on average $5/6$. That is the account of the **customers**.

The **clock** keeps another one. There was one customer inside for 3 minutes, two for 4, three for 1 and four for 2. Two counters
serve two at a time, so the line had on average $(1 \cdot 1 + 2 \cdot 2)/10 = 0.5$ customers, and the counters worked
$(3 \cdot 0.5 + 4 + 1 + 2)/10 = 0.85$ of their time.

The two accounts add up the same 5 minutes. Each minute that a customer spends in the line is a minute in which the clock counts
that customer. With $n$ customers in a time $T$, the sum is $n W_q$ for one and $T L_q$ for the other, and $n/T$ is the rate
$\lambda$:

```math
L_q = \lambda W_q, \qquad L = \lambda W .
```

This is **Little's law**. It asks nothing of the distributions, of the order of the line or of the number of counters. From an
empty room to an empty room it holds for each run, exactly, and in a long run whatever is left at the ends stops counting. In the
program the two accounts are separate code, and the tests compare them.

### In the code

`queueing/engine.py` has the loop in three short methods, `step`, `_arrive` and `_depart`. The rule for ties is the order of the
fields of `Event`, in `queueing/events.py`. `python -m queueing events` prints the table above for random customers, and `watch`
draws them.

## One counter: M/M/1

### The formula

While there are $n$ customers inside, an arrival takes the room to $n + 1$ at the rate $\lambda$, and a departure takes it back at
the rate $\mu$. In the steady state, the passages from $n$ to $n + 1$ are as many as the ones back. If $p_n$ is the share of the
time with $n$ inside, $\lambda p_n = \mu p_{n+1}$, so each share is $\rho$ times the one before. They add up to 1, and

```math
p_n = (1 - \rho) \rho^n .
```

The room is empty a share $1 - \rho$ of the time, and the counter works the share $\rho$. The mean of this distribution, and
Little's law, give the rest:

```math
L = \frac{\rho}{1 - \rho}, \qquad W = \frac{1}{\mu - \lambda}, \qquad W_q = W - \frac{1}{\mu} = \frac{\rho}{\mu - \lambda}, \qquad L_q = \lambda W_q .
```

### Worked example

With 0.8 arrivals per minute and services of one minute, $\rho = 0.8$, $L = 4$, $W = 5$ minutes, $W_q = 4$ minutes and
$L_q = 3.2$. The counter rests 20% of the time, and the customers still wait four services on average. The free minutes come when
nobody is there to use them.

The price of each bit of load grows with the load. From 0.5 to 0.8 the wait goes from 1 to 4 minutes, and from 0.8 to 0.9 it goes
to 9:

```mermaid
xychart-beta
    title "M/M/1: waiting time, 20 runs and the formula"
    x-axis "load" ["0.1", "0.2", "0.3", "0.4", "0.5", "0.6", "0.7", "0.8", "0.9"]
    y-axis "services"
    bar [0.11, 0.25, 0.43, 0.68, 1.02, 1.52, 2.35, 4.09, 9.12]
    line [0.11, 0.25, 0.43, 0.67, 1.00, 1.50, 2.33, 4.00, 9.00]
```

The bars are the simulation and the line is the formula.

## More counters: M/M/c

### The formula

With $n$ customers inside and $c$ counters, $\min(n, c)$ of them are being served, and departures come at the rate
$\min(n, c) \cdot \mu$. The balance is the same, with this rate in the place of $\mu$. The important number is the share of the
customers who have to wait, the **Erlang C formula**. With the offered load $a = \lambda / \mu$:

```math
C = \frac{\dfrac{a^c}{c!} \dfrac{1}{1 - \rho}}{\displaystyle\sum_{k=0}^{c-1} \frac{a^k}{k!} + \frac{a^c}{c!} \frac{1}{1 - \rho}}, \qquad W_q = \frac{C}{c\mu - \lambda} .
```

Whoever waits sees all the counters busy. They become free at the rate $c\mu$, against the $\lambda$ of the arrivals, and that
gives an exponential wait with mean $1/(c\mu - \lambda)$. So $P(\text{wait} > t) = C e^{-(c\mu - \lambda) t}$.

### Without overflowing

With 200 counters and $a = 180$, $a^c$ has 452 digits, and a floating-point number stops near $10^{308}$. The way out goes through
another formula, the **Erlang B**: the share of the customers who are lost when there is no line, and whoever finds the counters
busy goes away. It has a recurrence whose results are all from 0 to 1, with no subtraction in it:

```math
B_0 = 1, \qquad B_k = \frac{a B_{k-1}}{k + a B_{k-1}}, \qquad C = \frac{B_c}{1 - \rho (1 - B_c)} .
```

### Worked example

On a rainy day 2.4 people arrive per minute, and a service still takes one minute. With three counters, $a = 2.4$ and
$\rho = 0.8$:

```math
B_1 = \frac{2.4}{3.4} = 0.7059, \qquad B_2 = \frac{1.6941}{3.6941} = 0.4586, \qquad B_3 = \frac{1.1007}{4.1007} = 0.2684 .
```

Then $C = 0.2684 / (1 - 0.8 \cdot 0.7316) = 0.6472$, and $W_q = 0.6472 / 0.6 = 1.0787$ minutes. With a fourth counter it would be
0.1794, and with two it would have no limit.

Compare the three counters with three rooms, each with one counter, its own line and a third of the people. The load is the same
0.8, but in each room the wait is 4 minutes. In one line nobody waits while a counter is free, and in three lines that happens all
the time.

```mermaid
xychart-beta
    title "Waiting time with 1, 2 and 5 servers"
    x-axis "load of each server" ["0.1", "0.2", "0.3", "0.4", "0.5", "0.6", "0.7", "0.8", "0.9"]
    y-axis "services"
    line [0.11, 0.25, 0.43, 0.67, 1.00, 1.50, 2.33, 4.00, 9.00]
    line [0.01, 0.04, 0.10, 0.19, 0.33, 0.56, 0.96, 1.78, 4.26]
    line [0.00, 0.00, 0.01, 0.02, 0.05, 0.12, 0.25, 0.55, 1.52]
```

The upper line has one server, and the lower one has five.

## Other services: M/G/1

### The formula

With one counter, the mean wait needs only the mean and the variance of the services, whatever their distribution. A customer who
arrives waits for two things: the services of those in the line, $L_q$ of them, and what is left of the service at the counter.

Poisson arrivals see the averages of the time, so the customer finds $L_q$ people in the line and a busy counter with probability
$\rho$. What is left of a service found in the middle is $\mathrm{E}[S^2] / (2 \mathrm{E}[S])$ on average, and not half a service:
an arrival is more likely to fall in a long one. Then

```math
W_q = L_q\, \mathrm{E}[S] + \rho\, \frac{\mathrm{E}[S^2]}{2\, \mathrm{E}[S]}
\quad\text{and}\quad L_q = \lambda W_q
\quad\text{give}\quad
W_q = \frac{\lambda\, \mathrm{E}[S^2]}{2 (1 - \rho)} = \frac{1 + v}{2} \cdot \frac{\rho}{1 - \rho}\, \mathrm{E}[S] .
```

This is the **Pollaczek-Khinchine formula**. The $v$ is the squared coefficient of variation, the variance of the services over
the square of their mean.

### Worked example

With a load of 0.8 and services of one minute on average, only the luck in them changes:

| Queue | Services | $v$ | $W_q$ |
|---|---|---:|---:|
| M/D/1 | all of one minute | 0 | 2 |
| M/E4/1 | four exponential stages | 0.25 | 2.5 |
| M/M/1 | exponential | 1 | 4 |
| M/H2/1 | many quick ones and a few very long ones | 4 | 10 |

A machine that always takes one minute cuts the wait in half, without being faster. The other half comes from the luck in the
arrivals.

## What is wrong with the average of the waits

It seems simple: simulate 40,000 customers and take the average of their waits, with $\pm 1.96 s / \sqrt n$ around it. That
interval is wrong for two reasons, and neither shows in the number.

### The room opens empty

The first customer never waits, and the next ones find a short line. The exact mean number inside, minute by minute, for a load of
0.8:

```mermaid
xychart-beta
    title "M/M/1 at a load of 0.8, from empty"
    x-axis "minute" ["50", "100", "150", "200", "250", "300", "350", "400", "450", "500"]
    y-axis "mean number inside"
    line [3.41, 3.79, 3.92, 3.96, 3.98, 3.99, 4.00, 4.00, 4.00, 4.00]
    line [4.00, 4.00, 4.00, 4.00, 4.00, 4.00, 4.00, 4.00, 4.00, 4.00]
```

More runs do not help: each one starts with the same mistake. The cure is to throw away the **warm-up**. Its length has to follow
from the queue, because a busy one forgets slowly. For M/M/1 the memory fades by a factor $e$ in about one **relaxation time**,
$1/(\sqrt\mu - \sqrt\lambda)^2$. That is 90 services at a load of 0.8, 380 at 0.9 and 39,800 at 0.99.

The rule of the program is five times the sum of a service and a relaxation time, with $c\mu$ in the place of $\mu$, and the
relaxation time multiplied by $(1 + v)/2$. At a load of 0.8 that is 454 minutes, after which the mean is at 99.98% of its place.
The exact means above, which come from the Markov chain and not from the simulation, check the rule for 1 to 30 counters and loads
from 0.3 to 0.95.

From a load of 1 on there is nothing to wait for. At 1.1 the room gets one more customer every 10 minutes, and at exactly 1 the
mean number inside grows like $2\sqrt{\lambda t/\pi}$, without any limit. The program refuses to look for an average there.

### Neighbours wait alike

If somebody waits an hour, the next one waits about an hour too. A thousand neighbouring waits are nothing like a thousand
independent numbers. For M/M/1, in units of the service time, the variance of one wait and the one that counts in the average of
many are

```math
\sigma^2 = \frac{\rho (2 - \rho)}{(1 - \rho)^2}, \qquad n \mathrm{Var}(\bar W_n) \to \frac{\rho (2 + 5\rho - 4\rho^2 + \rho^3)}{(1 - \rho)^4} .
```

At a load of 0.8 they are 24 and 1,976. A wait is worth $1/82$ of an independent one, the standard error is 9 times too small, and
the interval that promised 95% holds the mean 17% of the times.

The cure is to have observations that are really independent. With **independent replications** the program runs the queue 20
times, with other random numbers each time. Each run gives one number, its average after the warm-up, and the 20 numbers go into a
t interval. The other way is one long run cut into 20 **batches**, each one so long that its neighbours hardly matter.

### Worked example

A thousand experiments with 40,000 customers each, at a load of 0.8, where the mean wait is 4. Each recipe gets the same
customers, and all of them promise 95% (`python -m queueing mistakes`):

| Recipe | Mean of the centres | Half width | Holds the mean |
|---|---:|---:|---:|
| one run, each wait as independent | 3.9842 | 0.04766 | 18.40% |
| 200 short runs, from empty | 3.4989 | 0.30012 | 12.50% |
| 20 runs, from empty | 3.9372 | 0.43463 | 91.10% |
| 20 runs, after a warm-up | 3.9873 | 0.48528 | 92.30% |
| one run, a warm-up, 20 batches | 3.9872 | 0.44604 | 93.20% |

The first interval is in the right place and is ten times too narrow. The second one has a fair width around a wrong place. The
third one is better only because its runs are longer. The last two are right, and still below 95%: 2,000 customers are few for
this load, and the averages of such short runs lean to one side. With 20,000 customers in each run it is 94.60% (`coverage`).

### How long is long enough

The variance of a time average can be computed for this chain, without simulating. For the number inside M/M/1 it is close to
$v_L / T$ in a long time $T$, with $v_L = 2\rho(1 + \rho) / (\mu (1 - \rho)^4)$. The customers that an interval within 5% of $L$
takes grow like $1/(1 - \rho)^2$:

| Load | $L$ | Customers of the warm-up | Customers for ±5% |
|---:|---:|---:|---:|
| 0.5 | 1 | 32 | 18,440 |
| 0.8 | 4 | 363 | 138,293 |
| 0.9 | 9 | 1,714 | 583,902 |
| 0.95 | 19 | 7,414 | 2,397,071 |
| 0.99 | 99 | 197,014 | 61,156,025 |

Near 1 a simulation that looks long says almost nothing. A formula, where there is one, says it at once. The simulation is for the
queues without one, and the ones with a formula are where it is tested.

## The line in front of a CPU

Processes that wait for a CPU are customers of one server, their bursts are the service times, and *first come, first served* is
the order of the line. The program reads the files of the CPU scheduler and gives the same times. The other policies of [CPU
scheduling](../../operating-systems/notes/cpu-scheduling.md) change who waits. What they cannot change, apart from the price of
the context switches, is the work that arrives, and the load with it.

## Common mistakes

- Reading a load of 90% as "10% to spare". The wait there is nine services, and at 95% it is nineteen.
- Computing $1.96 s / \sqrt n$ with neighbouring waits. The sign of it is another seed, whose result is many half widths away.
- Curing the empty beginning with more runs. The interval gets narrower around the same wrong place.
- Stopping the simulation in the middle and averaging only the customers who already left. The ones still inside tend to be the
  ones who wait longest. Here every customer that counts is followed to the end.
- Forgetting the rule for ties. With times in whole minutes they happen all the time.
- Choosing the seed whose interval holds the theory. Of right 95% intervals, one in twenty misses.

## Check yourself

1. In the worked example, the customer 3 needs 3 minutes. What changes in the table if it is 2? (D3 is at the minute 7, when both
   counters are free, and at the minute 8 there is no departure left to tie with.)
2. At a load of 0.5, how long is the wait of M/M/1, in services? And with two counters and the same load? (One, and a third.)
   Compare with `theory --arrival-rate 0.5 --servers 1` and with `theory --arrival-rate 1 --servers 2`.
3. A new machine has the same mean time and half of the variance of an exponential. By how much does the wait fall? (From
   $(1 + 1)/2$ to $(1 + 0.5)/2$: a quarter.)
4. Why does the interval of `compare --loads 0.9` have a half width four or five times the one of `--loads 0.8`, with the same
   customers? (The variance of the average has $(1 - \rho)^4$ below it: 35,901 in the place of 1,976, whose root is 4.3 times
   larger.)

## References

- CHWIF, L.; MEDINA, A. C. Modelagem e simulação de eventos discretos: teoria & aplicações. 2. ed. Autores, 2007. For simulation
  projects, from the model to the analysis of the results.
- FREITAS FILHO, P. J. Introdução à modelagem e simulação de sistemas: com aplicações em Arena. 2. ed. Visual Books, 2008. For the
  same subject, with a simulation package.
- FUJIMOTO, R. M. Parallel and distributed simulation systems. Wiley, 2000. For an event list that is spread over several
  computers.
- KENDALL, D. G. Stochastic processes occurring in the theory of queues and their analysis by the method of the imbedded Markov
  chain. The Annals of Mathematical Statistics, 24(3), 338-354, 1953. For the notation and for M/G/1.
- LITTLE, J. D. C. A proof for the queuing formula: $L = \lambda W$. Operations Research, 9(3), 383-387, 1961. For the law.
- POLLACZEK, F. Über eine Aufgabe der Wahrscheinlichkeitstheorie. I. Mathematische Zeitschrift, 32(1), 64-100, 1930. For the wait
  of M/G/1.
- MORSE, P. M. Stochastic properties of waiting lines. Journal of the Operations Research Society of America, 3(3), 255-261, 1955.
  For the time in which a line forgets.
- DALEY, D. J. The serial correlation coefficients of waiting times in a stationary single server queue. Journal of the Australian
  Mathematical Society, 8(4), 683-699, 1968. For how alike neighbouring waits are.
- WOLFF, R. W. Poisson arrivals see time averages. Operations Research, 30(2), 223-231, 1982. For the step of M/G/1 that says what
  an arrival sees.
- WHITT, W. Planning queueing simulations. Management Science, 35(11), 1341-1366, 1989. For the length of a run before making it.
- WHITT, W. Asymptotic formulas for Markov processes with applications to simulation. Operations Research, 40(2), 279-291, 1992.
  For the variance of a time average.

Where and when each entry was checked is in the [probability and statistics
references](../../docs/references/probability-and-statistics.md). Little's paper is in the [operating systems
references](../../docs/references/operating-systems.md).
