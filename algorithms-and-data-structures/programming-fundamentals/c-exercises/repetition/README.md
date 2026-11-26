**English** · [Português](README.pt-BR.md)

# Repetition

Five programs built on loops: a counted loop, a loop that stops at a sentinel value, and loops that run until
a condition changes.

| | |
|---|---|
| Area | [Programming fundamentals](../../README.md) |
| Language and tools | C11; GCC and Make |
| Runs in | `c-cpp` |

## What it asks

| File | What it asks |
|---|---|
| `factorial_table.c` | Reads how many numbers follow and then each of them, and prints the factorial of each in a table row; a factorial larger than 2<sup>32</sup> gets a message instead. |
| `primes_in_range.c` | Looks for the primes from 92 to 1477, but prints the squares of primes in that range (see the limitations). |
| `letter_grades.c` | Reads a code and three marks for each of 75 students and prints a letter from A to D for the mean of each. |
| `years_until_taller.c` | Counts the years until Zé, 110 cm tall and growing 3 cm a year, reaches Chico, 150 cm tall and growing 2 cm a year. |
| `mean_until_negative.c` | Reads numbers until a negative one and prints the mean of the others. |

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
| Linux | `gcc` and `make` from the package manager | `make build/c-exercises/repetition/factorial_table && build/c-exercises/repetition/factorial_table` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make build/c-exercises/repetition/factorial_table && build/c-exercises/repetition/factorial_table` |
| Windows | WSL, with the Linux requirements | `make build/c-exercises/repetition/factorial_table && build/c-exercises/repetition/factorial_table` |

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

### Examples

Each command builds the program and runs it on a sample input, in the folder of the area. `head`, `tail` and
`cut` only shorten long outputs.

`factorial_table.c`:

```text
$ make -s build/c-exercises/repetition/factorial_table && printf '3\n5\n10\n20\n' | build/c-exercises/repetition/factorial_table
---------------------------------------------------------
| 5|120|
---------------------------------------------------------
---------------------------------------------------------
|10|3628800|
---------------------------------------------------------
---------------------------------------------------------
|20!|Factorial exceeds the limit of long int or is negative|
---------------------------------------------------------
```

`primes_in_range.c` (reads no input):

```text
$ make -s build/c-exercises/repetition/primes_in_range && build/c-exercises/repetition/primes_in_range
121
169
289
361
529
841
961
1369
```

`letter_grades.c`:

```text
$ make -s build/c-exercises/repetition/letter_grades && build/c-exercises/repetition/letter_grades < tests/c-exercises/repetition/letter_grades.c.in | head -n 6
|Student number: 2001|
|Grade : D|
|Student number: 2002|
|Grade : C|
|Student number: 2003|
|Grade : B|
```

`years_until_taller.c` (reads no input):

```text
$ make -s build/c-exercises/repetition/years_until_taller && build/c-exercises/repetition/years_until_taller
It will take 40 years for Ze to be taller than Chico
```

`mean_until_negative.c`:

```text
$ make -s build/c-exercises/repetition/mean_until_negative && echo "4 5 6 -1" | build/c-exercises/repetition/mean_until_negative
Arithmetic mean: 5.00
```

## Concepts

- **Counted loop.** `while (count--)` runs `count` times, and `count` is 0 when it ends.
- **Sentinel.** A loop reads until a value that only marks the end, and that value is not used:

  ```c
  while (scanf("%lf", &value), value >= 0) {
      total += value;
      count++;
  }
  ```

- **Trial division.** `primes_in_range.c` counts the divisors of each number by trying every candidate below
  it, which takes about $n$ steps for the number $n$ and about $\frac{N^2}{2}$ for the whole range up to $N$.

## Tests

Each program has its recorded output in `tests/c-exercises/repetition/<file>.expected`, and the ones that read
input have it in `tests/c-exercises/repetition/<file>.in`. `make test` runs every program of the area on its
input, compares the output and runs the C and C++ programs under Valgrind; the [README of the
area](../../README.md#how-to-run) describes it.

```sh
./run algorithms-and-data-structures/programming-fundamentals test
```

## Limitations

- `primes_in_range.c` counts the divisors below each number, without the number itself, and prints the numbers
  with two of them. Those are the squares of primes, so it prints 121, 169, 289, 361, 529, 841, 961 and 1369
  in place of the primes.
- `factorial_table.c` prints nothing for 0, and calls 20! too large for a `long int`, although it is below the
  limit of the `long long` it uses: its limit is 2<sup>32</sup>.
- `years_until_taller.c` stops when the two heights are equal, at 230 cm, and not when Zé is taller.
- `mean_until_negative.c` prints `-nan` when the first number is negative.
- `letter_grades.c` always reads 75 students, and prints nothing for a mean outside 0 to 10.
- The programs read with `scanf` and do not check what it returns, so an input that is not a number gives
  results that make no sense.
