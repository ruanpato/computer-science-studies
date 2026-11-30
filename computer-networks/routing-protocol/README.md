**English** · [Português](README.pt-BR.md)

# Routing protocol

The first stages of a distance-vector routing protocol in C, for routers that are to run as processes on
one machine and talk over UDP. What works today is the message that routers are to exchange, the queue
that holds messages, and the opening of a UDP socket; `main` does nothing yet, and reading the topology,
sending and receiving and the Bellman-Ford computation are only declared.

| | |
|---|---|
| Area | [Computer networks](../README.md) |
| Language and tools | C (GNU C11), GCC, Make, Valgrind (Memcheck), AddressSanitizer, clang-format |
| Runs in | `c-cpp` |

## What it asks

A set of routers, each one a process with its own UDP port, has to find the cheapest route to every other
router without any of them seeing the whole network. Each router reads which routers exist and at which
address, and which links join them at which cost; it then exchanges distance vectors with its neighbours
until the routes settle, and forwards data messages to the next hop of their destination. The parts, as
the headers of the program declare them:

- a configuration file of routers (`src/config/routers.config`) and one of links with their costs
  (`src/config/links.config`);
- a UDP socket per router;
- control messages that carry distance vectors, and data messages that carry text, in a queue;
- the distributed Bellman-Ford computation of the routing table of each router.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run computer-networks/routing-protocol test     # build with the Makefile and run the 21 checks
./run computer-networks/routing-protocol run      # build and run the program, which prints nothing yet
./run computer-networks/routing-protocol shell    # open a shell in the c-cpp image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments.

### Natively

| System | Requirements | Build and run |
|---|---|---|
| Linux | `gcc` and `make` from the package manager; `valgrind`, `clang-format` and `python3` for the tests | `make && ./sockets-and-routing`, and `sh tests/run-tests.sh` |
| macOS | Docker or Podman | the container commands: `message.c` and `queue.c` include `<stdio_ext.h>`, a header of the GNU C library |
| Windows | WSL, with the Linux requirements | the Linux commands |

`make clean` removes the objects and the program. The commands were checked on Linux, inside the
container, and not on macOS or Windows.

### Example

```text
$ ./run computer-networks/routing-protocol run
$ ./run computer-networks/routing-protocol test
...
ok      queue-and-messages: messages pushed to a queue and popped, printed after each step
ok      message-json: the first message that to_string_message prints is valid JSON
ok      queue-and-messages-asan: the same run reads and writes only memory it allocated, under AddressSanitizer
ok      destroy-queue-memcheck: destroy_queue frees the nodes and allocates nothing that it loses, under Memcheck
ok      socket: a socket opens on the default server, and an address that is not valid ends the program

21 checks passed, 0 failed.
```

The program ends at once without printing anything. What the parts do is seen through the tests:
`tests/queue_and_messages.c` prints each message as JSON and the queue after each step, and
`tests/socket_addresses.c` prints

```text
socket open: yes, port 9000
retrieved: nothing
Can't start server at not an address:9000
```

## Concepts

- **Distance vector.** Each router keeps the cost it knows to every destination and sends that list to
  its neighbours. From the lists it receives it computes
  $D_x(y) = \min_{v \in N(x)} \{ c(x, v) + D_v(y) \}$, the Bellman-Ford equation, and the neighbour that
  gives the minimum is the next hop. On `links.config` the vectors settle after three rounds.
- **UDP sockets.** A router is to have one UDP socket, opened with `socket(AF_INET, SOCK_DGRAM,
  IPPROTO_UDP)` on its own port, and to send each message as one datagram of at most 512 bytes.
- **The message and the queue.** A message has a header (destination, origin, type) and a payload, and is
  written as JSON. Messages wait in a doubly linked queue that adds at one end and removes at the other in
  $O(1)$, so the oldest one leaves first.

The full explanation, with the worked example on `links.config` and the count to infinity, is in
[distance-vector routing](../notes/distance-vector-routing.md).

## Tests

`tests/run-tests.sh`, which `./run ... test` runs, compares what each check prints with `tests/expected/`:

- `make` and `program`: the Makefile builds the program with no warning, and the program ends at once
  without printing anything;
- `compile-*`: each `.c` file compiles on its own with `gcc -std=gnu11 -Wall -Wextra -Wpedantic`;
- `header-*`: each header compiles when it is the only include;
- `format`: the C files follow the `.clang-format` of the repository;
- `main`: `src/main.c` built alone starts and ends without printing anything;
- `queue-and-messages` and `message-json`: messages pushed to the queue and popped, printed after each
  step, and the first one is valid JSON;
- `queue-and-messages-asan` and `destroy-queue-memcheck`: the same run under AddressSanitizer reads and
  writes only memory it allocated, and under Memcheck `destroy_queue` loses no block it allocated;
- `socket`: a socket opens on `127.0.0.1`, and an address that is not valid ends the program with a
  message.

```sh
./run computer-networks/routing-protocol test
```

A failed check prints the difference between the expected file and what was printed;
`sh tests/run-tests.sh --record` writes the expected files again from what is printed now.

## Limitations

The stages that are missing are the work of
[#89](https://github.com/ruanpato/computer-science-studies/issues/89):

- `main` holds two comments and nothing else, so the program does not route anything.
- Reading the configuration: `load_link_config` and `load_router_config` are only declared, and so are
  `find_if_router_is_linked`, `get_router` and the functions that print the lists.
- Sending and receiving: `send_message_socket` is only declared, `retrieve_message_socket` returns `NULL`,
  and no socket is bound to its port.
- Bellman-Ford: `src/headers/distributed_bellman_ford.h` is empty, and the payload of a message has no
  distance vector yet (`tp_distance_vector` is commented out).
- `copy_message`, `get_message_type` and `show_routing_of_control_message` are only declared.
- Link failures, the count to infinity, forwarding of data messages and a script that starts several
  routers do not exist.

Known problems in the code that exists:

- `src/config/routers.config` holds the same lines as `links.config`, not the id, port and address of
  each router that `router.h` describes.
- The default paths, `../config/links.config` and `../config/routers.config`, lead to `src/config/` only
  from a folder inside `src/`.
- `TYPE_MESSAGE_CONTROL` and `TYPE_MESSAGE_DATA` end with `;`, so they cannot be used inside an expression.
- `new_queue` prints `new_queue == NULL` and goes on when `malloc` fails, and `push_queue` and
  `new_message` do not check `malloc` at all.
- `router.h` declares `int ip_address[INET6_ADDRSTRLEN]`, an array of `int` the length of an address
  written as text.
- `pop_queue` and `destroy_queue` free the nodes and not the strings of their messages, and nothing frees
  the string that `to_string_message` returns.
- `to_string_message` does not escape `"` or `\` in the fields, so such a payload gives JSON that is not
  valid.
- The queue has no lock, so it cannot yet be shared between a thread that receives and one that sends.
- `link.h`, `router.h`, `socket.h` and `custom_string.h` have no include guard, and the colours of
  `print_test` cannot be turned off.

## References

- KUROSE, J. F.; ROSS, K. W. Redes de computadores e a Internet: uma abordagem top-down. 5. ed. Pearson, 2010.
- TANENBAUM, A. S. Redes de computadores. 5. ed. Pearson Prentice Hall, 2011.
- PETERSON, L. L.; DAVIE, B. S. Computer networks: a systems approach. 5th ed. Morgan Kaufmann, 2011.
- COMER, D. E. Redes de computadores e Internet. 4. ed. Bookman, 2007.
- FOROUZAN, B. A. Comunicação de dados e redes de computadores. 4. ed. McGraw-Hill, 2008.
- POSTEL, J. User Datagram Protocol. RFC 768, 1980.
- The Open Group Base Specifications Issue 8 (IEEE Std 1003.1-2024), for `socket`, `htons`, `sendto` and
  `recvfrom`.

Where and when each entry was checked is in the
[computer networks references](../../docs/references/computer-networks.md).
