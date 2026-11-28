**English** · [Português](README.pt-BR.md)

# Doubly linked list

A list of products whose nodes point to the previous and the next node, with pointers to both ends and a
count, and a menu to insert, remove and list.

| | |
|---|---|
| Area | [Data structures](../README.md) |
| Language and tools | C11; GCC, Make and Valgrind |
| Runs in | `c-cpp` |

## What it asks

| File | What it does |
|---|---|
| `doubly_linked_list.c` | Inserts products at the end, refusing a code already in the list, removes a product by code, asking again for a code that is not there, and lists from the first to the last. |

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run algorithms-and-data-structures/data-structures test     # build and test the area
./run algorithms-and-data-structures/data-structures shell    # a shell in the image
```

In that shell, each command of the examples below builds one program and runs it.

On Windows PowerShell, use `.\run.ps1` with the same arguments.

### Natively

In `algorithms-and-data-structures/data-structures`:

| System | Requirements | Build and run |
|---|---|---|
| Linux | `gcc` and `make` from the package manager | `make build/doubly-linked-list/doubly_linked_list && build/doubly-linked-list/doubly_linked_list` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make build/doubly-linked-list/doubly_linked_list && build/doubly-linked-list/doubly_linked_list` |
| Windows | WSL, with the Linux requirements | `make build/doubly-linked-list/doubly_linked_list && build/doubly-linked-list/doubly_linked_list` |

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

### Examples

Each command builds the program and runs it on a recorded input, in the folder of the area. The outputs were
taken with `TERM=dumb`, where the menus do not clear the screen; `grep`, `sed`, `head` and `tail` only pick
the lines that show the result.

`doubly_linked_list.c`:

```text
$ make -s build/doubly-linked-list/doubly_linked_list && build/doubly-linked-list/doubly_linked_list < tests/doubly-linked-list/doubly_linked_list/insert-remove-list.in | grep -E 'Product [0-9]|Code:'
Product 1
Code: 1
Product 2
Code: 2
Product 3
Code: 3
Product 1
Code: 1
Product 2
Code: 3
Product 1
Code: 3
```

## Concepts

With a pointer to the previous node in each node and a pointer to the last node in the list, inserting at the
end and unlinking a node once it is found take a fixed number of pointer changes, and the list can be walked
in both directions. Removing a node is one of four cases: the only node, the first, the last or one in the
middle; each fixes the pointers of its neighbours and the ends of the list.

```mermaid
flowchart LR
    first["first"] --> a
    last["last"] --> c
    a["prev | 1 | next"] <--> b["prev | 2 | next"] <--> c["prev | 3 | next"]
```

### Complexity

| Operation | Best | Average | Worst | Extra space |
|---|---|---|---|---|
| Insert at the end, after checking the code | $\Theta(1)$ | $\Theta(n)$ | $\Theta(n)$ | $\Theta(1)$ |
| Remove by code | $\Theta(n)$ | $\Theta(n)$ | $\Theta(n)$ | $\Theta(1)$ |
| List | $\Theta(n)$ | $\Theta(n)$ | $\Theta(n)$ | $\Theta(1)$ |
| Free the list | $\Theta(n)$ | $\Theta(n)$ | $\Theta(n)$ | $\Theta(1)$ |

$n$ is the number of elements. Linking the node at the end is $\Theta(1)$; the check for a repeated code walks
the list, and is immediate only when the list is empty. Removing checks the code and then walks the whole
list.

The full explanation is in [Linear structures](../../notes/linear-structures.md), which follows the four cases
of a removal.

## Tests

Each case runs the program on a recorded input in `tests/doubly-linked-list/`, compares what it prints with
the recorded output and runs it under Valgrind; the [README of the area](../README.md#tests) describes how.

- `doubly_linked_list/insert-remove-list`: lists an empty list, inserts three products with one repeated code
  refused, removes the middle one, asks again for a missing code, removes the first and lists.

```sh
./run algorithms-and-data-structures/data-structures test
```

## Limitations

- Names are read with `fgets` into 20 characters; a longer name is cut, and the rest of the line is read as
  the next answer.
- Prices are printed without decimals (`%.f`).
- The programs read with `scanf` and do not check what it returns, so an input that is not a number gives
  results that make no sense.

## References

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
- ZIVIANI, N. Projeto de algoritmos com implementações em Pascal e C. 2. ed. Thomson, 2004. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
