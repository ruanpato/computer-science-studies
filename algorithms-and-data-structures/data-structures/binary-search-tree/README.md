**English** · [Português](README.pt-BR.md)

# Binary search tree

A binary search tree of integers with a coloured menu to insert, remove, insert random values and print the
tree in order, pre order and post order.

| | |
|---|---|
| Area | [Data structures](../README.md) |
| Language and tools | C11; GCC, Make and Valgrind |
| Runs in | `c-cpp` |

## What it asks

| File | What it does |
|---|---|
| `binary_search_tree.c` | Inserts values, ignoring repeated ones, removes a value with any number of children, inserts random values from 0 to 999, and prints the three traversals. |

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
| Linux | `gcc` and `make` from the package manager | `make build/binary-search-tree/binary_search_tree && build/binary-search-tree/binary_search_tree` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make build/binary-search-tree/binary_search_tree && build/binary-search-tree/binary_search_tree` |
| Windows | WSL, with the Linux requirements | `make build/binary-search-tree/binary_search_tree && build/binary-search-tree/binary_search_tree` |

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

### Examples

Each command builds the program and runs it on a recorded input, in the folder of the area. The outputs were
taken with `TERM=dumb`, where the menus do not clear the screen; `grep`, `sed`, `head` and `tail` only pick
the lines that show the result.

`binary_search_tree.c`:

```text
$ make -s build/binary-search-tree/binary_search_tree && build/binary-search-tree/binary_search_tree < tests/binary-search-tree/binary_search_tree/insert-print-remove.in | sed 's/\x1b\[[0-9;]*m//g' | grep -F '[*]'
-> [*] In order: [ 20 30 40 50 60 70 80 ]
-> [*] Pre order: [ 50 30 20 40 70 60 80 ]
-> [*] Post order: [ 20 40 30 60 80 70 50 ]
-> [*] In order: [ 20 40 50 60 70 80 ]
-> [*] In order: [ 40 50 60 80 ]
-> [*] Pre order: [ 50 40 60 80 ]
-> [*] Program ended.
```

## Concepts

Every node has smaller keys in its left subtree and larger ones in its right subtree, so a search, an
insertion or a removal walks one path from the root, and an in-order traversal prints the keys sorted.
Removing a node with two children replaces it with the largest node of its left subtree, its predecessor,
which has no right child; if the predecessor has a left child, that child takes its place. The height $h$ of
the tree decides the cost: about $\log_2 n$ for keys inserted at random, and $n$ for keys inserted in order.

```mermaid
flowchart TB
    n50["50"] --> n30["30"] & n70["70"]
    n30 --> n20["20"] & n40["40"]
    n70 --> n60["60"] & n80["80"]
```

### Complexity

| Operation | Best | Average | Worst | Extra space |
|---|---|---|---|---|
| Insert | $\Theta(1)$ | $\Theta(\log n)$ | $\Theta(n)$ | $\Theta(h)$ |
| Remove | $\Theta(1)$ | $\Theta(\log n)$ | $\Theta(n)$ | $\Theta(h)$ |
| Traverse (in, pre or post order) | $\Theta(n)$ | $\Theta(n)$ | $\Theta(n)$ | $\Theta(h)$ |
| Insert $k$ random values | $\Theta(k)$ | $\Theta(k \log (n + k))$ | $\Theta(k (n + k))$ | $\Theta(h)$ |

$n$ is the number of elements. The functions are recursive, so their space is the height of the tree. The
average case is that of keys inserted in random order; the worst is a tree that is a path.

The full explanation is in [Search trees](../../notes/search-trees.md), which follows the removal of the test
`remove-with-predecessor-child`.

## Tests

Each case runs the program on a recorded input in `tests/binary-search-tree/`, compares what it prints with
the recorded output and runs it under Valgrind; the [README of the area](../README.md#tests) describes how.

- `binary_search_tree/insert-print-remove`: builds the tree of the diagram, prints the three traversals, and
  removes 30, which has two children, then 20, which took its place, a missing 99 and 70.
- `binary_search_tree/remove-with-predecessor-child`: removes 50, whose predecessor 40 has the left child 35.
- `binary_search_tree/random-fill`: inserts eight random values, with the clock fixed by the tests, and prints
  them.
- `binary_search_tree/empty`: prints and removes on an empty tree.

```sh
./run algorithms-and-data-structures/data-structures test
```

## Limitations

- Random values that are already in the tree are not inserted again, so the tree may get fewer values than
  asked for.
- The menu uses ANSI colours, and there is no option to turn them off.
- The programs read with `scanf` and do not check what it returns, so an input that is not a number gives
  results that make no sense.

## Credits

- The starter code came with the assignment.

## References

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
- ZIVIANI, N. Projeto de algoritmos com implementações em Pascal e C. 2. ed. Thomson, 2004. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
- SANTOS, C. S.; AZEREDO, P. A. Tabelas: organização e pesquisa. Bookman, 2008. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
