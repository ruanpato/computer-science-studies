**English** · [Português](README.pt-BR.md)

# Repetition with while

Eight programs written with `while` loops: a series, two surveys that summarise their answers, a payroll, and
four drawings in text.

| | |
|---|---|
| Area | [Programming fundamentals](../../README.md) |
| Language and tools | C11; GCC and Make |
| Runs in | `c-cpp` |

## What it asks

| File | What it asks |
|---|---|
| `series_sum.c` | Adds the series 1/1 + 3/2 + 5/3 + ... + 97/49 and prints the sum. |
| `payroll_deductions.c` | Reads the code, the hours worked and the dependants of 10 employees and prints, for each one, the INSS and IR deductions and the net salary. The gross salary is R$ 12 an hour plus R$ 40 per dependant, and the deductions are 8.5% and 5% of it. |
| `audience_statistics.c` | Reads the age, the id and the score of 200 people in an audience, and prints how many gave a 10, the mean age, the share that gave 5 or less and the id of the oldest. |
| `reading_survey.c` | Reads, for each pupil, the school year, the books read and whether they like writing (1 or 0), until a year of 0. It prints the pupils in the third year, the most books read by a pupil in the fourth year and the share of third-year pupils who do not like writing. |
| `slash_pattern.c` | Draws a frame of slashes and bars, with no input. |
| `asterisk_diamond.c` | Reads a size and draws a diamond of asterisks that is that wide. |
| `number_pyramid.c` | Reads a size and draws a pyramid whose rows count up and down, with a smaller triangle below it whose rows count up. |
| `number_pyramid_of_nine.c` | The same pyramid, with the size fixed at 9. |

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
| Linux | `gcc` and `make` from the package manager | `make build/c-exercises/repetition-while/series_sum && build/c-exercises/repetition-while/series_sum` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make build/c-exercises/repetition-while/series_sum && build/c-exercises/repetition-while/series_sum` |
| Windows | WSL, with the Linux requirements | `make build/c-exercises/repetition-while/series_sum && build/c-exercises/repetition-while/series_sum` |

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

### Examples

Each command builds the program and runs it on a sample input, in the folder of the area. `head`, `tail` and
`cut` only shorten long outputs.

`series_sum.c` (reads no input):

```text
$ make -s build/c-exercises/repetition-while/series_sum && build/c-exercises/repetition-while/series_sum
S = 93.52
```

`payroll_deductions.c`:

```text
$ make -s build/c-exercises/repetition-while/payroll_deductions && build/c-exercises/repetition-while/payroll_deductions < tests/c-exercises/repetition-while/payroll_deductions.c.in | head -n 8
Code: 1:
|INSS: R$157.42|
|IR: R$92.60|
|Net salary: R$1601.98|
Code: 2:
|INSS: R$161.84|
|IR: R$95.20|
|Net salary: R$1646.96|
```

`audience_statistics.c`:

```text
$ make -s build/c-exercises/repetition-while/audience_statistics && build/c-exercises/repetition-while/audience_statistics < tests/c-exercises/repetition-while/audience_statistics.c.in
Scores of 10: 18
Average age of the audience, approximately: 42
Scores of 5 or less: 0%
ID of the oldest person: 59
```

`reading_survey.c`:

```text
$ make -s build/c-exercises/repetition-while/reading_survey && printf '3\n5 1\n4\n7 0\n3\n2 0\n0\n' | build/c-exercises/repetition-while/reading_survey
Pupils in the third year: 2
The most books read by a pupil in the fourth year: 7
Pupils in the third year who do not like writing, approximately: 50%
```

`slash_pattern.c` (reads no input):

```text
$ make -s build/c-exercises/repetition-while/slash_pattern && build/c-exercises/repetition-while/slash_pattern
+/\/\/\/\/\+
 |        |
+/\/\/\/\/\+
+/\/\/\/\/\+
 |        |
 |        |
 |        |
 |        |
 |        |
+/\/\/\/\/\+
```

`asterisk_diamond.c`:

```text
$ make -s build/c-exercises/repetition-while/asterisk_diamond && echo "4" | build/c-exercises/repetition-while/asterisk_diamond
   *
  **
 ***
****
 ***
  **
   *
```

`number_pyramid.c`:

```text
$ make -s build/c-exercises/repetition-while/number_pyramid && echo "4" | build/c-exercises/repetition-while/number_pyramid
      1
    1 2 1
  1 2 3 2 1
1 2 3 4 3 2 1
  1 2 3
    1 2
      1
```

`number_pyramid_of_nine.c` (reads no input):

```text
$ make -s build/c-exercises/repetition-while/number_pyramid_of_nine && build/c-exercises/repetition-while/number_pyramid_of_nine | head -n 4
                1
              1 2 1
            1 2 3 2 1
          1 2 3 4 3 2 1
```

## Concepts

- **Nested loops for drawings.** Each row of a drawing is one turn of the outer loop; inner loops print the
  spaces and then the characters of that row:

  ```c
  while (size--) {
      counter = 1;
      aux = count - size;
      while (counter <= size) {
          printf(" ");
          counter++;
      }
      while (aux--) {
          printf("*");
      }
      printf("\n");
  }
  ```

- **Accumulators.** The surveys keep counters, sums and the largest value seen, and print them after the last
  answer.

## Tests

Each program has its recorded output in `tests/c-exercises/repetition-while/<file>.expected`, and the ones
that read input have it in `tests/c-exercises/repetition-while/<file>.in`. `make test` runs every program of
the area on its input, compares the output and runs the C and C++ programs under Valgrind; the [README of the
area](../../README.md#how-to-run) describes it.

```sh
./run algorithms-and-data-structures/programming-fundamentals test
```

## Limitations

- `audience_statistics.c` computes the share of scores of 5 or less with integers, as the count times 100 /
  200 / 200, which is the count times 0, so it always prints 0%.
- `reading_survey.c` prints `-nan%` when no pupil is in the third year.
- The payroll and the audience always read 10 employees and 200 people.
- The programs read with `scanf` and do not check what it returns, so an input that is not a number gives
  results that make no sense.
