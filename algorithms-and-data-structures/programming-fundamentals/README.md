**English** · [Português](README.pt-BR.md)

# Programming fundamentals

First programs in C: sequential code, conditionals, loops, arrays, functions and structs, in seven exercise
lists, a list (`list-00`) that redoes some of them with formatted tables, and an inventory with a menu that puts
functions and structs together.

| | |
|---|---|
| Area | Algorithms and data structures |
| Language and tools | C11, one C++17 program, one Python script; GCC, Make, clang-format and Valgrind |
| Runs in | `c-cpp` |

## Contents

The README of each folder says what each exercise asks, shows an example of each program and lists what
its programs do not handle.

| Folder | Topic | Programs |
|---|---|---|
| [c-exercises/intro-to-c](c-exercises/intro-to-c/) | sequential programs: read, compute, print | 12 |
| [c-exercises/selection](c-exercises/selection/) | conditionals | 3 |
| [c-exercises/repetition](c-exercises/repetition/) | counted and conditional loops | 5 |
| [c-exercises/repetition-while](c-exercises/repetition-while/) | `while` loops and text patterns | 8 |
| [c-exercises/arrays](c-exercises/arrays/) | arrays | 4 |
| [c-exercises/functions](c-exercises/functions/) | functions, parameters by value and by pointer, recursion | 8 |
| [c-exercises/structs](c-exercises/structs/) | records, arrays of records and nested records | 6 |
| [list-00](list-00/) | functions, structs and formatted tables | 5 in C, 1 in Python |
| [inventory](inventory/) | a program with a menu, in several source files | 1 |
| [lunchtime](lunchtime/) | a game for the terminal, with its rules in functions that do not know the screen; a work of its own | 1 |

The note on [functions and records](../notes/functions-and-records.md) explains the ideas of the last lists, and the one
on [game loops](../notes/game-loops.md) those of the game.

### intro-to-c

| File | What it does |
|---|---|
| `product_of_two_constants.c` | prints the product of 28 and 43 |
| `mean_of_three.c` | reads three numbers and prints their arithmetic mean |
| `predecessor_and_successor.c` | reads a number and prints it with its predecessor and successor |
| `sum_of_two.c` | reads two numbers and prints their sum |
| `third_of_a_number.c` | reads a number and prints a third of it |
| `quotient_and_remainder.c` | reads two integers and prints them, their quotient and their remainder |
| `weighted_mean.c` | reads four numbers and prints their mean weighted by 1, 2, 3 and 4 |
| `ten_percent_increase.c` | reads a price and prints it with a 10% increase |
| `rectangle_perimeter_and_area.c` | reads the sides of a rectangle and prints its perimeter and area |
| `circle_perimeter_and_area.c` | reads a radius and prints the perimeter and area of the circle |
| `triangle_area.c` | reads the base and height of a triangle and prints its area |
| `minutes_since_midnight.c` | reads a time as hours.minutes and prints the minutes since midnight |

### selection

| File | What it does |
|---|---|
| `absolute_difference.c` | reads two integers and prints the larger minus the smaller |
| `parity_and_sign.c` | reads an integer and says whether it is even or odd, positive or negative |
| `larger_of_two.c` | reads two integers and prints the larger, or says that they are equal |

### repetition

| File | What it does |
|---|---|
| `factorial_table.c` | reads how many numbers follow, then prints the factorial of each in a table |
| `primes_in_range.c` | looks for the primes from 92 to 1477 and prints the squares of primes in that range |
| `letter_grades.c` | reads a code and three marks for 75 students and prints a letter for each mean |
| `years_until_taller.c` | counts the years until a person growing 3 cm a year passes one growing 2 cm a year |
| `mean_until_negative.c` | reads numbers until a negative one and prints their mean |

### repetition-while

| File | What it does |
|---|---|
| `series_sum.c` | adds the series 1/1 + 3/2 + 5/3 + ... + 97/49 |
| `payroll_deductions.c` | reads the code, hours and dependants of 10 employees and prints deductions and net pay |
| `audience_statistics.c` | reads the age, id and score of 200 people in an audience and prints statistics about them |
| `reading_survey.c` | reads school year, books read and whether each pupil likes writing, until 0, and prints statistics |
| `slash_pattern.c` | draws a framed pattern of slashes in text |
| `asterisk_diamond.c` | reads a size and draws a diamond of asterisks |
| `number_pyramid.c` | reads a size and draws a pyramid of numbers |
| `number_pyramid_of_nine.c` | the same pyramid, with the size fixed at 9 |

### arrays

| File | What it does |
|---|---|
| `reverse_array.c` | reads an array and prints it in reverse |
| `sort_ten_numbers.c` | reads 10 integers and prints them in ascending order |
| `digit_by_digit_sum.c` | reads two numbers as arrays of digits and prints their sum digit by digit |
| `maximum_segment_sum.cpp` | reads a sequence and prints the largest sum of a contiguous segment |

### functions

| File | What it does |
|---|---|
| `number_classification.c` | reads numbers until 0 and says whether each is perfect, deficient or abundant |
| `split_the_bill.c` | splits a bill and its tip among pirates, in whole coins |
| `swap_two_values.c` | swaps two numbers by value and by pointer, and shows what each call changed |
| `seconds_to_clock.c` | turns seconds into hours, minutes and seconds, and back |
| `order_three_values.c` | prints three heights in ascending order and counts the swaps |
| `array_statistics.c` | prints the smallest, the largest and the mean of an array |
| `reduce_fraction.c` | reduces a fraction with a recursive greatest common divisor, showing each call |
| `pancake_tower.c` | moves a pile of pancakes from plate to plate, as in the tower of Hanoi |

### structs

| File | What it does |
|---|---|
| `segment_midpoint.c` | prints the distance between two points and the point halfway |
| `recipe_scaling.c` | changes a recipe to another number of servings, in a copy and in the recipe itself |
| `days_later.c` | prints the date some days after another one |
| `favourite_bands.c` | keeps five bands in an array and finds them by position, genre and name |
| `rectangle_overlap.c` | prints the part that two rectangles share |
| `library_fines.c` | prints the days late and the fine of each loan of a library |

### list-00

| File | What it does |
|---|---|
| `factorial_table.c` | reads numbers and prints a table with the factorial of each, up to 20 |
| `prime_product_expression.c` | prints the primes from 92 to 1478 joined by `*`, as the expression of their product |
| `prime_product.py` | computes that product in Python, with arbitrary-precision integers |
| `letter_grades.c` | reads the code and final mark of 75 students and prints a table with a letter for each |
| `empty_program.c` | an empty program |
| `mean_until_negative.c` | reads numbers until a negative one and prints their mean |

### inventory

| File | What it does |
|---|---|
| `main.c` | the menu, the questions and the tables |
| `inventory.c` | the records of the items and the operations on them |
| `storage.c` | turns items into lines of text and keeps them in a file |

### lunchtime

| File | What it does |
|---|---|
| `rules.c` | one step of a match: walking, shots, balls, damage, the end and the points |
| `session.c` | the opening, the choice of the side, the countdown, the pause and the end |
| `scene.c` | draws all of it in a table of characters |
| `terminal.c`, `frame_clock.c` | the loop of the game in a terminal, with ncurses |
| `pilot.c`, `demo.c` | the machine plays, and some of its screens become text |

## How to run

The folder is one work, except for [LunchTime](lunchtime/README.md), which has its own commands.
`make` builds every C and C++ program into `build/` with `-Wall -Wextra -Wpedantic`
and stops on any warning. `make test` then runs each program on its input in `tests/` and compares what it
prints with the recorded output next to it (`tests/<file>.in` and `tests/<file>.expected`), and runs each
C and C++ program under Valgrind, failing on any memory error. The Python script runs when `python3` is
installed. Then come the unit tests of the functions and structs lists (`tests/unit/`) and of the inventory, the
wrong inputs that the two lists have to refuse (`tests/wrong-inputs.sh`), and the recorded sessions of the
inventory (`inventory/tests/sessions.sh`).

In a container, from the root of the repository:

```sh
./run algorithms-and-data-structures/programming-fundamentals test                       # build and test everything
./run algorithms-and-data-structures/programming-fundamentals run inventory/lair.txt     # the menu of the inventory
./run algorithms-and-data-structures/programming-fundamentals demo                       # the inventory, played by itself
./run algorithms-and-data-structures/programming-fundamentals/lunchtime run              # the game
```

One program by hand, in this folder: `make build/c-exercises/arrays/reverse_array && build/c-exercises/arrays/reverse_array`.

Natively, in this folder:

| System | Requirements | Build and run |
|---|---|---|
| Linux | `gcc`, `g++`, `make`, `valgrind` and `python3` from the package manager | `make test` |
| macOS | Xcode Command Line Tools (`xcode-select --install`); Valgrind does not run on recent macOS, and the test skips it when it is missing | `make test` |
| Windows | WSL, with the Linux requirements | `make test` |

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

`tests/known-warnings.txt` and `tests/known-memory-errors.txt` list files that are allowed to build with
warnings or to fail under Valgrind; both are empty.

## Limitations

- `digit_by_digit_sum.c` carries only into the next digit: 099 + 001 prints `0 0 10 0` instead of `1 0 0`.
- Except for the functions and structs lists and the inventory, the programs read with `scanf` and do not check
  what it returns, so an input that is not a number gives
  results that make no sense, and a menu or loop waits for input that never comes.
- The README of each list names the inputs its programs do not handle.
- `make test` compares the output for one input per program. Only the functions and structs lists and the
  inventory have unit tests that check other inputs.

## References

The books are in the [references of the area](../../docs/references/algorithms-and-data-structures.md).
