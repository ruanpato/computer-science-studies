**English** · [Português](README.pt-BR.md)

# Distributed systems

Programs that run apart, talk only by messages and have to go on when a message or a program gets lost. And programs that
share one computation, as threads or as processes, to have it sooner. Each folder below is a work of its own, with its README,
its `work.toml` and its tests.

| Work | What it shows | Runs in |
|---|---|---|
| [pubsub-broker](pubsub-broker/README.md) | `pubsub`: an MQTT 3.1.1 broker over TCP with topic wildcards, QoS 0 and 1, acknowledgement and retransmission, kept sessions, retained messages and wills; simulated sensors; an edge node that summarises their readings in windows of time and takes duplicates out; a command that starts all of it as processes; a dashboard, a trace of every packet and a benchmark. The tests lose acknowledgements on purpose, move a simulated clock and compare the broker with Mosquitto | `go`, with the service `mqtt` |
| [chord](chord/README.md) | `chord` and the Go package `chord`: a simulation of a distributed hash table on a ring, with consistent hashing, finger tables and a count of the hops; nodes that join, say goodbye and fail; stabilisation, lists of successors and copies of the keys; a drawing of the ring, lookups explained step by step, a language of events, simulations from a seed, and charts of the load and of the hops. Every lookup is compared with a search of the whole ring, and after each simulation everything that every node knows is checked | `go` |
| [logical-clocks](logical-clocks/README.md) | `clocks` and the Go package `simnet`: a network of processes with simulated time and delays from a seed, in which processes crash and start again, messages get lost and the network splits. Lamport and vector clocks for every event, a timeline, the total order, the relation of each pair and a space-time diagram; the Bully election and one on a ring, with random crashes, counts of their messages, and what happens when the limit on the delay is wrong. The clocks are compared with the causal paths of the messages | `go` |
| [replicated-store](replicated-store/README.md) | `replicas`: a replicated key-value store on the simulated network of the logical clocks, with a primary and backups, synchronous or not, whose primary is chosen by the Bully election, or with quorums with any N, R and W, versions, read repair and reads that write back. Clients read and write while replicas crash, messages get lost and the network splits. A checker that knows only what the clients did and saw looks for old values, lost writes and histories that are not linearizable, and shows the few operations that are to blame; tables of every R and W, and of availability against consistency | `go` |
| [parallel-speedup](parallel-speedup/README.md) | `speedup`: matrix multiplication and prefix sum, sequential, with OpenMP and with MPI, with the same bits from every number of threads and processes. The loops in three orders, blocked for the cache among them; a prefix sum in two steps, whose limit comes from its additions, and a step between the processes that is compared with `MPI_Scan`. Times, speedup, efficiency and the serial part of Amdahl's law, with strong and weak scaling, as tables and charts. Helgrind looks for data races on a small OpenMP library made of POSIX threads | `c-cpp` |

From the root of the repository:

```sh
./run distributed-systems/pubsub-broker test                  # every test, with the race detector
./run distributed-systems/pubsub-broker demo                  # ten scenes, without input
./run distributed-systems/pubsub-broker run up --dashboard    # a broker, ten sensors, an edge node and the dashboard
./run distributed-systems/chord test                          # every test of the distributed hash table
./run distributed-systems/chord demo                          # nine scenes, without input
./run distributed-systems/chord run simulate                  # 200 rounds in which nodes join, leave and fail
./run distributed-systems/logical-clocks test                 # every test of the clocks and the elections
./run distributed-systems/logical-clocks demo                 # twelve scenes, without input
./run distributed-systems/logical-clocks run timeline         # processes that write to each other, with their clocks
./run distributed-systems/replicated-store test               # every test of the replicated store
./run distributed-systems/replicated-store demo               # eleven scenes, without input
./run distributed-systems/replicated-store run sweep          # which R and W give old values
./run distributed-systems/parallel-speedup test               # every test of the programs with OpenMP and MPI
./run distributed-systems/parallel-speedup demo               # nine scenes, without input
./run distributed-systems/parallel-speedup run study          # times, speedups and charts of this machine
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The README of each work gives the native commands.

Most works of this area are written in Go: goroutines and channels are close to the processes and messages of the theory,
and the standard library has the network and a simulated clock for tests. `parallel-speedup` is in C, the language in which
OpenMP and MPI are at home.

## Concepts

| Note | What it explains |
|---|---|
| [Publish/subscribe and message delivery](notes/publish-subscribe.md) | a broker in the middle and what it decouples, topics and wildcards and the tree that matches them, a message on the wire, at most once, at least once and exactly once, duplicates and the two ends, order, sessions, retained messages and wills, silence and failure, slow subscribers, and windows over measured time, with a worked example of each on the broker |
| [Consistent hashing and Chord](notes/consistent-hashing-and-chord.md) | why the remainder of a hash moves nearly every key, the ring and the successor, how uneven the load is and what virtual nodes do about it, finger tables and the logarithm, joining and stabilisation, goodbyes, failures, lists of successors and copies, and what Chord does not promise, with a worked example of each on the ring that the program draws |
| [Logical clocks and the election of a leader](notes/logical-clocks-and-election.md) | what "before" means without a common clock, causal paths and concurrent events, Lamport clocks and the total order, vector clocks and why they need an entry for each process, what an election has to assume about time, the Bully election, one on a ring and how many messages they take, limits that are wrong and networks that split, with a worked example of each from the simulation |
| [Replication and consistency](notes/replication-and-consistency.md) | what a reader may expect, stale reads, lost writes and writes without an answer, linearizability and how to check a history, a primary that waits for its backups and one that does not, quorums with R + W > N and what else they need, why they are not linearizable and how a read that writes back helps, and what a split network costs, with a worked example of each from the simulation |
| [Parallel programs and their speedup](notes/parallel-programs-and-speedup.md) | threads that share a memory and processes that send messages, how the work is split, speedup and efficiency, Amdahl's law and the serial part that measurements point to, problems that grow with the workers, the messages of a matrix multiplication and the order of its loops, the prefix sum in two steps, why it gains at most half, doubling between processes, integers against doubles, and how to find a data race, with worked examples |

The books, papers and standards are in the [distributed systems references](../docs/references/distributed-systems.md).
