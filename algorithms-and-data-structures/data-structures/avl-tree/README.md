**English** · [Português](README.pt-BR.md)

# AVL tree

A binary search tree that keeps itself balanced with rotations, so that the heights of the two subtrees of
every node differ by at most one, with a menu to create, insert, delete and print each node with its balance
factor.

| | |
|---|---|
| Area | [Data structures](../README.md) |
| Language and tools | C11; GCC, Make and Valgrind |
| Runs in | `c-cpp` |

## What it asks

| File | What it does |
|---|---|
| `avl_tree.c` | Creates a tree from a list of values, inserts and deletes values with rebalancing, and prints the pre-order, in-order and post-order traversals with the balance factor of each node. |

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
| Linux | `gcc` and `make` from the package manager | `make build/avl-tree/avl_tree && build/avl-tree/avl_tree` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make build/avl-tree/avl_tree && build/avl-tree/avl_tree` |
| Windows | WSL, with the Linux requirements | `make build/avl-tree/avl_tree && build/avl-tree/avl_tree` |

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

### Examples

Each command builds the program and runs it on a recorded input, in the folder of the area. The outputs were
taken with `TERM=dumb`, where the menus do not clear the screen; `grep`, `sed`, `head` and `tail` only pick
the lines that show the result.

`avl_tree.c`:

```text
$ make -s build/avl-tree/avl_tree && build/avl-tree/avl_tree < tests/avl-tree/avl_tree/create-ascending.in | grep sequence
Pre order sequence: 4(BF=0)2(BF=0)1(BF=0)3(BF=0)6(BF=0)5(BF=0)7(BF=0)
In order sequence: 1(BF=0)2(BF=0)3(BF=0)4(BF=0)5(BF=0)6(BF=0)7(BF=0)
Post order sequence: 1(BF=0)3(BF=0)2(BF=0)5(BF=0)7(BF=0)6(BF=0)4(BF=0)
```

## Concepts

The balance factor of a node is the height of its left subtree minus the height of its right subtree,
$BF = h_L - h_R$, and an AVL tree keeps it in $`\{-1, 0, 1\}`$. After an insertion or a removal, a node that
reaches $\pm 2$ is fixed by one rotation (left-left or right-right) or two (left-right or right-left), each of
which changes a constant number of pointers. The height stays below $1.45 \log_2 (n + 2)$, so a path from the
root has $O(\log n)$ nodes.

Each node stores the height of its subtree, from which `balance_factor()` computes the factor in $\Theta(1)$.

```mermaid
flowchart TB
    subgraph before ["1, 2, 3 inserted: 1 has BF -2"]
        b1["1"] --> b2["2"]
        b2 --> b3["3"]
    end
    subgraph after ["after a left rotation at 1"]
        a2["2"] --> a1["1"] & a3["3"]
    end
    before --> after
```

### Complexity

| Operation | Best | Average | Worst | Extra space |
|---|---|---|---|---|
| `insert` | $\Theta(1)$ | $\Theta(\log n)$ | $\Theta(\log n)$ | $\Theta(\log n)$ |
| `remove_value` | $\Theta(1)$ | $\Theta(\log n)$ | $\Theta(\log n)$ | $\Theta(\log n)$ |
| A rotation | $\Theta(1)$ | $\Theta(1)$ | $\Theta(1)$ | $\Theta(1)$ |
| `update_all_bf`, after each operation of the menu | $\Theta(n)$ | $\Theta(n)$ | $\Theta(n)$ | $\Theta(\log n)$ |
| Print the three traversals | $\Theta(n)$ | $\Theta(n)$ | $\Theta(n)$ | $\Theta(\log n)$ |
| Create from $n$ values | $\Theta(n \log n)$ | $\Theta(n \log n)$ | $\Theta(n \log n)$ | $\Theta(n)$ |

$n$ is the number of elements. `main` calls `update_all_bf` after every creation, insertion and deletion, and
it visits every node, so each operation of the menu costs $\Theta(n)$ although the tree operation itself costs
$\Theta(\log n)$. The functions are recursive; their space is the height.

The full explanation is in [Search trees](../../notes/search-trees.md), which follows the rotations of the
test `create-ascending` step by step. The [red-black tree](../red-black-tree/README.md#the-comparison)
compares its height and its rotations with those of this tree.

## Tests

Each case runs the program on a recorded input in `tests/avl-tree/`, compares what it prints with the recorded
output and runs it under Valgrind; the [README of the area](../README.md#tests) describes how.

- `avl_tree/create-ascending`: creates the tree from 1 to 7, which needs left rotations, and prints a perfect
  tree rooted at 4.
- `avl_tree/create-descending`: creates it from 7 to 1, which needs right rotations, and prints the same tree.
- `avl_tree/insert-and-delete`: inserts 10, 5, 15 and 3, deletes 10, the root, and a missing 42.
- `avl_tree/create-replaces-tree`: creates a tree over one that holds two values.
- `avl_tree/create-fifteen-ascending`: creates the tree from 1 to 15, which rotates again at nodes that
  earlier rotations moved, and prints a perfect tree rooted at 8.

```sh
./run algorithms-and-data-structures/data-structures test
```

## Limitations

- The field `bf` of each node holds the height of its subtree, and not its balance factor, which
  `balance_factor()` computes from the heights of the children.
- A value that is already in the tree is not inserted again.
- The programs read with `scanf` and do not check what it returns, so an input that is not a number gives
  results that make no sense.

## Credits

- The starter code came with the assignment.

## References

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
- ZIVIANI, N. Projeto de algoritmos com implementações em Pascal e C. 2. ed. Thomson, 2004. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
- SANTOS, C. S.; AZEREDO, P. A. Tabelas: organização e pesquisa. Bookman, 2008. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
