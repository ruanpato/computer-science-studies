**English** · [Português](balanced-trees.pt-BR.md)

# Balanced trees: red-black trees and B-trees

A search tree is only as fast as it is short. The AVL tree keeps itself short by watching the heights of its subtrees;
this note has two other ways. A red-black tree gives each node a colour and a looser rule, and changes less to keep it.
A B-tree puts many keys in each node, so that a tree with millions of keys has three or four levels, which is what
matters when each level is a page to read from a disk.

**Before reading:** binary search trees, rotations and AVL trees, in [Search trees](search-trees.md); the queue, in
[Queues and heaps](queues-and-heaps.md), for the visit level by level.
**In this repository:** [red-black tree](../data-structures/red-black-tree/README.md),
[B-tree](../data-structures/b-tree/README.md) and [AVL tree](../data-structures/avl-tree/README.md).

$n$ is the number of keys, and the height $h$ is the number of edges on the longest path from the root down.

## Red-black trees

A red-black tree is a binary search tree in which each node is red or black. An empty subtree counts as black. These
**invariants** hold between operations:

1. the root is black;
2. a red node has no red child;
3. every path from a node down to an empty subtree passes through the same number of black nodes.

The number of the third rule, without counting the node itself, is the **black height** of the node.

### Why it is short

Let $b$ be the number of black nodes on each path from the root to an empty subtree. A tree whose paths all have $b$
black nodes has at least $2^b - 1$ keys: with black nodes alone it is a full tree of $b$ levels, and red nodes only add
keys. On the other hand, at least half of the nodes of the longest path are black, because the root is black and no two
reds come in a row. That path has $h + 1$ nodes, so $b \geq (h + 1) / 2$, and

$$
n \geq 2^{(h + 1) / 2} - 1 \quad \Longrightarrow \quad h \leq 2 \log_2 (n + 1) - 1.
$$

### Insertion

A new key goes in as in any binary search tree, in a **red** node. Rule 3 still holds, since the paths have the same
number of black nodes. If its parent is black, that is all. If the parent is red, rule 2 is broken, and the repair looks
at the **uncle** of the node, the sibling of its parent. The grandparent is black, because its child is red.

| Case | Uncle | Node | What to do |
|---|---|---|---|
| 1 | red | any | parent and uncle become black and the grandparent red; go on from the grandparent |
| 2 | black | inner: on the side of the uncle | rotate the parent outwards, which gives case 3 |
| 3 | black | outer | parent black, grandparent red, and rotate the grandparent towards the uncle: done |

Case 1 moves the problem two levels up and rotates nothing; cases 2 and 3 end it. So an insertion makes at most two
rotations, however high the tree is. If the problem reaches the root, the root becomes black again, which adds a black
to every path.

### Worked example: 1 to 8 in order

The test `insertions` inserts them. Here, red nodes are in parentheses:

| Key | What happens | Root, then each level |
|---|---|---|
| 1 | the root becomes black | 1 |
| 2 | black parent | 1 / (2) |
| 3 | parent 2 red, uncle empty, outer: case 3, rotate at 1 | 2 / (1) (3) |
| 4 | parent 3 red, uncle 1 red: case 1, and the root goes back to black | 2 / 1 3 / (4) |
| 5 | parent 4 red, uncle empty, outer: case 3, rotate at 3 | 2 / 1 4 / (3) (5) |
| 6 | parent 5 red, uncle 3 red: case 1; the parent of 4 is black | 2 / 1 (4) / 3 5 / (6) |
| 7 | parent 6 red, uncle empty, outer: case 3, rotate at 5 | 2 / 1 (4) / 3 6 / (5) (7) |
| 8 | parent 7 red, uncle 5 red: case 1; now 6 is red under a red 4, with a black uncle 1: case 3, rotate at 2 | 4 / (2) (6) / 1 3 5 7 / (8) |

The last key shows both kinds of repair, one after the other:

```mermaid
flowchart LR
    subgraph a ["8 goes in: 7 and 8 are red"]
        a2["2"] --> a1["1"] & a4["(4)"]
        a4 --> a3["3"] & a6["6"]
        a6 --> a5["(5)"] & a7["(7)"]
        a7 --> a8["(8)"]
    end
    subgraph b ["case 1 at 6: 4 and 6 are red"]
        b2["2"] --> b1["1"] & b4["(4)"]
        b4 --> b3["3"] & b6["(6)"]
        b6 --> b5["5"] & b7["7"]
        b7 --> b8["(8)"]
    end
    subgraph c ["case 3: rotate at 2"]
        c4["4"] --> c2["(2)"] & c6["(6)"]
        c2 --> c1["1"] & c3["3"]
        c6 --> c5["5"] & c7["7"]
        c7 --> c8["(8)"]
    end
    a --> b --> c
```

### Removal

A node with two children gets the next key, and the node of that key, which has at most one child, goes instead. If the
node that goes is red, the paths keep their black nodes. If it is black and its child is red, the child becomes black
and makes up for it. Otherwise the paths through that place have one black node less than the others, and the repair
looks at the **sibling** of the place, which cannot be empty. The nephews are the children of the sibling, and the outer
one is the one farther from the place.

| Case | Sibling | Nephews | What to do |
|---|---|---|---|
| 1 | red | black | sibling black, parent red, rotate the parent towards the place; the new sibling is black: go on to the other cases |
| 2 | black | both black | sibling red: now both sides lack a black; go on from the parent, or stop there if it is red, making it black |
| 3 | black | only the inner one is red | inner nephew black, sibling red, rotate the sibling outwards, which gives case 4 |
| 4 | black | the outer one is red | the sibling takes the colour of the parent, parent and outer nephew become black, rotate the parent towards the place: done |

Only case 2 goes up, and it rotates nothing. After case 1, the parent is red, so a case 2 ends there. The worst sequence
is 1, 3 and 4: three rotations.

Each case, on the smallest trees that have it, as the unit tests build them. The 1 goes out of each one:

```mermaid
flowchart LR
    subgraph four ["case 4: sibling 3, outer nephew 4"]
        a2["2"] --> a1["1: goes"] & a3["3"]
        a3 --> a4["(4)"]
    end
    subgraph four2 ["one rotation"]
        b3["3"] --> b2["2"] & b4["4"]
    end
    four --> four2
```

```mermaid
flowchart LR
    subgraph three ["case 3: sibling 4, inner nephew 3"]
        a2["2"] --> a1["1: goes"] & a4["4"]
        a4 --> a3["(3)"]
    end
    subgraph three2 ["rotate at 4: case 4"]
        b2["2"] --> b1["empty"] & b3["3"]
        b3 --> b4["(4)"]
    end
    subgraph three3 ["rotate at 2"]
        c3["3"] --> c2["2"] & c4["4"]
    end
    three --> three2 --> three3
```

```mermaid
flowchart LR
    subgraph one ["case 1: sibling 4 is red"]
        a2["2"] --> a1["1: goes"] & a4["(4)"]
        a4 --> a3["3"] & a5["5"]
        a5 --> a6["(6)"]
    end
    subgraph one2 ["rotate at 2: the sibling is 3, case 2"]
        b4["4"] --> b2["(2)"] & b5["5"]
        b2 --> b1["empty"] & b3["3"]
        b5 --> b6["(6)"]
    end
    subgraph one3 ["3 becomes red and 2 black"]
        c4["4"] --> c2["2"] & c5["5"]
        c2 --> c3["(3)"]
        c5 --> c6["(6)"]
    end
    one --> one2 --> one3
```

### Cost

A search, an insertion or a removal goes down one path and up at most the same path: $O(\log n)$. The rotations are at
most 2 in an insertion and 3 in a removal, where a removal in an AVL tree can rotate at every level. The colours can
change all the way up, but changing a bit is cheaper than moving pointers.

### In the code

- The two children of a node are in the array `child[2]`, so `child[side]` and `child[!side]` make each case and its
  mirror one piece of code in `red_black_tree.c`.
- `rotate(tree, node, side)` takes the node down to a side. It also changes the links to the parents, which the repair
  needs to go up without recursion.
- `repair_insertion()` and `repair_removal()` are the two tables, with the number of each case in a comment.
- An empty subtree is `NULL`, which has no parent to ask for, so `repair_removal()` receives the parent apart.
- `red_black_check()` walks the tree in order and checks the three rules, the order of the keys and the links.

## B-trees

Reading from a disk costs a page at a time, whether it brings one key or two hundred. In a binary tree, each level is
another node, and often another page: with 10 million keys, at least 23 edges from the root to the deepest node. A
B-tree makes a node as large as a page. Each node then divides the keys not in two parts but in hundreds, and the tree
has few levels.

With a **minimum degree** $t \geq 2$, the **invariants** are:

1. every node has at most $2t - 1$ keys, in ascending order, and every node but the root has at least $t - 1$;
2. a node with $k$ keys is a leaf or has $k + 1$ children, and the keys of child $i$ are between the keys $i - 1$ and
   $i$ of the node;
3. all the leaves are on the same level.

### Why it is short

The tree of height $h$ with the fewest keys has one key in the root, two children, and $t - 1$ keys in every other node.
There are $2 t^{i - 1}$ nodes at depth $i$, so

$$
n \geq 1 + (t - 1) \sum_{i = 1}^{h} 2 t^{i - 1} = 2 t^h - 1
\quad \Longrightarrow \quad h \leq \log_t \frac{n + 1}{2}.
$$

The degree comes from the page. With pages of 4096 bytes, entries of 16 bytes (a key and a value) and page numbers of 8
bytes, a full node takes $16 (2t - 1) + 8 \cdot 2t = 48t - 16$ bytes, which fits up to $t = 85$. With 10 million keys,
$`h \leq \log_{85} 5\,000\,000.5 \approx 3.47`$: at most 4 pages for any search, and usually 3 from the disk, since the
root can stay in memory.

### Search

In each node, a binary search finds the key or the child that can have it. The comparisons add up to $O(\log n)$, as in
a binary tree; what is different is that they happen in $O(\log_t n)$ nodes.

### Insertion

A key always goes into a leaf. If the leaf is full, with $2t - 1$ keys, it has to be **split**: its middle key goes up
to the parent, and the $t - 1$ keys on each side of it become two nodes. The parent needs room for the key that goes up.
Instead of going back up to make it, the insertion splits every full node on its way down, before going into it, so that
the parent of a full node is never full. When the root is full, a new root is made above it. That is the only way that
the tree grows in height, and it is why the leaves are always on the same level.

```text
insert(x):
    if the root is full: make a new root above it and split the old one
    node = root
    while node is not a leaf:
        i = the child of node that can have x
        if child i is full:
            split it; the middle key is now key i of node
            if x > key i: i = i + 1
        node = child i
    put x in its place in node
```

### Worked example: ten keys with $t = 2$

The test `insertions` inserts 10, 20, ..., 100 with at most 3 keys in a node. A bar separates the children of different
nodes:

| Key | What happens | Tree |
|---|---|---|
| 10, 20, 30 | one leaf, now full | [10 20 30] |
| 40 | the root splits, and 20 goes up | [20] → [10] [30 40] |
| 50, 60 | [30 40 50] splits before the 60 | [20 40] → [10] [30] [50 60] |
| 70, 80 | [50 60 70] splits before the 80 | [20 40 60] → [10] [30] [50] [70 80] |
| 90 | the root is full and splits, although the leaf has room | [40] → [20] [60] → [10] [30] / [50] [70 80 90] |
| 100 | [70 80 90] splits, and 80 goes up | [40] → [20] [60 80] → [10] [30] / [50] [70] [90 100] |

```mermaid
flowchart TB
    r["40"] --> a["20"] & b["60 80"]
    a --> c["10"] & d["30"]
    b --> e["50"] & f["70"] & g["90 100"]
```

### Removal

Taking a key out of a leaf with the minimum of $t - 1$ keys would break the first rule. As in the insertion, the removal
goes down once and prepares each node before going into it, here by giving it at least $t$ keys:

- **Borrow:** if a sibling next to it has $t$ keys or more, the key between the two in the parent comes down to the
  node, and the nearest key of the sibling goes up in its place, with the child that was next to it.
- **Merge:** if the siblings next to it have the minimum too, the node, one of them and the key between them become one
  node with $2t - 1$ keys. The parent can lose that key, since it was prepared before.

When the key is found in a leaf, it goes out. When it is found in a node with children, a key of a leaf takes its place:
the largest key of the child before it, if that child has at least $t$ keys, or the smallest one of the child after it.
If both children have the minimum, they are merged with the key in the middle, and the removal goes on into the merged
node. If the root ends up without keys, its only child becomes the root, and the tree loses a level.

### Worked example

The test `removals` starts from the tree above:

| Key | What happens | Tree |
|---|---|---|
| 100 | in a leaf with keys to spare | [40] → [20] [60 80] → [10] [30] / [50] [70] [90] |
| 70 | [70] and its siblings have the minimum: [70] merges with 80 and [90], and 70 goes out | [40] → [20] [60] → [10] [30] / [50] [80 90] |
| 40 | in the root, with [20] and [60] at the minimum: they merge around the 40, and the tree loses a level; the 40 is now between [30] and [50], which merge too, and it goes out of the leaf | [20 60] → [10] [30 50] [80 90] |
| 10 | [10] has the minimum and [30 50] does not: 20 comes down and 30 goes up | [30 60] → [20] [50] [80 90] |

### Cost

Both go down one path, with at most one split, or one borrow or merge, per level, and each one moves $O(t)$ keys:
$O(t \log_t n)$ steps in memory and $O(\log_t n)$ nodes read and written. For data on a disk, the second number is what
counts.

### In the code

- `b_tree.h` is the interface, and `node_t` is declared only in `b_tree.c`: a node is one block of memory with its
  entries and, unless it is a leaf, its children.
- `split_child()`, `borrow_from_left()`, `borrow_from_right()` and `merge_children()` are the four changes, and
  `prepare_child()` chooses between the last three.
- `b_tree_insert()` and `remove_key()` are loops, since neither goes back up.
- `b_tree_search()` and `b_tree_range()` count the nodes they read, which stand for the pages of an index.
- `b_tree_check()` checks the number of keys of every node, the order of all the keys and the level of the leaves.

## The three side by side

| | AVL tree | Red-black tree | B-tree |
|---|---|---|---|
| What is kept | the heights of two siblings differ by at most 1 | colours, with the same number of blacks on every path | from $t - 1$ to $2t - 1$ keys in a node, and all the leaves on one level |
| Height | $< 1.45 \log_2 (n + 2)$ | $\leq 2 \log_2 (n + 1) - 1$ | $\leq \log_t \frac{n + 1}{2}$ |
| Insertion | at most 2 rotations | at most 2 rotations, $O(\log n)$ colours | $O(\log_t n)$ splits |
| Removal | $O(\log n)$ rotations | at most 3 rotations, $O(\log n)$ colours | $O(\log_t n)$ borrows and merges |
| Extra in each node | the height | one bit | the room for up to $2t - 1$ keys |
| Good for | many searches in memory | many changes in memory | data read by pages |

The program `tree_comparison` puts the same keys in the three of them. With 64,000 keys in random order, the AVL tree
has height 18 with 0.698 rotations per insertion, the red-black tree 19 with 0.587, and a B-tree with $t = 64$ has
height 2. In ascending order, the AVL tree has height 15 and the red-black tree 28, close to its limit of 30. The whole
table is in the [README of the red-black tree](../data-structures/red-black-tree/README.md#the-comparison).

The two trees of this note are relatives: joining each black node of a red-black tree with its red children gives a
B-tree with $t = 2$, where a node has from 1 to 3 keys and all the leaves are on the same level, the black height. A
split, in that tree, is case 1 of the insertion.

## Common mistakes

- **Inserting in black.** It keeps rule 2 and breaks rule 3 on every path through the new node, which is harder to
  repair. Insert in red.
- **Testing the colour of an empty subtree.** The uncle and the nephews can be empty, and they count as black.
  `is_red()` in `red_black_tree.c` answers for `NULL` too.
- **Forgetting to look again after case 1 of the removal.** The rotation changes the sibling, and the cases that follow
  are about the new one.
- **Splitting a child of a full parent.** The middle key has no place to go. Split on the way down, or go back up.
- **Moving the keys of a node and leaving the children behind.** A borrow takes a child along with the key, on the right
  side, or the keys end up under the wrong node. The order check finds it, and a search that still works by luck does
  not.
- **Testing only a few keys.** The rarer cases of a removal need a certain shape to appear. The tests of this repository
  build each shape, and then run thousands of random operations with the check after every one.

## Check yourself

1. Which keys, inserted in a red-black tree with only 10 and 20, make case 2 of the insertion? Try them with `insert` in
   `build/red-black-tree/red_black_set` and look for the 2 rotations.
2. Can a red-black tree have only black nodes? Which sizes can such a tree have? Insert 1 to 4 and remove 4 to see one.
3. Why can a red node with one child not exist between operations?
4. With $t = 3$, how many keys can a B-tree of height 1 have, at least and at most? See the smaller one with `degree 3`,
   `insert 1 2 3 4 5 6` and `remove 6` in `build/b-tree/b_tree_index`.
5. From the tree of the first B-tree example, which key can you remove so that the node `20` borrows from `60 80`? Try it
   with `remove`.

## References

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. Red-black trees and B-trees, with the cases of each operation and the proofs of the heights.
- ZIVIANI, N. Projeto de algoritmos com implementações em Pascal e C. 2. ed. Thomson, 2004. Balanced trees and searching in secondary memory, with code in C.
- GUIBAS, L. J.; SEDGEWICK, R. A dichromatic framework for balanced trees. 19th Annual Symposium on Foundations of Computer Science, 1978. The paper that describes balanced trees with two colours.
- BAYER, R.; MCCREIGHT, E. M. Organization and maintenance of large ordered indexes. Acta Informatica, 1(3), 1972. The paper that introduced the B-tree, for indexes on disks.

The ISBN or DOI of each one is in the [references of the area](../../docs/references/algorithms-and-data-structures.md).
