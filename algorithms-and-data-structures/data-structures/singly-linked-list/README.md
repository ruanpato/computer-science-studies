**English** · [Português](README.pt-BR.md)

# Singly linked lists

Two lists whose nodes point only to the next one: a list of integers kept in ascending order, and a list of
products with a menu.

| | |
|---|---|
| Area | [Data structures](../README.md) |
| Language and tools | C11; GCC, Make and Valgrind |
| Runs in | `c-cpp` |

## What it asks

| File | What it does |
|---|---|
| `sorted_integers.c` | Reads integers until a 0 and inserts each in order, then reads values to erase until a 0, and prints the list. |
| `product_list.c` | A list of products (code, name, price) with a menu to insert at the head, remove by code and list. |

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
| Linux | `gcc` and `make` from the package manager | `make build/singly-linked-list/sorted_integers && build/singly-linked-list/sorted_integers` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make build/singly-linked-list/sorted_integers && build/singly-linked-list/sorted_integers` |
| Windows | WSL, with the Linux requirements | `make build/singly-linked-list/sorted_integers && build/singly-linked-list/sorted_integers` |

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

### Examples

Each command builds the program and runs it on a recorded input, in the folder of the area. The outputs were
taken with `TERM=dumb`, where the menus do not clear the screen; `grep`, `sed`, `head` and `tail` only pick
the lines that show the result.

`sorted_integers.c`:

```text
$ make -s build/singly-linked-list/sorted_integers && echo "5 3 8 1 0 3 42 0" | build/singly-linked-list/sorted_integers
Fill the list with integers (type 0 to go on): Erase inserted values (type 0 to go on): Sorted values
1 5 8
```

`product_list.c`:

```text
$ make -s build/singly-linked-list/product_list && build/singly-linked-list/product_list < tests/singly-linked-list/product_list/insert-remove-list.in | grep -E 'Code|Product:'
|   Code: 20|
|   Product: Infinite coffee|
|   Code: 10|
|   Product: Rubber duck|
|   Code: 20|
|   Product: Infinite coffee|
```

## Concepts

Each node holds a value and the address of the next node, and the list is the address of the first one.
Inserting or removing at the head changes one pointer. Anywhere else, the program first walks from the head to
the node before the place, keeping that previous node, and then links the new node after it or unlinks the one
that follows it. `sorted_integers.c` stops its walk at the first value that is not smaller, which keeps the
list sorted.

```mermaid
flowchart LR
    head["list"] --> n1["1 | next"] --> n2["5 | next"] --> n3["8 | next"] --> null["NULL"]
```

### Complexity

| Operation | Best | Average | Worst | Extra space |
|---|---|---|---|---|
| Insert in order (`sorted_integers`) | $\Theta(1)$ | $\Theta(n)$ | $\Theta(n)$ | $\Theta(1)$ |
| Insert at the head (`product_list`) | $\Theta(1)$ | $\Theta(1)$ | $\Theta(1)$ | $\Theta(1)$ |
| Remove a value or a code | $\Theta(1)$ | $\Theta(n)$ | $\Theta(n)$ | $\Theta(1)$ |
| Print or list | $\Theta(n)$ | $\Theta(n)$ | $\Theta(n)$ | $\Theta(1)$ |

$n$ is the number of elements. The best cases are a value that goes, or is found, at the head. Each node takes
one value and one pointer, $\Theta(n)$ for the list.

The full explanation is in [Linear structures](../../notes/linear-structures.md), which follows an insertion
and a removal of `sorted_integers.c` step by step.

## Tests

Each case runs the program on a recorded input in `tests/singly-linked-list/`, compares what it prints with
the recorded output and runs it under Valgrind; the [README of the area](../README.md#tests) describes how.

- `sorted_integers/insert-and-remove`: inserts 5, 3, 8 and 1, erases 3 and a missing 42, and prints 1 5 8.
- `sorted_integers/remove-first`: erases the value at the head.
- `product_list/insert-remove-list`: lists an empty list, inserts two products, removes one and a missing
  code, and lists again.
- `product_list/remove-from-empty`: removes a code from an empty list.

```sh
./run algorithms-and-data-structures/data-structures test
```

## Limitations

- `sorted_integers.c` erases only the first node of a repeated value.
- `product_list.c` inserts at the head, so it lists the products from the last inserted to the first, and it
  accepts repeated codes.
- The programs read with `scanf` and do not check what it returns, so an input that is not a number gives
  results that make no sense.

## References

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
- ZIVIANI, N. Projeto de algoritmos com implementações em Pascal e C. 2. ed. Thomson, 2004. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
