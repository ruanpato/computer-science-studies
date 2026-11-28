**English** · [Português](README.pt-BR.md)

# Binary search

Ten values kept sorted in an array as they are read, and a recursive binary search that finds the position of
a value or says that it is not there.

| | |
|---|---|
| Area | [Data structures](../README.md) |
| Language and tools | C11; GCC, Make and Valgrind |
| Runs in | `c-cpp` |

## What it asks

| File | What it does |
|---|---|
| `binary_search.c` | Reads ten integers, sorting the array by insertion after each one, and then searches values or shows the array from a menu. |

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
| Linux | `gcc` and `make` from the package manager | `make build/binary-search/binary_search && build/binary-search/binary_search` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make build/binary-search/binary_search && build/binary-search/binary_search` |
| Windows | WSL, with the Linux requirements | `make build/binary-search/binary_search && build/binary-search/binary_search` |

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

### Examples

Each command builds the program and runs it on a recorded input, in the folder of the area. The outputs were
taken with `TERM=dumb`, where the menus do not clear the screen; `grep`, `sed`, `head` and `tail` only pick
the lines that show the result.

`binary_search.c`:

```text
$ make -s build/binary-search/binary_search && build/binary-search/binary_search < tests/binary-search/binary_search/search-missing.in | grep 'The value'
The value 42 is not in the vector.
The value 0 is not in the vector.
The value 10 is element 10 of the vector.
```

## Concepts

Binary search compares the value with the middle of a sorted range and goes on with the half that can hold it,
until it finds the value or the range is empty (`fir > las`). Each step halves the range, so a range of $n$
values takes at most $\lfloor \log_2 n \rfloor + 1$ comparisons: 4 for the ten values here.

The array is kept sorted by insertion sort: after each new value, every value moves back past the larger ones
before it. Only the newest value is out of place, so each pass costs up to the current length.

```mermaid
flowchart LR
    subgraph v ["v, sorted"]
        a0["1"] --- a1["2"] --- a2["3"] --- a3["4"] --- a4["5"] --- a5["6"] --- a6["7"] --- a7["8"] --- a8["9"] --- a9["10"]
    end
    fir["fir = 0"] --> a0
    mid["mid = 4"] --> a4
    las["las = 9"] --> a9
```

### Complexity

| Operation | Best | Average | Worst | Extra space |
|---|---|---|---|---|
| Binary search | $\Theta(1)$ | $\Theta(\log n)$ | $\Theta(\log n)$ | $\Theta(\log n)$ |
| Insert a value and sort again | $\Theta(k)$ | $\Theta(k)$ | $\Theta(k)$ | $\Theta(1)$ |
| Read and sort the $n$ values | $\Theta(n^2)$ | $\Theta(n^2)$ | $\Theta(n^2)$ | $\Theta(n)$ |
| Show the array | $\Theta(n)$ | $\Theta(n)$ | $\Theta(n)$ | $\Theta(1)$ |

$n$ is the number of elements. $k$ is the number of values read so far: each pass walks the whole prefix, even
when only the last value moves. The search is recursive, so its space is the depth of the recursion; its best
case finds the value at the first middle.

The full explanation is in [Sorting and searching](../../notes/sorting-and-searching.md), which follows the
search for 7 of the test `search-and-show`.

## Tests

Each case runs the program on a recorded input in `tests/binary-search/`, compares what it prints with the
recorded output and runs it under Valgrind; the [README of the area](../README.md#tests) describes how.

- `binary_search/search-and-show`: reads 1 to 10 out of order, finds 7 and 1 and shows the sorted array.
- `binary_search/search-missing`: searches 42 and 0, which are not in the array, and 10, the last value.

```sh
./run algorithms-and-data-structures/data-structures test
```

## Limitations

- The program always reads ten values.
- With repeated values, the search finds one of them, not always the first.
- The programs read with `scanf` and do not check what it returns, so an input that is not a number gives
  results that make no sense.

## References

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
- DASGUPTA, S.; PAPADIMITRIOU, C.; VAZIRANI, U. Algoritmos. 1. ed. McGraw-Hill Brasil, 2009. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
- ZIVIANI, N. Projeto de algoritmos com implementações em Pascal e C. 2. ed. Thomson, 2004. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
