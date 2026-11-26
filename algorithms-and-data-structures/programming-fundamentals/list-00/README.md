**English** · [Português](README.pt-BR.md)

# List 0

Some of the earlier exercises written again with functions, recursion, a struct and tables in the terminal,
and the product of a range of primes computed in Python.

| | |
|---|---|
| Area | [Programming fundamentals](../README.md) |
| Language and tools | C11 and Python 3; GCC and Make |
| Runs in | `c-cpp` |

## What it asks

| File | What it asks |
|---|---|
| `factorial_table.c` | Reads how many numbers follow and then each one, and prints a framed table row with its factorial, computed by a recursive function; a number above 20 gets a message. |
| `prime_product_expression.c` | Prints the primes from 92 to 1478 joined by `*`, as the expression of their product. |
| `prime_product.py` | Computes that product in Python, whose integers have no size limit, and prints it. |
| `letter_grades.c` | Reads the number and the final mark of 75 students and prints a table with a letter for each. |
| `empty_program.c` | An empty program that returns 0. |
| `mean_until_negative.c` | Reads integers until a negative one and prints their mean. |

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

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
| Linux | `gcc`, `python3` and `make` from the package manager | `make build/list-00/factorial_table && build/list-00/factorial_table` |
| macOS | Xcode Command Line Tools (`xcode-select --install`), and Python 3 | `make build/list-00/factorial_table && build/list-00/factorial_table` |
| Windows | WSL, with the Linux requirements | `make build/list-00/factorial_table && build/list-00/factorial_table` |

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

### Examples

Each command builds the program and runs it on a sample input, in the folder of the area. `head`, `tail` and
`cut` only shorten long outputs.

`factorial_table.c`:

```text
$ make -s build/list-00/factorial_table && printf '2\n5\n10\n' | build/list-00/factorial_table
How many numbers: Type number 1: |--------------------|
| Number | Factorial |
| 5      | 120       |
|-------------------|
Type number 2: |--------------------|
| Number | Factorial |
| 10     | 3628800   |
|-------------------|
```

`prime_product_expression.c` (reads no input):

```text
$ make -s build/list-00/prime_product_expression && build/list-00/prime_product_expression | cut -c 1-80
97*101*103*107*109*113*127*131*137*139*149*151*157*163*167*173*179*181*191*193*1
```

`prime_product.py` (reads no input):

```text
$ python3 list-00/prime_product.py | cut -c 1-80
38661760591139719569490109399460560097612006774084954125731626698743115809508849
```

`letter_grades.c`:

```text
$ make -s build/list-00/letter_grades && build/list-00/letter_grades < tests/list-00/letter_grades.c.in | tail -n 4
| 3074      | C        |
|----------------------|
| 3075      | C        |
|----------------------|
```

`empty_program.c` (reads no input):

```text
$ make -s build/list-00/empty_program && build/list-00/empty_program
```

`mean_until_negative.c`:

```text
$ make -s build/list-00/mean_until_negative && echo "4 5 6 -1" | build/list-00/mean_until_negative
5.000000
```

## Concepts

- **Functions and recursion.** `factorial_table.c` computes $n! = n \cdot (n-1)!$, with $0! = 1$, in a
  function that calls itself:

  ```c
  unsigned long long int factorial(unsigned long long int n) {
      if (n >= 1)
          return n * factorial(n - 1);
      else
          return 1;
  }
  ```

  An `unsigned long long` holds up to $2^{64} - 1$, so 20! is the largest factorial it keeps.
- **Structs.** `letter_grades.c` keeps the number and the mark of each student together in a `struct`.
- **Integers without a limit.** The product of the primes from 92 to 1478 has hundreds of digits; Python's
  integers grow as needed, so `prime_product.py` prints it exactly.

## Tests

Each program has its recorded output in `tests/list-00/<file>.expected`, and the ones that read input have it
in `tests/list-00/<file>.in`. `make test` runs every program of the area on its input, compares the output and
runs the C and C++ programs under Valgrind; the [README of the area](../README.md#how-to-run) describes it.

```sh
./run algorithms-and-data-structures/programming-fundamentals test
```

## Limitations

- `prime_product_expression.c` ends the expression with `*1`, the product it starts with and never multiplies.
- In `factorial_table.c` the top border of each row has one dash more than the bottom one.
- `letter_grades.c` sizes the number column with the digits of the last student, not of the longest number,
  and always reads 75 students.
- `mean_until_negative.c` prints `-nan` when the first number is negative.
- The programs read with `scanf` and do not check what it returns, so an input that is not a number gives
  results that make no sense.
