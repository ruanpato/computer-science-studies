**English** · [Português](README.pt-BR.md)

# Introduction to C

Twelve sequential programs: each reads a few numbers, computes one result and prints it. They are the first
exercises of the area, before conditionals and loops.

| | |
|---|---|
| Area | [Programming fundamentals](../../README.md) |
| Language and tools | C11; GCC and Make |
| Runs in | `c-cpp` |

## What it asks

| File | What it asks |
|---|---|
| `product_of_two_constants.c` | Prints the product of 28 and 43. |
| `mean_of_three.c` | Reads three numbers and prints their arithmetic mean. |
| `predecessor_and_successor.c` | Reads a number and prints it with its predecessor and its successor. |
| `sum_of_two.c` | Reads two numbers and prints their sum. |
| `third_of_a_number.c` | Reads a number and prints a third of it. |
| `quotient_and_remainder.c` | Reads two integers and prints them, their integer quotient and the remainder. |
| `weighted_mean.c` | Reads four marks and prints their mean with the weights 1, 2, 3 and 4. |
| `ten_percent_increase.c` | Reads a price and prints it with a 10% increase. |
| `rectangle_perimeter_and_area.c` | Reads the base and the height of a rectangle and prints its perimeter and area. |
| `circle_perimeter_and_area.c` | Reads a radius and prints the perimeter and the area of the circle. |
| `triangle_area.c` | Reads the base and the height of a triangle and prints its area. |
| `minutes_since_midnight.c` | Reads a time written as hours.minutes, such as 13.45, and prints how many minutes have passed since midnight. |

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
| Linux | `gcc` and `make` from the package manager | `make build/c-exercises/intro-to-c/product_of_two_constants && build/c-exercises/intro-to-c/product_of_two_constants` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make build/c-exercises/intro-to-c/product_of_two_constants && build/c-exercises/intro-to-c/product_of_two_constants` |
| Windows | WSL, with the Linux requirements | `make build/c-exercises/intro-to-c/product_of_two_constants && build/c-exercises/intro-to-c/product_of_two_constants` |

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

### Examples

Each command builds the program and runs it on a sample input, in the folder of the area. `head`, `tail` and
`cut` only shorten long outputs.

`product_of_two_constants.c` (reads no input):

```text
$ make -s build/c-exercises/intro-to-c/product_of_two_constants && build/c-exercises/intro-to-c/product_of_two_constants
The product of 28 and 43: 1204
```

`mean_of_three.c`:

```text
$ make -s build/c-exercises/intro-to-c/mean_of_three && echo "7 8 9" | build/c-exercises/intro-to-c/mean_of_three
Arithmetic mean: 8.00
```

`predecessor_and_successor.c`:

```text
$ make -s build/c-exercises/intro-to-c/predecessor_and_successor && echo "41" | build/c-exercises/intro-to-c/predecessor_and_successor
Number: 41.00,Predecessor: 40.00, Successor: 42.00
```

`sum_of_two.c`:

```text
$ make -s build/c-exercises/intro-to-c/sum_of_two && echo "2.5 4" | build/c-exercises/intro-to-c/sum_of_two
SUM 6.50
```

`third_of_a_number.c`:

```text
$ make -s build/c-exercises/intro-to-c/third_of_a_number && echo "10" | build/c-exercises/intro-to-c/third_of_a_number
3.33
```

`quotient_and_remainder.c`:

```text
$ make -s build/c-exercises/intro-to-c/quotient_and_remainder && echo "17 5" | build/c-exercises/intro-to-c/quotient_and_remainder
17 5 3 2
```

`weighted_mean.c`:

```text
$ make -s build/c-exercises/intro-to-c/weighted_mean && echo "6 7 8 9" | build/c-exercises/intro-to-c/weighted_mean
8.00
```

`ten_percent_increase.c`:

```text
$ make -s build/c-exercises/intro-to-c/ten_percent_increase && echo "100" | build/c-exercises/intro-to-c/ten_percent_increase
R$ 110.00
```

`rectangle_perimeter_and_area.c`:

```text
$ make -s build/c-exercises/intro-to-c/rectangle_perimeter_and_area && echo "3 4" | build/c-exercises/intro-to-c/rectangle_perimeter_and_area
Perimeter: 14.00, Area: 12.00
```

`circle_perimeter_and_area.c`:

```text
$ make -s build/c-exercises/intro-to-c/circle_perimeter_and_area && echo "2" | build/c-exercises/intro-to-c/circle_perimeter_and_area
Perimeter: 12.566, Area: 12.566
```

`triangle_area.c`:

```text
$ make -s build/c-exercises/intro-to-c/triangle_area && echo "6 4" | build/c-exercises/intro-to-c/triangle_area
Area: 12.00
```

`minutes_since_midnight.c`:

```text
$ make -s build/c-exercises/intro-to-c/minutes_since_midnight && echo "13.30" | build/c-exercises/intro-to-c/minutes_since_midnight
810 minutes have passed since the start of the day
```

## Concepts

- **Reading and printing.** `scanf` reads into the address of each variable, and `printf` prints with a fixed
  number of decimals:

  ```c
  scanf("%lf", &radius);
  printf("Perimeter: %.3lf, Area: %.3lf\n", (2 * PI * radius), (PI * (radius * radius)));
  ```

- **Integer and real division.** With `int` operands, `/` gives the integer quotient and `%` the remainder
  (`quotient_and_remainder.c`); with `double` operands, `/` gives the real quotient.
- **Constants.** `#define PI 3.14159265` names a value that the preprocessor writes in its place.

## Tests

Each program has its recorded output in `tests/c-exercises/intro-to-c/<file>.expected`, and the ones that read
input have it in `tests/c-exercises/intro-to-c/<file>.in`. `make test` runs every program of the area on its
input, compares the output and runs the C and C++ programs under Valgrind; the [README of the
area](../../README.md#how-to-run) describes it.

```sh
./run algorithms-and-data-structures/programming-fundamentals test
```

## Limitations

- `minutes_since_midnight.c` takes the minutes from the fraction of a `double`, which is not exact: 13.45
  gives 824 in place of 825.
- `quotient_and_remainder.c` stops with a floating point exception when the second number is 0.
- `weighted_mean.c` prints no newline after the mean.
- The programs read with `scanf` and do not check what it returns, so an input that is not a number gives
  results that make no sense.
