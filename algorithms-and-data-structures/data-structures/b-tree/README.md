**English** · [Português](README.pt-BR.md)

# B-tree

A search tree whose nodes hold many keys, made for data that is read a page at a time. It maps whole numbers to 64-bit
values, as an index maps a key to the place of its record, and a command program shows its nodes and counts how many
each operation reads or changes.

| | |
|---|---|
| Area | [Data structures](../README.md) |
| Language and tools | C11; GCC, Make and Valgrind |
| Runs in | `c-cpp` |

## What it asks

| File | What it does |
|---|---|
| `b_tree.h` | The interface: insertion, search, removal, ranges in order, a visit level by level, counts of what happened to the nodes, and a check of the rules. |
| `b_tree.c` | The tree, with a minimum degree chosen when it starts. The nodes are known only here. |
| `b_tree_index.c` | The index of an imaginary table, changed by commands: it finds the row of a key and shows the nodes level by level. |

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run algorithms-and-data-structures/data-structures test     # build and test the area
./run algorithms-and-data-structures/data-structures demo     # play the scripted sessions, without input
./run algorithms-and-data-structures/data-structures shell    # a shell in the image
```

In that shell, `make build/b-tree/b_tree_index && build/b-tree/b_tree_index` starts the program, and `help` lists its
commands. On Windows PowerShell, use `.\run.ps1` with the same arguments.

### Natively

In `algorithms-and-data-structures/data-structures`:

| System | Requirements | Build and run |
|---|---|---|
| Linux | `gcc` and `make` from the package manager | `make build/b-tree/b_tree_index && build/b-tree/b_tree_index` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make build/b-tree/b_tree_index && build/b-tree/b_tree_index` |
| Windows | WSL, with the Linux requirements | `make build/b-tree/b_tree_index && build/b-tree/b_tree_index` |

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

### Example

Part of the session that the test `insertions` records, with up to 3 keys in a node. Each pair of brackets is a node,
and a bar separates the children of different nodes:

```text
$ make -s build/b-tree/b_tree_index && build/b-tree/b_tree_index < tests/b-tree/b_tree_index/insertions.in
> insert 50 60 70 80
Inserted 50.
Inserted 60, 1 split.
Inserted 70.
Inserted 80, 1 split.
  level 0: [20 40 60]
  level 1: [10] [30] [50] [70 80]
> insert 90 100
Inserted 90, 1 split, now with 3 levels.
Inserted 100, 1 split.
  level 0: [40]
  level 1: [20] [60 80]
  level 2: [10] [30]  /  [50] [70] [90 100]
> find 70
70 is in row 7: 3 nodes read.
> find 75
75 is not there: 3 nodes read.
> range 35 75
           40  row 4
           50  row 5
           60  row 6
           70  row 7
4 keys: 6 nodes read.
```

`--no-color` and the `NO_COLOR` variable turn the colours off.

### From another program

`b_tree.h` is all that a program needs to know, besides building `b_tree.c` with the files `queue.c` and
`circular_array.c` of the [queue](../queue-and-deque/README.md), which the visit level by level uses. The type
`b_tree_t` is opaque: the nodes are declared in `b_tree.c`, and what is outside sees keys, values and counts of nodes.

```c
#include "b_tree.h"

b_tree_t *index = b_tree_create(64); // from 63 to 127 keys in a node
uint64_t row;
int nodes_read;

b_tree_insert(index, 1897, 5);
if (b_tree_search(index, 1897, &row, &nodes_read))
    printf("row %" PRIu64 ", after %d nodes\n", row, nodes_read);
b_tree_range(index, 1890, 1915, visit, context); // calls visit with each entry, in order
b_tree_destroy(index);
```

In an index kept in a file, a node would be a page, and the pointers to the children would be page numbers. The
functions of `b_tree.c` that make, read and free a node would change; splitting, borrowing and merging would stay the
same. A B+ tree, the usual form of a database index, keeps all the values in the leaves and only copies of the keys
above them. The [DBMS simulator](../../../databases/dbms-simulator/README.md) has one, in the pages of a file, and its tests
compare it with this tree.

## Concepts

With a **minimum degree** $t \geq 2$, the **invariants** of a B-tree are:

1. every node has at most $2t - 1$ keys, in ascending order, and every node but the root has at least $t - 1$;
2. a node with $k$ keys is a leaf or has $k + 1$ children, and the keys of each child are between the two keys around
   it;
3. all the leaves are on the same level.

A tree of height $h$, in edges, has at least $2t^h - 1$ keys, so

$$
h \leq \log_t \frac{n + 1}{2}.
$$

With $t = 64$, a tree of 64,000 keys has at most three levels, and a search reads at most three nodes.

An insertion goes down once, and **splits** each full node before going into it: the middle key goes up to the parent,
which is not full. A removal also goes down once, and gives each node one key more than the minimum before going into
it: it **borrows** one through the parent from a sibling that can spare it, or **merges** the node with a sibling.

```mermaid
flowchart TB
    subgraph before ["insert 40 with t = 2: the root is full"]
        a["10 20 30"]
    end
    subgraph after ["20 goes up, and 40 goes into the leaf on the right"]
        b["20"] --> c["10"] & d["30 40"]
    end
    before --> after
```

### Complexity

| Operation | Nodes visited | Time, worst case | Extra space |
|---|---|---|---|
| `b_tree_search` | $O(\log_t n)$ | $O(\log n)$, with a binary search in each node | $\Theta(1)$ |
| `b_tree_insert` | $O(\log_t n)$ | $O(t \log_t n)$ | one new node per split, and a new root when the root splits |
| `b_tree_remove` | $O(\log_t n)$ | $O(t \log_t n)$ | $\Theta(1)$ |
| A split, a borrow or a merge | 3 | $\Theta(t)$ | one node, for a split |
| `b_tree_range`, with $k$ keys in the range | $O(\log_t n + k / t)$ | $O(\log n + k)$ | $O(\log_t n)$ |
| `b_tree_level_order` | all | $\Theta(n)$ | $\Theta(n / t)$, the queue |
| `b_tree_check` | all | $\Theta(n)$ | $O(\log_t n)$ |
| `b_tree_stats` | none | $\Theta(1)$ | $\Theta(1)$ |

$n$ is the number of keys. In the best case, a search finds the key in the root, in one node. Moving the keys of a node
costs $\Theta(t)$ steps in memory, which are cheap next to reading a page from a disk.

The full explanation is in [Balanced trees](../../notes/balanced-trees.md), with each case of the insertion and of the
removal.

## Tests

[tests/b_tree_test.c](tests/b_tree_test.c) has the unit tests, which `make test` also runs under Valgrind. A failure
prints the file, the line and the condition that was false, and the tree when its shape is wrong.

- The shape of the tree after a split, a borrow and a merge, with the number of each one, and the nodes that a range
  reads.
- 10,000 random operations for each of the minimum degrees 2, 3, 4, 5 and 16, with fixed seeds. After every one of
  them, the check of the rules runs, and all the entries, with their values, and those of a random range are compared
  with a sorted array.
- The check itself: the test breaks each rule on purpose and sees the check notice.
- An allocation that fails, for the node of a split or for the new root: the keys stay as they were.
- 5000 keys with minimum degree 50, all of them removed again until the tree is one empty leaf.

The recorded sessions in `tests/b-tree/` run the program and compare what it prints, as the
[README of the area](../README.md#tests) describes:

- `b_tree_index/insertions`: ten keys, with splits up to three levels, a search, a range and the numbers of the tree.
- `b_tree_index/removals`: the same ten keys out, with the keys that nodes get from siblings and the merges, and the
  graph.
- `b_tree_index/degrees-and-wrong-commands`: a tree with up to 5 keys in a node, and an explanation for what is not a
  number, a degree or a command.

[tree_comparison](../red-black-tree/README.md#the-comparison) also checks the rules of two B-trees with up to 64,000
keys.

```sh
./run algorithms-and-data-structures/data-structures test
```

## Limitations

- The tree is in memory. A node stands for a page, and counting nodes stands for counting reads; nothing is written to
  a file.
- The keys are of type `int` and the values are 64-bit numbers. There is one value for each key, and inserting a key
  again does not change it.
- An insertion prepares the way down before it knows whether the key is there, so inserting a key again can split
  nodes, and removing a missing key can merge them. The keys and the rules stay right.
- A node takes the memory of $2t - 1$ entries even when it has fewer.
- The program shows trees with up to 100 keys.

## Beyond the assignment

- Values next to the keys, and ranges: the tree works as an index. Try `find` and `range` in
  `build/b-tree/b_tree_index`.
- The number of nodes that a search or a range read, and of splits, borrows and merges.
- The tree as a Graphviz graph, with the `dot` command. `dot -Tsvg` turns it into a picture; Graphviz is not in the
  image.
- The [comparison](../red-black-tree/README.md#the-comparison) of its height with the AVL tree and the red-black tree.

## References

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
- ZIVIANI, N. Projeto de algoritmos com implementações em Pascal e C. 2. ed. Thomson, 2004. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
- BAYER, R.; MCCREIGHT, E. M. Organization and maintenance of large ordered indexes. Acta Informatica, 1(3), 1972. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
