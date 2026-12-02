**English** · [Português](README.pt-BR.md)

# Sockets: TCP and UDP echo and an HTTP client

Echo servers and clients over TCP and over UDP, and a minimal HTTP/1.1 client, written in C directly on the
socket calls. They run on `127.0.0.1` and can print every call they make, so the transport layer and the
application layer can be followed byte by byte.

| | |
|---|---|
| Area | [Computer networks](../README.md) |
| Language and tools | C11 with POSIX sockets and threads, Make, AddressSanitizer, UBSan, Helgrind; Python 3 for the tests |
| Runs in | `c-cpp` |

The programs are in C because the socket interface is a C interface: what the code calls is what the operating
system offers.

## What it asks

An echo server sends back what it receives. It is the smallest program in which the two transport protocols of
the Internet show how they differ, and HTTP is the next layer up:

- a TCP echo server that serves several clients at the same time, and its client;
- a UDP echo server and a client that does not wait for ever for an answer that may never come;
- an HTTP/1.1 client that sends a GET and prints the status line, the headers and the body;
- partial reads and writes handled everywhere, and the body of the response counted by `Content-Length`;
- a script that starts the servers and runs the clients on localhost.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run computer-networks/sockets test                       # build and run the tests
./run computer-networks/sockets demo                       # play a scripted session, without input
./run computer-networks/sockets run tcp "agua de coco"     # a TCP server and its client, with every call
./run computer-networks/sockets run udp-lossy one two      # UDP, through a server that ignores half of it
./run computer-networks/sockets run http /chunked          # a GET to a local server with fixed responses
./run computer-networks/sockets run benchmark              # latency and throughput of every server
./run computer-networks/sockets run help                   # the commands of run
./run computer-networks/sockets shell                      # open a shell in the same image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. Each `./run` is a container of its own without a
network, so `run` starts the server and the client together. `run tcp` and `run udp` without a message send the
lines that you type, until Ctrl+D, and `DESIGN=threads` inside `shell` chooses the design of the TCP server.

### Natively

| System | Requirements | Build and run |
|---|---|---|
| Linux | `gcc`, `make` and `python3`; `clang-format` and `valgrind` for the tests | `make`, then `sh scripts/localhost.sh tcp "agua de coco"`, `sh scripts/demo.sh` and `make test` |
| macOS | the command line tools of Xcode and `python3`; `clang-format` for the tests | the same commands |
| Windows | WSL, with the requirements of Linux | the commands of Linux |

With two terminals, the programs of `build/` also run apart: `build/tcp_echo_server --port 9000` in one and
`build/tcp_echo_client 9000` in the other. Each one has `--help`. The commands were checked on Linux, inside the
container, and not on macOS or in WSL.

### The programs

| Program | What it does |
|---|---|
| `tcp_echo_server [--design poll\|processes\|threads]` | sends back to each client what it sends |
| `tcp_echo_client PORT [MESSAGE...]` | sends each message, or the standard input, and prints the echo |
| `udp_echo_server [--drop N]` | sends back each datagram, or ignores one in every `N` |
| `udp_echo_client PORT [MESSAGE...]` | sends each message as a datagram, waits `--timeout` and tries `--tries` times |
| `http_client URL` | sends a GET to an `http://` URL and prints the response |
| `echo_benchmark PORT` | measures an echo server and prints a row of a table |

The servers listen only on `127.0.0.1`, at a port that the system chooses unless `--port` says otherwise, and
print it in their first line. The exit status is 0 when it worked, 1 when the network failed and 2 for a wrong
command line. `--trace` prints every send and receive, and `--no-color` or `NO_COLOR` turns the colours off.

### Example

```text
$ ./run computer-networks/sockets run http /
client build/http_client --trace http://127.0.0.1:45133/
> GET / HTTP/1.1
> Host: 127.0.0.1:45133
> User-Agent: sockets-http-client
> Accept: */*
> Connection: close
>
* received 123 bytes
* body: 58 bytes, as many as Content-Length says
HTTP/1.1 200 OK
Content-Type: text/plain
Content-Length: 58

capivara burger
suco de caju
pastel de vento, extra vento
server
    listening on 127.0.0.1:45133 (http)
```

## TCP and UDP, side by side

The same 12 bytes go through both servers, each one with a buffer that is too small for them. These exchanges
were captured with `--trace`, and `./run computer-networks/sockets demo` repeats them.

**TCP is a stream of bytes.** The server takes 5 bytes at a time. What it did not take stays in the buffer of the
kernel for the next `recv()`, and the client gets all 12:

```text
$ build/tcp_echo_client --trace 40363 "agua de coco"        client 1: connected from 127.0.0.1:49076
tcp_echo_client: sent 12 bytes                              client 1: recv() gave 5 bytes
                                                            client 1: send() took 5 bytes
                                                            client 1: recv() gave 5 bytes
                                                            client 1: send() took 5 bytes
                                                            client 1: recv() gave 2 bytes
                                                            client 1: send() took 2 bytes
tcp_echo_client: received 12 bytes                          client 1: closed after 12 bytes
agua de coco
```

One `send()` became three `recv()` in the server, and three `send()` became one `recv()` in the client. The
number of calls on one side says nothing about the other, so a program that uses TCP has to know by itself where
a message ends.

**UDP sends datagrams.** The server takes 9 bytes of each one: 4 of the number that the client puts in front and
5 of text. The rest of the datagram is thrown away, and no later call finds it:

```text
$ build/udp_echo_client --trace 33504 "agua de coco"        datagram 1 from 127.0.0.1:59513: 9 bytes,
udp_echo_client: sent datagram 1, 12 bytes, try 1             the rest did not fit in the buffer
udp_echo_client: received the echo of datagram 1, 5 bytes
udp_echo_client: the echo of datagram 1 has 5 bytes and 12 were sent
```

**UDP loses datagrams and says nothing.** This server ignores every second one. The client only notices because
it counts the time, and sends again:

```text
$ build/udp_echo_client --timeout 300 --trace 50146 pao de
udp_echo_client: sent datagram 1, 3 bytes, try 1            datagram 1 from 127.0.0.1:51924: 7 bytes
udp_echo_client: received the echo of datagram 1, 3 bytes
udp_echo_client: sent datagram 2, 2 bytes, try 1            datagram 2 from 127.0.0.1:51924: 6 bytes, dropped on purpose
udp_echo_client: no echo in 300 ms
udp_echo_client: sent datagram 2, 2 bytes, try 2            datagram 3 from 127.0.0.1:51924: 6 bytes
udp_echo_client: received the echo of datagram 2, 2 bytes
```

| | TCP | UDP |
|---|---|---|
| Before the first byte | `connect()` makes a handshake, and fails when nobody listens | nothing; `connect()` only fixes the address |
| The server has | one socket that listens and one per client, so it needs a design to wait for all of them | one socket for every client |
| A `recv()` gives | some bytes of the stream, from 1 to what was asked for | one whole datagram, or its beginning |
| An empty message | does not exist: 0 bytes means that the other side closed | is a datagram like the others |
| What gets lost | is sent again by the kernel | is lost, and the program decides what to do |
| What is late or repeated | is put in order by the kernel | arrives like that: the client compares the number in front of the datagram |
| The end | is seen by the other side as an end of file | is not seen by anyone |
| Nobody at the port | `Connection refused` in the `connect()` | the same error, one call later, when the ICMP message comes back |
| A sender that is too fast | is slowed down, because the buffers fill up | overflows the buffer of the receiver and loses datagrams |

## Concepts

- **Partial reads and writes.** `send()` may take fewer bytes than it was given and `recv()` gives what has
  arrived. `net_send_all()` in [`src/net.c`](src/net.c) goes on from where the last call stopped, and each client
  counts the bytes it expects.
- **The deadlock of an echo.** A client that sends a large input before it reads anything fills the buffers of
  both directions, and both sides wait for ever. `tcp_echo_client` waits for both directions with `poll()`.
- **Three designs for several clients.** One process per client, one thread per client, or one thread that asks
  `poll()` which sockets are ready. The first two block in simple calls; the third keeps a small state per client.
- **Timeout and repetition.** Over UDP the client sends a datagram, waits until a limit and sends it again up to
  `--tries` times. A number in front of it tells a late echo from the one it waits for.
- **HTTP framing.** The end of a body is where the headers say: after the chunk of size zero when the
  body is chunked, after `Content-Length` bytes when it has that header, and otherwise when the connection closes.
  The parser in [`src/http.c`](src/http.c) takes pieces of any size and keeps its state between them.

```mermaid
flowchart LR
    F["feed(bytes)"] --> S["status line"] --> H["headers"]
    H -->|"1xx"| S
    H -->|"204, 304"| E["complete"]
    H -->|"Transfer-Encoding: chunked"| C["chunk size"]
    C --> D["chunk data"] --> C
    C -->|"size 0"| T["trailers"] --> E
    H -->|"Content-Length: n"| B["n bytes"] --> E
    H -->|"neither"| U["until close"] --> E
```

The full explanation is in [Sockets: TCP, UDP and HTTP](../notes/sockets.md).

## Tests

`make test` runs everything twice, with the programs built with AddressSanitizer and UBSan and with the ordinary
ones:

- the style check of `clang-format`;
- `tests/unit_tests.c`: the HTTP parser fed with a response cut in two at every byte, in pieces of 1 to 8 bytes
  and cut short at every byte; the responses that it refuses and why; the URLs; a million bytes through a socket
  that takes a few thousand at a time; and the limits of the waits;
- `tests/test_integration.py`: 31 tests that run the programs as processes. Random bytes, up to 16 MiB over TCP
  and up to the largest datagram over UDP, have to come back equal, through each design, with several clients at
  the same time, with a client that says nothing and with one that disappears. Servers written in Python lose,
  delay and repeat datagrams. The HTTP client reads the fixed responses of
  [`tests/fixed_http_server.py`](tests/fixed_http_server.py), whole, byte by byte and in pieces, and has to print
  what the `http.client` of Python reads. Helgrind looks for data races in the design with threads.

No test waits for a fixed time: each one waits for a line, for bytes or for the end of a process. A failure
prints the sentence that the test demonstrates and the difference.

```sh
./run computer-networks/sockets test
```

`sh tests/run-tests.sh lost` runs only the tests between processes whose name has `lost`.

## Limitations

- The servers listen on IPv4 and only on `127.0.0.1`. The clients also connect to IPv6 addresses.
- The UDP client waits for each echo before it sends the next datagram, with a fixed timeout: it does not measure
  the round trip and does not slow down when datagrams are lost.
- The number in front of the UDP datagrams is for the client. A server of another program that does not return it
  unchanged looks like one that does not answer.
- The HTTP client only does GET, without TLS, redirects, cookies, compression or connections that are used again.
  The body stays in memory and may have up to 64 MiB, and the headers up to 64 KiB.
- The body and the headers are printed as they come, so a server can send control sequences to the terminal.
- The TCP server serves 128 clients at a time; the others wait in the queue of the system.
- macOS refuses datagrams above 9216 bytes unless its limit is raised, so the UDP test with the largest datagram
  is expected to fail there.

## Beyond the assignment

- **Chunked bodies**: the HTTP client decodes `Transfer-Encoding: chunked`, with extensions and trailers, and
  skips the 1xx responses that come before the final one. Try `./run computer-networks/sockets run http /chunked`.
- **Three designs of the TCP server**, in [`src/serve_poll.c`](src/serve_poll.c),
  [`src/serve_processes.c`](src/serve_processes.c) and [`src/serve_threads.c`](src/serve_threads.c), behind the
  same options: `build/tcp_echo_server --design threads`.
- **A server that loses datagrams on purpose**: `build/udp_echo_server --drop 3`.
- **A benchmark** of the round trip: `./run computer-networks/sockets run benchmark`. One run, in the container,
  on a laptop with an i7-13620H (16 threads) that was also busy with other containers, 20,000 messages per client:

  | Server | Clients | Bytes | Median (µs) | 99th percentile (µs) | Round trips/s | Lost |
  |---|---|---|---|---|---|---|
  | TCP, `poll` | 1 | 64 | 11.2 | 33.3 | 79,464 | 0 |
  | TCP, `poll` | 32 | 64 | 306.5 | 2,950.4 | 66,875 | 0 |
  | TCP, processes | 1 | 64 | 11.2 | 51.2 | 49,972 | 0 |
  | TCP, processes | 32 | 64 | 30.5 | 1,104.2 | 325,275 | 0 |
  | TCP, threads | 1 | 64 | 11.6 | 48.9 | 50,468 | 0 |
  | TCP, threads | 32 | 64 | 38.7 | 1,228.2 | 270,922 | 0 |
  | UDP | 1 | 64 | 15.2 | 60.3 | 53,993 | 0 |
  | UDP | 32 | 64 | 367.3 | 4,552.8 | 59,631 | 0 |
  | UDP | 32 | 8192 | 117.4 | 1,273.5 | 55,753 | 1,216 |

  With one client the designs are alike. With 32, the servers with one thread stay at what one core does, and the
  ones with a process or a thread per client use the other cores. The UDP server with one socket loses datagrams
  when 32 clients send 8 KiB at the same time, because they do not fit in its receive buffer. The numbers change
  from run to run; the order between the rows with 32 clients did not in the runs that were made.
- **Nagle's algorithm against the delayed acknowledgement**: the server turns the algorithm off, and `--nagle`
  leaves it on. A message of 8192 bytes, which the server echoes in two pieces of 4096, had a median round trip of
  24.7 µs without it and of 44,734 µs with it. The [note](../notes/sockets.md#nagle-and-the-delayed-acknowledgement)
  explains why.

## References

- KUROSE, J. F.; ROSS, K. W. Redes de computadores e a Internet: uma abordagem top-down. 5. ed. Pearson, 2010.
- TANENBAUM, A. S. Redes de computadores. 5. ed. Pearson Prentice Hall, 2011.
- PETERSON, L. L.; DAVIE, B. S. Computer networks: a systems approach. 5th ed. Morgan Kaufmann, 2011.
- EDDY, W. (ed.). Transmission Control Protocol (TCP). RFC 9293, 2022.
- POSTEL, J. User Datagram Protocol. RFC 768, 1980.
- POSTEL, J. Echo Protocol. RFC 862, 1983.
- FIELDING, R.; NOTTINGHAM, M.; RESCHKE, J. (ed.). HTTP Semantics. RFC 9110, 2022, and HTTP/1.1. RFC 9112, 2022.
- NAGLE, J. Congestion Control in IP/TCP Internetworks. RFC 896, 1984.
- BRADEN, R. (ed.). Requirements for Internet Hosts - Communication Layers. RFC 1122, 1989.
- The Open Group Base Specifications Issue 8 (IEEE Std 1003.1-2024), for the socket calls.

Where and when each entry was checked is in the
[computer networks references](../../docs/references/computer-networks.md). The
[routing protocol](../routing-protocol/README.md) of this area is also built on UDP sockets.
