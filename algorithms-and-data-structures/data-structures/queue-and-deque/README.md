**English** · [Português](README.pt-BR.md)

# Queue and deque

A queue and a double-ended queue on the same circular array, which wraps around its end and doubles when it is
full, and a command program that draws the array after each operation.

| | |
|---|---|
| Area | [Data structures](../README.md) |
| Language and tools | C11; GCC, Make and Valgrind |
| Runs in | `c-cpp` |

## What it asks

| File | What it does |
|---|---|
| `circular_array.h`, `circular_array.c` | The array behind both structures: items of any size, added and removed at either end, with automatic growth. |
| `queue.h`, `queue.c` | The queue: enqueue, dequeue, peek and count. |
| `deque.h`, `deque.c` | The deque: push, pop and peek at the front and at the back, and count. |
| `queues.c` | A program with a queue and a deque of names, changed by commands. |

Each header says what its functions do, what they return and what they cost.

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run algorithms-and-data-structures/data-structures test     # build and test the area
./run algorithms-and-data-structures/data-structures demo     # play the scripted sessions, without input
./run algorithms-and-data-structures/data-structures shell    # a shell in the image
```

In that shell, `make build/queue-and-deque/queues && build/queue-and-deque/queues` starts the program, and `help`
lists its commands. On Windows PowerShell, use `.\run.ps1` with the same arguments.

### Natively

In `algorithms-and-data-structures/data-structures`:

| System | Requirements | Build and run |
|---|---|---|
| Linux | `gcc` and `make` from the package manager | `make build/queue-and-deque/queues && build/queue-and-deque/queues` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make build/queue-and-deque/queues && build/queue-and-deque/queues` |
| Windows | WSL, with the Linux requirements | `make build/queue-and-deque/queues && build/queue-and-deque/queues` |

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

### Example

Part of the session that the test `queue-wraps-and-grows` records, after Duck, Moose and Yeti came in:

```text
$ make -s build/queue-and-deque/queues && build/queue-and-deque/queues < tests/queue-and-deque/queues/queue-wraps-and-grows.in
> dequeue
Duck left.
queue: 2 of 4 slots in use
  slot   0       1       2       3
       +-------+-------+-------+-------+
       |       | Moose | Yeti  |       |
       +-------+-------+-------+-------+
                 front   back
  order  Moose, Yeti
> enqueue Gnome Kraken
queue: 4 of 4 slots in use
  slot   0        1        2        3
       +--------+--------+--------+--------+
       | Kraken | Moose  | Yeti   | Gnome  |
       +--------+--------+--------+--------+
         back     front
  order  Moose, Yeti, Gnome, Kraken
> enqueue Bigfoot
The array was full: Bigfoot made it grow from 4 to 8 slots, and 4 names were copied.
```

`--no-color` and the `NO_COLOR` variable turn the colours off.

## Concepts

A queue gives its items back in the order in which they came, and an array that shifted everybody forward at each
removal would take $\Theta(n)$ for it. A circular array moves the front instead. It keeps the slot of the first
item, `head`, and the number of items, `count`, and the item at position $i$ is in slot

$$
(\text{head} + i) \bmod \text{capacity},
$$

so the row goes on at slot 0 after the last slot. Removing the first item moves `head` one slot on; inserting
before it, as a deque does, moves it one slot back.

```mermaid
flowchart LR
    subgraph slots ["capacity 4, head 1, count 4"]
        s0["slot 0: Kraken (position 3)"] --- s1["slot 1: Moose (position 0)"] --- s2["slot 2: Yeti (position 1)"] --- s3["slot 3: Gnome (position 2)"]
    end
    s3 -->|"after the last slot"| s0
```

When the array is full, the next insertion copies the items, in order from slot 0, to an array twice as large.

### Complexity

| Operation | Best | Average | Worst | Extra space |
|---|---|---|---|---|
| `queue_enqueue`, `deque_push_front`, `deque_push_back` | $\Theta(1)$ | $\Theta(1)$ amortised | $\Theta(n)$, when the array grows | $\Theta(n)$ when it grows |
| `queue_dequeue`, `deque_pop_front`, `deque_pop_back` | $\Theta(1)$ | $\Theta(1)$ | $\Theta(1)$ | $\Theta(1)$ |
| `queue_peek`, `deque_peek_front`, `deque_peek_back` | $\Theta(1)$ | $\Theta(1)$ | $\Theta(1)$ | $\Theta(1)$ |
| `queue_count`, `deque_count` | $\Theta(1)$ | $\Theta(1)$ | $\Theta(1)$ | $\Theta(1)$ |

$n$ is the number of items. Inserting $n$ items into an empty structure copies fewer than $2n$ items in all the
growths together, which is where the amortised $\Theta(1)$ comes from.

The full explanation is in [Queues and heaps](../../notes/queues-and-heaps.md).

## Tests

[tests/queue_and_deque_test.c](tests/queue_and_deque_test.c) has the unit tests, which `make test` also runs under
Valgrind. A failure prints the file, the line and the condition that was false.

- The empty, single-item, full and wrap-around cases; growth with the items in two runs; items of 112 bytes.
- 20,000 random operations on a queue and on a deque, for each of five fixed seeds, compared after every
  operation with a plain array that shifts its items.
- An allocation that fails: the insertion returns `false` and the items stay as they were. The tests are built with
  `malloc` replaced by the one of [tests/check_malloc.c](../tests/check_malloc.c), which can run out of memory.

The recorded sessions in `tests/queue-and-deque/` run the program and compare what it prints, as the
[README of the area](../README.md#tests) describes:

- `queues/queue-wraps-and-grows`: the queue goes around the end of the array and then doubles it.
- `queues/deque-both-ends`: names go in and out at both ends of the deque.
- `queues/wrong-commands`: a command that does not exist, a name that is too long, a line that is too long and
  an empty queue get an explanation, and the program goes on.

```sh
./run algorithms-and-data-structures/data-structures test
```

## Limitations

- The array grows and never shrinks; only `queue_free` and `deque_free` give its memory back.
- The item size is given when the structure starts, and the compiler cannot check the type of what goes in or out.
- An item given to an insertion must not be inside the structure itself, since the array may move.
- Nothing protects the structures from two threads at once.
- The drawing puts all the slots on one line, so a terminal wraps it when the array is large.

## Beyond the assignment

- A program that draws the circular array after each operation: `build/queue-and-deque/queues`, or the `demo`
  command.
- Items of any size: the structures copy them in and out, and work for names, numbers and
  records. The visits level by level of the [red-black tree](../red-black-tree/README.md) and of the
  [B-tree](../b-tree/README.md) keep their nodes in this queue.

## References

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
- ZIVIANI, N. Projeto de algoritmos com implementações em Pascal e C. 2. ed. Thomson, 2004. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
