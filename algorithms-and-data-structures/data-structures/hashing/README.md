**English** · [Português](README.pt-BR.md)

# Hash table with chaining

A hash table of integers with eight buckets, in which the values that fall in the same bucket form a linked
list, and a menu to insert, search and list.

| | |
|---|---|
| Area | [Data structures](../README.md) |
| Language and tools | C11; GCC, Make and Valgrind |
| Runs in | `c-cpp` |

## What it asks

| File | What it does |
|---|---|
| `hash_table.c` | Inserts a value at the end of the chain of its bucket, searches a value in its bucket, and lists every bucket. |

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
| Linux | `gcc` and `make` from the package manager | `make build/hashing/hash_table && build/hashing/hash_table` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make build/hashing/hash_table && build/hashing/hash_table` |
| Windows | WSL, with the Linux requirements | `make build/hashing/hash_table && build/hashing/hash_table` |

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

### Examples

Each command builds the program and runs it on a recorded input, in the folder of the area. The outputs were
taken with `TERM=dumb`, where the menus do not clear the screen; `grep`, `sed`, `head` and `tail` only pick
the lines that show the result.

`hash_table.c`:

```text
$ make -s build/hashing/hash_table && build/hashing/hash_table < tests/hashing/hash_table/chain-in-one-bucket.in | grep -A3 'Key \[3\]'
Key [3] = 3
11
19
```

## Concepts

A value $x$ goes to bucket $h(x) = ((x \bmod 8) + 8) \bmod 8$, the remainder of the division by 8 brought back
into 0 to 7, since in C the remainder of a negative value is negative. Values with the same bucket are chained
in a list, so a search looks only at the chain of one bucket. With $n$ values spread over $m = 8$ buckets, a
chain holds on average the load factor $\alpha = \frac{n}{m}$ values; when all of them share one bucket, the
table is one list.

```mermaid
flowchart LR
    t["table[8]"] --> k0["0"] & k3["3"] & k5["5"] & k7["7"]
    k3 --> v3["3"] --> v11["11"] --> v19["19"] --> n3["NULL"]
    k5 --> vm3["-3"] --> n5["NULL"]
    k0 --> n0["NULL"]
    k7 --> n7["NULL"]
```

### Complexity

| Operation | Best | Average | Worst | Extra space |
|---|---|---|---|---|
| Insert | $\Theta(1)$ | $\Theta(1 + \alpha)$ | $\Theta(n)$ | $\Theta(1)$ |
| Search | $\Theta(1)$ | $\Theta(1 + \alpha)$ | $\Theta(n)$ | $\Theta(1)$ |
| List every bucket | $\Theta(n + m)$ | $\Theta(n + m)$ | $\Theta(n + m)$ | $\Theta(1)$ |

$n$ is the number of elements. Insertion walks the chain of its bucket twice, to print it and to reach its
end. The averages assume that the values spread evenly over the buckets. The table takes $\Theta(n + m)$
space.

The full explanation is in [Sorting and searching](../../notes/sorting-and-searching.md), which follows the
buckets of the tests `chain-in-one-bucket` and `negative-value`.

## Tests

Each case runs the program on a recorded input in `tests/hashing/`, compares what it prints with the recorded
output and runs it under Valgrind; the [README of the area](../README.md#tests) describes how.

- `hash_table/insert-search-list`: inserts 3 and 5, lists the buckets, finds 3 and does not find 4.
- `hash_table/chain-in-one-bucket`: puts 3, 11 and 19 in bucket 3 and lists them.
- `hash_table/search-in-a-chain`: finds 11 in bucket 3 and does not find 19 or 4.
- `hash_table/negative-value`: puts -3 in bucket 5 and finds it.

```sh
./run algorithms-and-data-structures/data-structures test
```

## Limitations

- The table has a fixed eight buckets and does not grow.
- Insertion prints the values already in the bucket before it adds the new one, and accepts repeated values.
- The programs read with `scanf` and do not check what it returns, so an input that is not a number gives
  results that make no sense.

## References

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
- ZIVIANI, N. Projeto de algoritmos com implementações em Pascal e C. 2. ed. Thomson, 2004. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
- SANTOS, C. S.; AZEREDO, P. A. Tabelas: organização e pesquisa. Bookman, 2008. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
