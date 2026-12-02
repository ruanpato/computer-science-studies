**English** · [Português](README.pt-BR.md)

# Computer networks

The transport and application layers in C, directly on sockets: echo servers and clients over TCP and UDP and
an HTTP client. And routing over UDP sockets: the first stages of a distance-vector routing protocol, with the
message that routers exchange, the queue that holds messages and the opening of a UDP socket. Each folder below
is a work of its own, with its README, its Makefile and its tests.

| Work | What it shows | Runs in |
|---|---|---|
| [sockets](sockets/README.md) | TCP and UDP echo servers and clients, with every call traced to compare the two protocols; a TCP server in three designs (`poll`, processes, threads); a client that sends again what UDP loses; an HTTP/1.1 client with `Content-Length` and chunked bodies, compared with the one of Python; and a benchmark | `c-cpp` |
| [routing-protocol](routing-protocol/README.md) | the message as JSON, a first-in first-out queue of messages and a UDP socket, checked under AddressSanitizer and Memcheck; reading the topology, the exchange of distance vectors and Bellman-Ford come with [#89](https://github.com/ruanpato/computer-science-studies/issues/89) | `c-cpp` |

From the root of the repository:

```sh
./run computer-networks/sockets test              # build and run the tests of the echo servers and the HTTP client
./run computer-networks/sockets demo              # play a scripted session, without input
./run computer-networks/routing-protocol test     # build with the Makefile and run the checks of the work
./run computer-networks/routing-protocol run      # build and run the program, which prints nothing yet
./run --all test                                  # test every work of the repository
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The README of each work gives the native
commands.

## Concepts

| Note | What it explains |
|---|---|
| [Sockets: TCP, UDP and HTTP](notes/sockets.md) | the stream of bytes of TCP and the datagrams of UDP, partial reads and writes, the deadlock of an echo, serving several clients with processes, threads or `poll`, timeouts and repetition, Nagle's algorithm against the delayed acknowledgement, and where the body of an HTTP message ends |
| [Distance-vector routing](notes/distance-vector-routing.md) | the network as a graph, the Bellman-Ford equation and its distributed version, worked on the topology of `links.config`, the count to infinity and its remedies, UDP sockets, and the message and the queue of the program |

The books, RFCs and manuals are in the [computer networks references](../docs/references/computer-networks.md).
