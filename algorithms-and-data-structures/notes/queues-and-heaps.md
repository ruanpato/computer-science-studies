**English** · [Português](queues-and-heaps.pt-BR.md)

# Queues and heaps

A queue serves whoever came first, and a priority queue serves whoever is most urgent. Both fit in a plain array,
without a pointer, if the array is read in the right way: as a circle for the queue, and as a tree for the priority
queue. The tree, called a heap, also sorts.

**Before reading:** arrays, how they grow and stacks, in [Linear structures](linear-structures.md); insertion and
selection sort, in [Sorting and searching](sorting-and-searching.md).
**In this repository:** [queue and deque](../data-structures/queue-and-deque/README.md) and
[heap](../data-structures/heap/README.md).

$n$ is the number of items in the structure, and $\log_2$ is the logarithm in base 2.

## Queues on a circular array

A queue is first in, first out: items go in at the back and leave at the front. In an array, the back is easy, since
it is the end of the items. The front is the problem: if the first item is always in slot 0, each removal shifts all
the others, in $\Theta(n)$.

The way out is to let the front move. The array keeps `head`, the slot of the first item, and `count`, the number of
items. A removal only adds one to `head` and leaves a free slot behind it. When the back reaches the end of the array,
it goes on at slot 0, in the slots that the front gave up, so the array works as a circle.

### How it works

The item at position $i$ of the row, counting from 0, is in slot $(\text{head} + i) \bmod \text{capacity}$.

```text
enqueue(x):
    if count == capacity: grow()
    slots[(head + count) mod capacity] = x
    count = count + 1

dequeue():
    if count == 0: there is nothing to take
    x = slots[head]
    head = (head + 1) mod capacity
    count = count - 1
    return x

grow():
    new = an array with twice the slots
    for i = 0 to count - 1: new[i] = slots[(head + i) mod capacity]
    slots = new; head = 0
```

A **deque**, or double-ended queue, adds the two missing operations: insertion at the front, which moves `head` one
slot back, from 0 to the last slot, and removal at the back, which only takes one from `count`.

### Worked example

The test `queue-wraps-and-grows` starts with a capacity of 4. Duck, Moose and Yeti come in, Duck leaves, Gnome and
Kraken come in, and then Bigfoot does:

| Operation | Slot 0 | Slot 1 | Slot 2 | Slot 3 | `head` | `count` |
|---|---|---|---|---|---|---|
| enqueue Duck, Moose, Yeti | Duck | Moose | Yeti | | 0 | 3 |
| dequeue, which gives Duck | | Moose | Yeti | | 1 | 2 |
| enqueue Gnome | | Moose | Yeti | Gnome | 1 | 3 |
| enqueue Kraken, in slot $(1 + 3) \bmod 4 = 0$ | Kraken | Moose | Yeti | Gnome | 1 | 4 |

The array is full, and Bigfoot makes it grow. The items are in two runs, from the head to the end of the array and
from its start to the back, and the copy puts them in a single one:

```mermaid
flowchart TB
    subgraph old ["capacity 4, head 1"]
        direction LR
        a0["Kraken"] --- a1["Moose (front)"] --- a2["Yeti"] --- a3["Gnome"]
    end
    subgraph new ["capacity 8, head 0, then Bigfoot"]
        direction LR
        b0["Moose (front)"] --- b1["Yeti"] --- b2["Gnome"] --- b3["Kraken"] --- b4["Bigfoot"] --- b5["3 free slots"]
    end
    old --> new
```

### Cost

Each operation changes one slot and one or two numbers: $\Theta(1)$. Growing copies every item, $\Theta(n)$, but it
happens more and more rarely. From a capacity of 4, the copies of $n$ insertions add up to

$$
4 + 8 + 16 + \dots + 2^k < 2 \cdot 2^k < 2n,
$$

where $2^k$ is the last capacity that filled up, so $2^k < n$. Spread over the $n$ insertions, that is less than 2
copies for each: insertion is **amortised** $\Theta(1)$.
[Analysis of algorithms](algorithm-analysis.md#amortised-analysis) has two more ways to arrive at it.

### In the code

`circular_array.c` has the four operations, and `queue.c` and `deque.c` give them the names of each structure. The
first line below is the formula of the slot; the second is the step back of an insertion at the front, where
`head - 1` would not work for a `head` of 0, since the number has no sign:

```c
return array->slots + (array->head + position) % array->capacity * array->item_size;
array->head = (array->head == 0 ? array->capacity : array->head) - 1;
```

## Binary heaps

A priority queue gives back the smallest item, whatever the order in which they came. A sorted array has it at once,
but an insertion shifts up to $n$ items; an unsorted one inserts at once, but a removal looks at all of them. A heap is
between the two: it keeps the items in an order that is loose enough to be cheap and strict enough to know the smallest.

A **min-heap** is a binary tree with two properties:

- **shape:** every level is full, except the last one, which is filled from the left;
- **order:** no item is smaller than its parent.

By the order property, the smallest item is at the root. By the shape, a heap of $n$ items has height
$\lfloor \log_2 n \rfloor$, and can be in an array, level by level, without pointers. With the root at position 0, the
item at position $i$ has

$$
\text{parent}(i) = \left\lfloor \frac{i - 1}{2} \right\rfloor, \qquad
\text{left}(i) = 2i + 1, \qquad
\text{right}(i) = 2i + 2.
$$

A heap is not a search tree: nothing is said about the left child and the right one, so looking for a key that is not
the smallest means looking at every item in the worst case.

### How it works

Every operation breaks the order at one place, and repairs it by moving one item up or down the tree.

```text
sift_up(i):                                  sift_down(i):
    while i > 0 and v[i] < v[parent(i)]:         repeat:
        swap v[i] and v[parent(i)]                   m = the smallest of v[i] and its children
        i = parent(i)                                if m is v[i]: stop
                                                     swap v[i] and m; i = the old position of m
insert(x):
    v[n] = x; n = n + 1                      extract_min():
    sift_up(n - 1)                               swap v[0] and v[n - 1]; n = n - 1
                                                 sift_down(0)
                                                 return v[n]
```

### Worked example

The test `tasks` inserts the priorities 5, 3, 8 and 1. The 1 goes in at the end, below the 5, and climbs twice:

```mermaid
flowchart LR
    subgraph s1 ["1 at the end: 1 < 5"]
        a3["3"] --> a5["5"] & a8["8"]
        a5 --> a1["1"]
    end
    subgraph s2 ["swap with 5: 1 < 3"]
        b3["3"] --> b1["1"] & b8["8"]
        b1 --> b5["5"]
    end
    subgraph s3 ["swap with 3: at the root"]
        c1["1"] --> c3["3"] & c8["8"]
        c3 --> c5["5"]
    end
    s1 --> s2 --> s3
```

The array goes from `3 5 8 1` to `3 1 8 5` and to `1 3 8 5`. The program says `Added with 2 comparisons.`, one for each
level that the item climbed.

Taking the 1 out of this heap puts the 5, the last item, at the root: `5 3 8`. The smallest child of the root is the 3,
which is smaller than 5, so the two change places, and the heap is `3 5 8`.

### Building a heap

With $n$ items at hand, $n$ insertions take $\Theta(n \log n)$ in the worst case. There is a faster way, by Floyd: put
all of them in the array as they are, and call `sift_down` for each one that has a child, from the last one back to the
root. When the turn of an item comes, both its subtrees are already heaps, which is what `sift_down` needs.

```text
build(v, n):
    for i = floor(n / 2) - 1 down to 0: sift_down(i)
```

The test `build-and-sort` builds from 9, 4, 7, 1, 8, 2, 6, 3 and 5. The last item with a child is at position 3:

| $i$ | Item | What happens | Comparisons | Array after it |
|---|---|---|---|---|
| | | | | 9 4 7 1 8 2 6 3 5 |
| 3 | 1 | smaller than its children 3 and 5: stays | 2 | 9 4 7 1 8 2 6 3 5 |
| 2 | 7 | changes places with 2 | 2 | 9 4 **2** 1 8 **7** 6 3 5 |
| 1 | 4 | changes places with 1, and then with 3 | 4 | 9 **1** 2 **3** 8 7 6 **4** 5 |
| 0 | 9 | changes places with 1, 3 and 4 | 6 | **1 3** 2 **4** 8 7 6 **9** 5 |

The 14 comparisons are the ones that the program counts.

### Cost

An item moves at most along one path, so an insertion makes at most $\lfloor \log_2 n \rfloor$ comparisons and a removal
at most twice as many, since each level down compares the two children too. Both are $O(\log n)$, and looking at the
smallest item is $\Theta(1)$.

In random order, an insertion is much cheaper than its worst case. Half of the items of a heap are in its last level
and tend to be large, so a new item usually stops after a step or two: `heap_costs` counts 2.29 comparisons on average
for 100,000 random keys, where $\log_2 n$ is 16.6. A removal has no such luck. It takes an item from the last level to
the root, and that item usually goes back all the way down.

In the building, most items are near the bottom and have little way to go. There are at most
$\lceil n / 2^{h+1} \rceil$ items with height $h$, and each moves down at most $h$ levels, so

$$
T(n) = \sum_{h=0}^{\lfloor \log_2 n \rfloor} \left\lceil \frac{n}{2^{h+1}} \right\rceil O(h)
     = O\left( n \sum_{h=0}^{\infty} \frac{h}{2^h} \right) = O(n),
$$

because the last sum is 2. More precisely, the heights of all the items add up to less than $n$, and each level down
makes 2 comparisons, so the building makes fewer than $2n$ comparisons in any order. With insertions it is the other
way around: most items are near the bottom and have a long way up.

### In the code

`sift_up()`, `sift_down()` and `order_items()` in `heap.c` are the pseudocode above. `heap_extract_min()` copies the
item from the slot that the heap has just given up, after `remove_root()` left it there. The heapsort uses that too.

## Heapsort

An array can be sorted by putting it in heap order and taking the items out one by one. The trick that makes it need no
second array is where each one goes: a removal swaps the root with the last item of the heap and shrinks the heap, so
the item taken out stays right after the heap. With the **largest** item at the root, a max-heap, the largest goes to
the last position, the second largest to the one before it, and the array ends up in ascending order.

### How it works

```text
heapsort(v, n):
    build a max-heap with v[0 .. n - 1]
    while the heap has more than 1 item:
        swap the root and the last item of the heap
        shrink the heap by 1
        sift_down(0)
```

### Worked example

Sorting 5, 3, 8 and 1. The bar separates the heap from the part that is already sorted:

| Step | Array | Comparisons |
|---|---|---|
| start | 5 3 8 1 | |
| max-heap | 8 3 5 1 | 1 for the 3, 2 for the 5 |
| swap 8 and 1, sift 1 down | 5 3 1 \| 8 | 2 |
| swap 5 and 1, sift 1 down | 3 1 \| 5 8 | 1 |
| swap 3 and 1 | 1 \| 3 5 8 | 0 |

`sort 5 3 8 1`, in `priority_queue`, prints `Sorted with 6 comparisons: 1 3 5 8`.

### Cost

The building takes $O(n)$, and each of the $n - 1$ removals takes $O(\log n)$, so the sort takes $O(n \log n)$ in every
case, with $\Theta(1)$ extra space. Insertion sort and selection sort also sort in place, but take $\Theta(n^2)$ on
random input. The price is that the heapsort jumps around the array, from a position to twice that position, and swaps
carry items over equal ones, so it is not stable.

### In the code

`heap_sort()` in `heap.c` makes a `heap_t` over the array of the caller, with `largest_first` on, and calls the same
`order_items()` and `remove_root()` of the priority queue:

```c
heap_t heap = {items, item_size, count, count, compare, true};
order_items(&heap);
while (heap.count > 1)
    remove_root(&heap);
```

## Which one to use

| Structure | Insert | Remove | What it gives back |
|---|---|---|---|
| Stack, in an array | $\Theta(1)$ amortised | $\Theta(1)$ | the last one in |
| Queue, in a circular array | $\Theta(1)$ amortised | $\Theta(1)$ | the first one in |
| Deque, in a circular array | $\Theta(1)$ amortised | $\Theta(1)$ | either end |
| Priority queue, in an unsorted array | $\Theta(1)$ amortised | $\Theta(n)$ | the smallest |
| Priority queue, in a sorted array | $O(n)$ | $\Theta(1)$ | the smallest |
| Priority queue, in a heap | $O(\log n)$ | $O(\log n)$ | the smallest |

## Common mistakes

- **Telling full from empty by the two ends alone.** In a circular array that keeps `front` and `back`, the two are in
  the same slot both when it is empty and when it is full. Keep the count, or leave one slot always free.
- **Growing a circular array with `realloc` alone.** The run at the start of the old array stays there, and the row is
  cut by the new free slots. Copy the items in order, or move one of the runs.
- **Going back from slot 0.** `(head - 1) % capacity` is negative in C when `head` is a signed 0, and a huge number when
  it has no sign. Test for 0, or add the capacity before the remainder.
- **Swapping with any smaller child.** `sift_down` has to choose the smaller of the two; the other one would become the
  parent of an item smaller than it.
- **Building from the root down with `sift_down`.** The subtrees are not heaps yet, and the result is not one either.
  Go from the last item with a child back to the root.
- **Expecting a heap to be sorted.** Only each path from the root down is in order. `1 3 2 4 8 7 6 9 5` is a heap.

## Check yourself

1. In a circular array with capacity 8, `head` 6 and `count` 5, which slots are in use? In which one does the next item
   go?
2. Where does the first `push-front` on an empty deque of capacity 4 put its item? Check with `build/queue-and-deque/queues`.
3. Can the second smallest item of a min-heap of 10 items be at position 5? And the largest at position 4?
4. Follow `insert 2 ...` on the heap `1 3 2 4 8 7 6 9 5` by hand, and check it with `build 9 4 7 1 8 2 6 3 5` followed
   by `insert 2 anything` in `priority_queue`.
5. Sorting an array that is already in ascending order: does the heapsort make fewer comparisons? Try
   `sort 1 2 3 4 5 6 7 8` and `sort 8 7 6 5 4 3 2 1`.

## References

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. Queues on a circular array, heaps, the cost of building one, heapsort and priority queues.
- ZIVIANI, N. Projeto de algoritmos com implementações em Pascal e C. 2. ed. Thomson, 2004. Queues and heapsort, with code in C.
- WILLIAMS, J. W. J. Algorithm 232: Heapsort. Communications of the ACM, 7(6), 1964. The algorithm that introduced the heap.
- FLOYD, R. W. Algorithm 245: Treesort. Communications of the ACM, 7(12), 1964. The building of a heap from the bottom up.

The ISBN or DOI of each one is in the [references of the area](../../docs/references/algorithms-and-data-structures.md).
