**English** · [Português](README.pt-BR.md)

# Circular linked list

A list of integers whose last node points back to the first, built from a fixed set of values, printed, and
printed again after two removals.

| | |
|---|---|
| Area | [Data structures](../README.md) |
| Language and tools | C11; GCC, Make and Valgrind |
| Runs in | `c-cpp` |

## What it asks

| File | What it does |
|---|---|
| `circular_list.c` | Inserts 2, 1, 13, 37, 559, 5591 and 1123, prints the list, removes 5 (missing) and 5591, and prints it again. |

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
| Linux | `gcc` and `make` from the package manager | `make build/circular-linked-list/circular_list && build/circular-linked-list/circular_list` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make build/circular-linked-list/circular_list && build/circular-linked-list/circular_list` |
| Windows | WSL, with the Linux requirements | `make build/circular-linked-list/circular_list && build/circular-linked-list/circular_list` |

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

### Examples

Each command builds the program and runs it on a recorded input, in the folder of the area. The outputs were
taken with `TERM=dumb`, where the menus do not clear the screen; `grep`, `sed`, `head` and `tail` only pick
the lines that show the result.

`circular_list.c`:

```text
$ make -s build/circular-linked-list/circular_list && build/circular-linked-list/circular_list
37
559
13
5591
2
1123
1

/===========================================================================================================================================================/

37
559
13
2
1123
1
```

## Concepts

In a circular list no node points to `NULL`: the walk starts at the head and stops when it comes back to it,
so printing is a `do ... while` loop. Each insertion walks to the last node, links the new one between it and
the head, and then makes one pass that swaps neighbouring values that are out of order.

```mermaid
flowchart LR
    head["head"] --> a["37 | next"] --> b["559 | next"] --> c["13 | next"] --> d["... | next"]
    d --> a
```

### Complexity

| Operation | Best | Average | Worst | Extra space |
|---|---|---|---|---|
| Insert | $\Theta(n)$ | $\Theta(n)$ | $\Theta(n)$ | $\Theta(1)$ |
| Remove a value | $\Theta(1)$ | $\Theta(n)$ | $\Theta(n)$ | $\Theta(1)$ |
| Print | $\Theta(n)$ | $\Theta(n)$ | $\Theta(n)$ | $\Theta(1)$ |

$n$ is the number of elements. Insertion always walks to the last node and makes its pass, both $\Theta(n)$; a
list with one node or none is the only case in $\Theta(1)$. Removal is fastest when the value is right after
the head.

The full explanation is in [Linear structures](../../notes/linear-structures.md), which follows the list of
this program and compares arrays and lists.

## Tests

Each case runs the program on a recorded input in `tests/circular-linked-list/`, compares what it prints with
the recorded output and runs it under Valgrind; the [README of the area](../README.md#tests) describes how.

- `circular_list/fixed-values`: builds the list of seven values, removes two and prints it before and after.

```sh
./run algorithms-and-data-structures/data-structures test
```

## Limitations

- One pass of swaps after each insertion does not sort the list: it prints `37 559 13 5591 2 1123 1`.
- The removal cannot remove the head of a list with more than one node, and `main` does not use the head it
  returns.

## References

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
- ZIVIANI, N. Projeto de algoritmos com implementações em Pascal e C. 2. ed. Thomson, 2004. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
