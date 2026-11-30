**English** · [Português](README.pt-BR.md)

# Computer networks

Routing in C over UDP sockets: the first stages of a distance-vector routing protocol, with the message
that routers exchange, the queue that holds messages and the opening of a UDP socket. Each folder below is
a work of its own, with its README, its Makefile and its tests.

| Work | What it shows | Runs in |
|---|---|---|
| [routing-protocol](routing-protocol/README.md) | the message as JSON, a first-in first-out queue of messages and a UDP socket, checked under AddressSanitizer and Memcheck; reading the topology, the exchange of distance vectors and Bellman-Ford come with [#89](https://github.com/ruanpato/computer-science-studies/issues/89) | `c-cpp` |

From the root of the repository:

```sh
./run computer-networks/routing-protocol test     # build with the Makefile and run the checks of the work
./run computer-networks/routing-protocol run      # build and run the program, which prints nothing yet
./run --all test                                  # test every work of the repository
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The README of each work gives the native
commands.

## Concepts

| Note | What it explains |
|---|---|
| [Distance-vector routing](notes/distance-vector-routing.md) | the network as a graph, the Bellman-Ford equation and its distributed version, worked on the topology of `links.config`, the count to infinity and its remedies, UDP sockets, and the message and the queue of the program |

The books, RFCs and manuals are in the [computer networks references](../docs/references/computer-networks.md).
