**English** · [Português](README.pt-BR.md)

# Distributed systems

Programs that run apart, talk only by messages and have to go on when a message or a program gets lost. Each folder below
is a work of its own, with its README, its `work.toml` and its tests.

| Work | What it shows | Runs in |
|---|---|---|
| [pubsub-broker](pubsub-broker/README.md) | `pubsub`: an MQTT 3.1.1 broker over TCP with topic wildcards, QoS 0 and 1, acknowledgement and retransmission, kept sessions, retained messages and wills; simulated sensors; an edge node that summarises their readings in windows of time and takes duplicates out; a command that starts all of it as processes; a dashboard, a trace of every packet and a benchmark. The tests lose acknowledgements on purpose, move a simulated clock and compare the broker with Mosquitto | `go`, with the service `mqtt` |

From the root of the repository:

```sh
./run distributed-systems/pubsub-broker test                  # every test, with the race detector
./run distributed-systems/pubsub-broker demo                  # ten scenes, without input
./run distributed-systems/pubsub-broker run up --dashboard    # a broker, ten sensors, an edge node and the dashboard
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The README of each work gives the native commands.

The works of this area are written in Go: goroutines and channels are close to the processes and messages of the theory,
and the standard library has the network and a simulated clock for tests.

## Concepts

| Note | What it explains |
|---|---|
| [Publish/subscribe and message delivery](notes/publish-subscribe.md) | a broker in the middle and what it decouples, topics and wildcards and the tree that matches them, a message on the wire, at most once, at least once and exactly once, duplicates and the two ends, order, sessions, retained messages and wills, silence and failure, slow subscribers, and windows over measured time, with a worked example of each on the broker |

Two subjects have no work yet: time, order and the election of a leader
([#151](https://github.com/ruanpato/computer-science-studies/issues/151)), and replication and consistency
([#152](https://github.com/ruanpato/computer-science-studies/issues/152)). The note says where each one starts.

The books, papers and standards are in the [distributed systems references](../docs/references/distributed-systems.md).
