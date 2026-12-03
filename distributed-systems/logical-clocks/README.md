**English** · [Português](README.pt-BR.md)

# Logical clocks and leader election

A simulation of processes that only talk by messages. It gives each event the value of a Lamport clock and of a vector
clock, shows which events happened before which, and lets the processes choose a leader while some of them crash. The
network is a package of its own: time is simulated and the delays come from a seed, so that a run can be repeated, event
by event.

| | |
|---|---|
| Area | [Distributed systems](../README.md) |
| Language and tools | Go 1.27, standard library only; `gofmt`, `go vet`, `go test` |
| Runs in | `go` |

The work is in Go, like the [broker](../pubsub-broker/README.md) and the [hash table](../chord/README.md) of the area, so
that the next works can import its network.

## What it asks

Simulate processes that exchange messages, and what they can know about time:

- a network of processes with a delay for each message, drawn from a seed;
- Lamport clocks, and the total order of the events that follows from them;
- vector clocks, and for each pair of events whether one happened before the other or neither did;
- the Bully election, with processes that crash and start again;
- a timeline of the events with the values of the clocks, and a space-time diagram.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run distributed-systems/logical-clocks test                                        # gofmt, go vet and every test
./run distributed-systems/logical-clocks demo                                        # twelve scenes, without input
./run distributed-systems/logical-clocks run timeline                                # three processes that chat at random
./run distributed-systems/logical-clocks run relations                               # before, after or concurrent
./run distributed-systems/logical-clocks run diagram --svg build/run.svg --until 100 # the space-time diagram
./run distributed-systems/logical-clocks run election crash:5@150 restart:5@400      # a leader that goes and comes back
./run distributed-systems/logical-clocks run storm                                   # many elections with random crashes
./run distributed-systems/logical-clocks run messages                                # Bully against ring
./run distributed-systems/logical-clocks shell                                       # a shell in the go image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The drawing is in `build/`, inside this folder; a browser
opens it.

### Natively

With Go 1.27 or newer, from this folder:

| System | Requirements | Build and run |
|---|---|---|
| Linux | Go from [go.dev/dl](https://go.dev/dl/) or the package manager | `go test ./...`, `go run ./cmd/clocks demo`, `go build -o build/clocks ./cmd/clocks` |
| macOS | Go from go.dev/dl or Homebrew (`brew install go`) | the Linux commands |
| Windows | Go from go.dev/dl or `winget install GoLang.Go` | `go test ./...`, `go run ./cmd/clocks demo`, `go build -o build\clocks.exe ./cmd/clocks` |

The commands were checked inside the container, and not natively on any system.

### Commands

```text
timeline     what happened, event by event, with the Lamport and the vector clock of each one
order        the same events in the total order that the Lamport clocks give
relations    which events happened before which, and which are concurrent (--why o2,t1: a path between two)
diagram      the space-time diagram: --svg FILE, or a graph in Mermaid
election     processes choose a leader, with the Bully algorithm or on a ring
storm        many elections with random crashes, for limits that are right and wrong
messages     how many messages an election takes, Bully against ring
```

Without events, the first four let processes chat at random. With events, they play a script, in which the processes are
those that it names:

```text
do:WHO:WHAT@TIME               WHO does something on its own
send:WHO:WHOM:WHAT@TIME        WHO sends WHAT to WHOM; with +DELAY at the end it takes that long
crash:WHO@TIME                 WHO stops without a word
restart:WHO@TIME               WHO starts again
split:WHO,WHO/WHO,WHO@TIME     no message passes between the groups
heal@TIME                      the network is whole again
```

`election` takes the last four, with the numbers of the processes. `--seed`, `--processes`, `--delay 5-20` and others
describe the run, and `COMMAND --help` lists them. The exit status is 1 when the clocks are wrong, when an election does not
end with the highest process as the leader, or when somebody took the lead below a process that was up. It is 2 after a
mistake. Colours turn off with `--no-color` or the `NO_COLOR` variable.

### Example

```text
$ clocks timeline do:otter:naps@1 send:otter:wombat:soup@2+3 do:tapir:hums@3 do:wombat:hums@4 send:wombat:tapir:thanks@6+4 do:otter:hums@8
  time  o w t  what happens                            event  Lamport  vector
  ────────────────────────────────────────────────────────────────────────────
     1  ● │ │  otter naps                              o1           1  [1 0 0]
     2  ● │ │  otter sends soup to wombat              o2           2  [2 0 0]
     3  │ │ ●  tapir hums                              t1           1  [0 0 1]
     4  │ ● │  wombat hums                             w1           1  [0 1 0]
     5  │ ● │  wombat receives soup from otter (o2)    w2           3  [2 2 0]
     6  │ ● │  wombat sends thanks to tapir            w3           4  [2 3 0]
     8  ● │ │  otter hums                              o3           3  [3 0 0]
    10  │ │ ●  tapir receives thanks from wombat (w3)  t2           5  [2 3 2]
```

## Concepts

### Causality

An event *happened before* another one when it is an earlier event of the same process, when it sent the message that the
other one received, or when a chain of such steps leads there. If there is no chain in either direction, the two are
*concurrent*: neither can have had an influence on the other.

This is the example as a space-time diagram, as `clocks diagram` prints it. Each box has the event, its Lamport value and
its vector. One event happened before another when a path of arrows leads there:

```mermaid
flowchart LR
    subgraph P0["otter"]
        e0["o1<br/>1<br/>1 0 0"]
        e1["o2<br/>2<br/>2 0 0"]
        e0 --> e1
        e6["o3<br/>3<br/>3 0 0"]
        e1 --> e6
    end
    subgraph P1["wombat"]
        e3["w1<br/>1<br/>0 1 0"]
        e4["w2<br/>3<br/>2 2 0"]
        e3 --> e4
        e5["w3<br/>4<br/>2 3 0"]
        e4 --> e5
    end
    subgraph P2["tapir"]
        e2["t1<br/>1<br/>0 0 1"]
        e7["t2<br/>5<br/>2 3 2"]
        e2 --> e7
    end
    e1 -.->|"soup"| e4
    e5 -.->|"thanks"| e7
```

### Two clocks

A **Lamport clock** is a number: one more than all that the process has seen. If $a$ happened before $b$, then $L(a) < L(b)$.
The converse does not hold: o3 has 3 and t2 has 5, and they are concurrent. With the number of the process to break ties,
the values put all events into one order that respects causes and that every process can work out. `clocks order` prints it.

A **vector clock** has a number for each process: how many of its events the present one can know about. $a$ happened before
$b$ exactly when $V(a) < V(b)$, entry by entry. o3 has `3 0 0` and t2 has `2 3 2`: none is smaller, so they are concurrent.
The price is $n$ numbers in every message.

### The Bully election

The highest process that is up should lead. Who misses the signs of life of the leader asks all the processes above itself.
If nobody answers in time, it leads and tells those below. If somebody answers, that one takes over, and the first one
waits for its word, for a limited time. A process that starts again calls an election, and so the highest one takes the lead
back.

```mermaid
sequenceDiagram
    participant p1
    participant p2
    participant p3
    participant p4
    Note over p4: crashes
    p1-->>p2: ELECTION
    p1-->>p3: ELECTION
    p1--xp4: ELECTION
    p2-->>p1: ANSWER
    p3-->>p1: ANSWER
    p2-->>p3: ELECTION
    p2--xp4: ELECTION
    p3-->>p2: ANSWER
    p3--xp4: ELECTION
    Note over p3: no answer in 2D: leads
    p3-->>p1: COORDINATOR
    p3-->>p2: COORDINATOR
```

**It depends on a known limit.** The processes believe that no message takes longer than $D$ (`--limit`), and take a silence
of $2D$ for a crash. If that is wrong, an election can give two leaders, or more:

```text
$ clocks election --processes 4 --limit 5 crash:4@150
  time  1 2 3 4  what happens
  ─────────────────────────────────────────────────────────
   150  │ │ │ ✕  p4 crashes
   ...
   224  │ │ ●    p3 leads
   228  │ ● │    p2 leads
   ...
   233  ● │ │    p1 leads
   ...
✘ at 228, p2 took the lead although p3 was up
✘ at 233, p1 took the lead although p3 was up
✘ p3 is the highest that is up, and they do not agree: p1 follows p2, p2 follows p3, p3 follows p3
```

The same happens on both sides of a split network, whatever the limit is. Even with a limit that is right there is a short
overlap, of $D$ at most, when a higher process comes back and the old leader has not heard of it yet. The promise is about
the end: when the crashes stop, all that are up follow the highest of them.

The full explanation, with the argument for each step and the worked examples, is in [Logical clocks and the election of a
leader](../notes/logical-clocks-and-election.md).

## The network for other works

Package [simnet](simnet/simnet.go) knows nothing of clocks or elections. A process is a type with `Receive`, made by a
function that also runs after each crash:

```go
w := simnet.New(simnet.Options{Seed: 1, MinDelay: 5, MaxDelay: 20, Loss: 0.1})
w.Add("otter", func(n *simnet.Node) simnet.Process { return newOtter(n) })  // n.Send, n.After, n.Do, n.Rand
w.At(100, func() { w.Crash(0) })
w.At(300, func() { w.Restart(0) })
w.Run(1000)
// w.Log has every event, for whoever checks the run from outside
```

It has crashes, restarts, lost messages and partitions. What the function keeps outside of the process is its disk. With
`Options.Stamp: clock.New(n).Stamp`, each event of any protocol gets both clocks. Three more packages are made for other
works:

- [election](election/election.go): `election.New` is the part of a process that elects, for a process that does more;
- [script](script/script.go): the events such as `crash:p3@100`, to which a program adds its own;
- [term](term/term.go): the tables, the flags and the demonstration of a command.

Another module of the area imports them with a `replace` line in its `go.mod` and names this folder in `uses` in its
`work.toml`. The [replicated store](../replicated-store/README.md) does, and its primary is the leader of this election.

## What it measures

**Crashes and limits**, with `clocks storm`: five processes, messages of 5 to 20 ticks, and 10 random crashes or restarts in
3000 ticks. A usurper is a process that took the lead below one that was up.

| Election | Limit | Agreed in the end | Usurpers in 500 runs | Two leaders, ticks per run | Messages per run |
|---|---:|---:|---:|---:|---:|
| Bully | 40 | 100.0 % | 0 | 10.5 | 81.6 |
| Bully | 20 | 100.0 % | 0 | 11.9 | 82.7 |
| Bully | 10 | 95.8 % | 2566 | 50.4 | 142.3 |
| Bully | 5 | 84.4 % | 7320 | 176.1 | 256.9 |
| ring | 20 | 100.0 % | 52 | 59.5 | 94.7 |
| ring | 5 | 83.2 % | 25525 | 445.2 | 5739.3 |

On the ring a process may come back after a number has gone past its place, and so there are a few usurpers also with a limit
that is right. The next heartbeats remove them.

**Messages of one election**, with `clocks messages`. The highest process is down, and the lowest one notices it, or the next
leader does:

| Processes | Bully, lowest | Bully, next leader | Ring, lowest | Ring, next leader |
|---:|---:|---:|---:|---:|
| 4 | 11 | 3 | 18 | 14 |
| 16 | 239 | 15 | 90 | 62 |
| 64 | 4031 | 63 | 378 | 254 |

Bully takes about $n^2$ messages in the first case, and the ring $6n - 6$, of which half are acknowledgements. With 64
processes the election on the ring takes 2522 ticks, and Bully 72.

The numbers come from seed 1, and the same commands give them again.

## Tests

```sh
./run distributed-systems/logical-clocks test
```

- **The clocks against the causes** ([clock_test.go](clock/clock_test.go)): 150 random runs with 1 to 6 processes, in which
  messages overtake each other and get lost and processes crash and restart. The test works out all the causal paths from
  the process and the messages of each event, with a closure over the whole graph and without any clock. For every pair of
  events, a path means a smaller Lamport value, and the vectors say before, after or concurrent exactly as the paths do. The
  total order has each event after its causes. Clocks that forget their value in a crash fail, as they should.
- **The elections** ([election_test.go](election/election_test.go)): 3000 random histories for each algorithm, with 1 to 8
  processes and up to 29 crashes and restarts at any moment, also during an election, and some in which everybody goes down.
  In the end all that are up follow the highest of them, within a bound, and after that nothing moves. With Bully, no process
  ever leads below one that is up. A limit that is wrong does give usurpers, and a split network gives two leaders.
- **The number of messages** of an election, for 3 to 12 processes, against a formula.
- **The network** ([simnet_test.go](simnet/simnet_test.go)): the same seed gives the same run; delays, ties, lost messages,
  crashes, timers of an earlier life, and partitions.
- **The language of events** ([script_test.go](script/script_test.go)), with an event of another program.
- **Commands and the demonstration** ([cli_test.go](internal/cli/cli_test.go)).

A random test that fails prints its seed. No test looks at a clock on the wall.

## Limitations

- The processes are values in one program, which runs one event at a time. They take no time to act on a message.
- The elections promise nothing while the limit on the delay does not hold, and they expect that no message gets lost between
  two processes that are up. There is no election with a majority.
- All the processes know from the start how many there are and their numbers.
- The clocks survive a crash, as if they were on a disk. How to write them there before each message is not simulated.
- A vector has an entry for each process, also for one that never comes back.
- The total order is worked out from the whole log. A process that wanted to act on it would have to wait until no earlier
  event can arrive, and nobody does this here.
- The lanes of the timeline are made for up to 20 processes. The graph in Mermaid shows the order of causes, and not the time;
  the SVG shows the time.

## Beyond the assignment

- **An election on a ring,** with acknowledgements and processes that are skipped, compared with Bully:
  `clocks election --algorithm ring --processes 4 crash:4@150` and `clocks messages`.
- **A space-time diagram from the log of a run,** as SVG with tooltips, for light and dark themes: `clocks diagram --svg
  build/run.svg`, and `clocks election crash:5@150 --svg build/election.svg`.
- **An experiment on the limit** of the delay: `clocks storm --limits 40,20,10,5`.
- **The path between two events,** or why there is none: `clocks relations --why o2,t1`.
- **A language of events** to build any situation, also a split network.

## References

- LAMPORT, L. Time, clocks, and the ordering of events in a distributed system. Communications of the ACM, 21(7), 1978.
  DOI 10.1145/359545.359563.
- FIDGE, C. Logical time in distributed computing systems. Computer, 24(8), 1991. DOI 10.1109/2.84874.
- GARCIA-MOLINA, H. Elections in a distributed computing system. IEEE Transactions on Computers, C-31(1), 1982.
  DOI 10.1109/TC.1982.1675885.
- CHANG, E.; ROBERTS, R. An improved algorithm for decentralized extrema-finding in circular configurations of processes.
  Communications of the ACM, 22(5), 1979. DOI 10.1145/359104.359108.
- COULOURIS, G.; DOLLIMORE, J.; KINDBERG, T. Sistemas distribuídos: conceitos e projeto. 4. ed. Bookman, 2007.
- TANENBAUM, A. S.; VAN STEEN, M. Sistemas distribuídos: princípios e paradigmas. 2. ed. Pearson, 2007.

Where and when each entry was checked is in the [distributed systems
references](../../docs/references/distributed-systems.md).
