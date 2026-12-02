**English** · [Português](README.pt-BR.md)

# Functions

Eight programs about functions: splitting a problem into small ones, passing copies and addresses, returning
values and functions that call themselves. The data is about naps, pirates, garden gnomes and pancakes.

| | |
|---|---|
| Area | [Programming fundamentals](../../README.md) |
| Language and tools | C11; GCC and Make |
| Runs in | `c-cpp` |

## What it asks

| File | What it asks | What it is about |
|---|---|---|
| `number_classification.c` | Reads numbers until a 0 and says whether each one is perfect, deficient or abundant, comparing it with the sum of its proper divisors. | decomposition: one function per question |
| `split_the_bill.c` | Reads the bill of a tavern in gold coins, the tip in percent and the number of pirates, and says how many pay each amount, without cutting a coin. | a returned value and one more through a pointer |
| `swap_two_values.c` | Reads two numbers, swaps them in a function that receives copies and in one that receives addresses, and shows the variables on each side of each call. | parameters by value and by pointer |
| `seconds_to_clock.c` | Reads a number of seconds, prints it as hours, minutes and seconds, and turns it back. | three values given back through pointers |
| `order_three_values.c` | Reads three heights and prints them in ascending order, with the number of swaps it took. | functions that pass on the addresses they received |
| `array_statistics.c` | Reads how many naps a cat took and how long each one was, and prints the shortest, the longest, the mean and how many were above it. | arrays as arguments, and `const` |
| `reduce_fraction.c` | Reads a fraction of a pizza and reduces it by the greatest common divisor, showing each recursive call. | recursion with one call |
| `pancake_tower.c` | Reads the size of a pile of pancakes and moves it to another plate, one at a time and never a larger one on a smaller one. | recursion with two calls |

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
| Linux | `gcc` and `make` from the package manager | `make build/c-exercises/functions/pancake_tower && build/c-exercises/functions/pancake_tower` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make build/c-exercises/functions/pancake_tower && build/c-exercises/functions/pancake_tower` |
| Windows | WSL, with the Linux requirements | `make build/c-exercises/functions/pancake_tower && build/c-exercises/functions/pancake_tower` |

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

### Examples

Each command builds the program and runs it on a sample input, in the folder of the area. `tail` only hides
the questions the program asks.

`number_classification.c`:

```text
$ make -s build/c-exercises/functions/number_classification && printf '6\n8\n12\n0\n' | build/c-exercises/functions/number_classification
Type a number, or 0 to stop:
6 is perfect: its proper divisors add up to 6
Type a number, or 0 to stop:
8 is deficient: its proper divisors add up to 7
Type a number, or 0 to stop:
12 is abundant: its proper divisors add up to 16
Type a number, or 0 to stop:
```

`split_the_bill.c`:

```text
$ make -s build/c-exercises/functions/split_the_bill && printf '95\n10\n6\n' | build/c-exercises/functions/split_the_bill | tail -n 4
Tip: 10
Total: 105
Pirates who pay 17: 3
Pirates who pay 18: 3
```

`swap_two_values.c`:

```text
$ make -s build/c-exercises/functions/swap_two_values && printf '3\n14\n' | build/c-exercises/functions/swap_two_values | tail -n 5
main, at the start          3   14
swap_copies, at its end    14    3
main, after swap_copies     3   14
swap_values, at its end    14    3
main, after swap_values    14    3
```

`seconds_to_clock.c`:

```text
$ make -s build/c-exercises/functions/seconds_to_clock && echo 7384 | build/c-exercises/functions/seconds_to_clock
How many seconds did the nap last?
7384 s is 2:03:04
Back to seconds: 7384
```

`order_three_values.c`:

```text
$ make -s build/c-exercises/functions/order_three_values && printf '42\n17\n30\n' | build/c-exercises/functions/order_three_values | tail -n 2
For the photo, from left to right: 17 30 42
Swaps: 2
```

`array_statistics.c`:

```text
$ make -s build/c-exercises/functions/array_statistics && printf '5\n20\n95\n15\n240\n30\n' | build/c-exercises/functions/array_statistics | tail -n 4
Shortest nap: 15 min
Longest nap: 240 min
Mean: 80.00 min
Naps above the mean: 2
```

`reduce_fraction.c`:

```text
$ make -s build/c-exercises/functions/reduce_fraction && printf '18\n48\n' | build/c-exercises/functions/reduce_fraction | tail -n 6
gcd(18, 48)
  gcd(48, 18)
    gcd(18, 12)
      gcd(12, 6)
        gcd(6, 0) = 6
18/48 of a pizza is 3/8 of a pizza
```

`pancake_tower.c`:

```text
$ make -s build/c-exercises/functions/pancake_tower && echo 2 | build/c-exercises/functions/pancake_tower
How many pancakes are in the pile?
pancake 1: A -> B
pancake 2: A -> C
pancake 1: B -> C
Moves: 3, and the fewest possible is 3
```

## Concepts

- **Decomposition.** Each function answers one question, and the next one is written with its answer. In
  `number_classification.c`, `main()` only reads; `classification()` compares; `sum_of_proper_divisors()` adds;
  `divides()` tests one divisor.
- **By value.** C copies every argument into the parameter, so a function that changes its parameter changes
  only its copy. `swap_copies()` swaps two copies, and the variables of `main()` stay as they were.
- **By pointer.** When the argument is an address, the function reaches the variable of the caller:

  ```c
  void swap_values(long *a, long *b) {
      long kept = *a;
      *a = *b;
      *b = kept;
  ```

- **More than one answer.** `return` gives back one value. `share()` returns what each pirate pays and writes
  the coins still missing in `*missing`.
- **Recursion.** Euclid's algorithm uses $\gcd(a, b) = \gcd(b, a \bmod b)$ and $\gcd(a, 0) = a$. The tower needs
  $`T(n) = 2\,T(n-1) + 1 = 2^n - 1`$ moves, since the pile above each pancake moves twice.

The full explanation is in [Functions and records](../../../notes/functions-and-records.md).

## Tests

Each program has an input in `tests/c-exercises/functions/<file>.in` and the output it gives in
`tests/c-exercises/functions/<file>.expected`; `make test` compares them and runs each program under Valgrind.
Two more files test this list:

- `tests/unit/functions_test.c` calls the functions directly. It compares Euclid's algorithm with trying every
  divisor, orders every triple of numbers from 1 to 3, and checks that the shares of a bill always add up to it.
- `tests/wrong-inputs.sh` gives each program an input it does not accept, and expects exit status 1 and a
  message that says what to type.

A failure prints the program and the difference, or the file and the line of the check.

```sh
./run algorithms-and-data-structures/programming-fundamentals test
```

## Limitations

- A wrong input ends the program, which does not ask again.
- Each number has the limits that its message gives, such as 1 to 10 pancakes and up to 100 naps.
- `number_classification.c` tries every divisor up to half of the number, which takes $\Theta(n)$ steps for
  each one.
- `reduce_fraction.c` does not take negative numbers.

## Beyond the assignment

- **The calls, drawn.** `reduce_fraction.c` prints each recursive call further to the right than the one that
  made it.
- **Unit tests with properties.** `tests/unit/functions_test.c` checks the functions over many inputs, and not
  only the recorded one.
- **Checked input.** [`input.h`](../input.h), shared with the [structs list](../structs/README.md), reads one
  value, checks its limits and gives it back through a pointer, as the functions of the list do.
- **A program with both lists.** The [inventory](../../inventory/README.md) puts functions and structs together
  behind a menu.

## References

- FORBELLONE, A. L. V.; EBERSPÄCHER, H. F. Lógica de programação: a construção de algoritmos e estruturas de
  dados. 3. ed. Pearson Prentice Hall, 2005.
- MANZANO, J. A. N. G.; OLIVEIRA, J. F. de. Algoritmos: lógica para desenvolvimento de programação de
  computadores. 22. ed. Érica, 2009.

See the [references of the area](../../../../docs/references/algorithms-and-data-structures.md).
