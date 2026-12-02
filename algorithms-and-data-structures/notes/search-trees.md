**English** · [Português](search-trees.pt-BR.md)

# Search trees: binary search trees and AVL trees

A binary search tree keeps its keys in order the way binary search reads a sorted array, but in nodes linked
by pointers, so a key can be added or removed without moving the others. Its cost depends on its height,
which can be anything from $\log_2 n$ to $n$; an AVL tree keeps the height near $\log_2 n$ with rotations
after each change. Red-black trees and B-trees, two other ways of doing it, are in
[Balanced trees](balanced-trees.md).

**Before reading:** linked nodes, in [Linear structures](linear-structures.md); binary search, in
[Sorting and searching](sorting-and-searching.md); and recursion.
**In this repository:** [binary search tree](../data-structures/binary-search-tree/README.md) and
[AVL tree](../data-structures/avl-tree/README.md).

$n$ is the number of keys. The height $h$ of a tree is the number of edges on its longest path from the root
down, so a tree with one node has height 0.

## Binary search trees

Each node has a key and up to two children, and every key in its left subtree is smaller than its own, and
every key in its right subtree is larger. Searching compares with the root and goes left or right, as binary
search goes to one half of the array, so each comparison goes one level down.

### How it works

```text
insert(t, x):
    if t is empty: return a new node with x
    if x < t.key: t.left = insert(t.left, x)
    if x > t.key: t.right = insert(t.right, x)
    return t                                    (an equal key is not inserted again)
```

Search follows the same path and stops at the key or at an empty subtree. The three traversals visit every
node: **in order** visits the left subtree, the node and the right subtree, which gives the keys sorted;
**pre order** visits the node before its subtrees, and **post order** after them.

### Worked example

The test `insert-print-remove` inserts 50, 30, 70, 20, 40, 60 and 80:

```mermaid
flowchart TB
    n50["50"] --> n30["30"] & n70["70"]
    n30 --> n20["20"] & n40["40"]
    n70 --> n60["60"] & n80["80"]
```

| Traversal | What the program prints |
|---|---|
| In order | `20 30 40 50 60 70 80` |
| Pre order | `50 30 20 40 70 60 80` |
| Post order | `20 40 30 60 80 70 50` |

### Removal

Removing a node depends on its children:

- **No child:** unlink it.
- **One child:** the child takes its place.
- **Two children:** replace it with its **predecessor**, the largest key of its left subtree, which is the
  rightmost node there and so has no right child; if the predecessor has a left child, that child takes the
  predecessor's place. The smallest key of the right subtree, the **successor**, works the same way.

The test `remove-with-predecessor-child` inserts 50, 30, 70, 20, 40 and 35, and removes 50, which has two
children. Its predecessor is 40, and 40 has a left child, 35:

```mermaid
flowchart TB
    subgraph before ["before: remove 50"]
        a50["50"] --> a30["30"] & a70["70"]
        a30 --> a20["20"] & a40["40, the predecessor"]
        a40 --> a35["35"]
    end
    subgraph after ["after: 40 at the root, 35 in its old place"]
        b40["40"] --> b30["30"] & b70["70"]
        b30 --> b20["20"] & b35["35"]
    end
    before --> after
```

The program then prints `20 30 35 40 70` in order and `40 30 20 35 70` in pre order.

### Cost

Search, insertion and removal walk one path from the root, so each takes $\Theta(h)$, and the traversals take
$\Theta(n)$. The height is what changes:

- keys inserted in random order give an average depth of about $2 \ln n \approx 1.39 \log_2 n$;
- keys inserted in order give a path, $h = n - 1$, and each operation becomes a walk along a list.

A tree of height $h$ holds at most $2^{h+1} - 1$ keys, so $h \geq \lfloor \log_2 n \rfloor$ whatever the order.

### In the code

`insert()` in `binary_search_tree.c` is the pseudocode. `remove_node()` takes a pointer to the pointer that
leads to the node, `node_t **root`, so it can change that pointer in place, and `largest_node()` finds the
predecessor and links its left child where it was. `insert_random()` inserts keys drawn with
`rand() % 1000`, close to the random order of the average case.

## AVL trees

An AVL tree is a binary search tree in which, at every node, the heights of the two subtrees differ by at most
one. The **balance factor** of a node is

$$
BF = h_{\text{left}} - h_{\text{right}},
$$

with $-1$ as the height of an empty subtree, and every node keeps it in $`\{-1, 0, 1\}`$. An insertion or a
removal changes the heights only along its path, so after it the tree goes back up that path and fixes the
first node whose factor became $\pm 2$.

### How it works

A **rotation** turns a node and one of its children around without breaking the order of the keys. A left
rotation at $x$, whose right child is $y$:

```text
rotate_left(x):
    y = x.right
    x.right = y.left          (the keys between x and y stay between them)
    y.left = x
    update the heights of x, then of y
    return y                  (y takes the place of x)
```

A right rotation is the mirror. Which rotations fix a node with $BF = \pm 2$ depends on where the new key went:

| The new key went into | Case | Fix |
|---|---|---|
| the left subtree of the left child | left-left | one right rotation at the node |
| the right subtree of the right child | right-right | one left rotation at the node |
| the right subtree of the left child | left-right | a left rotation at the left child, then a right rotation at the node |
| the left subtree of the right child | right-left | a right rotation at the right child, then a left rotation at the node |

### Worked example

The test `create-ascending` creates the tree from 1 to 7. Each value goes in at the right of the tree, so
every fix is a right-right case and one left rotation:

```mermaid
flowchart TB
    subgraph s3 ["insert 3: BF of 1 is -2, rotate left at 1"]
        c2["2"] --> c1["1"] & c3["3"]
    end
    subgraph s5 ["insert 4, then 5: BF of 3 is -2, rotate left at 3"]
        e2["2"] --> e1["1"] & e4["4"]
        e4 --> e3["3"] & e5["5"]
    end
    subgraph s6 ["insert 6: BF of 2 is -2, rotate left at 2"]
        f4["4"] --> f2["2"] & f5["5"]
        f2 --> f1["1"] & f3["3"]
        f5 --> f6["6"]
    end
    subgraph s7 ["insert 7: BF of 5 is -2, rotate left at 5"]
        g4["4"] --> g2["2"] & g6["6"]
        g2 --> g1["1"] & g3["3"]
        g6 --> g5["5"] & g7["7"]
    end
    s3 --> s5 --> s6 --> s7
```

At the rotation at 2, the left subtree of 4, holding 3, moves to the right of 2: the keys between 2 and 4 stay
between them. The program prints the pre order `4 2 1 3 6 5 7`, all with $BF = 0$.

Inserting 10, 5 and 7 gives a left-right case: 7 goes into the right subtree of 5, the left child of 10. A
left rotation at 5 makes it a left-left case, and a right rotation at 10 ends it:

```mermaid
flowchart LR
    subgraph a ["10, 5, 7: BF of 10 is 2"]
        a10["10"] --> a5["5"]
        a5 --> a7["7 (right of 5)"]
    end
    subgraph b ["rotate left at 5"]
        b10["10"] --> b7["7"]
        b7 --> b5["5 (left of 7)"]
    end
    subgraph c ["rotate right at 10"]
        c7["7"] --> c5["5"] & c10["10"]
    end
    a --> b --> c
```

### Removal

A removal unlinks a node as in a binary search tree and fixes the factors on its way back up, and it can
need a rotation at each level of the path. The test `insert-and-delete` builds 10 with children 5 and 15, and
3 under 5, then deletes 10. The program copies the successor, 15, into the root and removes 15 from the right
subtree; the root then has $BF = 2$, and a right rotation makes 5 the root, with children 3 and 15.

### Cost

The fewest nodes an AVL tree of height $h$ can have, $N(h)$, come from a root, one subtree of height $h - 1$
and one of height $h - 2$:

$$
N(h) = N(h-1) + N(h-2) + 1, \qquad N(0) = 1, \quad N(1) = 2.
$$

That is the Fibonacci recurrence plus one, so $N(h)$ grows as $\varphi^h$, with $\varphi \approx 1.618$, and a
tree of $n$ nodes has $h < 1.45 \log_2 (n + 2)$. Search, insertion and removal take $\Theta(\log n)$, each
rotation changes a fixed number of pointers in $\Theta(1)$, and an insertion needs at most one single or
double rotation.

### In the code

- The field `bf` of each node holds the height of its subtree, 0 for a leaf, and `balance_factor()`
  computes the factor from the heights of the two children.
- `insert()` and `remove_value()` check `balance_factor(T) == 2` or `== -2` on the way back and call one of
  `ll_rotation()`, `rr_rotation()`, `lr_rotation()` and `rl_rotation()`.
- `rotate_left()` and `rotate_right()` write the new heights of the two nodes they move.
- After every operation of the menu, `main` also calls `update_all_bf()`, which visits every node, so each
  operation costs $\Theta(n)$ in this program, although the tree operation itself costs $\Theta(\log n)$.

## Common mistakes

- **Mixing the height and the balance factor.** The rotations of `avl_tree.c` wrote a balance factor in the
  field that holds the height, until a fix in this repository. A tree created from 1 to 29 then had height
  13 instead of 4, and one from 1 to 7509 had height 3753 instead of 12: the following insertions read wrong
  heights and stopped rotating.
- **Inserting sorted keys into a plain binary search tree.** The tree becomes a path, each operation costs
  $\Theta(n)$, and a recursive function can overflow the stack on a long enough path.
- **Not returning the new root of a subtree.** A rotation changes which node is at the top of a subtree, so
  the function that rotates must return it and the caller must store it, as in `T->left = insert(T->left, x)`.
- **Removing a node with two children by unlinking it.** Its two subtrees need one parent: copy in the
  predecessor or the successor, and remove that node instead, which has at most one child.

## Check yourself

1. Insert 1, 2, 3, 4 and 5, in this order, into a binary search tree and into an AVL tree. What is the height
   of each?
2. In the tree of `insert-print-remove`, which node takes the place of 30 when 30 is removed? The test removes
   it; check the in-order line it prints next.
3. Why does a left rotation keep the keys in order? Use the subtree that moves from $y$ to $x$.
4. What is the smallest number of nodes in an AVL tree of height 3, and how does such a tree look?
5. Create a tree from 1 to 15 with option 1 of `avl_tree.c`: `make build/avl-tree/avl_tree && build/avl-tree/avl_tree < tests/avl-tree/avl_tree/create-fifteen-ascending.in`,
   in `algorithms-and-data-structures/data-structures`. Which key is at the root, and why?

## References

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. Binary search trees, rotations and balanced search trees.
- ZIVIANI, N. Projeto de algoritmos com implementações em Pascal e C. 2. ed. Thomson, 2004. Search trees, with code in C.
- SANTOS, C. S.; AZEREDO, P. A. Tabelas: organização e pesquisa. Bookman, 2008. Tables organised for searching.

The ISBN of each book is in the [references of the area](../../docs/references/algorithms-and-data-structures.md).
