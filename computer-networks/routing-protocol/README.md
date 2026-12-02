**English** · [Português](README.pt-BR.md)

# Routing protocol

A distance-vector routing protocol in C. Each router is a process that talks to its neighbours over UDP, finds
the cheapest route to every other router without seeing the whole network, notices when a neighbour stops and
passes messages on hop by hop. A script starts a whole network on localhost from a topology file and compares the
tables of the routers with the shortest paths.

| | |
|---|---|
| Area | [Computer networks](../README.md) |
| Language and tools | C (GNU C11) with POSIX threads, GCC, Make, AddressSanitizer, UBSan, Helgrind, clang-format; Python 3 for the scripts and the tests |
| Runs in | `c-cpp` |

## What it asks

A set of routers, each one a process with its own UDP port, has to find the cheapest route to every other
router without any of them seeing the whole network:

- a configuration file of routers and one of links with their costs;
- distance vectors exchanged between neighbours, from time to time, in control messages;
- the routing table computed with the Bellman-Ford equation, and printed when it changes;
- a link that fails noticed by a timeout, with a remedy against the count to infinity;
- data messages passed on along the routes, hop by hop;
- a script that starts several routers on localhost from a topology file.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run computer-networks/routing-protocol test     # build, run the checks and the tests with networks
./run computer-networks/routing-protocol demo     # play a scripted session, without input
./run computer-networks/routing-protocol run      # start six routers and type commands to them
./run computer-networks/routing-protocol run topologies/street-market.config --live    # with the tables on the screen
./run computer-networks/routing-protocol shell    # open a shell in the c-cpp image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. `run` takes a topology file, from this folder, and
`--interval`, `--timeout`, `--no-poisoned-reverse`, `--live` and `--no-color`; `run --help` describes them. In `shell`,
`python3 scripts/convergence.py` measures the convergence of every topology.

### Natively

| System | Requirements | Build and run |
|---|---|---|
| Linux | `gcc`, `make` and `python3`; `valgrind` and `clang-format` for the tests | `make`, then `python3 scripts/network.py`, `python3 scripts/demo.py` and `sh tests/run-tests.sh` |
| macOS | Docker or Podman | the container commands; the code avoids what macOS does not have, and was not tried there |
| Windows | WSL, with the Linux requirements | the Linux commands |

`make clean` removes the objects and the program. The commands were checked on Linux, inside the container, and not
on macOS or in WSL.

A router also runs by itself, one per terminal, at the ports of `src/config/routers.config`:
`./sockets-and-routing 1` in one, `./sockets-and-routing 2` in another. `help` lists what it takes: `send`, `table`,
`cut`, `restore`, `cost` and `quit`.

### Example

```text
$ ./run computer-networks/routing-protocol run
from \ to         1         2         3         4         5         6
        1         0  10 via 2  14 via 2  12 via 2  15 via 2  20 via 2
        2  10 via 1         0   4 via 4   2 via 4   5 via 5  10 via 5
        3  14 via 4   4 via 4         0   2 via 4   9 via 4  12 via 4
        4  12 via 2   2 via 2   2 via 3         0   7 via 2  10 via 6
        5  15 via 2   5 via 2   9 via 2   7 via 2         0   5 via 6
        6  20 via 5  10 via 5  12 via 4  10 via 4   5 via 5         0
network> send 1 3 oi
1 -> 2 -> 4 -> 3: delivered, cost 14
network> stop 4
the routers agree again after 0.999 s and 13 new tables
network> send 1 3 oi
1 -> 3: delivered, cost 15
```

One router by itself prints its own table when it changes:

```text
$ ./sockets-and-routing 1
[  0.000 s] router 1: listening on UDP port 25001, 2 neighbours
[  0.001 s] router 1: neighbour 2 is up: a vector came
[  0.001 s] router 1: 1 route changed
   to   cost   next hop
    1      0   itself
    2     10   2
    3      -   no path
```

## Configuration files

Both are text, with one item per line, and `#` starts a comment.

| File | Line | Example | Limits |
|---|---|---|---|
| links (`src/config/links.config`, `topologies/`) | `router_a router_b cost` | `1 2 10` | ids from 1 to 9999, cost from 1 to 999, one link between two routers, the same in both directions |
| routers (`src/config/routers.config`) | `id port address` | `1 25001 127.0.0.1` | at most 32 routers, IPv4 addresses |

A router reads the file of links and keeps only its own. `scripts/network.py` reads only a file of links: it lets the
system choose the ports, writes the file of routers itself and gives each router its socket already open.

## Message format

Every datagram is one message in JSON, of at most 512 bytes:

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

| Type | Payload | What the router that gets it does |
|---|---|---|
| `MESSAGE_CONTROL` | the distance vector of a neighbour, `router=cost` with spaces between; 1000 means "no path" | replaces the last vector of that neighbour and computes its table again |
| `MESSAGE_DATA` | any text | keeps it if it is the destination; otherwise takes 1 from the time to live and passes it on, or drops it at 0 |

A datagram from an address that is not of a neighbour, one that does not have this shape, and a vector in the name of
another router are ignored and counted.

## Concepts

- **Distance vector.** Each router keeps the last vector of each neighbour and computes
  $`D_x(y) = \min_{v \in N(x)} \{ c(x, v) + D_v(y) \}`$, the Bellman-Ford equation; the neighbour that gives the
  minimum is the next hop.
- **Periodic and triggered vectors.** A vector goes out every interval and also when the table changes. A neighbour
  that is silent for longer than the timeout is lost, and its vector is forgotten.
- **Count to infinity.** When a router disappears, old routes to it may go around between the others, more expensive
  each time. Poisoned reverse ends it between two neighbours, and a finite infinity, 1000, ends it everywhere.
- **One thread that routes.** One thread takes datagrams, one takes the lines of the keyboard, and both push
  messages to a queue with a lock. The main thread takes them out and is the only one that touches the table.

```mermaid
flowchart LR
    N["neighbours"] -->|"UDP"| R["receiver thread<br/>checks the sender and the JSON"] --> Q[("queue")]
    K["keyboard"] --> C["console thread"] --> Q
    Q --> M["main thread<br/>table and timers"]
    M -->|"vectors, data"| N2["neighbours"]
    M --> P["what it prints"]
```

The full explanation, with the tables of `links.config` worked out by hand and the count to infinity step by step, is in
[distance-vector routing](../notes/distance-vector-routing.md). The sockets are in
[Sockets: TCP, UDP and HTTP](../notes/sockets.md).

### The files

| File | What it has |
|---|---|
| `src/services/distributed_bellman_ford.c` | the table and the computation, without sockets or clocks |
| `src/services/routing_process.c` | the three threads, the timers, the commands and the passing on of messages |
| `src/services/message.c`, `queue.c`, `socket.c` | the JSON, the queue shared by the threads and the datagrams |
| `src/services/config_file.c`, `link.c`, `router.c` | the configuration files |
| `src/services/report.c` | what a router prints, for people or, with `--json`, for a program |
| `scripts/network.py` | starts a network, gives it commands, computes the shortest paths apart with Dijkstra's algorithm |
| `scripts/convergence.py`, `scripts/demo.py` | the measurement and the scripted session |

## Tests

`tests/run-tests.sh`, which `./run ... test` runs, has two parts. The first one compares what each check prints with
`tests/expected/`:

- `make`, `program`, `compile-*`, `header-*` and `format`: the program builds without warnings, each `.c` file and each
  header compiles on its own, and the code follows the `.clang-format` of the repository;
- `queue-and-messages`, `message-json`, `messages` and `socket`: the queue, also with four threads that push at the same
  time, the JSON and the datagrams, under AddressSanitizer and UBSan;
- `messages-and-json`: 2000 random messages written by the `json` module of Python, read and written by the program and
  read again, and 20 wrong ones that have to be refused;
- `config-files`: the files of the program, and wrong ones with the line and the reason;
- `routing-tables`: 500 random networks in memory, whose vectors arrive in a random order. The tables have to be the
  cheapest paths of the Floyd-Warshall algorithm at the start, after the cost of a link changes and after a router stops.

The second one, `tests/test_network.py`, runs networks of routers as processes, once with the program built with
AddressSanitizer and UBSan and once with the ordinary one. In every topology and in random ones, the tables have to
become the shortest paths, also after a router is killed and after it comes back, after links are cut and after costs
change. Messages between every pair have to take a cheapest path. A neighbour that is a socket of the test sees the vectors
go again and again, falls silent, and sends broken datagrams. Helgrind looks for data races between the threads;
`tests/helgrind.supp` leaves aside two warnings about what the GNU C library does inside `pthread_cond_timedwait`.

No test waits for a fixed time. The tables count as converged when they are right and did not change for some periods,
since during a count to infinity they may be right only for a moment.

```sh
./run computer-networks/routing-protocol test
```

A failed check prints the difference between the expected file and what was printed;
`sh tests/run-tests.sh --record` writes the expected files again from what is printed now.

## Limitations

- A path that costs 1000 or more is taken for no path, a network has at most 32 routers, and a message has to fit in
  512 bytes with its header.
- The count to infinity still happens where the links form cycles: it ends, but takes hundreds of vectors. There is no
  hold-down timer.
- While the tables change, a data message may be lost, go around until its time to live ends or be dropped. Nobody sends it
  again.
- A link costs the same in both directions, and each end has its own copy of the cost: changing it in one router only makes
  the two disagree.
- A neighbour is known by its address. Nothing is signed or encrypted, so whoever can send from that address can announce
  any route.
- A vector that arrives late, after a newer one, is taken for the newest until the next one comes. On localhost, datagrams
  stay in order.
- Only IPv4, and the routers read their configuration once, when they start.

## Beyond the assignment

- **A live view** of every table, which changes while you type `stop 4` or `cut 1 2`:
  `./run computer-networks/routing-protocol run --live`.
- **The count to infinity on purpose**: `run --no-poisoned-reverse`, and step 7 of the demo, which shows the costs that a
  router goes through.
- **A measurement per topology**, `python3 scripts/convergence.py`, with a vector every 100 ms and a timeout of 500 ms. One
  run in the container, on a laptop with other containers busy; "tables" counts the tables that the routers print until they
  agree:

  | Topology | Routers, links | Poisoned reverse | Start: ms, tables | Links of 1 cut: ms, tables | Router 1 stops: ms, tables |
  |---|---|---|---|---|---|
  | `links` | 6, 7 | yes | 15, 32 | 14, 240 | 420, 425 |
  | | | no | 125, 33 | 42, 1493 | 540, 1535 |
  | `bakery-line` | 8, 7 | yes | 22, 41 | 1, 8 | 501, 7 |
  | | | no | 13, 41 | 97, 4563 | 602, 4516 |
  | `family-group` | 5, 10 | yes | 10, 39 | 33, 626 | 534, 532 |
  | | | no | 9, 39 | 111, 1982 | 607, 1980 |
  | `june-ring` | 8, 8 | yes | 13, 49 | 1, 17 | 501, 21 |
  | | | no | 21, 50 | 25, 1093 | 521, 1115 |
  | `street-market` | 9, 12 | yes | 21, 75 | 98, 1379 | 530, 1838 |
  | | | no | 18, 74 | 85, 4141 | 603, 4161 |
  | `two-families` | 6, 7 | yes | 9, 30 | 22, 545 | 527, 545 |
  | | | no | 8, 30 | 44, 1364 | 536, 1409 |

  The time after a router stops is almost all timeout. Poisoned reverse is worth most in the line and in the ring, and
  less where there are short cycles. The counts depend on the order in which the vectors arrive, and change from run to run.
- **Links and costs that change while it runs**, with `cut`, `restore` and `cost`, and the topology as a diagram, with
  `mermaid`.
- **Five more topologies**, in [`topologies/`](topologies), from a line of a bakery to a street market.

## References

- KUROSE, J. F.; ROSS, K. W. Redes de computadores e a Internet: uma abordagem top-down. 5. ed. Pearson, 2010.
- TANENBAUM, A. S. Redes de computadores. 5. ed. Pearson Prentice Hall, 2011.
- PETERSON, L. L.; DAVIE, B. S. Computer networks: a systems approach. 5th ed. Morgan Kaufmann, 2011.
- COMER, D. E. Redes de computadores e Internet. 4. ed. Bookman, 2007.
- FOROUZAN, B. A. Comunicação de dados e redes de computadores. 4. ed. McGraw-Hill, 2008.
- HEDRICK, C. Routing Information Protocol. RFC 1058, 1988.
- POSTEL, J. User Datagram Protocol. RFC 768, 1980.
- The Open Group Base Specifications Issue 8 (IEEE Std 1003.1-2024), for `socket`, `bind`, `htons`, `sendto` and
  `recvfrom`.

Where and when each entry was checked is in the
[computer networks references](../../docs/references/computer-networks.md).
