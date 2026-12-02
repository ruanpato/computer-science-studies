**English** · [Português](README.pt-BR.md)

# Red-black tree

A set of whole numbers in a binary search tree whose nodes are red or black, under rules that keep it balanced. A
command program draws the tree after each operation, and a comparison puts the same keys in it, in the
[AVL tree](../avl-tree/README.md) and in the [B-tree](../b-tree/README.md).

| | |
|---|---|
| Area | [Data structures](../README.md) |
| Language and tools | C11; GCC, Make and Valgrind |
| Runs in | `c-cpp` |

## What it asks

| File | What it does |
|---|---|
| `red_black_tree.h`, `red_black_tree.c` | The tree: insertion, removal and search, the in-order traversal, a visit level by level, the height, and a check of its rules. |
| `red_black_set.c` | A set changed by commands. It draws the tree, with the red nodes in parentheses, and says how many rotations and changes of colour each key cost. |
| `tree_comparison.c` | The heights and the rotations of the AVL tree, the red-black tree and two B-trees for the same keys. |

`red_black_tree.h` says what each function does, what it returns and what it costs.

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run algorithms-and-data-structures/data-structures test     # build and test the area
./run algorithms-and-data-structures/data-structures demo     # play the scripted sessions, without input
./run algorithms-and-data-structures/data-structures shell    # a shell in the image
```

In that shell:

```sh
make build/red-black-tree/red_black_set && build/red-black-tree/red_black_set        # help lists its commands
make build/red-black-tree/tree_comparison && build/red-black-tree/tree_comparison    # the tables below
```

On Windows PowerShell, use `.\run.ps1` with the same arguments.

### Natively

In `algorithms-and-data-structures/data-structures`:

| System | Requirements | Build and run |
|---|---|---|
| Linux | `gcc` and `make` from the package manager | `make build/red-black-tree/red_black_set && build/red-black-tree/red_black_set` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make build/red-black-tree/red_black_set && build/red-black-tree/red_black_set` |
| Windows | WSL, with the Linux requirements | `make build/red-black-tree/red_black_set && build/red-black-tree/red_black_set` |

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

### Example

Part of the session that the test `insertions` records, after 1, 2, 3, 4 and 5 went in:

```text
$ make -s build/red-black-tree/red_black_set && build/red-black-tree/red_black_set < tests/red-black-tree/red_black_set/insertions.in
> insert 6 7 8
Inserted 6: 0 rotations, 3 changes of colour.
Inserted 7: 1 rotation, 2 changes of colour.
Inserted 8: 1 rotation, 5 changes of colour.

           4
       +---+---+
      (2)     (6)
     +-+-+   +-+-+
     1   3   5   7
                 +-+
                  (8)

> order
1 2 3 4 5 6 7 8
> levels
  level 0: 4
  level 1: (2) (6)
  level 2: 1 3 5 7
  level 3: (8)
```

`--no-color` and the `NO_COLOR` variable turn the colours off; the parentheses stay.

## Concepts

The tree is a binary search tree with one more bit in each node, its colour, and these **invariants**:

1. the root is black, and so are the empty subtrees;
2. a red node has no red child;
3. every path from a node down to an empty subtree passes through the same number of black nodes, the **black
   height** of the node.

By the third rule, the paths would all have the same length if there were only black nodes; by the second one, red
nodes can at most double a path. So no path is more than twice as long as another one, and the height, in edges, is at
most

$$
h \leq 2 \log_2 (n + 1) - 1.
$$

A new node goes in red, which can only break the second rule. The repair changes colours and goes up two levels while
the uncle of the node is red, and ends with one or two rotations when it is black. Removing a black node takes a black
from its paths, and the repair looks for another one in the sibling, in four cases.

```mermaid
flowchart LR
    subgraph before ["1, 2, 3: two reds in a row"]
        a1["1 black"] --> a2["2 red"]
        a2 --> a3["3 red"]
    end
    subgraph after ["after a rotation and two changes of colour"]
        b2["2 black"] --> b1["1 red"] & b3["3 red"]
    end
    before --> after
```

### Complexity

| Operation | Best | Average | Worst | Extra space |
|---|---|---|---|---|
| `red_black_contains` | $\Theta(1)$ | $\Theta(\log n)$ | $\Theta(\log n)$ | $\Theta(1)$ |
| `red_black_insert` | $\Theta(\log n)$ | $\Theta(\log n)$ | $\Theta(\log n)$ | $\Theta(1)$, the new node |
| `red_black_remove` | $\Theta(\log n)$ | $\Theta(\log n)$ | $\Theta(\log n)$ | $\Theta(1)$ |
| Rotations of an insertion | 0 | $\Theta(1)$ | 2 | $\Theta(1)$ |
| Rotations of a removal | 0 | $\Theta(1)$ | 3 | $\Theta(1)$ |
| `red_black_in_order`, `red_black_height`, `red_black_check` | $\Theta(n)$ | $\Theta(n)$ | $\Theta(n)$ | $\Theta(\log n)$ |
| `red_black_level_order` | $\Theta(n)$ | $\Theta(n)$ | $\Theta(n)$ | $\Theta(n)$, the queue |

$n$ is the number of keys, and the rows of the insertion and the removal are those of a key that does go in or out. The
traversals are recursive, and their space is the height; the visit level by level keeps the next nodes in the
[queue](../queue-and-deque/README.md) of this folder.

The full explanation is in [Balanced trees](../../notes/balanced-trees.md), with each case of the two repairs.

## Tests

[tests/red_black_tree_test.c](tests/red_black_tree_test.c) has the unit tests, which `make test` also runs under
Valgrind. A failure prints the file, the line and the condition that was false, and the tree when its shape is wrong.

- The shape of the tree after each case of the insertion and of the removal, and after its mirror, with the number of
  rotations.
- 10,000 random operations for each of four fixed seeds. After every one of them, the check of the rules runs, the
  keys are compared with a sorted array, and the rotations are within the limit.
- The check itself: the test breaks each rule on purpose and sees the check notice.
- 4095 keys in ascending and in descending order, with a height within the limit.
- An empty tree, the smallest and the largest `int`, and an allocation that fails.

The recorded sessions in `tests/red-black-tree/` run the programs and compare what they print, as the
[README of the area](../README.md#tests) describes:

- `red_black_set/insertions`: 1 to 8 in ascending order, which would make a list in a plain search tree.
- `red_black_set/removals`: a removal with a red sibling, and two where the next key takes the place of the one that
  goes; the graph; and then every key out.
- `red_black_set/wrong-commands`: what is not a number or a command gets an explanation, and a tree of 32 keys is too
  large to draw.
- `tree_comparison/table`: the tables below, always the same because the keys come from a fixed seed. The program also
  checks the rules of the four trees.

```sh
./run algorithms-and-data-structures/data-structures test
```

## Limitations

- The tree holds whole numbers of type `int`, without a value for each one.
- A key that is already there is not added again.
- The removal of a node with two children copies the next key into it and frees the node of that key, so nothing
  outside the tree can point to a node.
- The program draws up to 31 keys.
- The comparison counts levels and rotations, and not time.

## Beyond the assignment

- The tree as a drawing after each operation, and as a Graphviz graph: `show` and `dot` in
  `build/red-black-tree/red_black_set`. `dot -Tsvg` turns the graph into a picture; Graphviz is not in the image.
- The comparison of height and rotations with the AVL tree and the B-tree: `build/red-black-tree/tree_comparison`.

### The comparison

The same keys go into four trees, and then half of them come out. The AVL tree is the program of
[avl-tree](../avl-tree/README.md), unchanged. Its rotations are counted with the help of the compiler: with
`-finstrument-functions`, each call of `rotate_left()` and `rotate_right()` goes through a function that counts it. A
double rotation counts as 2. The `zigzag` order takes one key from each end of the range in turn: 1, $n$, 2, $n - 1$
and so on. In the `random` order, the keys that come out are random too; in the others, they are the first ones that
went in.

```text
After inserting n keys

                           height, in edges                      rotations per insertion
order            n  log2 n     AVL red-black  B, t = 2 B, t = 64       AVL red-black
ascending     1000    10.0       9        16         8         1     0.990     0.983
ascending     8000    13.0      12        22        11         1     0.998     0.997
ascending    64000    16.0      15        28        14         2     1.000     1.000
zigzag        1000    10.0      11        16         8         1     1.605     1.477
zigzag        8000    13.0      15        22        11         1     1.621     1.496
zigzag       64000    16.0      19        28        14         2     1.624     1.499
random        1000    10.0      11        11         7         1     0.677     0.588
random        8000    13.0      14        15         9         1     0.696     0.577
random       64000    16.0      18        19        12         2     0.698     0.587

After removing half of the keys

                           height, in edges                      rotations per removal
order            n  log2 n     AVL red-black  B, t = 2 B, t = 64       AVL red-black
ascending      500     9.0       9        14         7         1     0.496     0.498
ascending     4000    12.0      12        20        10         1     0.499     0.500
ascending    32000    15.0      15        26        13         2     0.500     0.500
zigzag         500     9.0      10        14         7         1     0.828     0.500
zigzag        4000    12.0      14        20        10         1     0.845     0.500
zigzag       32000    15.0      18        26        13         2     0.847     0.500
random         500     9.0      10        11         5         1     0.304     0.312
random        4000    12.0      13        14         7         1     0.376     0.368
random       32000    15.0      17        18         9         2     0.373     0.362
```

- In ascending order, the red-black tree is almost twice as high as the AVL tree, for the same number of rotations.
- In random order, the two heights differ by at most one, and the red-black tree makes 13% to 17% fewer rotations in
  the insertions.
- The stricter rule of the AVL tree costs more rotations in the zigzag order, above all in the removals.
- The B-tree with $t = 64$ has three levels of nodes for 64,000 keys.

## References

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
- GUIBAS, L. J.; SEDGEWICK, R. A dichromatic framework for balanced trees. 19th Annual Symposium on Foundations of Computer Science, 1978. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
