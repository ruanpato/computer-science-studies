**English** · [Português](distance-vector-routing.pt-BR.md)

# Distance-vector routing

A router that receives a packet for another network has to choose the neighbour that brings it closest.
In distance-vector routing no router sees the whole network: each one keeps the cost it knows to every
destination and tells its neighbours, and from what the neighbours say it works out the next hop. This
note explains that exchange, the Bellman-Ford equation behind it, the timers of a real router and the way it
fails, and then the UDP sockets, the message and the queue that the routing program of this area builds on.

**Before reading:** C, pointers and linked lists ([linear structures](../../algorithms-and-data-structures/notes/linear-structures.md)),
and graphs: vertices joined by edges with a weight ([graphs](../../algorithms-and-data-structures/notes/graphs.md)).
**In this repository:** [the routing protocol](../routing-protocol/README.md), and, for sockets in general,
[Sockets: TCP, UDP and HTTP](sockets.md).

## Routing as a graph

A network is a graph: each router is a vertex, each link an edge, and each link has a cost $c(x, v) > 0$,
which may stand for delay, distance or price. The cost of a path is the sum of the costs of its links, and
routing means finding, for every pair of routers, the path of least cost. A router only has to know the
first link of that path, the **next hop**: the next router does the same for the rest.

The topology of the program is in `routing-protocol/src/config/links.config`, one link per line, as
`router_a router_b cost`:

```text
1 2 10
1 3 15
2 4 2
2 5 5
3 4 2
4 6 10
5 6 5
```

```mermaid
graph LR
    R1((1)) ---|10| R2((2))
    R1 ---|15| R3((3))
    R2 ---|2| R4((4))
    R2 ---|5| R5((5))
    R3 ---|2| R4
    R4 ---|10| R6((6))
    R5 ---|5| R6
```

## The distance vector and the Bellman-Ford equation

Let $d_x(y)$ be the cost of the cheapest path from router $x$ to router $y$, and $N(x)$ the neighbours of
$x$. Any path from $x$ to $y$ starts with a link to some neighbour $v$ and goes on from $v$; the cheapest
one goes on along the cheapest path from $v$. That gives the **Bellman-Ford equation**:

```math
d_x(y) = \min_{v \in N(x)} \bigl\{\, c(x, v) + d_v(y) \,\bigr\}, \qquad d_x(x) = 0.
```

The **distance vector** of $x$ is the list $`D_x = [\, D_x(y) : y \text{ a router} \,]`$ of the costs $x$
knows today. The neighbour $v$ that gives the minimum is the next hop to $y$.

### How it works

The distributed version runs on every router at once, each with only its own links and what its
neighbours send:

```text
at start:
    D_x(x) = 0, and D_x(y) = infinity for every other y
    send D_x to every neighbour

when a vector D_v arrives from neighbour v, or the cost of a link changes:
    for each destination y:
        D_x(y) = min over the neighbours v of c(x, v) + D_v(y)
        next_hop_x(y) = the v that gives that minimum
    if D_x changed:
        send D_x to every neighbour
```

No router waits for the others: vectors arrive in any order and each one may change the table. If every
router sends its vector at the same time in **rounds**, then after round $k$

```math
D_x^{(k)}(y) = \min_{v \in N(x)} \bigl\{\, c(x, v) + D_v^{(k-1)}(y) \,\bigr\}
```

is the cost of the cheapest path from $x$ to $y$ that uses at most $k$ links. With $n$ routers a cheapest
path has at most $n - 1$ links, so the vectors stop changing after at most $n - 1$ rounds.

### Worked example

On the topology above, in rounds, with $\infty$ for a destination not heard of yet. The vector of router 1
lists the costs to routers 1 to 6:

| Round | $D_1$ | What changed |
|---|---|---|
| 1 | $[0, 10, 15, \infty, \infty, \infty]$ | router 1 knows its own links |
| 2 | $[0, 10, 15, 12, 15, \infty]$ | router 2 said $D_2(4) = 2$ and $D_2(5) = 5$: $10 + 2$ and $10 + 5$ |
| 3 | $[0, 10, 14, 12, 15, 20]$ | router 2 said $D_2(3) = 4$ (through 4) and $D_2(6) = 10$ (through 5) |
| 4 | $[0, 10, 14, 12, 15, 20]$ | nothing: the vectors are stable |

Round 3 is where the vector learns something the links do not show. To reach router 3, router 1 compares

```math
D_1(3) = \min \bigl\{\, c(1, 2) + D_2(3),\; c(1, 3) + D_3(3) \,\bigr\} = \min \{\, 10 + 4,\; 15 + 0 \,\} = 14,
```

so the direct link of cost 15 loses to the path 1, 2, 4, 3. The longest cheapest path, from 1 to 6 or from
3 to 5, has 3 links, which is why the vectors are stable after round 3.

When the rounds end, each router holds its row of this table, distance and next hop:

| From \ to | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| 1 | 0 | 10 via 2 | 14 via 2 | 12 via 2 | 15 via 2 | 20 via 2 |
| 2 | 10 via 1 | 0 | 4 via 4 | 2 via 4 | 5 via 5 | 10 via 5 |
| 3 | 14 via 4 | 4 via 4 | 0 | 2 via 4 | 9 via 4 | 12 via 4 |
| 4 | 12 via 2 | 2 via 2 | 2 via 3 | 0 | 7 via 2 | 10 via 6 |
| 5 | 15 via 2 | 5 via 2 | 9 via 2 | 7 via 2 | 0 | 5 via 6 |
| 6 | 20 via 5 | 10 via 5 | 12 via 4 | 10 via 4 | 5 via 5 | 0 |

A data message from 1 to 6 goes to 2, which sends it to 5, which sends it to 6: $10 + 5 + 5 = 20$.

### Cost

Each round, every router sends its vector of $n$ costs over each of its links, both ways: $2|E|$ messages
of $O(n)$ costs for $|E|$ links. Router $x$ recomputes its vector in $O(|N(x)| \cdot n)$. With at most
$n - 1$ rounds before the vectors are stable, the whole computation is

$$
O\bigl(n \cdot |E| \cdot n\bigr) = O(n^2 |E|)
$$

steps summed over the routers: the cost of running the Bellman-Ford algorithm once from each router,
spread over the routers.

### In the code

`load_link_config` in `src/services/link.c` reads `links.config`, and `list_neighbours` takes from it the links
of one router: the only ones that it is allowed to know. `src/services/distributed_bellman_ford.c` holds the
table. For each neighbour, `tp_neighbour` keeps the cost of the link and the last vector that came, and
`compute_route` is the equation:

```c
for (int i = 0; i < table->amount_of_neighbours; i++) {
    const tp_neighbour *neighbour = &table->neighbours[i];
    if (!neighbour->reachable)
        continue;
    int cost = neighbour->link_cost + announced_cost(neighbour, route->destination_router_id);
```

It runs again for every destination when a vector comes (`receive_vector`), when a neighbour is lost
(`lose_neighbour`) and when a cost changes (`change_link_cost`). Nothing in that file sends or waits, so
`tests/routing_tables.c` can deliver vectors between ten tables in memory, in a random order, and compare the
result with the Floyd-Warshall algorithm.

## From rounds to a running router

Routers have no rounds: each one runs at its own pace, and a vector may be lost. Three rules take the place of
the rounds.

1. **Periodic vectors.** A router sends its vector to each neighbour every $T$ seconds, even if nothing changed.
   A vector that was lost is replaced by the next one, so nothing has to be acknowledged.
2. **Triggered vectors.** When its table changes, a router sends the vectors at once instead of waiting for the
   next period.
3. **Silence is failure.** A neighbour that sent nothing for some multiple of $T$ is lost: its vector is forgotten
   and the table is computed without it. One vector that comes is enough to have it back.

The vectors that say "I am still here" are the same that carry the costs. RIP sends one every 30 seconds and gives
a route up after 180 seconds without news of it.

### Worked example

With $T = 100$ ms and a limit of 500 ms, router 4 of `links.config` is killed:

| When | What happens |
|---|---|
| 0 ms | router 4 dies; its last vectors are up to 100 ms old |
| 400 to 500 ms | routers 2, 3 and 6 count 500 ms since the last vector, each from its own moment, and lose neighbour 4 |
| at once | router 2 has no path to 3 any more and says so to 1 and 5; router 3 falls back on its link with 1 |
| some ms later | router 1 goes to 3 by the direct link, 15, and the others learn it: from 2, $10 + 15 = 25$ |

Almost all of the time goes to noticing the failure. A shorter limit notices it sooner, and takes a router that is
only slow for a dead one. The limit has to be longer than $T$, and several times longer when vectors are lost.

A router starts with $D_x(x) = 0$ and nothing else. It does not use a link of its own until a vector comes through
it, since the neighbour may not be there.

### Passing messages on

A data message carries its destination and nothing about the path. Each router looks the destination up in its table
and sends the message to the next hop. While the tables change they may disagree, and a message can go around a loop:
2 sends it to 4 and 4 sends it back to 2. A **time to live** in the message ends that. It starts at 32, loses one at
each hop, and a router that gets a message with 0 drops it.

### Cost

In a quiet network, each router sends one vector of $n$ costs to each neighbour in every period: $2|E|$ datagrams every
$T$ seconds, for ever. That is why $T$ is seconds and not milliseconds in a large network, and why a protocol of this
kind does not scale to one with many thousands of destinations.

### In the code

`route_messages` in `src/services/routing_process.c` is the loop of a router. It waits for a message until the next
period or until a neighbour has been silent for too long, whichever comes first. When the table changed, the vectors
go out only after the queue is empty, so that several messages that came together give one new vector.
`handle_data` passes a message on or drops it.

## Count to infinity

Good news travels fast: a cheaper path reaches router $k$ links away after $k$ rounds. Bad news does not.
When a link fails, a router may hear its old route back from a neighbour that learnt it from the router
itself, and the two keep raising the cost a little at a time.

### Worked example

From the stable tables above, the links 1–2 and 1–3 fail, so no path reaches router 1. The costs to
router 1, round by round:

| Round | $D_2(1)$ | $D_3(1)$ | $D_4(1)$ | $D_5(1)$ | $D_6(1)$ |
|---|---|---|---|---|---|
| before | 10 | 14 | 12 | 15 | 20 |
| 1 | 14 | 14 | 12 | 15 | 20 |
| 2 | 14 | 14 | 16 | 19 | 20 |
| 3 | 18 | 18 | 16 | 19 | 24 |
| 4 | 18 | 18 | 20 | 23 | 24 |

In round 1, router 2 has lost its link to 1, and its neighbour 4 still says $D_4(1) = 12$, so router 2
takes $2 + 12 = 14$ through 4, not knowing that the 12 of router 4 went through 2. In round 2, router 4
hears 14 from 2 and from 3 and takes $2 + 14 = 16$. The costs go up by 4 every two rounds and never stop,
because no vector in the network ever says that router 1 cannot be reached.

```mermaid
sequenceDiagram
    participant R2 as router 2
    participant R4 as router 4
    Note over R2: link 1–2 fails
    R4->>R2: D4(1) = 12
    Note over R2: 2 + 12 = 14, through 4
    R2->>R4: D2(1) = 14
    Note over R4: 2 + 14 = 16, through 2
    R4->>R2: D4(1) = 16
    Note over R2: 2 + 16 = 18, through 4
```

### The usual remedies

- **A finite infinity.** Costs are capped, and a cost at the cap means "unreachable". RIP, a
  distance-vector protocol, counts hops and takes 16 as infinity, so a loop like the one above ends after
  a few rounds, and a network can be at most 15 hops wide. The program of this area, whose links have costs, takes
  1000: a path that costs 1000 or more does not exist for it.
- **Split horizon.** A router does not tell a neighbour about the routes whose next hop is that neighbour.
  Router 4 would not send $D_4(1) = 12$ to router 2, since it goes through 2.
- **Poisoned reverse.** The router does send those routes, with cost $\infty$. It fixes loops of two
  routers; a loop of three or more can still count up.

In the program a vector replaces the whole vector that came before it, so a destination that is missing is the same as
one with cost $\infty$, and the two last remedies are the same thing. It uses poisoned reverse.

### What poisoned reverse does not fix

In a line of routers, every loop is between two neighbours, and poisoned reverse ends all of them. Where the
links form a cycle, it does not. Take the cycle 2, 4, 6, 5 of `links.config` when router 1 disappears:

1. router 2 tells 4 and 5 that there is no path;
2. router 4 still has the last vector of 6, $D_6(1) = 20$, which was not poisoned because 6 goes through 5 and
   not through 4. It takes $10 + 20 = 30$ through 6;
3. router 4 poisons this route for 6 and announces it to 2, which takes $2 + 30 = 32$ and announces it to 5,
   which announces it to 6, which announces it to 4.

The route goes around the cycle, more expensive at each step, until it costs 1000.

`scripts/convergence.py` counts the tables that the routers print after the links of router 1 are cut. One run gave:

| Topology | Shape | With poisoned reverse | Without |
|---|---|---|---|
| `bakery-line` | a line of 8 | 8 | 4563 |
| `june-ring` | a ring of 8 | 17 | 1093 |
| `two-families` | two triangles and a bridge | 545 | 1364 |
| `links` | the one of this note | 240 | 1493 |
| `street-market` | a 3 by 3 grid | 1379 | 4141 |

The count depends on which vector arrives first, so it changes from run to run, and it always ends with the right
tables, because infinity is finite. Protocols that avoid it altogether send more than costs: the whole path, as BGP does,
or the state of every link, so that each router computes the paths by itself.

## UDP and sockets

The routers of the program talk over **UDP**, the User Datagram Protocol. UDP sends **datagrams**: each one
is a message on its own, with an 8-byte header that holds the source port, the destination port, the
length and a checksum. There is no connection to open, no order and no delivery guarantee: a datagram may
arrive twice, late or not at all. That suits a routing protocol, which sends its vector again from time to
time anyway, and it means one socket can talk to every neighbour.

A **socket** is the end of a communication that the operating system gives a program, identified on the
network by an IP address and a port. For UDP over IPv4:

1. `socket(AF_INET, SOCK_DGRAM, IPPROTO_UDP)` asks for the socket and returns a file descriptor, or $-1$;
2. a `struct sockaddr_in` holds the address: `sin_family = AF_INET`, the port in network byte order
   (`htons`, since the network sends the most significant byte first) and the IP address, which
   `inet_aton` turns from text such as `"127.0.0.1"` into its 32 bits;
3. `bind` gives the socket its own address, so that datagrams sent to that port reach it;
4. `sendto` sends one datagram to an address, and `recvfrom` waits for one and says who sent it.

```mermaid
sequenceDiagram
    participant A as router 1, port 9001
    participant B as router 2, port 9002
    A->>B: sendto: control message, D1
    B->>A: sendto: control message, D2
    A->>B: sendto: data message for router 6
    Note over B: looks up the next hop to 6 and sends it on
```

### In the code

In `src/services/socket.c`, `create_new_socket` does steps 1 and 2 and ends the program with a message when
`inet_aton` does not accept the address. `bind_socket` is step 3, and `send_message_socket` and
`retrieve_message_socket` are step 4. A datagram carries at most `MAX_BUFFER_LEN`, 512 bytes, which is room for the
vector of 32 routers; a larger one is refused on both sides. `tests/socket_addresses.c` shows each case.

A datagram can come from anywhere. `receive_one` in `src/services/routing_process.c` compares the address that
`recvfrom` gave with the ones of the neighbours and throws the others away.

## The message and the queue

### The message

A message of the program (`tp_message`, in `src/headers/message.h`) has a header, with the router it is
for, the router it comes from, its type and its time to live, and a payload. A **control** message carries a distance
vector, and a **data** message carries text from one router to another. `to_string_message` writes the message as JSON,
which is the text of a datagram, and `parse_message` reads it back. This is the first vector that router 1 sends to
router 2, with 1000 for the routers that it does not know how to reach:

```json
{
  "header": {
    "destination_router_id": "2",
    "origin_router_id": "1",
    "type": "MESSAGE_CONTROL",
    "time_to_live": 32
  },
  "payload": "1=0 2=1000 3=1000"
}
```

What comes from the network may be anything, so `parse_message` accepts this shape and nothing else: a missing or
repeated name, a wrong type or something after the last brace makes it refuse the whole message.

### The queue

A router receives datagrams while it sends others, so messages wait in a **queue**: first in, first out.
`tp_struct_queue` (in `src/headers/queue.h`) is a doubly linked list with a pointer to each end:
`push_queue` adds at the left end and `pop_queue` removes at the right end, so the message removed is the
oldest one. Both take $O(1)$ steps, whatever the length.

A router has three threads. One takes datagrams from the socket, one takes lines from the keyboard, and both only
push messages to the queue. The main one takes them out and does all the rest, so the routing table belongs to a
single thread and needs no lock. The queue does have one, with a condition variable: `take_queue` sleeps until a
message comes or a time limit passes. With 100 messages waiting the queue is full and a datagram is thrown away, as
a busy router does.

```mermaid
flowchart LR
    push([push_queue]) --> L
    subgraph queue
        L["most_left<br/>newest"] <--> M["..."] <--> R["most_right<br/>oldest"]
    end
    R --> pop([pop_queue])
```

Pushing A, then B, then C and popping once leaves C, B: A went first. `tests/queue_and_messages.c` pushes
and pops messages and prints both ends after each step.

## Common mistakes

- **Taking the direct link as the route.** The link 1–3 costs 15 and the path through 2 and 4 costs 14:
  the table comes from the vectors, not from the links.
- **Trusting a route heard from the neighbour it goes through.** That is what counts to infinity; without
  split horizon, poisoned reverse or a finite infinity, a failed link never settles.
- **Forgetting the byte order.** A port written without `htons` reaches another port on a little-endian
  machine: 9000 is `0x2328`, read back as `0x2823`, 10275.
- **Expecting UDP to deliver.** A datagram can be lost; a protocol over UDP sends again, or sends
  periodically, and does not wait for an answer forever.
- **Freeing the node and not the message.** The strings of a message have memory of their own, and
  `destroy_message` frees them.
- **A timeout close to the period.** One vector that is late or lost then looks like a dead neighbour, and the routes
  come and go.
- **Believing that poisoned reverse ends every count.** It ends the ones between two neighbours; only a finite infinity
  ends them all.

## Check yourself

1. Write the Bellman-Ford equation for $D_5(3)$ on the topology of `links.config` and find its value and
   next hop.
2. If the cost of the link 2–4 rises from 2 to 20, which entries of the table of router 1 change?
3. In the count-to-infinity example, what would router 4 send to router 2 in round 1 under split horizon,
   and under poisoned reverse? Compare the two with `./run computer-networks/routing-protocol demo`, step 7.
4. Why does a datagram need the length in its header, when a TCP segment carries no length of its own?
5. With a vector every 100 ms and a limit of 500 ms, what are the shortest and the longest time that a router takes to
   notice that a neighbour died?
6. After `push_queue` of A, B and C and one `pop_queue`, what do `most_left` and `most_right` hold? Check
   with `tests/queue_and_messages.c`.

## References

The ISBNs and where each entry was checked are in the
[computer networks references](../../docs/references/computer-networks.md).

- KUROSE, J. F.; ROSS, K. W. Redes de computadores e a Internet: uma abordagem top-down. 5. ed. Pearson,
  2010. Distance vectors, count to infinity and poisoned reverse, and UDP.
- TANENBAUM, A. S. Redes de computadores. 5. ed. Pearson Prentice Hall, 2011. Routing algorithms,
  distance vectors and their count to infinity.
- PETERSON, L. L.; DAVIE, B. S. Computer networks: a systems approach. 5th ed. Morgan Kaufmann, 2011.
  Routing in a network as a graph, and UDP.
- COMER, D. E. Redes de computadores e Internet. 4. ed. Bookman, 2007. Routing and UDP, in Portuguese.
- FOROUZAN, B. A. Comunicação de dados e redes de computadores. 4. ed. McGraw-Hill, 2008. Routing and UDP,
  in Portuguese.
- POSTEL, J. User Datagram Protocol. RFC 768, 1980. The UDP header, field by field.
- HEDRICK, C. Routing Information Protocol. RFC 1058, 1988. A distance-vector protocol, with its
  infinity of 16, its timers, split horizon and triggered updates.
- The Open Group Base Specifications Issue 8 (IEEE Std 1003.1-2024). `socket`, `bind`, `htons`, `sendto`
  and `recvfrom`.
