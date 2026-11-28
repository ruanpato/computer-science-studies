**English** · [Português](README.pt-BR.md)

# MIPS assembly

MIPS programs for the MARS simulator: a loop over two vectors, a menu, a MIDI note and a minesweeper game with
fields of 5x5, 7x7 and 9x9. They show the register conventions, system calls, memory addressing of vectors
and matrices, and routines called with `jal`.

| | |
|---|---|
| Area | Computer organization |
| Language and tools | MIPS32 assembly, MARS 4.5 |
| Runs in | `mips` |

## What it asks

- Translate a C loop that writes `A[x] = B[x] + x` for ten elements into MIPS.
- Write a minesweeper game in MIPS: the player picks the size of the field, the program places the bombs
  with a pseudo-random routine, counts the bombs around each cell, and reads rows and columns until the
  player opens a bomb or every safe cell.

## Contents

| File | What it holds |
|---|---|
| [assembly-exercises/for_loop.s](assembly-exercises/for_loop.s) | the loop `A[x] = B[x] + x` over two vectors of ten words |
| [assembly-exercises/menu.s](assembly-exercises/menu.s) | a first menu of the minesweeper, which shows the field sizes |
| [assembly-exercises/midi.s](assembly-exercises/midi.s) | plays one MIDI note with syscall 31 |
| [assembly-exercises/README.md](assembly-exercises/README.md) | notes in Portuguese on the instruction formats and the register conventions |
| [minesweeper/main.s](minesweeper/main.s) | the minesweeper game |
| [c-versions/](c-versions/README.md) | C versions of the vector exercise and of the game, a work of their own |
| [tests/](tests/) | the recorded inputs, the expected outputs and the script that compares them |

Each routine has a header with the registers it reads, leaves and changes.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run computer-organization/mips test     # run every program in MARS and compare its output
./run computer-organization/mips shell    # open a shell in the mips image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. In the shell, `mars minesweeper/main.s`
plays the game: type a, b or c for the size, a seed for the bombs, and then a row and a column per move.

### Natively

MARS is a Java program: install Java 8 or newer and download `Mars4_5.jar`, then, in this folder:

| System | Requirements | Run |
|---|---|---|
| Linux | a Java runtime from the package manager | `java -jar Mars4_5.jar nc minesweeper/main.s` |
| macOS | a Java runtime | `java -jar Mars4_5.jar nc minesweeper/main.s` |
| Windows | a Java runtime | `java -jar Mars4_5.jar nc minesweeper/main.s` |

Without `nc`, MARS opens its window, where the program can be assembled and run step by step. The commands
were checked inside the container, and not natively on any system.

### Example

```text
$ mars minesweeper/main.s < tests/input/minesweeper-outside-the-field.in
Enter the size you want the matrix to have
a) 5x5
b) 7x7
c) 9x9
-> 5

Entre com a semente da funcao Rand:
...
Enter the column (1 to n):
->
Invalid option!
```

## Tests

`tests/run-tests.sh` runs each program in MARS, without its window, and compares what it prints with
`tests/expected/`:

- `for-loop`: the ten words of vector A after the loop, dumped by MARS;
- `midi` and `menu`: what they print;
- `minesweeper-*`: one recorded game per file of `tests/input/`, with the size, the seed and the moves:
  each size, an option that is not a, b or c, and a move outside the field.

`sh tests/run-tests.sh --record` writes the expected files again after a change that is meant.

## Limitations

- `for_loop.s` and `midi.s` end after their last instruction, without the exit system call.
- `menu.s` reads the option with syscall 8 and a length of 1, which reads no character, so the choice it
  prints is empty; it does not go on to a game.
- In the minesweeper, an option other than a, b or c plays the 5x5 field.
- `check_move` reads the cell before it checks the range, and each invalid move leaves a word on the stack.
- In the 5x5 games with seed 7, the cell at row 1, column 1 shows 9 and the game goes on; the next move ends
  it. The cause was not found.
- The prompt for the seed is in Portuguese: it belongs to the routine that came with the assignment.

## Credits

- `minesweeper/main.s`: The starter code came with the assignment.
