**English** · [Português](README.pt-BR.md)

# Structs

Six programs about records: declaring them, passing and returning them, keeping them in arrays and putting one
inside another. The data is about snacks, yoghurt, rugs, overdue books and five bands that do not exist.

| | |
|---|---|
| Area | [Programming fundamentals](../../README.md) |
| Language and tools | C11; GCC and Make |
| Runs in | `c-cpp` |

## What it asks

| File | What it asks | What it is about |
|---|---|---|
| `segment_midpoint.c` | Reads two points and prints the distance between them and the point halfway. | declaring a record, and returning one from a function |
| `recipe_scaling.c` | Reads a recipe and the number of guests, and changes the quantities in two ways: in a copy that is returned, and in the recipe itself. | a record by value and by pointer |
| `days_later.c` | Reads a date and a number of days, and prints the date that many days later. | a record that a function checks and another one changes |
| `favourite_bands.c` | Reads five bands in order of preference, each with a name, a genre and a number of members, and lists them; then shows the band in a position, the bands of a genre, and whether a name is in the list. | an array of records, and functions that go through it |
| `rectangle_overlap.c` | Reads two rectangles by their corners and prints the part that both cover, if there is one. | a record made of records |
| `library_fines.c` | Reads the loans that came back, each with a reader, a book and two dates, and prints the days late and the fine of each one, which never goes over the price of the book. | nested records in an array |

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
| Linux | `gcc` and `make` from the package manager | `make build/c-exercises/structs/days_later && build/c-exercises/structs/days_later` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make build/c-exercises/structs/days_later && build/c-exercises/structs/days_later` |
| Windows | WSL, with the Linux requirements | `make build/c-exercises/structs/days_later && build/c-exercises/structs/days_later` |

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

### Examples

Each command builds the program and runs it on a sample input, in the folder of the area. `tail` only hides
the questions the program asks.

`segment_midpoint.c`:

```text
$ make -s build/c-exercises/structs/segment_midpoint && printf '0 0\n3 4\n' | build/c-exercises/structs/segment_midpoint | tail -n 2
Distance: 5.00
Put the snack table at (1.50, 2.00), 2.50 from both
```

`recipe_scaling.c`:

```text
$ make -s build/c-exercises/structs/recipe_scaling && printf 'Stone soup\n2\n100\n10\n1\n6\n' | build/c-exercises/structs/recipe_scaling | tail -n 3
What scaled() returned: Stone soup for 6, with 300.0 g of flour, 30.0 g of sugar and 3.0 eggs
The recipe after scaled(): Stone soup for 2, with 100.0 g of flour, 10.0 g of sugar and 1.0 eggs
The recipe after scale(): Stone soup for 6, with 300.0 g of flour, 30.0 g of sugar and 3.0 eggs
```

`days_later.c`:

```text
$ make -s build/c-exercises/structs/days_later && printf '28 2 2024\n366\n' | build/c-exercises/structs/days_later | tail -n 1
Opened on 2024-02-28, it lasts until 2025-02-28
```

`favourite_bands.c`:

```text
$ make -s build/c-exercises/structs/favourite_bands && build/c-exercises/structs/favourite_bands < tests/c-exercises/structs/favourite_bands.c.in | tail -n 13
1. The Segmentation Faults        Punk                    4
2. Accordion Emergency            Polka                   3
3. Null and the Pointers          Jazz                    5
4. Three Left Shoes               Polka                   6
5. The Off-by-Ones                Rock                    5
Which position do you want to see?
3. Null and the Pointers          Jazz                    5
Which genre do you want to see?
2. Accordion Emergency            Polka                   3
4. Three Left Shoes               Polka                   6
Bands that play polka: 2
Which band are you looking for?
The Off-by-Ones is number 5 in the list
```

`rectangle_overlap.c`:

```text
$ make -s build/c-exercises/structs/rectangle_overlap && printf '0\n0\n6\n4\n4\n2\n9\n7\n' | build/c-exercises/structs/rectangle_overlap | tail -n 2
Areas: 24 and 25
Disputed: from (4, 2) to (6, 4), area 4
```

`library_fines.c`:

```text
$ make -s build/c-exercises/structs/library_fines && build/c-exercises/structs/library_fines < tests/c-exercises/structs/library_fines.c.in | tail -n 5
Reader               Book                           Days late   Fine
Barnacle Bob         Knots for Beginners                    3      6
Countess Crumb       The Silent Biscuit                    31     30
Captain Oops         Fireproof Spells                       0      0
Total: 36 coins
```

## Concepts

- **Records.** A `struct` puts values that belong together under one name, each in a field of its own, and they
  can have different types. `loan.book.price` reads a field of a record inside a record.
- **Copies.** Assigning, passing or returning a struct copies all its fields, arrays included.
  `scaled()` changes its copy and returns it, and the recipe of the caller stays as it was.
- **Addresses.** `scale(&recipe, guests)` changes the recipe itself. `recipe->servings` is the field `servings`
  of the record that the pointer `recipe` points to, the same as `(*recipe).servings`.
- **`const` pointers.** `print_recipe()` receives `const struct recipe *`: nothing is copied, and the compiler
  refuses a change.
- **Arrays of records.** `favourite_bands.c` finds a name or a genre by going through the array, which takes
  $\Theta(n)$ comparisons when the name is not there.
- **Dates as numbers.** `library_fines.c` turns each date into the number of days since the start of year 1.
  After $p$ whole years that is $365p + \lfloor p/4 \rfloor - \lfloor p/100 \rfloor + \lfloor p/400 \rfloor$,
  plus the days of the current year, and a subtraction gives the delay.

The full explanation is in [Functions and records](../../../notes/functions-and-records.md).

## Tests

Each program has an input in `tests/c-exercises/structs/<file>.in` and the output it gives in
`tests/c-exercises/structs/<file>.expected`; `make test` compares them and runs each program under Valgrind.
Three more files test this list:

- `tests/unit/structs_test.c` walks from 1970 to 2400 one day at a time and compares each date with the one
  that `gmtime()` gives, and compares the shared part of two rectangles with counting unit squares.
- `tests/unit/library_fines_test.c` compares the day numbers with `gmtime()` over the same years, and checks
  loans that came back early, late and very late.
- `tests/wrong-inputs.sh` gives each program an input it does not accept, such as 29 February 2023, and expects
  exit status 1 and a message that says what to type.

A failure prints the program and the difference, or the file and the line of the check.

```sh
./run algorithms-and-data-structures/programming-fundamentals test
```

## Limitations

- A wrong input ends the program, which does not ask again.
- Texts have up to 30 characters, and up to 20 for a genre or a reader. An accented letter in UTF-8 counts as
  two, so the columns of a table with one are a space short.
- Dates go from 1583 to 9999, in the Gregorian calendar. `days_later.c` can pass 9999 when it adds days.
- The sides of the rectangles are whole numbers, parallel to the axes.
- `days_later.c` and `library_fines.c` each have their own date record, since every program of the list is one
  file.

## Beyond the assignment

- **Comparison with the C library.** The dates are checked against `gmtime()` for every day from 1970 to 2400;
  run `make test`.
- **Checked input.** [`input.h`](../input.h), shared with the [functions list](../functions/README.md), refuses
  texts that do not fit in their field instead of cutting them.
- **A program with both lists.** The [inventory](../../inventory/README.md) keeps an array of structs behind a
  menu, and saves it in a file.

## References

- FORBELLONE, A. L. V.; EBERSPÄCHER, H. F. Lógica de programação: a construção de algoritmos e estruturas de
  dados. 3. ed. Pearson Prentice Hall, 2005.
- LOPES, A.; GARCIA, G. Introdução à programação: 500 algoritmos resolvidos. Campus, 2002.

See the [references of the area](../../../../docs/references/algorithms-and-data-structures.md).
