**English** · [Português](publish-subscribe.pt-BR.md)

# Publish/subscribe and message delivery

In a system of many small programs, most of the work is getting a message from one to another while some of them are
slow, away or broken. This note explains the pattern that puts a **broker** in the middle, how the broker finds the
receivers of a message, and what "delivered" can mean when an answer may get lost. The examples are packets of MQTT, the
protocol of the broker in this area.

**Before reading:** what a TCP connection is and how its stream of bytes ends
([Sockets: TCP, UDP and HTTP](../../computer-networks/notes/sockets.md)).
**In this repository:** [the broker, its sensors and its edge node](../pubsub-broker/README.md).

## A broker in the middle

A sensor that sends its readings straight to whoever needs them has to know their addresses, wait for each one and try
again when one is away. With a broker it knows one address and one name, the **topic** of the message:

```mermaid
flowchart LR
    O["otto<br/>publishes to spa/hot-tub/noise"] --> B(("broker"))
    B -->|"subscribed to spa/hot-tub/#"| M["masseur"]
    B -->|"subscribed to spa/+/noise"| N["night guard"]
    B -.->|"subscribed to spa/bar/#: nothing"| K["kitchen"]
```

The two sides are decoupled in three ways:

- **in space:** they do not know each other, nor how many there are;
- **in time:** they do not have to be there at the same moment, when the broker keeps the message;
- **in synchronisation:** a publisher goes on as soon as the broker has the message, and a subscriber is called when one
  comes.

The price is the broker. It is one more program that can fail, and everything goes through it.

| | Direct call | Queue | Publish/subscribe |
|---|---|---|---|
| Who gets a message | the one that was called | one of the consumers | every subscriber that matches |
| The sender knows | the address of the receiver | the name of the queue | the name of the topic |
| The receiver is away | the sender gets an error | the message waits | the message waits if there is a session, and is gone if not |

## Topics and filters

A topic is a path with levels between slashes, such as `spa/hot-tub/noise`. A subscriber gives a **filter**, which is a
topic or has wildcards: `+` stands for exactly one level, and `#`, only at the end, for all the levels that follow and also
for none. The broker of this area prints this table in its demonstration:

| Filter | `spa/hot-tub/noise` | `spa/hot-tub` | `spa` | `lobby/hot-tub/noise` | `$SYS/broker/uptime` |
|---|---|---|---|---|---|
| `spa/+/noise` | yes | no | no | no | no |
| `spa/#` | yes | yes | yes | no | no |
| `+/hot-tub/#` | yes | yes | no | yes | no |
| `#` | yes | yes | yes | yes | no |
| `$SYS/#` | no | no | no | no | yes |

Topics that start with `$` are for the broker itself, and a wildcard in the first level does not reach them. Otherwise
whoever asks for `#` would also get all the counters.

### How it works: a tree of filters

Comparing a topic with each of $n$ filters takes time in proportion to $n$ for every message. A tree does better. Each
edge is one level of a filter, and the wildcards are edges like the others:

```mermaid
flowchart TB
    R((" ")) -->|spa| S((" "))
    R -->|"#"| A["archive"]
    S -->|hot-tub| H((" "))
    S -->|"+"| P((" "))
    H -->|"#"| M["masseur"]
    H -->|noise| T["thermostat"]
    P -->|noise| N["night guard"]
```

```text
visit(node, levels):
    everybody at node.child("#") gets the message      # unless a $ topic is at the root
    if levels is empty:
        everybody at node gets the message
        return
    visit(node.child(first level), the other levels)   # where the child exists
    visit(node.child("+"), the other levels)
```

### Worked example

`spa/hot-tub/noise` in the tree above:

| Node | Levels to go | `#` here | Goes on with |
|---|---|---|---|
| root | `spa` `hot-tub` `noise` | archive | `spa` |
| `spa` | `hot-tub` `noise` | | `hot-tub` and `+` |
| `spa/hot-tub` | `noise` | masseur | `noise` |
| `spa/hot-tub/noise` | none | | thermostat |
| `spa/+` | `noise` | | `noise` |
| `spa/+/noise` | none | | night guard |

Four receivers and six nodes, and a thousand other filters under `lobby/` would change nothing.

### Cost

A topic with $d$ levels follows at most two edges from each node, so it visits at most

$$
\sum_{i=0}^{d} 2^i = 2^{d+1} - 1
$$

nodes, however many filters there are. In practice most branches do not exist. The memory is proportional to the number of
levels of all the filters.

### In the code

`Tree.Visit` in [topic/tree.go](../pubsub-broker/topic/tree.go). `Match` in
[topic/topic.go](../pubsub-broker/topic/topic.go) compares one filter with one topic, and the tests use it to check the tree.

## A message on the wire

An MQTT packet is a byte with the type and four flags, the length of the rest in groups of seven bits, and the rest. This is
`31.4 dB` published to `spa/otto/noise`:

```text
33 19 00 0e 73 70 61 2f 6f 74 74 6f 2f 6e 6f 69 73 65 00 0a 33 31 2e 34 20 64 42
│  │  └ 14 └ "spa/otto/noise"                         │     └ "31.4 dB", up to the end of the packet
│  └ 25 bytes follow                                  └ packet identifier 10
└ 0011 0011: type 3 (PUBLISH); DUP 0, QoS 01, RETAIN 1
```

The length takes one byte up to 127, and one more for each factor of 128: 321 is `c1 02`, because
$321 = 65 + 2 \cdot 128$ and the first byte has its high bit set to say that another follows. Four bytes go up to 268,435,455.
Whoever reads the packet should look at this number before asking for memory, because the sender chose it.

## What "delivered" means

The broker sends a message to a subscriber. Then one of three things happens, and the broker sees the same in two of them:

```mermaid
sequenceDiagram
    participant B as broker
    participant S as subscriber
    B->>S: PUBLISH id=1
    S->>B: PUBACK id=1
    Note over B: it arrived
    B-xS: PUBLISH id=2 (lost)
    Note over B: silence
    B->>S: PUBLISH id=3
    S-xB: PUBACK id=3 (lost)
    Note over B: the same silence
```

After a silence the sender can do one of two things, and each has its price:

- **Not send again.** A message arrives **at most once**: it may be lost, and never comes twice. This is QoS 0.
- **Send again until an answer comes.** It arrives **at least once**: it is never lost, and may come twice. This is QoS 1.

No third choice of the sender gives both, because the two silences look the same. **Exactly once** needs the receiver: it
remembers what it has seen and does not act twice. QoS 2 of MQTT puts this memory in the protocol, with four packets for
each message. It can also be in the application, which is where it has to be in any case, as the next section shows.

TCP does not solve this. It repeats lost segments while the connection lives. It does not know whether the program at the
other end did anything with the bytes, and when the connection breaks, the sender does not know which of the last bytes
arrived. That is when messages are lost in real life: the subscriber stops between taking a message and acknowledging it.

### How it works: QoS 1

```text
sender:
    give the message an identifier that is not in use, and keep it
    send PUBLISH (DUP = 0)
    without a PUBACK in time, or when the connection is there again:
        send the same PUBLISH with the same identifier and DUP = 1
    with the PUBACK: forget the message; the identifier is free

receiver:
    with a PUBLISH: take over the message, and then send PUBACK
```

The order in the receiver matters. If it acknowledged first and then stopped, the message would be lost, and QoS 1 would be
at most once.

The acknowledgement covers one hop. The publisher gets its PUBACK from the broker, when the message is in the queues of the
subscribers, and the broker waits for a PUBACK from each subscriber. None of them tells the publisher whether a subscriber
did its work.

### Worked example

The link loses the first two PUBACKs, and the broker waits 5 seconds:

| Time | Packet | Broker keeps | Subscriber has |
|---|---|---|---|
| 0 s | PUBLISH id=1 | message 1 | 1 copy |
| 0 s | PUBACK id=1, lost | message 1 | |
| 5 s | PUBLISH id=1 DUP | message 1 | 2 copies |
| 5 s | PUBACK id=1, lost | message 1 | |
| 10 s | PUBLISH id=1 DUP | message 1 | 3 copies |
| 10 s | PUBACK id=1 | nothing | |

DUP says that the packet *may* have come before. It is not enough to recognise a duplicate: the first copy may have been
lost, and the identifier 1 will be used again for another message.

### Duplicates belong to the receiver

Say the edge node adds up readings and gets one of them twice. The sum is wrong, and MQTT cannot help, for the duplicate may
also come from the sensor: it did not get the PUBACK of the broker and published again, and to the broker that is a new
message. Only the two ends know that it is the same reading. There are two remedies:

- **make the operation idempotent**, so that doing it twice is the same as doing it once: "the temperature is 38" and not "the
  temperature rose by 1";
- **give each message a name of its own and remember the names.** A reading has its sensor, its number and its time, and a
  window of the edge node counts each name once.

This is an instance of the end-to-end argument: a function that needs the knowledge of the two ends cannot be completed by
what is between them.

### Order

A connection keeps the order of its packets. Sending again breaks it: with messages 1, 2 and 3 on their way and the PUBACK of
2 lost, the receiver sees 1, 2, 3, 2. Who keeps the last value is left with an old one.

The sensors of this area ran into that. Each one says `online` when it connects and `offline` when it leaves, as retained
messages. The PUBACK of `online` got lost, the sensor said `offline`, and then its timer sent `online` again, which stayed. A
sensor now waits for every PUBACK before it says `offline`. A window of one message at a time always keeps the order, at the
price of one round trip per message.

Between two publishers there is no order at all. "Which came first?" has no answer in the messages themselves, unless they
carry a clock that the programs agree on. Logical clocks are the subject of issue
[#151](https://github.com/ruanpato/computer-science-studies/issues/151).

## What the broker keeps

| Kept | For whom | Until |
|---|---|---|
| a **session**: the subscriptions, the messages without a PUBACK and those with QoS 1 that come while the client is away | one client that asked for it | the client comes back and asks for a clean one |
| a **retained message**: the last one of a topic that was published with RETAIN | every later subscriber | a new one, or an empty one |
| a **will**: a message that a client leaves when it connects | the subscribers of its topic | the client says DISCONNECT; if it goes away in any other way, the broker publishes it |

A will with RETAIN and a retained `online` together give the state of a device: whoever asks, at any time, gets `online` or
`offline`.

### Is it dead or slow?

The broker finds out that a client is gone when the connection breaks, or when the client says nothing for one and a half
times the **keep-alive** that it announced. A device that loses its power sends no goodbye, and its silence looks like that
of a slow network. A short limit notices a failure soon and takes slow clients for dead ones; a long one is wrong less often
and later. No limit is always right while a message may take any time, which is why systems that choose a leader or replicate
data have to work also when a suspicion is wrong
([#151](https://github.com/ruanpato/computer-science-studies/issues/151) and
[#152](https://github.com/ruanpato/computer-science-studies/issues/152)).

## A slow subscriber

A publisher sends 1000 messages per second and a subscriber takes 100. The broker has three choices, and none is free:

- **keep them**, and run out of memory after a while;
- **slow the publisher down**, and with it all the other subscribers of the topic;
- **drop some**, and say how many.

The broker of this area puts a limit on the queue of each client and drops what comes after it. Two things follow. Routing a
message never waits for a client: it puts the message in the queues, and the writer goroutine of each connection empties its
own. And "at least once" is true *while the queue has room*, a condition that every real broker has in some form.

How long the queue lasts is a division. With arrivals at $\lambda$ messages per second, departures at $\mu < \lambda$ and
room for $Q$ messages, it is full after

$$
t = \frac{Q}{\lambda - \mu}
$$

seconds: with room for 10,000 messages, about 11 seconds in the example.

## Summaries over windows of time

An edge node stands near the sensors and sends a summary instead of every reading. It cuts time into **windows** of equal
length that follow one another. The window of a reading with time $t$ and windows of length $w$ starts at

$$
t - (t \bmod w).
$$

The time is the one at which the reading was **measured**, not the one at which it arrived. Otherwise a break in the network
of a minute would move the readings of a minute into the window in which the connection came back.

Measured time raises a question: when is a window complete? A late reading may always come. The edge node waits a **grace**
$g$ after the end of the window, publishes the summary and counts what comes later. A long grace gives more complete and later
summaries.

### Worked example

Windows of 10 s, a grace of 2 s:

| Arrives at | Reading | Measured at | What happens |
|---|---|---|---|
| 1 s | otto 1: 38 | 0 s | window 0–10: 38 |
| 6 s | gus 1: 41 | 5 s | window 0–10: 38, 41 |
| 7 s | gus 1: 41 | 5 s | the same name: a duplicate, not counted |
| 10.1 s | otto 3: 50 | 10 s | window 10–20: 50 |
| 11 s | otto 2: 39.5 | 9.999 s | window 0–10 is still open: 38, 41, 39.5 |
| 12 s | | | window 0–10 is closed: 3 readings, from 38 to 41, mean 39.5 |
| 13 s | gus 2: 99 | 9 s | too late: counted as late |

### In the code

`Aggregator` in [iot/edge.go](../pubsub-broker/iot/edge.go), and `TestWindows` in
[iot/iot_test.go](../pubsub-broker/iot/iot_test.go) goes through this table. Sending again is `session.next` in
[broker/session.go](../pubsub-broker/broker/session.go).

## Common mistakes

- **Taking QoS 1 for "processed".** The PUBACK of the broker says that the broker has the message.
- **Acknowledging before the work is done.** A program that stops in between loses the message.
- **Trusting DUP to find duplicates.** A copy without DUP can be a duplicate, and one with DUP can be the first to arrive.
- **Two clients with the same identifier.** The broker closes the first connection, the first client connects again, and they
  throw each other out for ever.
- **Forgetting the `/` at the start.** `/spa` has an empty first level and is not `spa`.
- **Subscribing with `#` in production.** It gets every message of everybody.
- **Testing a retransmission with a `sleep`.** The test is slow and fails on a busy machine. A clock that the test moves is
  fast and exact.

## Check yourself

1. Does `+/+` match `/spa`? And `+`? Try `pubsub match '+/+' /spa`.
2. A subscriber has the filters `a/#` with QoS 0 and `a/b` with QoS 1. A message comes to `a/b` with QoS 1. How many copies
   does the broker of this area send, and with which QoS? Look for the answer in `TestQoS`.
3. In the worked example of QoS 1, the subscriber adds up the messages. Which name for each message would make the sum right?
4. Why does a sensor leave its will when it connects, and not when it notices that its battery is ending?
5. Start `pubsub up --sensors 2 --for 10s`, and then the same with `--window 500ms`. What happens to the number of messages
   that the edge node sends, compared with the readings that it gets?

## References

Where each entry was checked is in the [distributed systems references](../../docs/references/distributed-systems.md).

- BANKS, A.; GUPTA, R. (ed.). MQTT Version 3.1.1. OASIS Standard, 2014. Chapter 3 for the packets, section 4.3 for the
  qualities of service, 4.4 and 4.6 for sending again and order, and 4.7 for topics.
- EUGSTER, P. T.; FELBER, P. A.; GUERRAOUI, R.; KERMARREC, A.-M. The many faces of publish/subscribe. ACM Computing Surveys,
  35(2), 2003. The three ways of decoupling, and a comparison with other kinds of communication.
- SALTZER, J. H.; REED, D. P.; CLARK, D. D. End-to-end arguments in system design. ACM Transactions on Computer Systems, 2(4),
  1984. Why duplicates and acknowledgements belong to the two ends.
- AKIDAU, T. et al. The dataflow model. Proceedings of the VLDB Endowment, 8(12), 2015. Windows over the time of the events,
  and the question of when they are complete.
- COULOURIS, G.; DOLLIMORE, J.; KINDBERG, T. Sistemas distribuídos: conceitos e projeto. 4. ed. Bookman, 2007. Events and
  notifications, and failure models.
- TANENBAUM, A. S.; VAN STEEN, M. Sistemas distribuídos: princípios e paradigmas. 2. ed. Pearson, 2007. Message-oriented
  communication, and systems based on coordination.
- LIU, M. L. Distributed Computing: Principles and Applications. Pearson/Addison Wesley, 2004. The message paradigm and the
  publish/subscribe model beside the others.
