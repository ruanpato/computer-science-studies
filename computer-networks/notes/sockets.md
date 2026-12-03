**English** · [Português](sockets.pt-BR.md)

# Sockets: TCP, UDP and HTTP

A program reaches the network through sockets: it asks the operating system for one end of a conversation and
then reads and writes bytes. This note explains the two kinds of conversation that the Internet offers, a stream
of bytes over TCP and separate datagrams over UDP, what a program has to do by itself with each one, how a server
waits for several clients, and how HTTP finds the end of a message in a stream that has no messages.

**Before reading:** C, pointers and file descriptors, processes and threads
([synchronisation](../../operating-systems/notes/synchronisation.md)).
**In this repository:** [the echo servers, their clients and the HTTP client](../sockets/README.md), and
[the routing protocol](../routing-protocol/README.md), whose routers talk over UDP.

## From the program to the wire

A message of an application goes down through the layers, and each one puts a header in front of it:

```mermaid
flowchart LR
    A["application<br/>GET / HTTP/1.1"] --> T["transport<br/>TCP or UDP: ports"] --> I["network<br/>IP: addresses"] --> L["link<br/>frames"]
```

- The **network** layer, IP, takes a packet from one machine to another. It may lose packets, repeat them and
  deliver them out of order.
- The **transport** layer adds the **ports**, which say which program of the machine a packet is for. UDP adds
  little more; TCP turns the packets into a reliable stream.
- The **application** layer gives a meaning to the bytes: an echo, a web page.

A **socket** is the end of a conversation inside a program. It has an address, an IP address and a port, and a TCP
connection is identified by the pair of them: the address of the client and the address of the server. That is why
a server on one port can have many clients: each connection has another address on the other side.

## TCP: a stream of bytes

TCP gives the program on each side the impression of a pipe: the bytes come out in the order they went in, all of
them, or the connection ends with an error.

### How it works

```mermaid
sequenceDiagram
    participant C as client
    participant S as server
    Note over S: socket, bind, listen
    C->>S: SYN, sequence number x
    S->>C: SYN, ACK: sequence number y, waiting for x+1
    C->>S: ACK: waiting for y+1
    Note over C,S: connect() returned, accept() can return
    C->>S: 12 bytes
    S->>C: ACK, and the 12 bytes of the echo
    C->>S: FIN: the client has no more to send
    S->>C: FIN: recv() gave 0 in the server, which closes too
```

1. `listen()` makes a socket that waits for connections, and `accept()` gives a **new** socket for each one.
2. The **handshake** of three segments agrees on the first sequence numbers. Every byte has a number, and an
   acknowledgement says which byte the receiver waits for.
3. A segment that is not acknowledged in time is sent again. A segment that comes twice or out of order is put in
   its place by its numbers.
4. Each side announces a **window**, the room left in its buffer, and the other side never sends more than that.
   A receiver that stops reading makes the sender stop.
5. Each direction closes on its own, with a FIN, which the other side reads as an end of file: `recv()` returns 0.

### Worked example: where the messages go

A client calls `send()` with the 12 bytes of `agua de coco`. The server calls `recv()` with a buffer of 5 bytes:

| Call in the server | What it gives | What is left in the kernel |
|---|---|---|
| `recv(fd, buffer, 5, 0)` | `agua ` | `de coco` |
| `recv(fd, buffer, 5, 0)` | `de co` | `co` |
| `recv(fd, buffer, 5, 0)` | `co` | nothing |

The stream has no mark where a `send()` ended. With a large buffer, two messages sent one after the other may come
out of a single `recv()`. And a `send()` may take only the first bytes of what it was given, when there is no room
for more. So every program over TCP needs two loops: one that sends what is left until nothing is, and one that
receives until it has a whole message, by a rule of the application.

### In the code

`net_send_all()` in `sockets/src/net.c` is the first loop:

```c
while (length > 0) {
    ssize_t sent = send(fd, next, length, 0);
    if (sent >= 0) {
        next += sent;
        length -= (size_t)sent;
    } else if (errno == EAGAIN || errno == EWOULDBLOCK) {
        /* no room now: wait until poll() says that there is, or until the limit */
```

The second one is in each client. The echo client knows that the echo is whole because it knows how many bytes it
sent; the HTTP client, because the headers say it.

## The deadlock of an echo

A client sends 16 MiB to an echo server and only then starts to read. Neither finishes:

```mermaid
flowchart LR
    CS["client waits in send():<br/>no room"] --> B1["buffers client to server: full"] --> SS["server waits in send():<br/>no room"]
    SS --> B2["buffers server to client: full"] --> CS
```

The server stops reading while it waits to send, the client stops sending, and nobody empties the other pair of
buffers. TCP works as it should, since a window that closes makes the sender wait; it is the program that has a
cycle of waits. `tcp_echo_client` breaks it by waiting for both directions at once: `poll()` says when the socket
has bytes to read and when it has room to send, and the client does whichever is ready.

## Several clients at once

`recv()` blocks until bytes come. A server with a single loop would stop at the first client that says nothing, so
it needs a way of waiting for all of them.

| Design | Who waits | What it costs | What can go wrong |
|---|---|---|---|
| a process per client | each process, in its own `recv()` | a `fork()` per connection, memory per process | [zombies](../../operating-systems/notes/processes-and-descriptors.md), if the parent does not collect the ones that ended |
| a thread per client | each thread, in its own `recv()` | a stack per thread | data races, since the memory is shared |
| one loop with `poll()` | the loop, for all of them | the state of each client has to be kept by hand | one slow step holds everybody; it uses one core |

### How it works

The loop of `serve_poll.c`, in short:

```text
repeat:
    for each client: ask for "can send" if it has bytes waiting, or else for "has bytes"
    poll()                                   # sleeps until something is ready
    for each client that is ready:
        if it has bytes waiting: send what fits
        else: receive, then send what fits; 0 bytes received means that it closed
    if the listening socket is ready: accept a new client
```

A client with bytes waiting is not read again until they have gone. Its buffers fill up, its window closes, and the
client that does not read its echo is slowed down by TCP and by nobody else.

With $n$ clients, each `poll()` looks at the $n$ entries, so a call costs $O(n)$ even when a single client is ready.
Interfaces such as `epoll` on Linux keep the list in the kernel and return only the ready ones.

### Stopping

A server that waits in `poll()` also has to notice a signal. The handler may only call a few safe functions, so it
writes one byte to a pipe whose other end is in the list of `poll()`: the signal becomes one more descriptor that is
ready. A signal is delivered to any thread that does not block it, so the threads of the clients block it and the
main one gets it. Helgrind is what showed that this was missing in the first version of `serve_threads.c`.

## UDP: datagrams

UDP adds to IP the ports, a length and a checksum, in a header of 8 bytes, and nothing else.

- There is **no connection**. One socket sends to any address with `sendto()` and receives from any address with
  `recvfrom()`, which says who sent.
- A **datagram keeps its borders**. One `sendto()` is at most one `recvfrom()`, and what does not fit in the buffer of
  the reader is thrown away.
- A datagram can be **lost, repeated or late**, and the sender is not told. Nothing slows a sender down either: when
  the buffer of the receiver is full, the next datagram is dropped.
- The largest datagram over IPv4 has $65535 - 20 - 8 = 65507$ bytes: the largest IP packet, minus both headers.

### Worked example: a timeout and a late answer

The client waits 300 ms for each echo and sends again when it does not come. If the echo was only late, two echoes
of the same datagram arrive, and the second one looks like the answer to the next datagram. With a number in front
of each datagram, the client can tell:

```mermaid
sequenceDiagram
    participant C as client
    participant S as server
    C->>S: 1, "pao"
    Note over C: 300 ms without an echo
    C->>S: 1, "pao" (again)
    S->>C: 1, "pao" (late)
    Note over C: number 1: it is the answer
    C->>S: 2, "de"
    S->>C: 1, "pao"
    Note over C: number 1 and not 2: ignored
    S->>C: 2, "de"
```

This is **stop-and-wait**, the simplest protocol that makes a lossy network reliable: one message at a time, a number,
a timer and a repetition. TCP does the same with many segments on the way at once. Waiting for each echo costs speed:
with a round trip of $R$ and messages of $L$ bytes, stop-and-wait sends at most $L / R$ bytes per second, whatever the
network can carry.

If each datagram and each echo is lost with probability $p$, one try works with probability $(1 - p)^2$, and the number
of tries until one works has the average

$$
\frac{1}{(1 - p)^2}.
$$

### In the code

`exchange()` in `sockets/src/udp_echo_client.c` is the stop-and-wait, and `receive_reply()` ignores what has another
number. The client also calls `connect()` on its UDP socket. That sends nothing: it fixes the address of the other
side, so that datagrams from elsewhere are not delivered and an ICMP error, such as a port that nobody uses, comes
back as `ECONNREFUSED` in the next call.

## Which one to use

TCP suits what has to arrive whole and in order: files, pages, mail. UDP suits what is sent again anyway or is useless
when late: a routing table that goes out every few seconds, a question with a short answer, live sound. A program over
UDP that starts to add numbers, acknowledgements, repetitions and a window is writing TCP again.

## Nagle and the delayed acknowledgement

A program that sends one byte at a time would send 40 bytes of headers with each one. **Nagle's algorithm** avoids it:
while an older segment has not been acknowledged, a small one waits, to leave together with what comes next. On the
other side, an **acknowledgement is delayed** for a moment, some 40 ms on Linux, in the hope of leaving together with
an answer.

Each one is reasonable, and together they can stop a conversation. The echo server takes 4096 bytes at a time and the
client sends 8192:

1. the server receives 4096 bytes and sends them back: nothing is waiting for an acknowledgement, so they leave;
2. it receives the other 4096 and sends them: they are less than a full segment on localhost, and the first part was
   not acknowledged, so Nagle's algorithm keeps them;
3. the client has half of the echo and nothing to say until it is whole, so its acknowledgement waits for the timer;
4. some 40 ms later the acknowledgement leaves and the second half follows.

Measured with `echo_benchmark`, the median round trip of those 8192 bytes was 24.7 µs with the algorithm off and
44,734 µs with it on. `TCP_NODELAY` turns it off, and the server does so unless `--nagle` is given. Writing a message
with a single `send()` is the other cure, when the program has the whole message.

## HTTP: messages in a stream

HTTP/1.1 is text over a TCP connection. The client sends a request, and the server a response:

```text
GET /menu?day=friday HTTP/1.1          HTTP/1.1 200 OK
Host: 127.0.0.1:8080                   Content-Type: text/plain
Connection: close                      Content-Length: 58
(an empty line)                        (an empty line)
                                       capivara burger...
```

Each line ends with CR and LF, the bytes 13 and 10. The first line of the response is the **status line**: the version,
a code of three digits, whose first one gives its class (1 wait, 2 worked, 3 look elsewhere, 4 the request is wrong, 5
the server failed), and a text for people. Then come the **headers**, one per line, whose names do not depend on the
case, and an empty line.

### Where the body ends

The stream has no borders, so the response has to say where its body ends. RFC 9112 gives an order, and the first rule
that applies wins:

1. a 1xx, 204 or 304 response never has a body, whatever the headers say;
2. with `Transfer-Encoding: chunked`, the body is a sequence of chunks and ends at the one of size 0;
3. with `Content-Length: n`, it has `n` bytes;
4. otherwise it goes on until the server closes the connection.

In the first three, a connection that closes before the end is an error, and the client can tell. In the fourth, a body
that was cut short looks like a whole one.

### Worked example: chunks

A server that does not know the length in advance sends each piece with its size in front, in hexadecimal:

```text
10                       16 bytes follow
capivara burger\n
D;flavour=caju           13 bytes; what comes after the ; is an extension
suco de caju\n
1d                       29 bytes
pastel de vento, extra vento\n
0                        the last chunk
X-Wind: extra            a trailer: a header that came after the body
                         the empty line that ends the response
```

The client joins $16 + 13 + 29 = 58$ bytes. The end of the line after the data of each chunk is not part of it.

### Reading it in pieces

A `recv()` can end in the middle of a header, of the size of a chunk or between CR and LF. A parser that looks for a
whole line in what one call gave works on localhost and fails on a real network. `http_response_feed()` in
`sockets/src/http.c` is a state machine instead: it takes any number of bytes, keeps the unfinished line and the number
of bytes left in the body, and remembers in which part of the response it is. The test feeds it the same response cut in
two at every possible byte and expects the same result each time.

Parsing takes $O(n)$ steps for $n$ bytes: each byte is copied once to its place, and a buffer that doubles when it is
full copies, in all its moves, fewer bytes than its last size.

## Common mistakes

- **Taking one `recv()` for one message.** It works while the messages are small and the machines are near.
- **Ignoring how many bytes `send()` took.** The end of a large message disappears.
- **Writing everything before reading anything.** Both sides wait for ever when the buffers are full.
- **Waiting for a datagram without a limit.** If it was lost, nothing will ever arrive.
- **Taking any datagram for the answer.** A late one belongs to an older question.
- **Forgetting that a connection that is gone kills.** A `send()` to it raises SIGPIPE, which ends the program unless it
  is ignored; the call then returns `EPIPE`.
- **Trusting a length that came from the network.** `Content-Length` and the sizes of the chunks can be negative, huge
  or different in two headers. They have to be checked before any memory is asked for.

## Check yourself

1. A client calls `send()` three times with 100 bytes each. How many times can `recv()` return in the server, and with
   how many bytes? Answer for TCP and for UDP.
2. Why can `recv()` return 0 for a TCP socket and for a UDP socket, and what does it mean in each case?
3. With `udp_echo_server --drop 3`, which datagrams of the client are sent twice? Check with `--trace` on both sides.
4. A response has `Content-Length: 58` and the connection closes after 8 bytes. What would a client that reads until the
   end of the connection print? See what `http_client` says with `./run computer-networks/sockets run http /short-body`.
5. In the example of Nagle's algorithm, what changes if the buffer of the server has 8192 bytes? Try it with
   `tcp_echo_server --nagle --buffer 8192` and `echo_benchmark --size 8192 --round-trips 100`.

## References

The ISBNs and where each entry was checked are in the
[computer networks references](../../docs/references/computer-networks.md).

- KUROSE, J. F.; ROSS, K. W. Redes de computadores e a Internet: uma abordagem top-down. 5. ed. Pearson, 2010. The layers
  from the application down, HTTP, UDP and TCP.
- TANENBAUM, A. S. Redes de computadores. 5. ed. Pearson Prentice Hall, 2011. The transport layer, and sockets.
- PETERSON, L. L.; DAVIE, B. S. Computer networks: a systems approach. 5th ed. Morgan Kaufmann, 2011. TCP, UDP and
  protocols that send again.
- EDDY, W. (ed.). Transmission Control Protocol (TCP). RFC 9293, 2022. The handshake, the windows and the closing.
- POSTEL, J. User Datagram Protocol. RFC 768, 1980. The whole of UDP, in three pages.
- POSTEL, J. Echo Protocol. RFC 862, 1983. The echo service, over TCP and over UDP.
- FIELDING, R.; NOTTINGHAM, M.; RESCHKE, J. (ed.). HTTP/1.1. RFC 9112, 2022. The messages, the chunks and where a body
  ends. The meaning of the codes and the headers is in HTTP Semantics, RFC 9110, 2022.
- NAGLE, J. Congestion Control in IP/TCP Internetworks. RFC 896, 1984. The algorithm, and the problem it solves.
- BRADEN, R. (ed.). Requirements for Internet Hosts - Communication Layers. RFC 1122, 1989. The delayed
  acknowledgement.
- The Open Group Base Specifications Issue 8 (IEEE Std 1003.1-2024). `poll`, `send`, `recv` and the other calls.
