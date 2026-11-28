**English** · [Português](README.pt-BR.md)

# Pointers and dynamic allocation

Four programs that allocate arrays with `malloc` and `realloc`, walk them with pointer arithmetic and print
where each element lives in memory.

| | |
|---|---|
| Area | [Data structures](../README.md) |
| Language and tools | C11; GCC, Make and Valgrind |
| Runs in | `c-cpp` |

## What it asks

| File | What it does |
|---|---|
| `character_addresses.c` | Reads a length and that many characters into an allocated array, and prints the position, address and value of each. |
| `student_records.c` | Allocates an array of student records (name, address, number) of the length it reads, fills it and prints each record with its address. |
| `growing_array.c` | Reads integers until a 0, growing the array by five positions with `realloc` each time it is full. |
| `join_arrays.c` | Reads two arrays of integers, each ended by a 0 and grown with `realloc`, and copies both into a third. |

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
| Linux | `gcc` and `make` from the package manager | `make build/pointers-and-dynamic-allocation/character_addresses && build/pointers-and-dynamic-allocation/character_addresses` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make build/pointers-and-dynamic-allocation/character_addresses && build/pointers-and-dynamic-allocation/character_addresses` |
| Windows | WSL, with the Linux requirements | `make build/pointers-and-dynamic-allocation/character_addresses && build/pointers-and-dynamic-allocation/character_addresses` |

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

### Examples

Each command builds the program and runs it on a recorded input, in the folder of the area. The outputs were
taken with `TERM=dumb`, where the menus do not clear the screen; `grep`, `sed`, `head` and `tail` only pick
the lines that show the result.

`character_addresses.c`:

```text
$ make -s build/pointers-and-dynamic-allocation/character_addresses && printf '3\na\nb\nc\n' | build/pointers-and-dynamic-allocation/character_addresses
Type the length of vector: Position[0], Address[0x5f2ae16eb2c0], Value[a].
Position[1], Address[0x5f2ae16eb2c1], Value[b].
Position[2], Address[0x5f2ae16eb2c2], Value[c].
```

`student_records.c`:

```text
$ make -s build/pointers-and-dynamic-allocation/student_records && build/pointers-and-dynamic-allocation/student_records < tests/pointers-and-dynamic-allocation/student_records/two-students.in | tail -n 5
|Position [1].
Address(pointer) [0x5e407f05f35c].
|->Name: Grace Bytes
|->Student address: Null Pointer Avenue, 404
|-> Student id: 42
```

`growing_array.c`:

```text
$ make -s build/pointers-and-dynamic-allocation/growing_array && build/pointers-and-dynamic-allocation/growing_array < tests/pointers-and-dynamic-allocation/growing_array/grows-past-five.in | tail -n 8
->---> 3 [7]Type a different integer(0 to stop).
->Position[0], Address[0x5f6ec5c822e0], Value[1].
Position[1], Address[0x5f6ec5c822e4], Value[2].
Position[2], Address[0x5f6ec5c822e8], Value[3].
Position[3], Address[0x5f6ec5c822ec], Value[4].
Position[4], Address[0x5f6ec5c822f0], Value[5].
Position[5], Address[0x5f6ec5c822f4], Value[6].
Position[6], Address[0x5f6ec5c822f8], Value[7].
```

`join_arrays.c`:

```text
$ make -s build/pointers-and-dynamic-allocation/join_arrays && build/pointers-and-dynamic-allocation/join_arrays < tests/pointers-and-dynamic-allocation/join_arrays/two-arrays.in | tail -n 7
->v3[0] = 1
v3[1] = 2
v3[2] = 3
v3[3] = 4
v3[4] = 5
v3[5] = 3
v3[6] = 9
```

## Concepts

An array allocated with `malloc` is one block of consecutive elements; `v + i` is the address of element `i`,
and `*(v + i)` its value. `realloc` gives a larger block and copies the old elements into it when it cannot
grow the block in place, so the address of the array may change. `growing_array.c` grows by a fixed five
positions, so reading $n$ values may copy $5 + 10 + \dots$, about $\frac{n^2}{10}$ elements; doubling the size
instead would copy fewer than $2n$.

```mermaid
flowchart LR
    p["v (pointer)"] --> a0
    subgraph heap ["block from malloc"]
        a0["v[0]"] --- a1["v[1]"] --- a2["v[2]"] --- a3["v[3]"] --- a4["v[4]"]
    end
    a4 -.->|"full: realloc to 10"| b["new block with v[0..9]"]
```

### Complexity

| Operation | Best | Average | Worst | Extra space |
|---|---|---|---|---|
| Read and print $n$ values (`character_addresses`, `student_records`) | $\Theta(n)$ | $\Theta(n)$ | $\Theta(n)$ | $\Theta(n)$ |
| Read $n$ values, growing by 5 (`growing_array`) | $\Theta(n)$ | $O(n^2)$ | $O(n^2)$ | $\Theta(n)$ |
| Copy two arrays into a third (`join_arrays`) | $\Theta(n_1 + n_2)$ | $\Theta(n_1 + n_2)$ | $\Theta(n_1 + n_2)$ | $\Theta(n_1 + n_2)$ |

$n$ is the number of elements. The best case of a `realloc` keeps the block in place without copying; the
worst copies every element each time.

The full explanation is in [Linear structures](../../notes/linear-structures.md), which follows the growth of
the array of `growing_array.c` step by step.

## Tests

Each case runs the program on a recorded input in `tests/pointers-and-dynamic-allocation/`, compares what it
prints with the recorded output and runs it under Valgrind; the [README of the area](../README.md#tests)
describes how.

- `character_addresses/three-characters`: reads three characters and prints them with their addresses.
- `student_records/two-students`: fills and prints two fictional student records.
- `growing_array/grows-past-five`: types seven values, so the array grows once.
- `growing_array/zero-first`: ends at once with a 0 and prints nothing.
- `join_arrays/two-arrays`: joins five values, which make the first array grow, with two.

```sh
./run algorithms-and-data-structures/data-structures test
```

## Limitations

- `join_arrays.c` writes the second array after the first and keeps repeated values, although its function is
  called `array_union`.
- The addresses change from run to run; the tests print them as `0xADDRESS`.
- The programs read with `scanf` and do not check what it returns, so an input that is not a number gives
  results that make no sense.

## References

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
- ZIVIANI, N. Projeto de algoritmos com implementações em Pascal e C. 2. ed. Thomson, 2004. See [algorithms and data structures references](../../../docs/references/algorithms-and-data-structures.md).
