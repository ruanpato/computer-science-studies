**English** · [Português](README.pt-BR.md)

# Binary heap, priority queue and heapsort

A binary min-heap in an array, used as a priority queue, and a heapsort on the same heap. A to-do list draws the
heap as a tree after each operation, and another program counts the comparisons of each operation.

| | |
|---|---|
| Area | [Data structures](../README.md) |
| Language and tools | C11; GCC, Make and Valgrind |
| Runs in | `c-cpp` |

## What it asks

| File | What it does |
|---|---|
| `heap.h`, `heap.c` | The min-heap of items of any size: insert, extract the minimum, peek, build from an array in linear time, and check the heap order; and `heap_sort()`, on the same heap. |
| `priority_queue.c` | A to-do list where the smallest priority goes first, with commands to add, take out, build, sort and draw. |
| `heap_costs.c` | Counts the comparisons of each operation for up to 100,000 keys. |

`heap.h` says what each function does, what it returns and what it costs.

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
make build/heap/priority_queue && build/heap/priority_queue    # the to-do list; help lists its commands
make build/heap/heap_costs && build/heap/heap_costs            # the comparisons of each operation
```

On Windows PowerShell, use `.\run.ps1` with the same arguments.

### Natively

In `algorithms-and-data-structures/data-structures`:

| System | Requirements | Build and run |
|---|---|---|
| Linux | `gcc` and `make` from the package manager | `make build/heap/priority_queue && build/heap/priority_queue` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make build/heap/priority_queue && build/heap/priority_queue` |
| Windows | WSL, with the Linux requirements | `make build/heap/priority_queue && build/heap/priority_queue` |

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

### Example

The last insertion of the first four in the test `tasks`, and the next task taken out of a list of five:

```text
$ make -s build/heap/priority_queue && build/heap/priority_queue < tests/heap/priority_queue/tasks.in
> insert 1 put out the dragon's fire
Added with 2 comparisons.
  array  1 3 8 5

        1
      +-+-+
      3   8
    +-+
    5

> next
Next: put out the dragon's fire (priority 1), taken out with 3 comparisons.
  array  3 3 8 5

        3
      +-+-+
      3   8
    +-+
    5
```

`--no-color` and the `NO_COLOR` variable turn the colours off.

### From another program

`heap_sort()` takes the same arguments as `qsort()`, so a program that sorts with one can sort with the other, and a
comparison function that counts its calls counts the comparisons of both. Include `heap.h` and build `heap.c` with
the program:

```c
#include "heap.h"

static unsigned long comparisons;

static int compare_ints(const void *a, const void *b) {
    int first = *(const int *)a, second = *(const int *)b;
    comparisons++;
    return (first > second) - (first < second);
}

heap_sort(numbers, count, sizeof numbers[0], compare_ints);
```

The [shortest paths](../../graphs/shortest-paths/README.md), in C++, use the priority queue in Dijkstra's algorithm.

## Concepts

A heap is a binary tree with every level full, except the last one, which is filled from the left, and with no item
smaller than its parent. That shape needs no pointers: the items are in an array, level by level, and the item at
position $i$ has its parent at $\lfloor (i - 1) / 2 \rfloor$ and its children at $2i + 1$ and $2i + 2$.

- **Insert** puts the item at the end and moves it up while it is smaller than its parent.
- **Extract the minimum** takes the root out, puts the last item in its place and moves it down, each time
  changing places with its smaller child, while that child is smaller than it.
- **Build** takes the items in any order and moves each one down, from the last item with a child back to the root.
- **Heapsort** puts the array to sort in heap order with the largest item at the root, and then changes the root with
  the last item of the heap and shrinks the heap by one, until the array is sorted from its end to its start.

```mermaid
flowchart TB
    subgraph tree ["the tree"]
        a0["1 (position 0)"] --> a1["3 (position 1)"] & a2["8 (position 2)"]
        a1 --> a3["5 (position 3)"]
    end
    subgraph array ["the array"]
        direction LR
        b0["1"] --- b1["3"] --- b2["8"] --- b3["5"]
    end
    tree --> array
```

### Complexity

| Operation | Best | Average | Worst | Extra space |
|---|---|---|---|---|
| `heap_peek` | $\Theta(1)$ | $\Theta(1)$ | $\Theta(1)$ | $\Theta(1)$ |
| `heap_insert` | $\Theta(1)$ | $\Theta(1)$, for keys in random order | $\Theta(\log n)$ | $\Theta(1)$ |
| `heap_extract_min` | $\Theta(1)$ | $\Theta(\log n)$ | $\Theta(\log n)$ | $\Theta(1)$ |
| `heap_build` | $\Theta(n)$ | $\Theta(n)$ | $\Theta(n)$ | $\Theta(1)$ |
| `heap_is_valid` | $\Theta(1)$ | $\Theta(n)$ | $\Theta(n)$ | $\Theta(1)$ |
| `heap_sort` | $\Theta(n)$ | $\Theta(n \log n)$ | $\Theta(n \log n)$ | $\Theta(1)$ |

$n$ is the number of items. The best cases of the removal and of the sort are those of items that are all equal. An
insertion into a full array also copies it, in $\Theta(n)$, to one twice as large; over many insertions that is
$\Theta(1)$ for each.

The comparisons that `heap_costs` counts, divided by the number of keys:

```text
Comparisons per key, for n keys in random order

                     insert             extract-min         build  heap sort
       n  log2 n   average  largest   average  largest   average   average
      10     3.3      1.20        3      2.50        5      1.00      3.90
     100     6.6      1.92        6      8.76       12      1.67     10.11
    1000    10.0      2.24        9     14.95       18      1.86     16.87
   10000    13.3      2.25       12     21.65       26      1.87     23.55
  100000    16.6      2.29       16     28.31       32      1.88     30.19
```

An insertion in random order costs a little over 2 comparisons whatever the size, and a removal close to
$2 \log_2 n$. In descending order, where every new key goes up to the root, an insertion costs 14.69 comparisons on
average for 100,000 keys, and building from the array still costs 2.00.

The full explanation is in [Queues and heaps](../../notes/queues-and-heaps.md).

## Tests

[tests/heap_test.c](tests/heap_test.c) has the unit tests, which `make test` also runs under Valgrind. A failure
prints the file, the line and the condition that was false.

- The empty, single-item and full cases, and an allocation that fails.
- Building from 4096 keys in three orders makes fewer than 2 comparisons per key.
- 20,000 random operations for each of five fixed seeds: after every one of them, the order of the heap is checked and
  its smallest item and its size are compared with those of a sorted array.
- `heap_sort()` against `qsort()` on arrays of every size from 0 to 300, sorted, reversed, random and with many equal
  values, and on records larger than the buffer of the swap. It allocates nothing.

The [sorting bench](../sorting-bench/README.md#tests) tests `heap_sort()` next to the other sorts of the area. The
recorded sessions in `tests/heap/` run the programs and compare what they print, as the
[README of the area](../README.md#tests) describes:

- `priority_queue/tasks`: tasks come out by priority, and the ones with the same priority in the order in which they
  came in.
- `priority_queue/build-and-sort`: builds a heap from nine numbers, takes one out and sorts three lists.
- `priority_queue/wrong-commands`: what is not a number, a task that is too long and an empty list get an explanation,
  and the program goes on.
- `heap_costs/table`: the counts above, always the same because the keys come from a fixed seed.

```sh
./run algorithms-and-data-structures/data-structures test
```

## Limitations

- The heap finds only the smallest item. Looking for another one takes $\Theta(n)$, and there is no operation to
  change the priority of an item that is already in it.
- Items that compare equal come out in no particular order, and the sort is not stable. The to-do list compares the
  order of arrival too, to get around it.
- The array grows and never shrinks; `heap_free` gives its memory back.
- The to-do list draws up to 31 tasks.

## Beyond the assignment

- The heap as a tree: `build/heap/priority_queue` draws it after each operation, with the number of comparisons.
- The comparisons of each operation for growing sizes: `build/heap/heap_costs`.
- The heapsort against the other sorts of the area, in the [sorting bench](../sorting-bench/README.md).

### The times

The [sorting bench](../sorting-bench/README.md) runs `heap_sort()` next to eight other sorts, on four kinds of input. For
1,048,576 items of 8 bytes in random order, in its recorded run:

| Sort | Comparisons | Time |
|---|---|---|
| `heap_sort()` | 38,706,304 | 220 ms |
| `merge_sort()` | 19,645,476 | 172 ms |
| `quick_sort()` | 26,918,405 | 161 ms |
| `qsort()` of the C library | 19,645,476 | 122 ms |

The heapsort makes almost twice the comparisons of the merge sort, since each level of the heap takes two, and needs no
memory besides the array. Unlike the quick sort, it takes $n \log n$ on the sorted input too.

## References

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
- ZIVIANI, N. Projeto de algoritmos com implementações em Pascal e C. 2. ed. Thomson, 2004. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
- WILLIAMS, J. W. J. Algorithm 232: Heapsort. Communications of the ACM, 7(6), 1964. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
- FLOYD, R. W. Algorithm 245: Treesort. Communications of the ACM, 7(12), 1964. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
