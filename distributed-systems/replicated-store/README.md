**English** · [Português](README.pt-BR.md)

# Replicated key-value store

A simulation of a key-value store with several copies, or replicas, and of what its clients see when replicas crash and the
network splits. The copies are kept together by a primary with backups, synchronous or not, or by quorums with N, R and W.
The operations of the clients are recorded, and a checker that knows nothing of the replicas says which reads gave old
values, which writes are lost and whether the history is linearizable.

| | |
|---|---|
| Area | [Distributed systems](../README.md) |
| Language and tools | Go 1.27, standard library only; `gofmt`, `go vet`, `go test` |
| Runs in | `go` |

The work is in Go because it runs on the simulated network of the [logical clocks](../logical-clocks/README.md), which is a
Go package, and uses their Bully election to choose the primary.

## What it asks

Keep copies of the same data, and find out what can be promised about them:

- a key-value store on several replicas, with a primary and backups, synchronous and asynchronous;
- the same with quorums: configurable N, R and W, and a version for each value;
- failures from a seed: crashes, lost messages, and a network that splits;
- the history of what the clients did and saw;
- a check of these histories for old values and lost writes, and whether R + W > N prevents them.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run distributed-systems/replicated-store test                             # gofmt, go vet and every test
./run distributed-systems/replicated-store demo                             # eleven scenes, without input
./run distributed-systems/replicated-store run run --r 1 --w 1              # random clients and failures, and what went wrong
./run distributed-systems/replicated-store run run write:alice:x=soup@10 read:bob:x@40 --log  # a script, with every message
./run distributed-systems/replicated-store run sweep                        # every R and W, in many random runs
./run distributed-systems/replicated-store run compare                      # primary and quorums side by side
./run distributed-systems/replicated-store run check "alice:x=soup@3-9" "bob:x?@12-15"        # a history of your own
./run distributed-systems/replicated-store shell                            # a shell in the go image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments.

### Natively

With Go 1.27 or newer, from this folder. The module takes the network from `../logical-clocks`, so that folder has to be
there too.

| System | Requirements | Build and run |
|---|---|---|
| Linux | Go from [go.dev/dl](https://go.dev/dl/) or the package manager | `go test ./...`, `go run ./cmd/replicas demo`, `go build -o build/replicas ./cmd/replicas` |
| macOS | Go from go.dev/dl or Homebrew (`brew install go`) | the Linux commands |
| Windows | Go from go.dev/dl or `winget install GoLang.Go` | `go test ./...`, `go run ./cmd/replicas demo`, `go build -o build\replicas.exe ./cmd/replicas` |

The commands were checked inside the container, and not natively on any system.

### Commands

```text
run          one run: what each client did and saw, and which promises were kept
sweep        every choice of R and W, in many random runs: which of them give old values
compare      primary and quorums side by side: answers, old values, lost writes and time
check        checks a history that you write yourself, as in alice:x=soup@3-9 bob:x?soup@12-15
```

`run` takes the store with `--store quorum`, `--store sync` or `--store async`, and `--n`, `--r`, `--w`. Without events, the
clients read and write at random, and replicas crash and the network splits, from `--seed`. With events, it plays a script:

```text
write:CLIENT:KEY=VALUE@TIME    the client writes
read:CLIENT:KEY@TIME           the client reads
crash:WHO@TIME                 WHO stops without a word
restart:WHO@TIME               WHO starts again
split:WHO,WHO/WHO,WHO@TIME     no message passes between the groups
heal@TIME                      the network is whole again
```

The replicas are `r1`, `r2` and so on, and every other name is a client. At the end the network is whole, all the replicas
are up, and an auditor reads every key from all of them. What it does not find is lost.

The exit status of `run` and `check` is 1 when the history is not linearizable, and that of `sweep` when R + W > N did not
keep its promise. It is 2 after a mistake. Colours turn off with `--no-color` or the `NO_COLOR` variable.

### Example

The network splits, and a write and a read need one replica each:

```text
$ replicas run --r 1 --w 1 split:alice,r1/bob,r2,r3@5 write:alice:x=soup@10 read:bob:x@40 heal@60
  client   does              from  to  when
  ───────────────────────────────────────────────────────────────────────────────────────
  alice    x = soup            10  30  ├───────────────────────┤
  bob      reads x: nothing    40  50                                      ├────────────┤
  auditor  reads x: soup               at the end, from all the replicas

  1 of 1 writes and 1 of 1 reads had an answer
✘ a read gave an old value:
    bob read x: nothing (40 to 50), after alice wrote x=soup (10 to 30)
✔ no write is lost
✘ not linearizable: no order of these 2 operations explains what they saw
  ...
```

## Concepts

### The promises

Each key is a register: a write sets it, and a read gives it back. An operation takes from its start to its answer, and its
effect is somewhere in between. The checker looks for three things, from the weakest to the strongest:

- **A lost write:** it had an answer, no later write took its place, and at the end no replica gives it back.
- **An old value:** a read gives a value that was already replaced when the read began. Precisely: the write of the value
  was over before another write began, and that one was over before the read began.
- **Not linearizable:** there is no order of all the operations that respects their times and in which every read gives the
  value of the last write before it. Both of the above are cases of this, and there are others.

A write without an answer may have happened or not, and may still happen. So nobody has to see it, and whoever does is
right.

### A primary and backups

One replica, the primary, takes all the writes and passes them on. The others are the backups. When the primary goes down,
the [Bully election](../logical-clocks/README.md#the-bully-election) chooses the next one.

```mermaid
sequenceDiagram
    participant alice
    participant r3 as r3, primary
    participant r2 as r2, backup
    alice->>r3: WRITE x=soup
    Note over r3: asynchronous: answers here
    r3->>r2: PUT x=soup v1
    r2->>r3: STORED
    Note over r3: synchronous: answers here
    r3->>alice: DONE
```

**Asynchronous:** the primary answers at once. If it goes down before the backups have the write, the next primary does not
know of it. **Synchronous:** it answers when *all* the backups have the write. Then any replica that becomes the primary has
every write that had an answer, also when there are two primaries for a while. The price is that no write has an answer
while one backup is missing.

### Quorums

All replicas are equal. A write goes to all N and is done when W have it. A read asks all N and takes the newest of the
first R answers. If R + W > N, the R and the W have a replica in common:

```mermaid
flowchart LR
    W(["a write, W = 2"]) --> r1
    W --> r2
    R(["a read, R = 2"]) --> r2
    R --> r3
    r1["r1: soup v2"]
    r2["r2: soup v2"]
    r3["r3: tea v1"]
```

"Newest" needs a version. A client that writes asks R replicas for theirs first, and takes the next number. Its own number
decides when two have the same.

**What R + W > N promises here, and under which conditions.** A read gives the latest write that had an answer before the
read began, or a newer one. This needs all of the following, and the program can take each of them away:

| Condition | Without it |
|---|---|
| versions grow from one write to the next: the version comes from R replicas | `--clocks --skew 80`: the version is the time on the clock of a client, and a later write from a slow clock is thrown away |
| replicas remember after a crash | `--forgetful`: the common replica may have forgotten |
| R and W are always counted among the same N replicas | not simulated: they never change here |

### R + W > N is not linearizable

The condition says nothing about writes that only half happened. Alice writes soup over tea, and goes down when one replica
has it:

```text
$ replicas run --r 2 --w 2 write:alice:x=tea@10 write:alice:x=soup@50 split:alice,r1/bob,carol,r2,r3@62 crash:alice@64 split:bob,r1,r2/carol,r3@70 read:bob:x@80 split:carol,r2,r3/bob,r1@105 read:carol:x@110
  client   does           from         to  when
  ───────────────────────────────────────────────────────────────────────────────────────────
  alice    x = tea          10         30  ├───────┤
  alice    x = soup         50  no answer                   ├───────────────────────────────→
  bob      reads x: soup    80         90                                 ├───┤
  carol    reads x: tea    110        120                                              ├────┤
  ...
✔ no read gave an old value
✔ no write is lost
✘ not linearizable: no order of these 4 operations explains what they saw
```

Bob asks r1 and r2, and reads soup. Carol begins after him, asks r2 and r3, and reads tea. Neither has missed a write with an
answer, so the promise holds. But the register went from soup back to tea, which one copy never does. The same happens while
a slow write is on its way, without any crash.

The repair is a read that writes: with `--write-back`, bob brings the soup to W replicas before he gives it to anybody, and
carol finds it. With it, no run of the tests was ever wrong.

The full explanation, with the argument for each claim, is in [Replication and
consistency](../notes/replication-and-consistency.md).

## The histories that were observed

**Every R and W with three replicas**, with `replicas sweep`: 200 runs for each line, with four clients, two keys, four
crashes and three splits in 3000 ticks.

| R | W | R + W > 3 | Reads answered | Writes answered | Old values | Lost writes | Runs that are not linearizable |
|---:|---:|---|---:|---:|---:|---:|---:|
| 1 | 1 | no | 99.6 % | 99.3 % | 1154 | 15 | 195 |
| 1 | 2 | no | 99.6 % | 96.0 % | 512 | 6 | 175 |
| 1 | 3 | yes | 99.6 % | 82.6 % | 0 | 0 | 85 |
| 2 | 1 | no | 97.5 % | 96.8 % | 34 | 2 | 26 |
| 2 | 2 | yes | 97.7 % | 95.8 % | 0 | 0 | 6 |
| 2 | 3 | yes | 97.6 % | 82.6 % | 0 | 0 | 0 |
| 3 | 1 | yes | 87.4 % | 86.3 % | 0 | 0 | 0 |
| 3 | 2 | yes | 87.7 % | 85.1 % | 0 | 0 | 0 |
| 3 | 3 | yes | 88.2 % | 81.3 % | 0 | 0 | 0 |

Where R = N, a value that one read has seen is seen by every later one, because all of them ask the same replicas. With
R = 2 and W = 3 the same mistake as with R = W = 2 is possible, and rare: none of these runs has it.

**Availability against consistency**, with `replicas compare`, in the same kind of trouble:

| Store | Reads answered | Writes answered | Ticks, read and write | Old values | Lost writes | Runs that are not linearizable |
|---|---:|---:|---:|---:|---:|---:|
| primary, async, reads there | 99.0 % | 95.9 % | 36, 33 | 347 | 7 | 112 |
| primary, async, reads anywhere | 99.3 % | 94.4 % | 32, 37 | 312 | 2 | 124 |
| primary, sync, reads there | 98.8 % | 79.2 % | 39, 80 | 0 | 0 | 25 |
| primary, sync, reads anywhere | 99.3 % | 77.7 % | 32, 82 | 0 | 0 | 30 |
| quorums, R=1 W=1 | 99.6 % | 99.3 % | 23, 44 | 1154 | 15 | 195 |
| quorums, R=1 W=1, repair | 99.7 % | 99.2 % | 23, 44 | 995 | 17 | 195 |
| quorums, R=2 W=2 | 97.7 % | 95.8 % | 35, 61 | 0 | 0 | 6 |
| quorums, R=2 W=2, write-back | 97.3 % | 95.7 % | 36, 62 | 0 | 0 | 0 |

- The stores that answer nearly everything give old values and lose writes.
- A synchronous primary is as careful as W = N with R = 1, and has the same holes: an unfinished write that one primary has
  shown may be missing at the next one.
- **Read repair** sends the new value to the replicas that answered a read with an old one. It makes old values a little
  rarer, and promises nothing.
- A write-back costs little, because nearly always W replicas have the value already.

The numbers come from seed 1, and the same commands give them again. `--crashes 0` leaves only the splits, and `--loss 0.1`
also loses messages.

## Tests

```sh
./run distributed-systems/replicated-store test
```

- **The checker** ([history_test.go](history/history_test.go)): 19 histories whose answer can be seen by hand, and 30,000
  random ones of up to 7 operations, compared with a search that tries every order. A history with an old value, a lost write
  or an invented value is never linearizable, and the part that is printed as the reason is never larger than it must be.
- **The promises** ([sim_test.go](sim/sim_test.go)): thousands of random runs with crashes, splits and lost messages, for 1 to
  4 replicas and every R and W. With R + W > N there is no old value and no lost write. With write-back each run is
  linearizable. A synchronous primary loses nothing, wherever the clients read. Each of these has its opposite: stores without
  the condition are caught.
- **What still has an answer** when one replica is gone, for each kind of store.
- **The replicas of a primary become equal** when the trouble is over, also when messages get lost.
- **A write happens once**, also when its answer gets lost or the primary crashes in between.
- **The number of messages** of an operation, against a formula.
- **Scripts with a known outcome, the commands and the demonstration** ([cli_test.go](internal/cli/cli_test.go)).

The checker and the replicas share no code: [history](history) reads only what the clients wrote into the log.

## Limitations

- The replicas are values in one program, on a simulated network. Their disks never fail, and never lose the last write.
- The number of replicas never changes, and none is ever replaced by another one.
- The election uses a limit on the delay of a message that is right. When messages get lost, or the network splits, there
  may be two primaries all the same.
- There is no agreement on an order of the writes, as in Raft or Paxos. A synchronous primary waits for all the backups, and
  never goes on without one that is down.
- Two writes at the same time: one of them wins, and the other one is gone. This is right for a register, and is not counted
  as lost. There are no counters, no transactions over several keys and no deletion.
- Each client does one operation at a time, and gives up after 15 times the longest delay.
- The search for an order takes exponential time in the worst case. It is for histories with a few operations at the same
  time, as here.
- A run without a mistake shows nothing about the next one. The argument why R + W > N works is in the concept note; the runs
  only look for holes in it.

## Beyond the assignment

- **A check for linearizability,** with the few operations that show the mistake, none of which is superfluous: `replicas check`.
- **Reads that write back,** which make quorums linearizable: `--write-back`.
- **Read repair** and its effect on old values: `replicas compare`.
- **A table of availability against consistency** for each kind of store: `replicas compare --crashes 0`.
- **What R + W > N silently assumes:** clocks that disagree with `--clocks --skew 80`, and replicas that forget with
  `--forgetful`. `replicas sweep` takes both.
- **Failover with a real election,** from the [logical clocks](../logical-clocks/README.md).

## References

- GIFFORD, D. K. Weighted voting for replicated data. In: Proceedings of the 7th ACM Symposium on Operating Systems
  Principles, 1979. DOI 10.1145/800215.806583.
- HERLIHY, M. P.; WING, J. M. Linearizability: a correctness condition for concurrent objects. ACM Transactions on
  Programming Languages and Systems, 12(3), 1990. DOI 10.1145/78969.78972.
- WING, J. M.; GONG, C. Testing and verifying concurrent objects. Journal of Parallel and Distributed Computing, 17(1–2),
  1993. DOI 10.1006/jpdc.1993.1015.
- ATTIYA, H.; BAR-NOY, A.; DOLEV, D. Sharing memory robustly in message-passing systems. Journal of the ACM, 42(1), 1995.
  DOI 10.1145/200836.200869.
- GILBERT, S.; LYNCH, N. Brewer's conjecture and the feasibility of consistent, available, partition-tolerant web services.
  ACM SIGACT News, 33(2), 2002. DOI 10.1145/564585.564601.
- DECANDIA, G. et al. Dynamo: Amazon's highly available key-value store. In: Proceedings of the 21st ACM SIGOPS Symposium on
  Operating Systems Principles, 2007. DOI 10.1145/1294261.1294281.
- COULOURIS, G.; DOLLIMORE, J.; KINDBERG, T. Sistemas distribuídos: conceitos e projeto. 4. ed. Bookman, 2007.
- TANENBAUM, A. S.; VAN STEEN, M. Sistemas distribuídos: princípios e paradigmas. 2. ed. Pearson, 2007.

Where and when each entry was checked is in the [distributed systems
references](../../docs/references/distributed-systems.md).
