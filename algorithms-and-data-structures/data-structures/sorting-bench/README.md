**English** · [Português](README.pt-BR.md)

# Sorting bench

Nine sorts behind one function signature, run on four kinds of input of growing size. The bench counts the comparisons,
takes the time and the stack of each sort, writes a CSV file and draws the growth of each one next to $n$, $n \log n$
and $n^2$.

| | |
|---|---|
| Area | [Data structures](../README.md) |
| Language and tools | C11 for the sorts and the measurements, Python with the standard library for the charts; GCC, Make and Valgrind |
| Runs in | `c-cpp` |

## What it asks

- Every sorting algorithm of the area behind the same function signature, with a counter of comparisons.
- Random, sorted, reversed and many-duplicates inputs, from a fixed seed.
- The median time of several runs, and the comparisons, by algorithm, input and size, in a CSV file.
- Charts of the time and of the comparisons against the size, on linear and on log-log axes.
- One command that measures and draws.

| File | What it does |
|---|---|
| `sorts.h`, `sorts.c` | Insertion sort, insertion sort with a binary search, selection sort, merge sort and quick sort on an array of items of any size. |
| `list_sorts.c` | The insertion and the selection sort of [product_sorting.c](../sorting/README.md), as they are, behind the same signature. |
| `sorting_bench.c` | Makes the inputs, runs the sorts and writes the CSV lines. |
| `charts.py` | Reads a CSV file, draws four SVG files and prints a table of the growth. |
| `bench.sh` | The one command: `sorting_bench` and then `charts.py`. |
| `measurements.csv` | A recorded run of the whole bench, which `charts.py` draws when no other file is given. |

The other two sorts are `heap_sort()`, of the [heap](../heap/README.md), and the `qsort()` of the C library.

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run algorithms-and-data-structures/data-structures run                         # measure everything and draw, in about 2 minutes
./run algorithms-and-data-structures/data-structures run --largest 4096          # the same up to 4096 items, in seconds
./run algorithms-and-data-structures/data-structures run --list                  # the algorithms, the inputs and the limits
./run algorithms-and-data-structures/data-structures test                        # build and test the area
./run algorithms-and-data-structures/data-structures shell                       # a shell in the image
```

`run` writes `measurements.csv` and the four charts to `build/sorting-bench/`, inside the folder of the area, and shows
its progress when it is in a terminal. `run --help` lists its options: the largest size, the number of runs, the seed,
and only one algorithm or one input. On Windows PowerShell, use `.\run.ps1` with the same arguments.

In the shell, `python3 sorting-bench/charts.py` draws the recorded measurements without measuring again.

### Natively

In `algorithms-and-data-structures/data-structures`:

| System | Requirements | Build and run |
|---|---|---|
| Linux | `gcc`, `make` and `python3` from the package manager | `make bench` |
| macOS | Xcode Command Line Tools (`xcode-select --install`), which bring Clang, Make and Python | `make bench` |
| Windows | WSL, with the Linux requirements | `make bench` |

The native commands were checked on Linux, inside the container, and not on macOS or Windows. The counts of the two
sorts of the list depend on a flag that Clang also has, `-fsanitize-coverage=trace-cmp`, and were checked only with GCC.

### Example

The lines of the random input in the table that the bench prints at the end, from the recorded measurements:

```text
$ python3 sorting-bench/charts.py | grep -E 'times|^algorithm| random '
                                                                      comparisons times         time times
algorithm                  input          items  comparisons     time  measured  expected     measured  expected
insertion sort             random        16,384   66,831,193   276 ms      4.02  4.00 n^2         3.96  4.00 n^2
binary insertion sort      random        16,384      206,641   205 ms      2.17  2.15 n log n     4.19  4.00 n^2
selection sort             random        16,384  134,209,536   553 ms      4.00  4.00 n^2         4.38  4.00 n^2
insertion sort of the list random        16,384  201,024,352   1.77 s      4.01  4.00 n^2         7.19  4.00 n^2
selection sort of the list random        16,384  134,226,982   1.03 s      4.00  4.00 n^2         7.09  4.00 n^2
merge sort                 random     1,048,576   19,645,476   172 ms      2.11  2.11 n log n     2.00  2.11 n log n
quick sort                 random     1,048,576   26,918,405   161 ms      2.14  2.11 n log n     2.03  2.11 n log n
heap sort                  random     1,048,576   38,706,304   220 ms      2.11  2.11 n log n     2.12  2.11 n log n
qsort() of the C library   random     1,048,576   19,645,476   122 ms      2.11  -                2.31  -
```

The two `times` columns say by how much the last doubling of the size multiplied the comparisons and the time.

### From other works

[Algorithm analysis](../../algorithm-analysis/README.md) reads the measurements and sets them next to what the theory
predicts.

[sorts.h](sorts.h) has the functions, with the arguments of `qsort()`. The recorded [measurements.csv](measurements.csv)
has one line for each algorithm, input and size:

| Column | What it is |
|---|---|
| `algorithm`, `input` | the names that `--list` prints |
| `size` | the number of items, a power of two from 256 |
| `comparisons` | the calls of the comparison function in one run |
| `stack_bytes` | how far down the stack the comparison function was called, from the function that calls the sort |
| `runs` | the number of timed runs |
| `median_us`, `fastest_us`, `slowest_us` | the processor time of those runs, in microseconds |

## Concepts

### One signature, and where the comparisons are counted

Every sort takes what `qsort()` takes: the array, the number of items, the size of an item and a comparison function.
The bench counts in that function, so it does not change a sort to count its comparisons. The timed runs use another
comparison function, without the counter.

The sorts of `product_sorting.c` sort a doubly linked list and compare two codes with `<`, without a function to
replace. `list_sorts.c` includes the program as it is and is built with `-fsanitize-coverage=trace-cmp`, which makes
the compiler call a function before each comparison of two numbers. `list_sorts.c` defines that function and, for two
codes, calls the comparison function of the bench. Its two sorts copy the array to a list, sort the list and copy it
back, and the copies are in their time.

```mermaid
flowchart LR
    bench["sorting_bench.c<br/>counts in compare()"] -->|"items, count, size, compare"| array["sorts.c, heap.c, qsort()"]
    bench -->|"the same"| list["list_sorts.c"]
    list -->|"a list of products"| program["product_sorting.c,<br/>unchanged"]
    program -->|"before each < of two codes"| list
    array -->|compare| bench
    list -->|compare| bench
```

### The inputs

| Input | Keys of $n$ items |
|---|---|
| `random` | $0$ to $n - 1$, each one once, shuffled |
| `sorted` | $0$ to $n - 1$ |
| `reversed` | $n - 1$ to $0$ |
| `duplicates` | 16 different numbers, at random |

The random numbers come from a generator in the repository and a fixed seed, so the inputs and the comparisons are the
same on every run and every system. An item has 8 bytes: its key and the place where it started. After every run, the
bench uses the places to check that the result is a permutation of the input.

### What each sort costs

| Sort | Comparisons, best | Comparisons, average | Comparisons, worst | Moves of items, worst | Extra space | Stable |
|---|---|---|---|---|---|---|
| Insertion | $\Theta(n)$ | $\Theta(n^2)$ | $\Theta(n^2)$ | $\Theta(n^2)$ | $\Theta(1)$ | yes |
| Binary insertion | $\Theta(n \log n)$ | $\Theta(n \log n)$ | $\Theta(n \log n)$ | $\Theta(n^2)$ | $\Theta(1)$ | yes |
| Selection | $\Theta(n^2)$ | $\Theta(n^2)$ | $\Theta(n^2)$ | $\Theta(n)$ | $\Theta(1)$ | no |
| Insertion, of the list | $\Theta(n^2)$ | $\Theta(n^2)$ | $\Theta(n^2)$ | none, it relinks nodes | $\Theta(1)$ | yes |
| Selection, of the list | $\Theta(n^2)$ | $\Theta(n^2)$ | $\Theta(n^2)$ | none, it relinks nodes | $\Theta(1)$ | no |
| Merge | $\Theta(n \log n)$ | $\Theta(n \log n)$ | $\Theta(n \log n)$ | $\Theta(n \log n)$ | $\Theta(n)$ | yes |
| Quick, around the last item | $\Theta(n \log n)$ | $\Theta(n \log n)$ | $\Theta(n^2)$ | $\Theta(n^2)$ | $\Theta(n)$ of stack in the worst case | no |
| Heap | $\Theta(n)$ | $\Theta(n \log n)$ | $\Theta(n \log n)$ | $\Theta(n \log n)$ | $\Theta(1)$ | no |

The best case of the heap sort is the one of items that are all equal. The copies of the list are $\Theta(n)$ of extra
space that `list_sorts.c` adds. The C standard says nothing about how `qsort()` sorts or what it costs.

[Sorting and searching](../../notes/sorting-and-searching.md) explains the sorts of this table with examples, and
[Queues and heaps](../../notes/queues-and-heaps.md) the heap sort.

### How to read the charts

Each file has a panel for each algorithm, all with the same axes, and a line for each input. In a browser, the pointer
over a mark shows its numbers.

On **linear axes**, the charts go up to the last size that every sort reaches. A cost of $n^2$ bends up: it is 4 times
higher at 16,384 than at 8,192. The $n \log n$ sorts stay on the floor of the same chart.

On **log-log axes**, equal distances are equal factors, so a cost $c n^k$ is a straight line of slope $k$, and the
constant $c$ only moves it up or down:

$$
\log (c n^k) = \log c + k \log n .
$$

The dashed lines are $n$, $n \log_2 n$ and $n^2$ comparisons, or as many nanoseconds in the charts of the time. A sort
grows like the dashed line that its own line is parallel to, and not like the one it is close to. $n \log n$ is not
quite straight: its slope is a little over 1 and falls towards it.

| Panel | Next to the dashed lines | What to see |
|---|---|---|
| Insertion | parallel to $n^2$; `sorted` is on $n$ | `random` has half the comparisons of `reversed`, since half of the pairs are out of order |
| Binary insertion | comparisons on $n \log_2 n$, time parallel to $n^2$ | it saves comparisons, and not moves: with 323 times fewer comparisons than the insertion sort on the random input, it takes about three quarters of the time |
| Selection | the four inputs in one line, parallel to $n^2$ | the order of the input changes nothing |
| Insertion and selection of the list | parallel to $n^2$, also on `sorted` | the program walks back to the head even when the item is in place |
| Merge | parallel to $n \log_2 n$ | `sorted` and `reversed` take about half of the comparisons: one half runs out first, and the rest of the other needs none |
| Quick | `random` is parallel to $n \log_2 n$; the others, to $n^2$ | 16 different keys are enough to make it quadratic, with about $\frac{n^2}{2 \cdot 16}$ comparisons |
| Heap | above $n \log_2 n$ and parallel to it | almost twice the comparisons of the merge sort |
| `qsort()` | like the merge sort | in this C library, the GNU one, version 2.41, it makes the same comparisons as `merge_sort()` in every line of the file |

At the last doubling, the comparisons follow the growth within 2%. The times do not follow it as closely. Other programs
compete for the machine, and the cost of reaching an item also changes with the size: from 8,192 to 16,384 random
nodes, the two sorts of the list make 4 times the comparisons and take 7 times longer. A node has 224 bytes, so 16,384
of them are 3.7 MB that the sort walks over again for each item. A likely cause is that they no longer fit in the faster
caches, which the bench does not measure.

### The limits of size

A quadratic sort of a million items would take over half an hour for each run, so each algorithm has a largest size for each input, which
`--list` prints, and which the bench prints before it measures:

```text
$ build/sorting-bench/sorting_bench --list | grep quick
algorithms: insertion binary-insertion selection list-insertion list-selection merge quick heap qsort
quick stops at 16384 items on these inputs: sorted, reversed, duplicates
```

The quick sort has one more reason to stop. When the last item is the largest one, everything goes to one side, and the
sort calls itself once for each item, each call inside the other. The column `stack_bytes` shows it: 655,417 bytes for
8,192 sorted items and 1,310,777 for twice as many, 80 for each item. At that rate, the 8 MiB of stack that Linux
usually gives a program end at about 100,000 items, and the system stops the program. The demonstration shows it with
less stack:

```text
$ (ulimit -s 256; build/sorting-bench/sorting_bench --algorithm quick --input sorted --runs 1)
quick stops at 16384 items on these inputs: sorted
algorithm,input,size,comparisons,stack_bytes,runs,median_us,fastest_us,slowest_us
quick,sorted,256,32640,20537,1,74.001,74.001,74.001
quick,sorted,512,130816,41017,1,269.444,269.444,269.444
quick,sorted,1024,523776,81977,1,1146.709,1146.709,1146.709
quick,sorted,2048,2096128,163897,1,4332.640,4332.640,4332.640
Segmentation fault (core dumped)
```

A pivot taken at random makes the sorted input as good as any other, and recursing only into the smaller side keeps the
depth below $\log_2 n$, whatever the pivot. This sort does neither, so that the worst case is there to see.

## Tests

[tests/sorts_test.c](tests/sorts_test.c) has the unit tests of the sorts, which `make test` runs under Valgrind:

- Each of the nine sorts returns a sorted permutation of its input, for sizes up to 300 and the four inputs. The stable
  ones keep equal items in order, and the others change it in at least one of the inputs.
- The comparisons are the ones that follow from each algorithm: the inversions of the input for the insertion sorts,
  $\frac{n(n-1)}{2}$ for the selection sort and for the quick sort on sorted and reversed items, and $k$ for a binary
  search among $2^k - 1$ items. The same test shows that every comparison of the list is counted.
- Items of 158 bytes, and an allocation that fails: the merge sort goes on by insertion, and the list sorts change
  nothing.

[tests/test_bench.py](tests/test_bench.py) runs the program and the charts from end to end. It compares comparisons and
never times, so a busy machine does not make it fail.

- Two runs count the same, and another seed changes only the inputs that come from it.
- The program counts again what `measurements.csv` says, up to 2,048 items, and the file has every size up to the
  limits.
- The quick sort runs out of a small stack on sorted items, and not on random ones.
- Each chart has a panel for each algorithm and a mark for each measurement, inside the picture.
- The last doubling multiplies the comparisons by what the growth of each algorithm says, within 2%.
- The table of this README is the one that `charts.py` prints.

```sh
./run algorithms-and-data-structures/data-structures test
```

## Limitations

- The times are of one machine: a 13th-generation Intel Core i7, in a container, with `-O2`, the median of 5 runs, on
  2026-12-03, while other programs ran on it. They are processor times, and another run gives others.
- Each sort calls the comparison function through a pointer and copies items with `memcpy`, as `qsort()` has to. A sort
  written for one type of item would be faster, and the constants of the time would change.
- The items have 8 bytes. With larger ones, moving weighs more than comparing, which favours the selection sort and the
  sorts of the list.
- Each size has one random input. Its comparisons are near the average for random inputs, and are not that average.
- The list sorts count the comparisons that the compiler sees. The tests check the number with GCC 14.
- `stack_bytes` depends on the compiler and on its options: with `-O2`, the second call of the quick sort is a jump and
  takes no stack.
- The charts are SVG files in `build/`, which Git ignores.

## Beyond the assignment

- The insertion sort with a binary search, which separates the cost of comparing from the cost of moving.
- The stack that each sort takes, and the quick sort running out of it: the last step on sorting of the demonstration.
- The growth that each doubling of the size shows, next to the theoretical one, for the comparisons and for the time:
  the table at the end of `run`.
- A progress bar while the bench runs in a terminal.

## References

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
- ZIVIANI, N. Projeto de algoritmos com implementações em Pascal e C. 2. ed. Thomson, 2004. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
- HOARE, C. A. R. Quicksort. The Computer Journal, 5(1), 1962. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
