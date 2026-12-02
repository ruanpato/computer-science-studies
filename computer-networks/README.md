**English** · [Português](README.pt-BR.md)

# Computer networks

The transport and application layers in C, directly on sockets: echo servers and clients over TCP and UDP and
an HTTP client. And the network layer above UDP: a distance-vector routing protocol whose routers are processes on
localhost, which find the cheapest routes, notice a router that stops and pass messages on. Each folder below is a
work of its own, with its README, its Makefile and its tests.

| Work | What it shows | Runs in |
|---|---|---|
| [sockets](sockets/README.md) | TCP and UDP echo servers and clients, with every call traced to compare the two protocols; a TCP server in three designs (`poll`, processes, threads); a client that sends again what UDP loses; an HTTP/1.1 client with `Content-Length` and chunked bodies, compared with the one of Python; and a benchmark | `c-cpp` |
| [routing-protocol](routing-protocol/README.md) | distance vectors as JSON datagrams, sent from time to time and when a table changes; the Bellman-Ford update; links that fail noticed by silence; poisoned reverse and a finite infinity against the count to infinity; data messages passed on hop by hop; a script that starts a network from a topology file, with a live view of the tables; and the convergence measured per topology and compared with Dijkstra and Floyd-Warshall | `c-cpp` |

From the root of the repository:

```sh
./run computer-networks/sockets test              # build and run the tests of the echo servers and the HTTP client
./run computer-networks/sockets demo              # play a scripted session, without input
./run computer-networks/routing-protocol test     # build with the Makefile and test it with networks of routers
./run computer-networks/routing-protocol demo     # play a scripted session, without input
./run computer-networks/routing-protocol run      # start six routers and type commands to them
./run --all test                                  # test every work of the repository
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The README of each work gives the native
commands.

## Concepts

| Note | What it explains |
|---|---|
| [Sockets: TCP, UDP and HTTP](notes/sockets.md) | the stream of bytes of TCP and the datagrams of UDP, partial reads and writes, the deadlock of an echo, serving several clients with processes, threads or `poll`, timeouts and repetition, Nagle's algorithm against the delayed acknowledgement, and where the body of an HTTP message ends |
| [Distance-vector routing](notes/distance-vector-routing.md) | the network as a graph, the Bellman-Ford equation and its distributed version, worked on the topology of `links.config`, the timers of a running router, the time to live, the count to infinity, its remedies and what they do not fix, UDP sockets, and the message and the queue of the program |

The books, RFCs and manuals are in the [computer networks references](../docs/references/computer-networks.md).
