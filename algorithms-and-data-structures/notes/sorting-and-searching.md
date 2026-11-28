**English** · [Português](sorting-and-searching.pt-BR.md)

# Sorting and searching

Finding a value among $n$ others takes $n$ comparisons when nothing is known about where it is. Sorting the
values first lets binary search find it in about $\log_2 n$ comparisons, and a hash table goes further,
computing from the value itself the place where it is kept. This note follows two simple sorts, binary search
and a hash table with chaining, as the programs of this repository do them.

**Before reading:** arrays and linked lists, in [Linear structures](linear-structures.md), and recursion.
**In this repository:** [sorting](../data-structures/sorting/README.md),
[binary search](../data-structures/binary-search/README.md) and [hashing](../data-structures/hashing/README.md).

$n$ is the number of values. The examples of the sorts use the codes of the five products of the test
`random-fill` of the sorting program, in the order they are drawn: 403, 210, 329, 889 and 625.

## Insertion sort

Keep a sorted part at the start, and grow it by one value at a time: take the first value after the sorted
part and move it back past the larger values before it, as cards are sorted in a hand.

### How it works

```text
insertion_sort(v, n):
    for i = 1 to n - 1:
        x = v[i]; j = i - 1
        while j >= 0 and x < v[j]:
            v[j + 1] = v[j]; j = j - 1     (shift a larger value one place right)
        v[j + 1] = x
```

### Worked example

| $i$ | Value taken | Comparisons | Shifts | After |
|---|---|---|---|---|
| | | | | 403, 210, 329, 889, 625 |
| 1 | 210 | 1 | 1 | **210, 403**, 329, 889, 625 |
| 2 | 329 | 2 | 1 | **210, 329, 403**, 889, 625 |
| 3 | 889 | 1 | 0 | **210, 329, 403, 889**, 625 |
| 4 | 625 | 2 | 1 | **210, 329, 403, 625, 889** |

Each shift undoes one inversion, a pair of values in the wrong order. The list starts with three: 403 and
210, 403 and 329, and 889 and 625.

```mermaid
flowchart LR
    subgraph s4 ["i = 4: take 625"]
        a["210"] --- b["329"] --- c["403"] --- d["889"] --- e["625"]
    end
    subgraph s5 ["625 < 889: shift 889; 625 > 403: stop"]
        a2["210"] --- b2["329"] --- c2["403"] --- e2["625"] --- d2["889"]
    end
    s4 --> s5
```

### Cost

The number of shifts is the number of inversions, $I$, and each value costs at most one comparison more than
its shifts, so the sort makes between $n - 1$ and $n - 1 + I$ comparisons. A sorted array has $I = 0$, which
gives $\Theta(n)$; an array in reverse order has every pair inverted,

$$
I = \binom{n}{2} = \frac{n(n-1)}{2},
$$

which gives $\Theta(n^2)$, and a random order has half of that on average, $\Theta(n^2)$ too. It sorts in
place, with $\Theta(1)$ extra space, and it is stable: equal values keep their order, since a value moves
back only past larger ones.

### In the code

- `insert_sorted()` in `binary_search.c` is the loop above, run after each value is read. The values read
  before are already sorted, so each call costs up to the number of values read so far.
- `insertion_sort()` in `product_sorting.c` sorts the doubly linked list of products by relinking nodes, so
  each shift is a swap of two neighbouring nodes. Its inner loop goes on back to the head even after the
  node stops moving, so it walks over every node before the one it takes, about $\frac{n^2}{2}$ steps in
  all: $\Theta(n^2)$, even on a sorted list.

## Selection sort

For each position, from the first, find the smallest value from there to the end and swap it into the
position.

### How it works

```text
selection_sort(v, n):
    for i = 0 to n - 2:
        m = i
        for j = i + 1 to n - 1:
            if v[j] < v[m]: m = j
        if m != i: swap v[i] and v[m]
```

### Worked example

| $i$ | Smallest from $i$ on | Comparisons | After |
|---|---|---|---|
| | | | 403, 210, 329, 889, 625 |
| 0 | 210 | 4 | **210**, 403, 329, 889, 625 |
| 1 | 329 | 3 | **210, 329**, 403, 889, 625 |
| 2 | 403, already in place | 2 | **210, 329, 403**, 889, 625 |
| 3 | 625 | 1 | **210, 329, 403, 625, 889** |

### Cost

It always makes $\frac{n(n-1)}{2}$ comparisons, here $4 + 3 + 2 + 1 = 10$, whatever the order, so it takes
$\Theta(n^2)$ in every case. It makes at most $n - 1$ swaps, fewer than insertion sort makes shifts on most
inputs, which matters when moving a value is expensive. A swap can carry a value past an equal one, so it is
not stable.

### In the code

`selection_sort()` in `product_sorting.c` keeps the node with the smallest code or price in `smallest` and
swaps it with `I` by relinking both, in four cases: `I` first and `smallest` last, `smallest` last, `I` first,
or neither at an end.

## Binary search

In a sorted array, compare the value with the one in the middle: if it is smaller, it can only be in the
first half; if it is larger, only in the second. Each comparison halves the range, until the value is found or
the range is empty.

### How it works

`binary_search.c` follows this, with the range between the positions `fir` and `las`:

```text
binary_search(v, x, fir, las):
    if fir > las: return not found
    mid = (fir + las) / 2, rounded down
    if x < v[mid]: return binary_search(v, x, fir, mid - 1)
    if x > v[mid]: return binary_search(v, x, mid + 1, las)
    return mid
```

### Worked example

The test `search-and-show` types the ten values 9, 2, 7, 4, 10, 1, 8, 3, 6 and 5, which the program keeps
sorted as 1 to 10 in positions 0 to 9, and searches for 7:

| Step | `fir` | `las` | `mid` | `v[mid]` | Then |
|---|---|---|---|---|---|
| 1 | 0 | 9 | 4 | 5 | 7 > 5: search 5 to 9 |
| 2 | 5 | 9 | 7 | 8 | 7 < 8: search 5 to 6 |
| 3 | 5 | 6 | 5 | 6 | 7 > 6: search 6 to 6 |
| 4 | 6 | 6 | 6 | 7 | found at position 6 |

```mermaid
flowchart LR
    r1["0 to 9, middle 5"] -->|"7 > 5"| r2["5 to 9, middle 8"] -->|"7 < 8"| r3["5 to 6, middle 6"] -->|"7 > 6"| r4["6 to 6, middle 7: found"]
```

The program prints `The value 7 is element 7 of the vector.`, counting from 1. A value that is not there,
such as 11, goes on to the range 10 to 9, which is empty.

### Cost

Each step does one comparison and halves the range, so

$$
T(n) = T\left(\left\lfloor \tfrac{n}{2} \right\rfloor\right) + \Theta(1), \qquad T(n) = \Theta(\log n),
$$

and a range of $n$ values takes at most $\lfloor \log_2 n \rfloor + 1$ comparisons: 4 for these ten. The
recursion goes as deep, so it takes $\Theta(\log n)$ space; a loop that changes `fir` and `las` would take
$\Theta(1)$.

### In the code

`binary_search()` in `binary_search.c` is the pseudocode. `binary_search()` in `product_sorting.c` searches
the sorted list with the same halving, but a list has no positions to jump to: each step walks from the start
of the range to its middle, $\frac{n}{2} + \frac{n}{4} + \dots < n$ nodes in all. It makes $O(\log n)$
comparisons and $\Theta(n)$ steps.

## Hashing

A hash table keeps its values in $m$ buckets and computes the bucket of a value from the value itself, with a
hash function $h$. To find a value, it looks only in the bucket $h(x)$. Two values with the same bucket
collide; with **chaining**, each bucket holds a linked list of its values.

### How it works

`hash_table.c` has $m = 8$ buckets and the hash function

$$
h(x) = ((x \bmod 8) + 8) \bmod 8.
$$

In C, `%` keeps the sign of the dividend, so `-3 % 8` is `-3`; adding 8 and taking the remainder again brings
every value into 0 to 7.

```text
insert(x):  append x to the list of bucket h(x)
search(x):  walk the list of bucket h(x) until x or the end
```

### Worked example

The test `chain-in-one-bucket` inserts 3, 11 and 19, which all go to bucket 3, and the test `negative-value`
inserts -3 and 5, which both go to bucket 5. Together, they give:

| $x$ | `x % 8` in C | $h(x)$ |
|---|---|---|
| 3 | 3 | 3 |
| 11 | 3 | 3 |
| 19 | 3 | 3 |
| -3 | -3 | 5 |
| 5 | 5 | 5 |

```mermaid
flowchart LR
    t["table"] --> k3["bucket 3"] & k5["bucket 5"]
    k3 --> v3["3"] --> v11["11"] --> v19["19"] --> n3["NULL"]
    k5 --> vm3["-3"] --> v5["5"] --> n5["NULL"]
```

Searching for 19 walks three nodes of bucket 3; searching for -3 finds it at the start of bucket 5, and the
program prints `The value is in 5`.

### Cost

With $n$ values in $m$ buckets, a chain holds on average the **load factor**

$$
\alpha = \frac{n}{m}
$$

values. When the hash function spreads the values evenly, a search costs $\Theta(1 + \alpha)$: one step to
reach the bucket and $\alpha$ on average along the chain. When all the values collide, the table is a single
list, and a search is $\Theta(n)$. Here $m$ stays 8, so $\alpha$ grows with $n$ and a search is $\Theta(n)$ for
large tables, 8 times shorter than a list on average; a table that doubles $m$ when $\alpha$ passes a limit
keeps the search in $\Theta(1)$ on average.

### In the code

`push()` in `hash_table.c` computes the bucket with `(new_node->value % MAX + MAX) % MAX`, walks the chain
once to print it and once more to reach its last node, and links the new node there. Linking it at the start
of the chain would take $\Theta(1)$. `search()` uses the same function and walks one chain.

## The four side by side

| Algorithm | Best | Average | Worst | Extra space | Stable |
|---|---|---|---|---|---|
| Insertion sort, array | $\Theta(n)$ | $\Theta(n^2)$ | $\Theta(n^2)$ | $\Theta(1)$ | yes |
| Selection sort | $\Theta(n^2)$ | $\Theta(n^2)$ | $\Theta(n^2)$ | $\Theta(1)$ | no |
| Binary search, array | $\Theta(1)$ | $\Theta(\log n)$ | $\Theta(\log n)$ | $\Theta(\log n)$, recursive | |
| Search in a hash table with chaining | $\Theta(1)$ | $\Theta(1 + \alpha)$ | $\Theta(n)$ | $\Theta(n + m)$ for the table | |

## Common mistakes

- **Going on from the node that moved.** In a sort that relinks nodes, the next node to take is the one that
  followed the current node before it moved. The insertion sort of `product_sorting.c` went on from the node
  after its new place and walked again over every node it had passed, until a fix in this repository: 4000
  products took 37 s, and now take less than 0.1 s.
- **A range that does not shrink.** If a half of a binary search still holds the middle, for example
  `search(fir, mid)`, a range of one or two values never empties, and a missing value recurses until the stack
  overflows. Leave the middle out: `mid - 1` and `mid + 1`. The search of `product_sorting.c` had this bug
  until a fix in this repository.
- **Searching values that are not sorted.** Binary search on an unsorted array returns wrong answers without
  any error. The sorting program allows option 9 only after a sort.
- **Overflow in the middle.** With large positions, `fir + las` can pass the largest `int`; `fir + (las - fir) / 2`
  gives the same middle without it.
- **A negative remainder.** In C, `x % m` is negative for a negative `x`, and using it as an index reads
  outside the table. `hash_table.c` put -3 in bucket -3, and crashed, until a fix in this repository.

## Check yourself

1. How many shifts does insertion sort make on 5, 4, 3, 2, 1, and how many swaps does selection sort make on
   the same values?
2. Why is selection sort $\Theta(n^2)$ even on a sorted array, when insertion sort is $\Theta(n)$?
3. Follow binary search by hand for 1 and for 11 in the values 1 to 10, and check the first with
   `make build/binary-search/binary_search && build/binary-search/binary_search < tests/binary-search/binary_search/search-and-show.in`,
   in `algorithms-and-data-structures/data-structures`.
4. Which bucket of `hash_table.c` gets -8, and which gets -9? Insert them with the menu and list the table to
   check.

## References

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. Insertion sort, why it is correct and what it costs, and hash tables with chaining.
- DASGUPTA, S.; PAPADIMITRIOU, C.; VAZIRANI, U. Algoritmos. 1. ed. McGraw-Hill Brasil, 2009. Divide and conquer, of which binary search is the simplest case.
- ZIVIANI, N. Projeto de algoritmos com implementações em Pascal e C. 2. ed. Thomson, 2004. Sorting, searching and hashing, with code in C.
- SANTOS, C. S.; AZEREDO, P. A. Tabelas: organização e pesquisa. Bookman, 2008. Tables organised for searching.

The ISBN of each book is in the [references of the area](../../docs/references/algorithms-and-data-structures.md).
