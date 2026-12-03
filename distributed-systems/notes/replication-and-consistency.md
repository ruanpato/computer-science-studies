**English** · [Português](replication-and-consistency.pt-BR.md)

# Replication and consistency

A value that is kept on one computer is gone when that computer is. Two copies survive one crash, and ask a new question:
what does a reader get when the copies differ? This note explains two ways of keeping copies together, what each of them can
promise, and how to find out from the answers of a store whether it kept its promise.

**Before reading:** why a silent process may be dead or slow, and how a leader is chosen
([Logical clocks and the election of a leader](logical-clocks-and-election.md)).
**In this repository:** [the replicated key-value store](../replicated-store/README.md), from which all the examples come.

## What a reader may expect

Take one key as a **register**: a write sets it, and a read gives its value. With one copy, and one operation after the other,
a read gives the value of the last write. With several copies and several clients, "the last write" needs some care, because
an operation takes time. It starts when the client asks, it ends when the client has its answer, and nobody sees what is in
between.

```text
alice   x = tea     ├────┤
alice   x = soup                ├──────────┤
bob     reads x        ├──┤       ├──┤         ├──┤
                        (1)        (2)          (3)
```

The first read overlaps the first write, so it may give nothing or tea. The second one may give tea or soup. The third one
begins after the soup has its answer, so it must give soup. If it gives tea, the value is **stale**:

> A read of a value $v$ is stale when another write began after the write of $v$ was over, and was itself over before the read
> began.

A write is **lost** when it had an answer, nobody has written since, and no copy gives it back.

A write *without* an answer is neither. Its client has waited in vain, and the write may have reached all copies, one or none.
It may even arrive later. Who reads it is right, and who does not is right as well.

### Linearizability

Looking at one read at a time is not enough. In this history no read is stale, because the second write never had an answer:

```text
alice   x = tea     ├────┤
alice   x = soup             ├────────────────────→
bob     reads x: soup           ├──┤
carol   reads x: tea                   ├──┤
```

But bob has seen the soup, and carol, who asked after him, got tea. No single copy goes back like that.

A history is **linearizable** when all its operations can be put into one order such that

1. each one that was over before another one began comes before it;
2. each read gives the value of the last write before it, or nothing if there is none.

It is as if each operation took place at one moment between its start and its end. For the history above, the tea comes first,
bob comes before carol, and the soup must be before bob. So carol would have to read soup.

A stale read or a lost write makes a history not linearizable: the three operations can only be in one order, and the read
does not fit. The converse does not hold, as carol shows.

### Checking a history

The checker tries to build the order from left to right. An operation can be the next one when no other one that is still
waiting was over before it began.

```text
place(rest, value):
    if every operation with an answer has its place: done
    end = the earliest end in the rest
    for each operation in the rest that began no later than end:
        a read:   only if it gave value; go on with the same value
        a write:  go on with its value
    if nothing works: go back
```

Two observations keep it small. A read that fits now can take its place at once, because it changes nothing for the others.
And what comes after depends only on *which* operations have their place and on the value, not on their order, so the same
situation is never looked at twice. There may still be exponentially many of them, when many operations overlap: the
question is NP-complete in general. With a few clients that do one thing at a time it is quick.

A store with many registers is linearizable exactly when each of them is. So each key is checked alone, which helps more than
everything else.

**In the code:** `Check` in [history/check.go](../replicated-store/history/check.go) looks for stale reads and lost writes, and
`Linearizable` in [history/linear.go](../replicated-store/history/linear.go) for an order. `Core` takes operations away as long
as the rest is still wrong, and leaves the few that show why. None of it knows anything about replicas.

## A primary and its backups

One replica is the **primary**. All writes go there, it puts them into an order by giving them versions, and passes them on to
the others, the **backups**. When the primary goes down, a backup takes its place. The question is when to answer the client.

**Asynchronous: at once.** This is as fast as one copy. Between the answer and the arrival at the backups, the write exists only
once.

**Synchronous: when all the backups have it.** Every write with an answer is then on every replica. Whoever becomes the next
primary has it.

### Worked example

Three replicas, of which r3 is the primary (`replicas run --store async split:alice,r3/bob,r1,r2@50 write:alice:x=soup@60
crash:r3@80 heal@90 read:bob:x@300 write:bob:x=tea@400`):

| Tick | What happens | r1 | r2 | r3 |
|---:|---|---|---|---|
| 50 | the network splits: alice and r3 on one side | | | |
| 65 | r3 takes the soup of alice, and answers her | | | soup v1 |
| 71 | r2 has missed the heartbeats of r3, and leads. There are two primaries | | | soup v1 |
| 80 | r3 crashes, and the soup has never left it | | | (soup v1) |
| 300 to 335 | bob looks for the primary, and reads nothing: stale | | | (soup v1) |
| 405 | r2 takes the tea of bob, answers him, and passes it on | | tea v1 | (soup v1) |
| at the end | r3 is back, and leads again | soup v1 | soup v1 | soup v1 |

Two writes have version 1, because r2 could not know about the other one. Some rule has to choose, and here the replica with
the larger number wins. So the soup comes back from the dead, and the tea, which was written 330 ticks after it, is lost. The
opposite rule would lose the soup. The mistake was made at tick 65.

In the synchronous store neither of the two writes has an answer: r3 never hears from r1 and r2, and r2 never hears from r3.
Nothing is stale and nothing is lost, and nothing can be written while one replica is down.

### Why the synchronous primary gives nothing stale

Let $w$ be a write with an answer, with version $v$. All N replicas have $v$ or something newer, and their disks survive a
crash. So

- a replica that takes a later write gives it a version above $v$, and
- a replica that answers a later read has $v$ or something newer.

This does not mention who the primary is. It also holds when the election gives two of them, and when the clients read from a
backup.

It is not linearizable all the same. A primary shows a write to readers before all the backups have it. If it goes down then,
the next primary may not have it, and the value goes away again. A primary that hides a write until all have it only moves the
problem to the next primary, which does not know what its predecessor has already shown.

Real systems do not wait for a replica that is down. They agree on a new list of members without it, and this agreement needs
more than half of the old ones. That is another algorithm, and it is not here.

## Quorums

Now no replica is special. A client writes to all N and is content when **W** have the write. It reads from all N and is content
with **R** answers, of which it takes the newest.

$$
R + W > N
$$

When this holds, the W that have a write and the R that answer a read cannot be different ones only: they would be more than N.
At least $R + W - N$ replicas are in both.

| N = 3 | Replicas in common | Crashes that a read survives | Crashes that a write survives |
|---|---:|---:|---:|
| R = 1, W = 1 | 0 | 2 | 2 |
| R = 1, W = 3 | 1 | 2 | 0 |
| R = 2, W = 2 | 1 | 1 | 1 |
| R = 3, W = 1 | 1 | 0 | 0 |

The last line may be a surprise: with R = 3, a write does not survive a crash either, because it has to read first.

### Versions

To take the newest answer, a reader needs a version with each value. Here it is a pair of a number and the writer, compared in
this order. To write, a client asks R replicas for their versions, takes the largest number, and adds one. The number of the
writer decides between two who do so at the same time.

A client must never use a version twice. Suppose that a write of alice with version 5 reaches one replica and has no answer. Her
next write asks two others, finds a 4, and would be version 5 as well: two values with the same version, and each replica keeps
the one that it got first. So a client remembers its last number, on its disk.

### Why R + W > N gives nothing stale

Let $w$ be a write with an answer, with version $v$, and let $w'$ begin after it.

1. $w'$ asks R replicas. One of them is among the W that have $v$ or something newer, so the version of $w'$ is above $v$.
2. Let a read begin after the end of $w'$. One of its R answers is the version of $w'$ or something newer. So it does not give
   $w$.

A lost write would be a stale read of all the replicas. This is the same argument.

The steps use more than the inequality, and each of these breaks them:

- **Versions that do not come from R replicas.** If the version is the time on the clock of the client, step 1 fails. With
  `--clocks --skew 80`, bob writes soup 50 ticks after the tea of alice, and his clock is 80 ticks behind. All three replicas
  have seen his write, answered it, and kept the tea. Systems that let "the last writer win" by clocks lose writes in this way.
- **Replicas that forget.** If the common replica comes back with an empty disk (`--forgetful`), it has no part in the W any
  more.
- **Other replicas.** If the write goes to a substitute while one of the N is down, the W are not among the N that the reader
  asks. Some stores do this to answer more often. This one does not.

### Why it is not linearizable

Step 2 only speaks of a write that has an answer. One that is on its way, or whose client went down, may be on fewer than W
replicas, and then it depends on the R that answer whether a read finds it. This is the story of bob and carol
(`replicas run` with the events of the [README](../replicated-store/README.md#r--w--n-is-not-linearizable)):

| | r1 | r2 | r3 |
|---|---|---|---|
| alice has written tea | tea v1 | tea v1 | tea v1 |
| alice writes soup, and goes down | soup v2 | tea v1 | tea v1 |
| bob reads from r1 and r2: soup | **soup v2** | **tea v1** | tea v1 |
| carol reads from r2 and r3: tea | soup v2 | **tea v1** | **tea v1** |

The remedy is that **a read finishes what it has seen**. Before bob gives the soup to anybody, he writes it, with its version, to
the replicas that do not have it, until W have it. This is the **write-back**. Then every later read finds it, or something
newer:

1. All reads and writes have a version: that of the value that they give or set.
2. When an operation with version $v$ is over, W replicas have $v$ or something newer. For a write that is the rule, and for a
   read it is the write-back.
3. So a later read has a version of at least $v$, and a later write one above $v$.

Sort the operations by version, the write of each version first and then its reads in the order of their starts. This order
respects the times because of step 3, and each read gives the last write before it. It is linearizable. The random runs show
both sides: 6 of 200 were not linearizable with R = W = 2, and none of them with write-back.

With R = N no write-back is needed. Every read asks all the replicas, so that what one read has found on one of them, each
later read finds there too.

**Read repair** is the weak form. A client that sees an old value among the answers sends the new one there, and does not wait.
The copies become equal sooner, and there is no promise.

**In the code:** the replicas of a quorum store only answer `GET` and `PUT`, in [store/store.go](../replicated-store/store/store.go).
All the rest is done by the client, `voter` in [store/client.go](../replicated-store/store/client.go). The primary is `server` in
[store/primary.go](../replicated-store/store/primary.go).

## What a split network costs

When the network splits, a client on the small side has two choices: to act with the replicas that it can reach, or to wait. If
it writes there and has an answer, a client on the other side cannot know, and a read there is stale. This holds for every
store, however clever: of consistency and an answer for everybody, a split leaves one. That is what the CAP theorem says.

The table is from 200 random runs with three splits and no crash each (`replicas compare --crashes 0`):

| Store | Writes answered | Old values | Runs that are not linearizable |
|---|---:|---:|---:|
| primary, async, reads there | 98.4 % | 336 | 108 |
| primary, sync, reads there | 93.4 % | 0 | 15 |
| quorums, R=1 W=1 | 99.4 % | 735 | 172 |
| quorums, R=2 W=2 | 97.4 % | 0 | 0 |
| quorums, R=2 W=2, write-back | 97.4 % | 0 | 0 |

The theorem is about a split only. For the rest of the time, the choice is between a fast answer and a careful one: the write
of a synchronous primary waits for the slowest backup, and took 64 ticks here, against 30 of the asynchronous one.

## Common mistakes

- **Reading "R + W > N" as "strongly consistent".** It excludes stale reads, under conditions, and it is not linearizable.
- **Taking a timeout for a failure.** A write without an answer may have happened. To send it again as a new write may set an old
  value after somebody else has written. Here the second message has the same number, and the primary does it once.
- **Trying another primary after a timeout.** The first one may still do the write. Only a reply that says "I did nothing, and
  never will" makes it safe.
- **Making versions from clocks** of different computers.
- **Testing only that the copies are equal in the end.** They can agree on the wrong value, as they do on the soup above.
- **Testing a store with a checker that asks the store.** The checker here reads only what the clients did and saw.
- **Taking a run without a mistake for an argument.** With R = 2 and W = 3, 200 runs found nothing, and others do.

## Check yourself

1. In the drawing of the first section, what may the second read give if the first write never had an answer?
2. Is this linearizable: alice writes 1 from 0 to 10, bob writes 2 from 0 to 10, carol reads 2 from 11 to 12, dave reads 1 from
   13 to 14? And if dave reads from 11 to 14? Ask `replicas check alice:x=1@0-10 bob:x=2@0-10 carol:x?2@11-12 dave:x?1@13-14`.
3. Five replicas, and two of them may be down at any time. Which R and W still answer everything and give nothing stale?
   `replicas sweep --n 5` has the numbers.
4. In the example of the asynchronous primary, let bob write twice before r3 comes back. What is there at the end, and is a write
   lost? Try it.
5. With N = 3, R = 1 and W = 3, a read asks one replica. Why may two reads one after the other still give soup and then tea?

## References

Where each entry was checked is in the [distributed systems references](../../docs/references/distributed-systems.md).

- GIFFORD, D. K. Weighted voting for replicated data. In: Proceedings of the 7th ACM Symposium on Operating Systems Principles,
  1979. Quorums with R and W, and versions.
- HERLIHY, M. P.; WING, J. M. Linearizability: a correctness condition for concurrent objects. ACM Transactions on Programming
  Languages and Systems, 12(3), 1990. The definition, and why each object can be checked alone.
- WING, J. M.; GONG, C. Testing and verifying concurrent objects. Journal of Parallel and Distributed Computing, 17(1–2), 1993.
  The search for an order.
- GIBBONS, P. B.; KORACH, E. Testing shared memories. SIAM Journal on Computing, 26(4), 1997. How hard it is to check a history.
- ATTIYA, H.; BAR-NOY, A.; DOLEV, D. Sharing memory robustly in message-passing systems. Journal of the ACM, 42(1), 1995. A
  register on a majority of replicas, whose reads write back.
- GILBERT, S.; LYNCH, N. Brewer's conjecture and the feasibility of consistent, available, partition-tolerant web services. ACM
  SIGACT News, 33(2), 2002. The CAP theorem.
- DECANDIA, G. et al. Dynamo: Amazon's highly available key-value store. In: Proceedings of the 21st ACM SIGOPS Symposium on
  Operating Systems Principles, 2007. N, R and W in a store in use, with substitutes and read repair.
- COULOURIS, G.; DOLLIMORE, J.; KINDBERG, T. Sistemas distribuídos: conceitos e projeto. 4. ed. Bookman, 2007. Replication.
- TANENBAUM, A. S.; VAN STEEN, M. Sistemas distribuídos: princípios e paradigmas. 2. ed. Pearson, 2007. Consistency and
  replication.
