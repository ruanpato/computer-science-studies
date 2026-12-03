**English** · [Português](README.pt-BR.md)

# Publish/subscribe broker with simulated devices

An MQTT 3.1.1 broker written from the specification, with a spa for capybaras around it: sensors that publish
readings, an edge node that turns them into summaries, and a dashboard. It shows what a message broker decouples, what
"at least once" costs when an acknowledgement gets lost, and what a receiver does with a message that comes twice.

| | |
|---|---|
| Area | [Distributed systems](../README.md) |
| Language and tools | Go 1.27, standard library only; `gofmt`, `go vet`, `go test -race` |
| Runs in | `go`, with the service `mqtt` (Mosquitto), which the tests compare with this broker |

The work is in Go because a broker is mostly goroutines that wait for a network, and the standard library has the
network, the race detector and a simulated clock for tests.

## What it asks

Build a message broker and a small Internet of Things around it:

- a broker over TCP, to which clients connect, subscribe, unsubscribe, publish and say goodbye;
- topics with levels, and subscriptions with a wildcard for one level and one for all the levels that follow;
- two qualities of service: send and forget, and send again until the other side acknowledges;
- simulated sensors that publish readings, each kind at its own rate;
- an edge node that subscribes to the readings and publishes a summary of each window of time;
- one command that starts all of it.

## Which protocol

It is the real protocol, MQTT version 3.1.1, the OASIS standard of 29 October 2014, so that other programs can talk to
it. The errors name the statement of the specification that a packet breaks, such as `[MQTT-3.3.1-4]`.

| Part of MQTT 3.1.1 | Here |
|---|---|
| CONNECT, CONNACK, PUBLISH, PUBACK, SUBSCRIBE, SUBACK, UNSUBSCRIBE, UNSUBACK, PINGREQ, PINGRESP, DISCONNECT | all of it |
| topics, wildcards, topics with `$` | all of it |
| QoS 0 and 1, sessions that are kept, retained messages, wills, keep-alive | all of it, in memory |
| QoS 2 | absent: a subscription that asks for 2 is granted 1, as the specification allows; a PUBLISH with QoS 2 ends the connection, which it does not allow; a will with QoS 2 is delivered with 1 |
| user name and password | read and ignored: everybody may connect |
| TLS, WebSocket | absent |
| MQTT 3.1 and 5 | absent: an MQTT 5 client gets the answer "unacceptable protocol version" |

One thing goes past the specification: it asks for a message to be sent again when a client comes back, and this broker
also does it after five seconds without a PUBACK. `--retry 0` turns that off.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run distributed-systems/pubsub-broker test                   # gofmt, go vet and every test, with the race detector
./run distributed-systems/pubsub-broker demo                   # ten scenes, without input
./run distributed-systems/pubsub-broker run up                 # broker, sensors, edge node and subscriber, until Ctrl+C
./run distributed-systems/pubsub-broker run up --dashboard     # the same, with the dashboard
./run distributed-systems/pubsub-broker run bench              # throughput and latency
./run distributed-systems/pubsub-broker run help               # every command
./run distributed-systems/pubsub-broker shell                  # a shell in the go image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments.

### Natively

With Go 1.27 or newer, from this folder:

| System | Requirements | Build and run |
|---|---|---|
| Linux | Go from [go.dev/dl](https://go.dev/dl/) or the package manager | `sh start.sh`, `go test ./...`, `go run ./cmd/pubsub demo` |
| macOS | Go from go.dev/dl or Homebrew (`brew install go`) | the Linux commands |
| Windows | Go from go.dev/dl or `winget install GoLang.Go` | `go run ./cmd/pubsub up`, `go test ./...`, `go run ./cmd/pubsub demo` |

`start.sh` builds the program and runs `pubsub up`. `go test -race` also needs a C compiler. The comparison with
Mosquitto is skipped unless the variable `MQTT_REFERENCE` has the address of one, such as `localhost:1883`. The commands
were checked inside the container, and not natively on any system.

To see the parts one by one, give each one a terminal:

```sh
go build -o build/pubsub ./cmd/pubsub
build/pubsub broker --trace                         # every packet, with an arrow from its sender
build/pubsub sub 'spa/#'                            # what goes through
build/pubsub sensors --n 4 --every 2s,noise=250ms   # a reading every 2 s, and of noise every 250 ms
build/pubsub edge --window 10s
build/pubsub pub --retain spa/news 'the orange pool is open'
```

The broker listens on 127.0.0.1:1883, and `--addr` chooses another address. `COMMAND --help` lists the flags. Colours
turn off with `--no-color` or the `NO_COLOR` variable.

### Example

The first lines of `pubsub up --sensors 4 --window 2s --every 500ms,noise=250ms`:

```text
broker     │ listening on 127.0.0.1:45335
broker     │ 15:16:06.703 anonymous-1 connected from 127.0.0.1:48178
edge       │ the edge node summarises spa/readings/+/+/+ in windows of 2s
sensors    │ 4 sensors publish to 127.0.0.1:45335 with QoS 1
broker     │ 15:16:06.710 edge connected from 127.0.0.1:48186
broker     │ 15:16:06.711 sensor-gus connected from 127.0.0.1:48192
...
edge       │ 15:16:08.0–15:16:10.0 hot-tub/temperature: 4 readings of 1 sensor, 40.4 to 40.8, mean 40.53 °C
edge       │ 15:16:08.0–15:16:10.0 steam-room/noise: 8 readings of 1 sensor, 32.5 to 41.8, mean 37.35 dB
```

And a scene of the demonstration, in which the link to a subscriber loses the first two acknowledgements:

```text
otto     → broker  PUBLISH spa/alarm qos=1 id=1 (14 bytes)
otto     ← broker  PUBACK id=1
masseur  ← broker  PUBLISH spa/alarm qos=1 id=1 (14 bytes)
masseur  ✘ lost    PUBACK id=1
masseur  ← broker  PUBLISH spa/alarm qos=1 id=1 DUP (14 bytes)
masseur  ✘ lost    PUBACK id=1
masseur  ← broker  PUBLISH spa/alarm qos=1 id=1 DUP (14 bytes)
masseur  → broker  PUBACK id=1
```

## The parts

```mermaid
flowchart LR
    S1["sensor otto"] -->|"spa/readings/hot-tub/temperature/otto"| B(("broker"))
    S2["sensor mildred"] -->|"spa/readings/steam-room/noise/mildred"| B
    B -->|"spa/readings/+/+/+"| E["edge node"]
    E -->|"spa/summary/steam-room/noise"| B
    B -->|"spa/summary/#"| U["subscriber"]
    B -->|"spa/# and $SYS/broker/#"| D["dashboard"]
```

| Package | What it has |
|---|---|
| [packet](packet/) | the bytes of the packets, in both directions |
| [topic](topic/) | the rules for topics and filters, and the tree that finds the subscriptions of a topic |
| [broker](broker/) | sessions, queues, retransmission, retained messages and wills |
| [client](client/) | a client that keeps what was not acknowledged for its next connection |
| [iot](iot/) | the sensors, their signals and the edge node |
| [internal/lossy](internal/lossy/) | a link that loses the packets it is told to, for the tests and the demonstration |
| [internal/cli](internal/cli/) | the commands |

| Topic | Message |
|---|---|
| `spa/readings/<room>/<kind>/<sensor>` | one reading: `{"sensor":"otto","seq":12,"value":40.5,"unit":"°C","at":"..."}` |
| `spa/status/<sensor>` | `online` or `offline`, retained; `offline` is also the will of the sensor |
| `spa/summary/<room>/<kind>` | the last window: readings, duplicates, sensors, least, mean and greatest value, retained |
| `$SYS/broker/...` | counters of the broker, every second, retained |

## Concepts

- **Decoupling.** A publisher names a topic and not a receiver. The two sides do not know each other, and with a kept
  session they do not have to be connected at the same time.
- **The tree of filters.** Each level of a filter is an edge of a tree, and `+` and `#` are edges like the others. A topic
  of $d$ levels follows at most two edges per level, so it visits at most $2^{d+1}$ nodes, whatever the number of
  subscriptions.
- **At least once.** With QoS 1 the sender keeps a message until its PUBACK. When nothing comes back, the sender cannot
  tell a lost message from a lost answer, so it sends again, and the receiver may get two. The broker does that on each side
  of itself, separately: with the publisher and with each subscriber.
- **Duplicates.** The edge node numbers nothing itself: each reading has the name of its sensor, its number and its time,
  and a window counts each of these once.
- **Order.** A message that is sent again may arrive after a newer one. A sensor that leaves therefore waits for the PUBACK
  of everything else before it says `offline`, and the edge node publishes one summary of a topic at a time; otherwise an
  old message could stay as the retained one. Between two publishers there is no order; [logical
  clocks](../logical-clocks/README.md) would give one.
- **Slow receivers.** Routing puts a message in the queue of each session and waits for nobody. A subscriber that does not
  read fills its own queue, and the broker drops what does not fit, counts it, and closes the connection after ten seconds.
- **Windows.** A reading belongs to a window by the time at which it was measured. A window stays open for a grace after its
  end, for the readings that are late.

The full explanation is in [Publish/subscribe and message delivery](../notes/publish-subscribe.md).

## Tests

```sh
./run distributed-systems/pubsub-broker test
```

- **Packets** ([packet](packet/packet_test.go)): each one against bytes worked out by hand from the tables of the
  specification, every packet cut at every byte, 23 packets that break a rule, 2000 series of random packets that go to
  bytes and back, and a fuzz test, which `go test ./packet -fuzz FuzzRead` runs for as long as you want.
- **Topics** ([topic](topic/topic_test.go)): the examples of the specification, and the tree against a comparison of every
  filter with every topic, while random subscriptions come and go.
- **Broker** ([broker](broker/broker_test.go)): connections in memory under the simulated clock of `testing/synctest`. The
  clock moves only when every goroutine waits, so a test sees a message sent again after exactly 5 and 10 seconds, takes no
  time and does not depend on the load of the machine. Here are also the clients that stop in the middle of a packet,
  announce 256 MiB, never read, or connect twice.
- **Against Mosquitto** ([broker](broker/mosquitto_test.go)): the same conversations with both brokers, packet by packet;
  wrong bytes, which both have to refuse; and 60 random filters with 60 random topics.
- **Delivery over TCP** ([client](client/client_test.go)): QoS 0 with five publishers and four subscribers; QoS 1 with a
  third of the PUBACKs lost on both sides of the broker, where every message arrives and some arrive twice; and sessions
  over a link that breaks again and again. The test chooses which packets are lost.
- **Devices** ([iot](iot/iot_test.go)): the windows against a direct computation on random orders and repetitions, and eight
  sensors with an edge node over a bad link, whose summaries have to count each reading once.
- **Commands** ([internal/cli](internal/cli/cli_test.go)): the program from the outside, with its processes, its mistakes
  and the whole demonstration.

No test waits for a fixed time: it waits for a condition, and a limit ends it when the condition never comes. A test that
compares brokers prints the two conversations when they differ.

## Limitations

- Everything is in memory. When the broker stops, the sessions, the queues and the retained messages are gone.
- At least once holds while the queue of a client has room, 10,000 messages by default (`--queue`). After that the broker
  drops messages, also those with QoS 1, and only the counter `dropped` tells. A session that is kept stays until the client
  comes back with a clean one: there is no expiry.
- Anybody who reaches the address can connect, read and publish everything. The broker listens only on this machine unless
  `--addr` says otherwise, and it should stay there.
- There is no QoS 2, TLS, WebSocket or MQTT 5, and there is one broker: no cluster and no bridge.
- A new subscription compares its filter with every retained message, one by one.
- A message larger than 1 MiB ends the connection of who sends it.
- A sensor without a broker goes on only when it has one again, and what it would have measured meanwhile is missing.
- The edge node trusts the clocks of the sensors, and keeps its open windows only in memory.

## Beyond the assignment

- **The real protocol**, compared with Mosquitto: `mosquitto_sub -V mqttv311` and `mosquitto_pub -V mqttv311` also work with
  this broker.
- **A dashboard** with the rate of messages, the latest readings, their trend, the readings that got lost and the last
  windows: `pubsub up --dashboard`, or `pubsub watch` for a broker that is running.
- **Retained messages, wills, kept sessions and keep-alive:** scenes 5 and 6 of the demonstration.
- **A trace of every packet:** `pubsub broker --trace`.
- **Duplicates taken out** by the edge node: scene 7.
- **A benchmark**, `pubsub bench`, with pairs of a publisher and a subscriber, each pair with a topic of its own, and
  messages of 100 bytes. The first number comes from publishers that send as fast as they can; with QoS 1, each one waits
  when 20 messages have no PUBACK. The latencies come from a second run, at 1000 messages per second over all pairs. One run
  in the container, on a laptop with 16 threads, with the clients and the broker in the same process:

  | QoS | Pairs | Messages/s | Latency: median | 99 % | Greatest |
  |---|---:|---:|---:|---:|---:|
  | 0 | 1 | 314,000 | 0.05 ms | 0.16 ms | 0.92 ms |
  | 0 | 10 | 919,000 | 0.07 ms | 0.20 ms | 0.31 ms |
  | 0 | 50 | 1,156,000 | 0.06 ms | 0.20 ms | 0.71 ms |
  | 0 | 200 | 1,276,000 | 0.08 ms | 0.22 ms | 0.73 ms |
  | 1 | 1 | 109,000 | 0.07 ms | 0.22 ms | 0.57 ms |
  | 1 | 10 | 302,000 | 0.06 ms | 0.23 ms | 0.53 ms |
  | 1 | 50 | 642,000 | 0.06 ms | 0.17 ms | 0.31 ms |
  | 1 | 200 | 715,000 | 0.06 ms | 0.16 ms | 1.00 ms |

  Each pair has its own goroutines, so more pairs do more at the same time. A message with QoS 1 takes four packets instead
  of two, and its publisher may have only 20 on their way. At 1000 messages per second the latency does not grow with the
  number of pairs. No real network is in between, so the numbers say what the program costs and not what a user would see.

## Credits

The first version of this project was a team project.

## References

- BANKS, A.; GUPTA, R. (ed.). MQTT Version 3.1.1. OASIS Standard, 29 October 2014.
- EUGSTER, P. T.; FELBER, P. A.; GUERRAOUI, R.; KERMARREC, A.-M. The many faces of publish/subscribe. ACM Computing Surveys,
  35(2), 2003. DOI 10.1145/857076.857078.
- COULOURIS, G.; DOLLIMORE, J.; KINDBERG, T. Sistemas distribuídos: conceitos e projeto. 4. ed. Bookman, 2007.
- TANENBAUM, A. S.; VAN STEEN, M. Sistemas distribuídos: princípios e paradigmas. 2. ed. Pearson, 2007.

Where and when each entry was checked is in the
[distributed systems references](../../docs/references/distributed-systems.md).
