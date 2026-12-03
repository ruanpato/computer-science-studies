**English** · [Português](README.pt-BR.md)

# MIPS assembly

MIPS programs for the MARS simulator: a loop over two vectors, a menu, a MIDI note and a minesweeper game with
fields of 5x5, 7x7 and 9x9. They show the register conventions, system calls, memory addressing of vectors
and matrices, and routines called with `jal`.

| | |
|---|---|
| Area | [Computer organization](../README.md) |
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
| [minesweeper/main.s](minesweeper/main.s) | the minesweeper game |
| [c-versions/](c-versions/README.md) | C versions of the vector exercise and of the game, a work of their own |
| [tests/](tests/) | the recorded inputs, the expected outputs, `encodings.s` and the script that compares them |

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

## Concepts

- **Instructions.** Every MIPS instruction is a 32-bit word in one of three formats, R, I and J;
  `tests/encodings.s` holds one instruction of each kind these programs use, and the test checks the word
  that MARS writes for it.
- **Addressing a vector or a matrix.** Element $x$ of a word array is at the address of the array plus
  $4x$; cell $(i, j)$ of an $n \times n$ matrix stored row by row is element $i \cdot n + j$.
- **Calls.** `jal` writes the return address into $ra and `jr $ra` goes back; a routine that calls
  another saves its $ra on the stack first. The arguments go in $a0 to $a3, the results in $v0 and $v1,
  and $s0 to $s7 must be given back unchanged. The game departs from this in two ways: its stack grows
  upwards, and `check_move` takes its arguments in $t0 and $t1.
- **System calls.** `syscall` asks MARS for the service whose number is in $v0: printing and reading
  integers, characters and strings, ending the program, or playing a MIDI note.

The full explanation is in [MIPS assembly and the calling convention](../notes/mips-calling-convention.md).
[Instruction sets](../instruction-sets/README.md) has one routine in this set and in RISC-V, side by side.

## Tests

`tests/run-tests.sh` runs each program in MARS, without its window, and compares what it prints with
`tests/expected/`:

- `for-loop`: the ten words of vector A after the loop, dumped by MARS;
- `encodings`: the machine code of each instruction of `tests/encodings.s`, which MARS assembles without
  running it;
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

## References

- PATTERSON, David A.; HENNESSY, John L. Organização e projeto de computadores. 3. ed. Campus, 2005.
- SANDERSON, Pete; VOLLMAR, Kenneth. MARS 4.5, August 2014.

See the [computer organization references](../../docs/references/computer-organization.md).
