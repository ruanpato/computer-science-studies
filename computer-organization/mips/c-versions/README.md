**English** · [Português](README.pt-BR.md)

# C versions of the MIPS programs

Two C programs written next to the MIPS assembly of [computer-organization/mips](../README.md): the
largest value and the index of the smallest of a vector, and the minesweeper game.

| | |
|---|---|
| Area | Computer organization |
| Language and tools | C, gcc, clang-format, Valgrind |
| Runs in | `c-cpp` |

## Contents

| File | What it holds |
|---|---|
| [largest_and_smallest.c](largest_and_smallest.c) | reads a size and the elements of a vector, and prints the largest value and the index of the smallest, keeping both in three extra cells at the end of the array |
| [minesweeper.c](minesweeper.c) | the minesweeper game on a 5x5, 7x7 or 9x9 field: places bombs with `rand`, counts the bombs around each cell and reads a row and a column per move until a bomb |
| [tests/](tests/) | the recorded inputs, the expected outputs, `fixed_time.c` and the script that compares them |

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run computer-organization/mips/c-versions test     # build, check the format and compare the outputs
./run computer-organization/mips/c-versions shell    # open a shell in the c-cpp image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments.

### Natively

| System | Requirements | Build and run |
|---|---|---|
| Linux | `gcc` from the package manager | `gcc -Wall -Wextra -Wpedantic -o minesweeper minesweeper.c && ./minesweeper` |
| macOS | the Xcode command line tools (`xcode-select --install`) | `cc -Wall -Wextra -Wpedantic -o minesweeper minesweeper.c && ./minesweeper` |
| Windows | WSL, with the Linux requirements | the Linux command |

The commands were checked inside the container, and not natively on any system.

### Example

```text
$ build/largest-and-smallest < tests/input/largest-and-smallest.in

Enter the size of the vector:
Enter the element of index 0:
...
Largest value: 12
Index of the smallest value: 1
```

## Tests

`tests/run-tests.sh` builds both programs with `gcc -Wall -Wextra -Wpedantic`, checks their format with
`clang-format`, and compares with `tests/expected/`:

- `largest-and-smallest`: six recorded values;
- `minesweeper-all-cells`: a 5x5 game that opens the cells in order until a bomb, with the clock fixed at 0
  by `tests/fixed_time.c`, loaded with `LD_PRELOAD`, so that `rand` draws the same field every time;
- `minesweeper-valgrind`: the same game under Valgrind, which must find no invalid read.

## Limitations

- `place_bombs` puts each bomb at `rand() % (n * n) + 1`, so a bomb never falls on the first cell and may fall
  on cell `n * n`, which is outside the field; two bombs may fall on the same cell.
- The game ends only on a bomb: it has no victory, and reads past the end of its input forever.
- A row or a column outside the field is not checked.
- On macOS, `LD_PRELOAD` does not apply, so the game test draws another field and fails.
