**English** · [Português](README.pt-BR.md)

# Chord-style distributed hash table

A simulation of a hash table that is spread over many nodes without anybody in charge. Nodes and keys get places on a
ring, each node knows a few others, and that is enough to find any key in a few steps, also while nodes join, leave
and fail. The program draws the ring, follows lookups, plays changes one by one or thousands of them from a seed, and
measures how the keys and the steps are spread.

| | |
|---|---|
| Area | [Distributed systems](../README.md) |
| Language and tools | Go 1.27, standard library only; `gofmt`, `go vet`, `go test` |
| Runs in | `go` |

The work is in Go, like the [broker](../pubsub-broker/README.md) of the area. The charts are SVG that the program
writes itself, so that one image runs all of it.

## What it asks

Build a distributed hash table after the idea of Chord, as a simulation:

- a ring of identifiers on which consistent hashing puts the nodes and the keys;
- the search for the owner of a key with finger tables, and a count of the hops;
- nodes that join, take over their keys and bring the finger tables up to date;
- nodes that leave, and the rounds of stabilisation that repair the ring;
- many lookups, joins and departures from a seed;
- charts of the keys of each node, and of the hops against the number of nodes.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run distributed-systems/chord test                                              # gofmt, go vet and every test
./run distributed-systems/chord demo                                              # nine scenes, without input
./run distributed-systems/chord run ring                                          # draw a small ring
./run distributed-systems/chord run lookup --from capybara-0 snack-9              # a lookup, node by node
./run distributed-systems/chord run play join:teapot@40 get:snack-4 settle check  # changes, one by one
./run distributed-systems/chord run simulate                                      # 200 rounds of changes
./run distributed-systems/chord run load --svg build/load.svg                     # the keys of each node, and the chart
./run distributed-systems/chord run hops --svg build/hops.svg                     # the hops, and the chart
./run distributed-systems/chord shell                                             # a shell in the go image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The charts are in `build/`, inside this folder; a
browser opens them.

### Natively

With Go 1.27 or newer, from this folder:

| System | Requirements | Build and run |
|---|---|---|
| Linux | Go from [go.dev/dl](https://go.dev/dl/) or the package manager | `go test ./...`, `go run ./cmd/chord demo`, `go build -o build/chord ./cmd/chord` |
| macOS | Go from go.dev/dl or Homebrew (`brew install go`) | the Linux commands |
| Windows | Go from go.dev/dl or `winget install GoLang.Go` | `go test ./...`, `go run ./cmd/chord demo`, `go build -o build\chord.exe ./cmd/chord` |

The commands were checked inside the container, and not natively on any system.

### Commands

```text
ring              draw a small ring, with the owner of each key
fingers NODE      the finger table of a node, each entry explained
lookup KEY        the way of a lookup, node by node
play EVENT...     joins, goodbyes, failures and rounds, one by one
simulate          many changes and lookups from a seed
load              how the keys are spread over the nodes, with virtual nodes too (--svg FILE: a chart)
hops              how many nodes a lookup asks as the network grows (--svg FILE: a chart)
```

A node is given by its name or by its place. The events of `play` are `join:NAME`, `join:NAME@PLACE`, `leave:NODE`,
`fail:NODE`, `get:KEY`, `get:KEY@NODE`, `round`, `settle`, `show` and `check`. `--nodes`, `--keys`, `--bits`,
`--successors`, `--copies` and `--seed` describe the network, and `COMMAND --help` lists the flags. The exit status is
1 when a network that should be at rest is not right, and 2 after a mistake. Colours turn off with `--no-color` or the
`NO_COLOR` variable.

### Example

```text
$ chord lookup --from capybara-0 snack-9
  capybara-0 (44) looks for the place 33
  capybara-0 (44)        its nearest node before 33 is otter-0 (12), finger 5
  otter-0 (12)           its nearest node before 33 is wombat-0 (23), finger 0
  wombat-0 (23)          its successor is tapir-0 (42), and 33 is between the two
  ✔ it is at tapir-0 (42), after 3 hops and 0 questions to nodes that are gone
```

## Concepts

### Consistent hashing

The first bits of the SHA-1 of a name are its place on a ring of $2^m$ places. A key belongs to its successor, the
first node at its place or after it, clockwise. This is `chord ring`, with 64 places and eight nodes:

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

A key at 33 belongs to node 42, and one at 54 to node 1, past 0. When a node joins or leaves, only the keys between it
and the node before it move, $1/n$ of them on average. With `hash mod n` nearly all of them would.

### The lookup

Finger $i$ of node $x$ is the successor of $x + 2^i$. A node that does not know the owner sends the one who asks to
the node nearest to the key, and before it, that it knows. At least half of the distance goes away in each step, so a
lookup takes $O(\log n)$ of them. These are the steps of the example above:

```mermaid
flowchart LR
    C["capybara-0 (44)<br/>53 places to go"] -->|"finger 5"| O["otter-0 (12)<br/>21 to go"]
    O -->|"finger 0"| W["wombat-0 (23)<br/>10 to go"]
    W -->|"33 is in (23, 42]"| T["tapir-0 (42)<br/>the owner"]
```

The lookup is iterative: the node that looks asks each one on the way itself. A node that does not answer is
remembered, and the one before it is asked for another.

### Joining and leaving

A node that joins looks up its own place, takes its keys from its successor at once, and builds its fingers. The
others learn about it in rounds: each node asks its successor who is before it, tells it about itself, and looks its
fingers up again. A node that leaves hands over its keys; one that fails does not, and the list of successors and the
copies of the keys make up for it. Until a round has passed, a lookup may have to take one step back from the
successor to somebody who has just joined.

The full explanation, with the proofs and the worked examples, is in [Consistent hashing and
Chord](../notes/consistent-hashing-and-chord.md).

## What it measures

**The keys of each node**, with `chord load`: 100,000 keys on 100 nodes. Each place is one virtual node.

| Places for each node | Least | Median | Most | Most ÷ mean | Deviation ÷ mean |
|---:|---:|---:|---:|---:|---:|
| 1 | 6 | 822 | 3785 | 3.79 | 0.83 |
| 8 | 296 | 914 | 2139 | 2.14 | 0.38 |
| 64 | 685 | 985 | 1485 | 1.49 | 0.15 |

With one place, the arcs between neighbours have very different lengths. The deviation goes down with the square root
of the number of places.

**The hops**, with `chord hops`: 20,000 lookups in each network. A hop is a node that was asked, the owner among them.

| Nodes | Mean | $\frac{1}{2} \log_2 n$ | 99 % of the lookups | Most |
|---:|---:|---:|---:|---:|
| 16 | 2.40 | 2 | 4 | 4 |
| 64 | 3.56 | 3 | 5 | 6 |
| 256 | 4.57 | 4 | 7 | 8 |
| 1024 | 5.56 | 5 | 9 | 10 |
| 4096 | 6.62 | 6 | 10 | 12 |

**A busy network**, with `chord simulate`: about 100 nodes, 2000 keys and 200 rounds. In each round two nodes join,
one says goodbye, one fails, and 50 lookups go through before the maintenance.

| | Right owner | Keys lost |
|---|---:|---:|
| three copies of each key | 100.0 % | 0 |
| no copies (`--copies 1`) | 100.0 % | 1778 |
| four failures in each round, two copies (`--fails 4 --joins 5 --copies 2`) | 99.2 % or more in each block of 20 rounds | 520 |

The numbers come from seed 1, and the same command gives them again.

## Tests

```sh
./run distributed-systems/chord test
```

- **The whole ring as reference** ([chord_test.go](chord_test.go)): `Ring` has the list of all the nodes, which no
  node has. In networks of 1 to 40 nodes, on rings from 6 to 63 bits, lookups give the owner that a search of the list
  gives, and no step goes back or too far. `Check` compares everything that every node knows with the list:
  successors, predecessor, fingers, keys and copies.
- **Changes without a round in between:** nodes that join one after the other, also at neighbouring places, after each
  of which every key has to be found; and joins and goodbyes in any order, in which no key may be lost.
- **Failures:** with three copies, pairs of neighbours that fail in the same moment, until four nodes are left. With two
  copies, a failure right after a neighbour joined or said goodbye, and one failure in each round until a single node is
  left. And 60 random histories with joins, goodbyes and failures, after which `Check` has to find nothing.
- **Edges:** a ring with one node, a full ring, places that go over 0, two nodes with the same place, keys with the
  same place, the last node that leaves.
- **Growth:** the mean number of hops from 16 to 4096 nodes is half the logarithm and a little more, and grows by one
  when the network grows four times.
- **An example from the literature:** the ten nodes of the article on Chord, with its finger table and its lookup.
- **The same seed:** a simulation and the whole demonstration give the same result twice.
- **Commands and charts** ([internal/cli](internal/cli/cli_test.go), [internal/chart](internal/chart/chart_test.go)).

A random test that fails prints its seed. The one with joins and goodbyes also prints the neighbours and the keys of
every node in the last states.

## Limitations

- The nodes are values in one process. A question has its answer at once, and each node does its maintenance without
  anybody else in between, so the races of a real network do not happen here. The [simulated network](../logical-clocks/README.md)
  of the area has messages that take time.
- A ring may break when a node loses its whole list of successors between two rounds, four nodes by default. In a ring of
  two or three nodes, one failure next to a join is enough. Two rings do not find each other again.
- A value that changes may come back old: the copies have no versions. The [replicated
  store](../replicated-store/README.md) has them. The keys are never deleted.
- A key with all its holders gone between two rounds is lost, and `simulate` says how many.
- `load` measures virtual nodes on the list of all the nodes. In the other commands each node has one place.
- In `simulate`, the maintenance looks up every finger in every round, which is more than a real system would do.
- A node may choose any place that is free, and is believed in all that it says.

## Beyond the assignment

- **Virtual nodes** and their effect on the load: `chord load --virtual 1,8,64`.
- **Lists of successors and copies of the keys,** so that nodes may fail without a word: `chord play fail:otter-0
  settle check`, and `chord simulate --copies 1` to see what happens without the copies.
- **A language of events** to build any situation and look at what each node knows, with a `!` on what is out of date:
  `chord play`.
- **A check of everything that every node knows,** after each simulation.
- **Charts without a library,** with tooltips, for light and dark themes: `--svg`.

## References

- STOICA, I. et al. Chord: a scalable peer-to-peer lookup protocol for Internet applications. IEEE/ACM Transactions on
  Networking, 11(1), 2003. DOI 10.1109/TNET.2002.808407.
- STOICA, I. et al. Chord: a scalable peer-to-peer lookup service for Internet applications. Proceedings of SIGCOMM,
  2001. DOI 10.1145/383059.383071.
- KARGER, D. et al. Consistent hashing and random trees. Proceedings of the 29th ACM Symposium on Theory of Computing,
  1997. DOI 10.1145/258533.258660.
- ZAVE, P. Reasoning about identifier spaces: how to make Chord correct. IEEE Transactions on Software Engineering,
  43(12), 2017. DOI 10.1109/TSE.2017.2655056.
- National Institute of Standards and Technology. Secure hash standard. FIPS 180-4, 2015. DOI 10.6028/NIST.FIPS.180-4.
- COULOURIS, G.; DOLLIMORE, J.; KINDBERG, T. Sistemas distribuídos: conceitos e projeto. 4. ed. Bookman, 2007.

Where and when each entry was checked is in the [distributed systems
references](../../docs/references/distributed-systems.md).
