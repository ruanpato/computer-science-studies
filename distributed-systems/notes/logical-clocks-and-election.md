**English** · [Português](logical-clocks-and-election.pt-BR.md)

# Logical clocks and the election of a leader

Programs that run apart do not share a clock, and a message between them takes an unknown time. Two questions that are
easy in one program become hard: which of two things came first, and who is in charge now. This note explains what "before"
can still mean, two clocks that count events instead of seconds, and two ways of choosing a leader, with the assumption
about time that they need.

**Before reading:** what a graph and a path are
([Graphs](../../algorithms-and-data-structures/notes/graphs.md)), and why a silent process may be dead or slow
([Publish/subscribe and message delivery](publish-subscribe.md#is-it-dead-or-slow)).
**In this repository:** [the simulation of processes, clocks and elections](../logical-clocks/README.md), from which all the
examples come.

## Before, without a clock

Two computers never show exactly the same time. A message that leaves at 10:00:00.005 may arrive at 10:00:00.003, by the
clock of the receiver, and a program that trusts these numbers sees an effect before its cause.

What is certain is this: a process knows the order of what it does itself, and a message is sent before it is received. The
relation **happened before**, written $a \rightarrow b$, is made of nothing else:

- if $a$ and $b$ are events of the same process and $a$ comes first, then $a \rightarrow b$;
- if $a$ sends a message and $b$ receives it, then $a \rightarrow b$;
- if $a \rightarrow b$ and $b \rightarrow c$, then $a \rightarrow c$.

When neither $a \rightarrow b$ nor $b \rightarrow a$, the two are **concurrent**, $a \parallel b$. It does not mean that they
took place at the same moment. It means that neither can have had an influence on the other, and that no process can find
out which one was earlier.

### Worked example

An otter takes a nap and sends soup to a wombat, who says thanks to a tapir. Each arrow is one of the first two rules, and
one event happened before another when a path leads there. The numbers in the boxes come in the next sections.

```mermaid
flowchart LR
    subgraph P0["otter"]
        e0["o1 naps<br/>1<br/>1 0 0"]
        e1["o2 sends<br/>2<br/>2 0 0"]
        e0 --> e1
        e6["o3 hums<br/>3<br/>3 0 0"]
        e1 --> e6
    end
    subgraph P1["wombat"]
        e3["w1 hums<br/>1<br/>0 1 0"]
        e4["w2 receives<br/>3<br/>2 2 0"]
        e3 --> e4
        e5["w3 sends<br/>4<br/>2 3 0"]
        e4 --> e5
    end
    subgraph P2["tapir"]
        e2["t1 hums<br/>1<br/>0 0 1"]
        e7["t2 receives<br/>5<br/>2 3 2"]
        e2 --> e7
    end
    e1 -.->|"soup"| e4
    e5 -.->|"thanks"| e7
```

The nap o1 happened before t2, by way of o2, w2 and w3. The event o3 and t2 are concurrent: no path leads from one to the
other. Of the 28 pairs of events, 16 are ordered and 12 are concurrent.

### In the code

`Read` in [clock/history.go](../logical-clocks/clock/history.go) takes the relation out of the log of a run. Each event
comes after its causes in the log, so the past of an event is the past of its two direct causes, and these two.

## Lamport clocks

A Lamport clock is a number in each process, which starts at 0.

```text
before an event of its own, or a sending:  L = L + 1
a message carries the L of its sending
at the receipt of a message with the value S:  L = max(L, S) + 1
```

Each step of the relation makes the number larger, and so does each path of steps. This is the **clock condition**:

$$
a \rightarrow b \quad \Longrightarrow \quad L(a) < L(b)
$$

### Worked example

In the diagram, the first number is $L$. The wombat has $L = 1$ when the soup comes with a 2, so w2 gets
$\max(1, 2) + 1 = 3$. The tapir also has 1, and t2 gets $\max(1, 4) + 1 = 5$.

The arrow of the condition goes one way. The event o3 has 3 and t2 has 5, and they are concurrent all the same. In a run of
three processes that chat for 60 ticks (`clocks relations`), 25 of the 35 concurrent pairs have different numbers and look
ordered. What a small number does tell is a negative: if $L(a) \ge L(b)$, then $a$ did not happen before $b$.

### One order for everybody

Sort the events by $L$, and by the number of the process where $L$ is equal:

```math
a \Rightarrow b \quad \text{when} \quad L(a) < L(b), \; \text{or} \; L(a) = L(b) \; \text{and} \; P(a) < P(b)
```

No two events of one process have the same $L$, so this is a **total order**: of two events, one is always first. It has
$\rightarrow$ inside, so that no event comes before its cause. And all the processes that know the events work out the same
order, without asking each other. That is what makes it useful: if all the copies of a data structure apply the same changes
in this order, they end up equal.

In the example the order is o1, w1, t1, o2, o3, w2, w3, t2. In the time of the simulation, o2 was before t1 and w1. Nobody
in the system can tell, and nothing in it depends on that.

To *use* the order, a process has to know that no event with a smaller number is still on its way. It can wait until it has
heard something larger from every other process, which only works while all of them are up.

## Vector clocks

A Lamport clock forgets where its value came from. A vector clock keeps one number for each process: entry $i$ counts the
events of process $i$ that the present one can know about.

```text
at each event of process p:            V[p] = V[p] + 1
a message carries the V of its sending
at the receipt of a message with S:    V[i] = max(V[i], S[i]) for each i, and V[p] counts this event too
```

Vectors are compared entry by entry. $V(a) < V(b)$ when no entry of $V(a)$ is larger and at least one is smaller. Now the
arrow goes both ways:

$$
a \rightarrow b \quad \Longleftrightarrow \quad V(a) < V(b)
$$

From left to right it is the same argument as before. From right to left, let $a$ be the event number $k$ of process $p$, so
that $V(a)[p] = k$. If $V(b)[p] \ge k$, then $b$ has the $k$ from somewhere. An entry for $p$ grows only at events of $p$
itself, and travels only in messages, so a path leads from event $k$ of $p$ to $b$. This also gives a shortcut: between
events of different processes, one comparison is enough.

### Worked example

| Pair | Vectors | Comparison | Relation |
|---|---|---|---|
| o1, t2 | `1 0 0` and `2 3 2` | no entry is larger | o1 before t2 |
| o3, t2 | `3 0 0` and `2 3 2` | 3 > 2, and 0 < 3 | concurrent |
| w1, t1 | `0 1 0` and `0 0 1` | 1 > 0, and 0 < 1 | concurrent |

The vector of t2 reads: two events of the otter, three of the wombat and two of my own. So it knows about o2, and not about
o3.

**The answer before the question.** The otter asks the tapir something, and then the wombat. The message to the tapir is
slow, and the wombat tells the tapir its answer at once:

| Event | Vector (otter, tapir, wombat) |
|---|---|
| o1: the otter asks the tapir | `1 0 0` |
| o2: the otter asks the wombat | `2 0 0` |
| w2: the wombat sends its answer to the tapir | `2 0 2` |
| t1: the tapir receives the answer | `2 1 2` |
| t2: the tapir receives the question | `2 2 2` |

The question carries `1 0 0` and the answer carries `2 0 2`. The first is smaller, so the tapir knows that the question is
in the past of the answer, although it came later. A chat program that shows messages in an order of this kind never shows
an answer above its question.

### Cost

| | Lamport | Vector |
|---|---|---|
| Size of a value, with $n$ processes | one number | $n$ numbers |
| Receipt of a message | $O(1)$ | $O(n)$ |
| Comparing two events | only excludes one direction | tells the relation, $O(n)$, or $O(1)$ when the processes are known |

The $n$ numbers cannot be saved in general: there are runs for which every vector that gives the relation in this way has
to have $n$ entries.

### In the code

`Lamport`, `Vector` and `Clocks` in [clock/clock.go](../logical-clocks/clock/clock.go). The network calls `Clocks.Stamp`
for each event that a process notices, and puts the stamp of a sending into the message. The processes themselves know
nothing of clocks, so that the same clocks also work for the elections.

A clock must not go back in a crash. If it starts again from 0, a later event of a process gets a smaller number than an
earlier one. Here the clocks survive a crash, as if each value was on a disk before anybody could see it.
`TestAClockThatForgets` takes the disk away, and both conditions break.

## Choosing a leader

Some tasks are simple when one process decides: who gets a lock, in which order things are written, who takes over a job.
All of them know the numbers of all the processes, and the one with the highest number that is up should lead. The problem
is to notice that the leader is gone, and to agree on the next one, while more of them may crash.

### What the election has to assume

A process notices a crash by a silence. With no limit on how long a message takes, a silence says nothing. So both elections
here assume a limit $D$ that no message exceeds, and that a process answers at once. A question without an answer after
$2D$ then means that the other one is down.

The leader sends a sign of life, a **heartbeat**, every $H$ ticks. The last one took a tick at least and the next one takes
$D$ at most, so whoever hears nothing for $H + D$ calls an election.

### How it works: the Bully election

```text
call an election:
    ask all the processes above me (ELECTION)
    nobody answers within 2D:  I lead, and tell all those below me (COORDINATOR)
    somebody answers:          wait for a COORDINATOR until 4D after the start; if none comes, call again

at an ELECTION from below:     ANSWER; then call an election, if none of mine is running
at a COORDINATOR:              follow the sender
at the start, and after a crash:  call an election
```

The highest process has nobody to ask, so it takes the lead as soon as it starts. That gave the algorithm its name.

Why $4D$? Say that $h$ is the highest process that is up. The question reaches $h$ after $D$ at most, $h$ waits $2D$ for
answers that do not come, and its word takes another $D$. If it has not arrived by then, $h$ has crashed in the meantime.

### Worked example

Four processes with $D = 20$ and $H = 100$. The leader p4 crashes at 150, and p3 at 240, when it has just promised to take
over (`clocks election --processes 4 crash:4@150 crash:3@240`):

| Tick | What happens |
|---:|---|
| 150 | p4 crashes |
| 225 | p1 has heard nothing for 120 ticks, and asks p2, p3 and p4 |
| 229 | p2 misses the leader too, and asks p3 and p4 |
| 233 | p3 answers p1, and asks p4 |
| 240 | p3 crashes. Its answer to p1 is still on its way |
| 250 | p1 has an answer, and waits for a word from above |
| 270 | nobody has answered p2 for 41 ticks: it leads, and tells p1 |
| 284 | p1 follows p2 |

Had p2 gone down as well, p1 would have waited until tick 307, called again, and led.

### When the limit is wrong

Now the messages take up to 20 ticks, and the processes believe in a limit of 5
(`clocks election --processes 4 --limit 5 crash:4@150`):

| Tick | What happens | Who thinks that it leads |
|---:|---|---|
| 150 | p4 crashes | |
| 213 to 222 | p3, p2 and p1 call elections, one after the other | |
| 224 | p3 waited 11 ticks for p4, which is down, and leads | p3 |
| 228 | p2 waited 11 ticks for p3. Its question is still on its way | p3, p2 |
| 233 | p1 waited 11 ticks for p2 and p3 | p3, p2, p1 |
| 238 | the word of p3 arrives | p3 |

Three leaders at once, and no process did anything wrong by its own rules. A longer limit makes this rare, and makes every
election slower. If messages may take any time, no limit is right, and then no algorithm can *guarantee* to decide: a
famous result says so for agreement among processes of which one may crash.

A **split network** is the extreme case, in which the messages between two groups never arrive. Each group elects the
highest of its own (`clocks election split:1,2,3/4,5@150 heal@500`), and both leaders stay until the network is whole. No
timeout helps. Systems that must never have two leaders count votes: only a group with more than half of *all* the
processes may elect, and there cannot be two such groups. The price is that the smaller side stands still.

There is a short overlap even when the limit is right. When a higher process comes back, it leads at once, and the old
leader hears of it up to $D$ later. Bully promises who leads in the end, and not that there is never more than one.

### How it works: the election on a ring

The processes stand in a ring, and each one writes only to the next.

```text
call an election:   send my number to the next process
at a number above mine:     pass it on
at a number below mine:     send mine instead, if I have not yet sent one as high
at my own number:           it has gone all the way round, so I am the highest: I lead, and a COORDINATOR goes round
```

In the plain form a single crash breaks the ring. Here each message is acknowledged, and after $2D$ without an
acknowledgement the sender tries the one after the next. A process that calls an election and hears no result calls again
after a time that is enough for three laps.

### How many messages

The highest of $n$ processes is down and the lowest one notices it. In the Bully election, process $i$ asks the $n - i$
above it. Each question to a process that is up is answered, and the winner tells the others:

```math
\underbrace{\frac{n(n-1)}{2}}_{\text{questions}} + \underbrace{\frac{(n-1)(n-2)}{2}}_{\text{answers}} + \underbrace{(n-2)}_{\text{result}} = (n-1)^2 + n - 2
```

On the ring, with the numbers in order, it takes $n - 2$ steps to the winner, $n - 1$ for its number to come round and $n - 1$
for the result. Each step has its acknowledgement, and two messages go to the process that is down: $6n - 6$ in all.

| Processes | Bully, messages | Bully, ticks | Ring, messages | Ring, ticks |
|---:|---:|---:|---:|---:|
| 4 | 11 | 66 | 18 | 157 |
| 16 | 239 | 72 | 90 | 659 |
| 64 | 4031 | 72 | 378 | 2522 |

Bully asks all at the same time, and takes about $3D$ however many there are. The ring is slow, and sparing. Where the process
just below the old leader notices first, Bully needs only $n - 1$ messages.

### In the code

[election/bully.go](../logical-clocks/election/bully.go), [election/ring.go](../logical-clocks/election/ring.go), and what
they share, the heartbeats, in [election/election.go](../logical-clocks/election/election.go). `Judge` in
[election/judge.go](../logical-clocks/election/judge.go) looks at a run from outside: who should lead, who thinks that it
does, and for how long there were two.

## Common mistakes

- **Reading "concurrent" as "at the same time".** Two concurrent events may be hours apart.
- **Reading $L(a) < L(b)$ as "$`a`$ happened before $b$".** It only excludes the opposite.
- **Adding one before taking the maximum.** $\max(L + 1, S)$ gives a receipt the same number as its sending when $S > L$.
- **Forgetting that the receipt is an event.** A vector that only takes the maximum does not count it, and a receipt with
  nothing new looks like the event before it.
- **Keeping the clock only in memory.** After a crash it goes back.
- **A timeout of exactly $2D$.** The answer may come in that tick. Whether the timer or the message is first is then chance.
- **Waiting for ever for the one that answered.** It may crash between its answer and its victory. The wait needs an end too,
  after which the process calls again.
- **Letting a token go round for ever.** On a ring, the number of a process that went down never meets its owner again. Here
  each token has a random number, and a process acts on it once.
- **Testing an election only with one crash.** The mistakes are in a crash during the election, two at once, and a process
  that comes back while the others are choosing.

## Check yourself

1. In the diagram, which events happened before w2? Read them out of its vector, and check with the paths.
2. Give a run of two processes with a receipt whose Lamport value is larger by more than 1 than that of the event before it.
3. Five processes, and the messages take from 5 to 20 ticks. In `clocks election --limit 20 crash:5@150`, why does the election
   start up to 140 ticks after the crash? Try `--heartbeat 20`. What does it cost?
4. How many messages does Bully take with 10 processes when the lowest one notices? And the ring? `clocks messages
   --processes 10` has the answers.
5. Seven processes split into groups of three and four. Which group may elect a leader if it takes more than half of all?
   And with six processes, in two groups of three?

## References

Where each entry was checked is in the [distributed systems references](../../docs/references/distributed-systems.md).

- LAMPORT, L. Time, clocks, and the ordering of events in a distributed system. Communications of the ACM, 21(7), 1978. The
  relation, the clock and the total order, with a lock as an example.
- FIDGE, C. Logical time in distributed computing systems. Computer, 24(8), 1991. Vector clocks, for processes and for
  programs with other ways of communication.
- CHARRON-BOST, B. Concerning the size of logical clocks in distributed systems. Information Processing Letters, 39(1),
  1991. Why a vector needs an entry for each process.
- GARCIA-MOLINA, H. Elections in a distributed computing system. IEEE Transactions on Computers, C-31(1), 1982. The Bully
  election, its assumptions, and another election for when they do not hold.
- CHANG, E.; ROBERTS, R. An improved algorithm for decentralized extrema-finding in circular configurations of processes.
  Communications of the ACM, 22(5), 1979. The election on a ring.
- FISCHER, M. J.; LYNCH, N. A.; PATERSON, M. S. Impossibility of distributed consensus with one faulty process. Journal of
  the ACM, 32(2), 1985. The result about processes without a limit on time.
- COULOURIS, G.; DOLLIMORE, J.; KINDBERG, T. Sistemas distribuídos: conceitos e projeto. 4. ed. Bookman, 2007. Time and
  global states, and coordination and agreement.
- TANENBAUM, A. S.; VAN STEEN, M. Sistemas distribuídos: princípios e paradigmas. 2. ed. Pearson, 2007. Synchronisation.
