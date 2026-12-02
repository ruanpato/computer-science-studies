**English** · [Português](consistent-hashing-and-chord.pt-BR.md)

# Consistent hashing and Chord

A thousand computers share a table of keys and values, and none of them is in charge. Which one has a given key? How
does anybody find it without a list of all the others? And what moves when a computer comes or goes? This note
explains the answer of consistent hashing to the first question and of Chord to the other two, on the ring that the
program of this area draws.

**Before reading:** hash functions and tables ([sorting and
searching](../../algorithms-and-data-structures/notes/sorting-and-searching.md)), and logarithms.
**In this repository:** [the simulation of a distributed hash table](../chord/README.md), and [publish/subscribe and
message delivery](publish-subscribe.md), about a system that does have somebody in the middle.

## Who has a key?

With $n$ computers numbered from 0, the first idea is to give the key $k$ to the computer $h(k) \bmod n$. It spreads
the keys evenly, and breaks when $n$ changes. A key stays where it is only if $h(k) \bmod n = h(k) \bmod (n + 1)$.
Over a cycle of $n (n + 1)$ hash values that happens $n$ times, so all but

$$
\frac{n}{n (n + 1)} = \frac{1}{n + 1}
$$

of the keys move: with 50 computers and one more, 98 % of the table goes over the network.

**Consistent hashing** hashes the computers as well. Both the names of the nodes and the keys get a place on a ring of
$2^m$ places, after which comes 0 again. A key belongs to its **successor**: the first node at its place or after it,
clockwise.

### Worked example

Eight nodes on a ring of $2^6 = 64$ places, as `chord ring` draws them. The places are the first 6 bits of the SHA-1
of each name:

```text
                                    1
                                          3
                           · · ·  · ● · ●
                    · · ·                  · · ·
                 ··               0              ··
               ·                                    ·    10
            · ·                                      ● ·    12
           ·                                            ●
          ··                                            ··
          ·                                              ·
          ·                                               ·
          ·                                              ·
          ··                                            ··
           ●                                            ·
      44    ● ●                                      · ·
       4342    ·                                    ●
                 ··                              ··     23
                    · · ·                  · · ·
                           · · ·  · · · ·
```

| Node | Place | Owns the places | Keys, with their places |
|---|---:|---|---|
| `badger-0` | 1 | 45 to 1 | `snack-10` (1), `snack-3` (54), `snack-5` (48), `snack-7` (63), `snack-8` (47) |
| `beaver-0` | 3 | 2 to 3 | `snack-0` (2) |
| `pangolin-0` | 10 | 4 to 10 | `snack-1` (8) |
| `otter-0` | 12 | 11 to 12 | |
| `wombat-0` | 23 | 13 to 23 | `snack-11` (13) |
| `tapir-0` | 42 | 24 to 42 | `snack-2` (24), `snack-4` (36), `snack-6` (39), `snack-9` (33) |
| `quokka-0` | 43 | 43 | |
| `capybara-0` | 44 | 44 | |

`badger-0` owns an interval that goes over 0. Now `teapot` joins at 40. It takes the places 24 to 40, with the keys
`snack-2`, `snack-4`, `snack-6` and `snack-9`, from `tapir-0`, and no other node notices. When a node leaves, its
successor takes its interval. On average a change moves $K / n$ of $K$ keys, the share of one node.

### How even is it?

Not very. A random ring has arcs of very different lengths, and the load follows them. Above, `badger-0` owns 21 of
the 64 places and `quokka-0` owns one. With $n$ nodes the length of an arc has approximately an exponential
distribution, whose standard deviation is as large as its mean, and the longest of the $n$ arcs is about

$$
H_n = 1 + \frac{1}{2} + \dots + \frac{1}{n} \approx \ln n + 0.58
$$

times the mean: 5.2 for a hundred nodes.

The remedy is to give each node several places, its **virtual nodes**. With $v$ places, the load of a node is a sum of
$v$ arcs, and the deviation of a sum grows more slowly than the sum itself:

$$
\frac{\text{deviation}}{\text{mean}} \approx \frac{1}{\sqrt{v}}.
$$

`chord load`, with 100,000 keys on 100 nodes:

| Places for each node | Least | Median | Most | Most ÷ mean | Deviation ÷ mean | $1/\sqrt{v}$ |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 6 | 822 | 3785 | 3.79 | 0.83 | 1.00 |
| 8 | 296 | 914 | 2139 | 2.14 | 0.38 | 0.35 |
| 64 | 685 | 985 | 1485 | 1.49 | 0.15 | 0.12 |

Virtual nodes also let a large machine take more places than a small one, and when a machine goes, its load is shared
by many successors instead of one. They cost memory and messages: each place is one more member of the ring.

## Finding the owner

Who has the list of all the nodes finds the owner by binary search, and many systems with some hundreds of nodes do
just that. The list has to be kept up to date on every node, with every change. Chord asks how little a node can know.

**Knowing only its successor** is enough: a question goes round the ring until it arrives. It takes $n/2$ steps on
average.

**Knowing $m$ nodes** makes it fast. The **finger** $i$ of node $x$ is the successor of $x + 2^i$, for $i$ from 0 to
$m - 1$. The fingers are dense near the node and sparse far from it. The fingers of `capybara-0`, at 44:

| Finger | First node from | Which is |
|---:|---|---|
| 0 | 44 + 1 = 45 | `badger-0` (1) |
| 1 | 44 + 2 = 46 | `badger-0` (1) |
| 2 | 44 + 4 = 48 | `badger-0` (1) |
| 3 | 44 + 8 = 52 | `badger-0` (1) |
| 4 | 44 + 16 = 60 | `badger-0` (1) |
| 5 | 44 + 32 = 12 | `otter-0` (12) |

With $n$ nodes spread at random, only about $\log_2 n$ of the fingers are different, whatever $m$ is.

### How it works

```text
find(x, id):                          # x wants to know the owner of id
    at = x
    while id is not in (at, successor of at]:
        at = the node in (at, id) that is nearest to id, among those that at knows
    return the successor of at
```

`(a, b]` is the interval that goes clockwise from $a$, without $a$, to $b$. It may go over 0, and that is where most
mistakes are.

### Worked example

`capybara-0` (44) looks for `snack-9`, which is at 33, 53 places ahead:

```mermaid
flowchart LR
    C["capybara-0 (44)<br/>53 places to go"] -->|"finger 5"| O["otter-0 (12)<br/>21 to go"]
    O -->|"finger 0"| W["wombat-0 (23)<br/>10 to go"]
    W -->|"33 is in (23, 42]"| T["tapir-0 (42)<br/>the owner"]
```

1. Node 44 does not know the owner. The node that it knows nearest to 33, and before it, is 12.
2. Node 12 knows 23, 42, 43 and 44, and the nearest before 33 is 23.
3. The successor of node 23 is 42, and 33 is between the two: 42 is the owner.

### Cost

Say the place is $d$ ahead, with $2^i \le d < 2^{i+1}$. Finger $i$ is at $2^i$ places or more, so there are two cases.
If finger $i$ is before the place, the step goes at least $2^i > d/2$ places, and less than half of the distance is
left. If it is past the place, no node is between $2^i$ ahead and the place. Then the rest of the way is shorter than
$2^i$, and the same argument holds for a smaller finger. So after $\log_2 n$ steps the distance is at most $2^m / n$,
where only a few nodes are expected, and

$$
\text{steps} = O(\log n)
$$

with high probability. On average it is half of that: a step is necessary for a finger when the corresponding bit of
the distance is 1, and half of the bits are. `chord hops`, with 20,000 lookups in each network, counts the nodes that
are asked, the owner among them:

| Nodes | Mean | $\frac{1}{2} \log_2 n$ | 99 % of the lookups | Most | Successor by successor |
|---:|---:|---:|---:|---:|---:|
| 16 | 2.40 | 2 | 4 | 4 | 8 |
| 64 | 3.56 | 3 | 5 | 6 | 32 |
| 256 | 4.57 | 4 | 7 | 8 | 128 |
| 1024 | 5.56 | 5 | 9 | 10 | 512 |
| 4096 | 6.62 | 6 | 10 | 12 | 2048 |

## Joining, and finding out about it

A node that joins knows its own name and one member. It looks its own place up, and the answer is its successor. If
the successor has that very place, the name has to change: two nodes cannot own the same interval.

Three things are now out of date: the successor of the node before, the fingers of many others, and the place of the
keys. Chord puts them right one by one, with rounds of **stabilisation** that every node does from time to time:

```text
stabilise(x):
    s = successor of x
    p = predecessor of s
    if p is in (x, s): s = p                 # somebody joined between the two
    successor of x = s
    notify(s, x)

notify(s, x):                                # x thinks that it is the predecessor of s
    if s has no predecessor, or x is in (predecessor of s, s):
        predecessor of s = x
        give x the keys that are not in (x, s]

fix_fingers(x):
    for each i: finger i of x = find(x, x + 2^i)
```

Only the successors are needed for a right answer. A finger that is out of date leads to a node that is farther from
the place than the best one, and the lookup takes one or two steps more.

### Worked example

`teapot` joins at 40, on a ring with the nodes 12, 23, 43 and 44 (`chord play --nodes 4 join:teapot@40 get:snack-4
settle`):

```mermaid
sequenceDiagram
    participant W as wombat-0 (23)
    participant T as teapot (40)
    participant Q as quokka-0 (43)
    T->>Q: join: find(40) gave 43
    Q->>T: keys in (23, 40], and "before you was 23"
    Note over W: still thinks that 43 comes after it
    W->>Q: stabilise: who is before you?
    Q->>W: 40
    W->>T: notify: I am before you
    Note over W: now 40 comes after it
```

Between the second message and the third, a lookup of `snack-4` (36) arrives at node 43 by way of 23. Node 43 has not
got the key any more. But it knows that its predecessor is 40 and that 36 is not in $(40, 43]$, so it sends the
question one node back. In the simulation each node checks this, and the lookups are right also when many nodes join
one after the other without a round in between. The tests try it on thousands of joins.

## Leaving, and failing

A node that **says goodbye** hands its keys to its successor and introduces its two neighbours to each other. A node
that **fails** says nothing, and two things are missing: a successor for the node before it, and its keys.

For the first, each node keeps a **list of $r$ successors**. When the first one does not answer, the next one takes
its place. The ring can break only when all the $r$ go between two rounds. If each node fails with the probability $q$,
independently, that is $q^r$: with $q = 0.5$ and $r = 4$ it is 6 %, and with $r = 16$ it is 0.0015 %.

For the second, the owner leaves **copies** of its keys with the nodes that follow it. They are the right ones, for
the first of them is who becomes the owner when it fails:

```mermaid
flowchart LR
    P["12"] --> O["23<br/>owner of snack-11"] --> A["42<br/>copy"] --> B["43<br/>copy"] --> C["44"]
    P -. "23 fails: 42 is the owner, and has the key" .-> A
```

In each round the owner shows the holders of the copies that it still needs them, and brings them up to date. A copy
that nobody asks for any more is offered to the node that owns the key now, and then dropped.

### What the rounds are worth

`chord simulate` runs 200 rounds on a ring of about 100 nodes. In each round two nodes join, one says goodbye and one
fails, and 50 lookups go through before anybody does maintenance:

| Copies of a key | Lookups with the right owner | Keys lost, of 2000 |
|---:|---:|---:|
| 1, the owner alone | 100.0 % | 1778 |
| 3 | 100.0 % | 0 |

The ring stands either way. What it keeps depends on the copies. With three, each node asked about 32 questions per
round, most of them to look its fingers up.

## What Chord does not promise

- **A ring can break into pieces that are each a good ring.** A node that loses its whole list of successors may go on
  alone, and stabilisation does not bring two rings together: each node asks only those that it knows. The original
  protocol could even reach wrong states from which it did not recover, with joins and failures in an unlucky order; a
  formal model of it found them years after the articles, together with conditions under which it is right.
- **Copies are not consistency.** If a value changes while a holder is out of reach, the old copy is still there. Who
  may read what, and after which write, is the subject of issue
  [#152](https://github.com/ruanpato/computer-science-studies/issues/152).
- **Time.** The simulation has rounds, in which each node has its turn, and an answer comes at once. Between real
  nodes messages take any time, and nobody sees a round. Processes with delays and their clocks are the subject of
  issue [#151](https://github.com/ruanpato/computer-science-studies/issues/151).
- **Near on the ring is not near on the map.** A lookup may cross an ocean at each step.
- **Friends only.** A node that chooses its own place chooses its keys, and one that lies sends lookups wherever it
  likes.

## Common mistakes

- **Comparing places with `<`.** It works until an interval goes over 0. Compare distances: $x$ is in $(a, b]$ when
  $(x - a) \bmod 2^m \le (b - a) \bmod 2^m$ and $x \ne a$.
- **Forgetting the interval $(a, a]$.** It is the whole ring, and not nothing. It is what a node alone owns.
- **Moving the keys before telling who has them,** or the other way round, without a rule for the moment in between.
- **Handing the keys of a node that leaves to the successor that it remembers.** A newer one may have joined between
  the two.
- **Testing only a ring at rest.** The mistakes are between the rounds: a join next to a join, a failure next to a
  join, a ring of two.
- **Trusting a hash to be fair.** Few random places are uneven; it takes many of them.

## Check yourself

1. Who owns the place 45 in the worked example? And after `badger-0` leaves?
2. Write the finger table of `badger-0` (1), and compare it with `chord fingers badger-0`.
3. Follow `chord lookup --from quokka-0 snack-9` by hand before you run it.
4. With 50 nodes and one that joins, what part of the keys moves with consistent hashing, and what part with the
   remainder? The test `TestFewKeysMove` counts both.
5. How long has the list of successors to be for `chord simulate --fails 10 --joins 12` to keep its ring? And how many
   copies for its keys?

## References

Where each entry was checked is in the [distributed systems references](../../docs/references/distributed-systems.md).

- KARGER, D. et al. Consistent hashing and random trees. Proceedings of the 29th ACM Symposium on Theory of Computing,
  1997. Where consistent hashing comes from.
- STOICA, I. et al. Chord: a scalable peer-to-peer lookup protocol for Internet applications. IEEE/ACM Transactions on
  Networking, 11(1), 2003. The protocol, the proofs and the measurements; a shorter version came out at SIGCOMM in
  2001.
- ZAVE, P. Using lightweight modeling to understand Chord. ACM SIGCOMM Computer Communication Review, 42(2), 2012. The
  states from which the original protocol does not recover.
- ZAVE, P. Reasoning about identifier spaces: how to make Chord correct. IEEE Transactions on Software Engineering,
  43(12), 2017. A version with a proof.
- DECANDIA, G. et al. Dynamo: Amazon's highly available key-value store. Proceedings of the 21st ACM Symposium on
  Operating Systems Principles, 2007. Consistent hashing with virtual nodes and copies in a system in use.
- COULOURIS, G.; DOLLIMORE, J.; KINDBERG, T. Sistemas distribuídos: conceitos e projeto. 4. ed. Bookman, 2007. The
  chapter on peer-to-peer systems.
- TANENBAUM, A. S.; VAN STEEN, M. Sistemas distribuídos: princípios e paradigmas. 2. ed. Pearson, 2007. Structured
  peer-to-peer architectures, and naming with distributed hash tables.
