**English** · [Português](README.pt-BR.md)

# Sorting a doubly linked list

A doubly linked list of products, typed or generated at random, sorted by insertion sort or selection sort on
the code or the price, by moving nodes rather than values, and then searched by binary search.

| | |
|---|---|
| Area | [Data structures](../README.md) |
| Language and tools | C11; GCC, Make and Valgrind |
| Runs in | `c-cpp` |

## What it asks

| File | What it does |
|---|---|
| `product_sorting.c` | A menu to insert, remove, list in either direction, fill with random products, sort with either method, and, once sorted, find a product by code or price. |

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
| Linux | `gcc` and `make` from the package manager | `make build/sorting/product_sorting && build/sorting/product_sorting` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make build/sorting/product_sorting && build/sorting/product_sorting` |
| Windows | WSL, with the Linux requirements | `make build/sorting/product_sorting && build/sorting/product_sorting` |

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

### Examples

Each command builds the program and runs it on a recorded input, in the folder of the area. The outputs were
taken with `TERM=dumb`, where the menus do not clear the screen; `grep`, `sed`, `head` and `tail` only pick
the lines that show the result.

`product_sorting.c`:

```text
$ make -s build/sorting/product_sorting && build/sorting/product_sorting < tests/sorting/product_sorting/insertion-sort-by-code.in | grep -E '^Code|Sorted|found'
Code: 30
Code: 10
Code: 20
-> Sorted by code with Insertion Sort.
Code: 30
Code: 20
Code: 10
-> Product found:
Code: 10
```

The first listing goes from the start to the end, before sorting; the second, after sorting, goes from the end
to the start.

## Concepts

- **Insertion sort.** Each node, from the second on, moves back by swapping places with the node before it
  while it is smaller. The swap relinks the two nodes and their neighbours, in one of four cases (at the head,
  at the tail, both, or in the middle), so the products never move in memory.
- **Selection sort.** For each position, it finds the smallest node from there to the end and swaps it with
  the node at that position.
- **Binary search on a list.** Each step walks from the start of the range to its middle, compares, and goes
  on with the half before or after the middle. It makes $O(\log n)$ comparisons, but the walks add up to about
  $\frac{n}{2} + \frac{n}{4} + \dots$, that is $\Theta(n)$ steps; on an array, the middle would be one index
  away.

```mermaid
flowchart LR
    subgraph before ["before the swap"]
        p1["30"] <--> j1["10 (J)"] <--> n1["20"]
    end
    subgraph after ["after the swap"]
        j2["10 (J)"] <--> p2["30"] <--> n2["20"]
    end
    before --> after
```

### Complexity

| Operation | Best | Average | Worst | Extra space |
|---|---|---|---|---|
| Insert at the end | $\Theta(1)$ | $\Theta(1)$ | $\Theta(1)$ | $\Theta(1)$ |
| Remove by code | $\Theta(n)$ | $\Theta(n)$ | $\Theta(n)$ | $\Theta(1)$ |
| Insertion sort | $\Theta(n^2)$ | $\Theta(n^2)$ | $\Theta(n^2)$ | $\Theta(1)$ |
| Selection sort | $\Theta(n^2)$ | $\Theta(n^2)$ | $\Theta(n^2)$ | $\Theta(1)$ |
| Binary search | $\Theta(n)$ | $\Theta(n)$ | $\Theta(n)$ | $O(\log n)$ |

$n$ is the number of elements. The inner loop of the insertion sort walks back to the head even when no swap
is needed, so a sorted list also takes $\Theta(n^2)$; the textbook version stops at the first node that is not
larger, and takes $\Theta(n)$ on a sorted list. Removal goes on to the end of the list after the code is
found. The binary search recurses, so its space is the depth of the recursion.

The full explanation is in [Sorting and searching](../../notes/sorting-and-searching.md), which follows both
sorts on the five codes of the test `random-fill`. The [sorting bench](../sorting-bench/README.md) counts
the comparisons of both and times them next to seven other sorts.

## Tests

Each case runs the program on a recorded input in `tests/sorting/`, compares what it prints with the recorded
output and runs it under Valgrind; the [README of the area](../README.md#tests) describes how.

- `product_sorting/insertion-sort-by-code`: types three products, sorts them by code with insertion sort,
  lists them backwards and finds code 10.
- `product_sorting/selection-sort-by-price`: sorts three typed products by price with selection sort.
- `product_sorting/random-fill`: fills five random products, with the clock fixed by the tests, and sorts them
  by code with both methods.
- `product_sorting/search-missing-code`: searches a sorted list for 15, 30 and 99.
- `product_sorting/insertion-sort-thousands`: fills 4000 random products, sorts them by code with insertion
  sort within the 5 seconds a case may take, and finds code 500.
- `product_sorting/search-by-price`: sorts by price and finds the product that costs 4.
- `product_sorting/empty-and-unimplemented`: tries the options on an empty list and the ones that are not
  implemented, then erases the list.

```sh
./run algorithms-and-data-structures/data-structures test
```

## Limitations

- Quick sort and merge sort are in the menu, but not implemented.
- The search by price reads a whole number, so it finds only products with a whole price.
- The names of the generated products are in Portuguese: `Nº1 gerado "aleatoriamente".`
- Names are read with `fgets` into 20 characters.
- The programs read with `scanf` and do not check what it returns, so an input that is not a number gives
  results that make no sense.

## References

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
- ZIVIANI, N. Projeto de algoritmos com implementações em Pascal e C. 2. ed. Thomson, 2004. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
