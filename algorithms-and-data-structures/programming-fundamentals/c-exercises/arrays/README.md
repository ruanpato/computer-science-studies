**English** · [Português](README.pt-BR.md)

# Arrays

Four programs that keep a sequence in an array: reverse it, sort it, add two numbers digit by digit, and find
the largest sum of a segment. The last one is in C++.

| | |
|---|---|
| Area | [Programming fundamentals](../../README.md) |
| Language and tools | C11 and C++17; GCC and Make |
| Runs in | `c-cpp` |

## What it asks

| File | What it asks |
|---|---|
| `reverse_array.c` | Reads a length and that many integers, and prints them in reverse order. |
| `sort_ten_numbers.c` | Reads 10 integers and prints them in ascending order. |
| `digit_by_digit_sum.c` | Reads a count and then two numbers, each as that many digits with the most significant first, and prints their sum digit by digit. |
| `maximum_segment_sum.cpp` | Reads a sequence and prints the largest sum of a run of consecutive values in it. |

## How to run

### In a container

From the root of the repository (see the [running guide](../../../../docs/running.md) for the first-time
setup):

```sh
./run algorithms-and-data-structures/programming-fundamentals test     # build and test the area
./run algorithms-and-data-structures/programming-fundamentals shell    # a shell in the image
```

In that shell, each command of the examples below builds one program and runs it.

On Windows PowerShell, use `.\run.ps1` with the same arguments.

### Natively

In `algorithms-and-data-structures/programming-fundamentals`:

| System | Requirements | Build and run |
|---|---|---|
| Linux | `gcc`, `g++` and `make` from the package manager | `make build/c-exercises/arrays/reverse_array && build/c-exercises/arrays/reverse_array` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make build/c-exercises/arrays/reverse_array && build/c-exercises/arrays/reverse_array` |
| Windows | WSL, with the Linux requirements | `make build/c-exercises/arrays/reverse_array && build/c-exercises/arrays/reverse_array` |

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

### Examples

Each command builds the program and runs it on a sample input, in the folder of the area. `head`, `tail` and
`cut` only shorten long outputs.

`reverse_array.c`:

```text
$ make -s build/c-exercises/arrays/reverse_array && printf '3\n1 2 3\n' | build/c-exercises/arrays/reverse_array
Type the length of the array:
Type the values
3
2
1
```

`sort_ten_numbers.c`:

```text
$ make -s build/c-exercises/arrays/sort_ten_numbers && echo "5 3 9 1 7 2 8 4 6 0" | build/c-exercises/arrays/sort_ten_numbers | head -n 4
0
1
2
3
```

`digit_by_digit_sum.c`:

```text
$ make -s build/c-exercises/arrays/digit_by_digit_sum && printf '3\n1 2 3\n9 9 9\n' | build/c-exercises/arrays/digit_by_digit_sum
1 1 2 2
```

`maximum_segment_sum.cpp`:

```text
$ make -s build/c-exercises/arrays/maximum_segment_sum && printf '5\n2 -1 3 -4 5\n' | build/c-exercises/arrays/maximum_segment_sum
Type the length of the sequence:
Type the sequence:
The sum of the segment is: 5
```

## Concepts

- **Arrays and indices.** A sequence goes into consecutive positions, read and written by index;
  `reverse_array.c` sizes its array with the length it reads.
- **Exchange sort.** `sort_ten_numbers.c` compares each position with every later one and swaps them when they
  are out of order, which takes $\frac{n(n-1)}{2}$ comparisons:

  ```c
  for (i = 0; i < 10; i++) {
      for (j = i + 1; j < 10; j++) {
          if (values[j] > values[i]) {
              temp = values[i];
              values[i] = values[j];
              values[j] = temp;
          }
      }
  }
  ```

- **Every segment.** `maximum_segment_sum.cpp` adds every segment that starts at each position, in $O(n^2)$
  time.

## Tests

Each program has its recorded output in `tests/c-exercises/arrays/<file>.expected`, and the ones that read
input have it in `tests/c-exercises/arrays/<file>.in`. `make test` runs every program of the area on its
input, compares the output and runs the C and C++ programs under Valgrind; the [README of the
area](../../README.md#how-to-run) describes it.

```sh
./run algorithms-and-data-structures/programming-fundamentals test
```

## Limitations

- `digit_by_digit_sum.c` carries only into the next digit: 099 + 001 prints `0 0 10 0` instead of `1 0 0`. It
  holds up to 112 digits.
- `maximum_segment_sum.cpp` prints 0 when every value is negative, the sum of an empty segment.
- `sort_ten_numbers.c` always reads 10 values.
- The programs read with `scanf` and do not check what it returns, so an input that is not a number gives
  results that make no sense.
