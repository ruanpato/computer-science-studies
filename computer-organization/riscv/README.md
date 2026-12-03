**English** · [Português](README.pt-BR.md)

# RISC-V assembly

Eight small RV32I programs for the RARS simulator: the minimum of an array, a swap and a selection sort
built on both, a recursive factorial and Fibonacci, multiplication by shifts and adds, a times table and
Floyd's triangle. They show how an array is reached in memory, how routines call each other by the
calling convention, and how the stack holds the frames of a recursion. Each run can be recorded as a
memory trace for the cache simulator of this area.

| | |
|---|---|
| Area | [Computer organization](../README.md) |
| Language and tools | RISC-V assembly (RV32I), RARS 1.6 |
| Runs in | `riscv` |

RV32I is the base that every RISC-V processor implements, so the programs use no extension, not even M
for multiplication; the [C versions](c-versions/README.md) of the same programs give the output to
compare with, as in the [MIPS work](../mips/README.md).

## What it asks

A set of short assembly exercises on memory access and recursive routines:

- Routines on an array of words: the index and the value of its smallest element; a swap of two
  positions; and a sort that uses only those two.
- Factorial and Fibonacci as recursive routines that follow the calling convention, each with a C version
  that gives the same results.
- Short programs with loops: a multiplication, a times table and a triangle of numbers.
- Every program runs in the simulator without its window, on recorded inputs, against expected outputs.

## Contents

| File | What it holds |
|---|---|
| [lib/array.s](lib/array.s) | `read_values`, `print_array`, `min_index`, `swap` and `selection_sort` |
| [lib/recursion.s](lib/recursion.s) | the recursive `factorial` and `fibonacci`, which counts its calls in `fib_calls` |
| [lib/arithmetic.s](lib/arithmetic.s) | `multiply`, by shifts and adds |
| [lib/io.s](lib/io.s) | `read_int_between`, which refuses a number out of range, `digit_count` and `print_padded`; the [Stirling triangles](../stirling-triangles/README.md) read their input with it too |
| [programs/](programs/) | one program per exercise: `minimum`, `swap`, `sort`, `factorial`, `fibonacci`, `multiply`, `times_table`, `triangle` |
| [run-program.sh](run-program.sh) | runs one program with the routines of `lib/`, or lists them |
| [traces.sh](traces.sh) | records the memory trace of each example and the table of counts |
| [demo.sh](demo.sh) | the scripted session |
| [tests/](tests/) | `cases.txt`, the inputs and expected outputs, `unit_tests.s` and the script that runs them |
| [c-versions/](c-versions/README.md) | the same programs in C, a work of its own |

Each routine has a header with the registers it reads, returns and changes, and the stack it uses.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run computer-organization/riscv test             # unit tests, every recorded case and the counts
./run computer-organization/riscv run              # list the programs
./run computer-organization/riscv run sort         # run one, reading the input from the keyboard
./run computer-organization/riscv demo             # play a scripted session, without input
./run computer-organization/riscv build            # record the traces in build/traces/
./run computer-organization/riscv shell            # open a shell in the riscv image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. A program asks for its input on its first
line, one integer per line; `printf '5\n' | ./run computer-organization/riscv run factorial` gives it from
a pipe.

### Natively

RARS is a Java program: install a Java runtime and download `rars1_6.jar` from the
[RARS releases](https://github.com/TheThirdOne/rars/releases/tag/v1.6). Then, in this folder, list the
program first and the four files of `lib/` after it:

| System | Requirements | Run |
|---|---|---|
| Linux | a Java runtime from the package manager | `java -jar rars1_6.jar nc programs/sort.s lib/arithmetic.s lib/array.s lib/io.s lib/recursion.s` |
| macOS | a Java runtime | the Linux command |
| Windows | a Java runtime | the Linux command, in PowerShell or in the command prompt |

`nc` leaves out the copyright line that RARS prints first. `java -jar rars1_6.jar`, without arguments,
opens its window, where a program can be run step by step with the registers and the memory in view. The
commands were checked inside the container, and not natively on any system.

### Example

```text
$ printf '12\n7\n3\n9\n5\n3\n8\n6\n0\n9\n4\n2\n7\n' | ./run computer-organization/riscv run sort
Selection sort. Type how many values (0 to 32), then the values, one per line.
before: 7 3 9 5 3 8 6 0 9 4 2 7
after:  0 2 3 3 4 5 6 7 7 8 9 9

$ printf '13\n' | ./run computer-organization/riscv run factorial
Recursive factorial. Type n (0 to 12).
Expected a number from 0 to 12, got 13.
```

The second run ends with exit status 1.

## Concepts

- **Arrays in memory.** Element $i$ of a word array is at $\text{base} + 4i$; the code computes $4i$
  with `slli` and reaches the element with `lw` and `sw`, the only instructions that touch memory.
- **Selection sort.** Position $i$ receives the smallest of positions $i$ to $n - 1$, found by
  `min_index` and moved by `swap`: $n(n-1)/2$ comparisons and at most $n - 1$ swaps.
- **The calling convention.** Arguments in `a0` to `a7`, results in `a0` and `a1`; `s0` to `s11` and `sp`
  are given back unchanged; a routine that calls another saves `ra` in its frame on the stack.
- **Recursion.** Each call has its own 16-byte frame, so the stack grows by $16n$ bytes for $n!$. The
  doubly recursive Fibonacci makes $`2\,\text{fib}(n+1) - 1`$ calls but holds only $n - 1$ frames at a time.
- **Multiplication in RV32I.** Without the M extension, $a \times b$ is the sum of $a \ll k$ over the bits
  $k$ of $b$ that are 1, modulo $2^{32}$.

The full explanation is in [RISC-V: memory access, recursion and the stack](../notes/riscv-memory-and-recursion.md).
[Instruction sets](../instruction-sets/README.md) has one routine in this set and in MIPS, side by side.

## Tests

`tests/run-tests.sh` runs everything in RARS, without its window, and compares with `tests/expected/`:

- `rv32i`: no file uses `mul`, `div`, `rem` or any other instruction outside RV32I;
- `unit-tests`: `tests/unit_tests.s` calls each routine of `lib/` on fixed cases (products that wrap,
  $0!$ to $12!$, fib(0) to fib(24) and their call counts, arrays with repeated and extreme values) through
  `call_checked`, which also fails a group when a routine does not give back `s0` to `s11` and `sp`;
- one check per line of [`tests/cases.txt`](tests/cases.txt), which names the case and says in one
  sentence what it demonstrates: the program reads `tests/input/<case>.in`, and its output, with the exit
  status when it is not 0, must equal `tests/expected/<case>.txt`. The C versions are checked against the
  same files;
- `counts`: the table that `traces.sh` takes from the traces of the examples.

`sh tests/run-tests.sh --record`, in the shell of the image, writes the expected files again after a change
that is meant. A failure prints the diff under the name of the check.

## Limitations

- A number is read with the system call ReadInt, which wants one integer per line; anything else stops
  RARS with a runtime error, and the program prints no message of its own.
- `read_int_between` checks the sizes and positions, but `read_values` and `multiply` take any 32-bit
  value, and products and sums wrap modulo $2^{32}$ without a warning.
- The arrays hold at most 32 values; factorial stops at 12 and Fibonacci at 24, where the doubly
  recursive version already takes 150049 calls.
- RARS starts `sp` at `0x7fffeffc`, which is not a multiple of 16; the frames keep their sizes multiples of
  16 anyway.
- The trace is of one run with one input; the counts change with the input.
- The RARS of the image has the M extension too; only the `rv32i` check keeps the programs from using it.

## Beyond the assignment

- **Memory traces for the cache simulator.** `./run computer-organization/riscv build` writes
  `build/traces/<program>.trace`, every instruction fetch, read and write of the example run, in the format
  of `rars-trace` that the [cache simulator](../cache-simulator/README.md) replays.
- **Cycles in a pipeline.** The [pipeline simulator](../pipeline-simulator/README.md) runs the eight programs and says
  where their cycles go: `./run computer-organization/pipeline-simulator run run sort`.
- **Instruction counts per program**, taken from the traces, with the depth of the stack:

  | Program | Example input | Instructions | Data reads | Data writes | Stack bytes |
  |---|---|---:|---:|---:|---:|
  | `factorial` | 5 | 182 | 55 | 10 | 80 |
  | `fibonacci` | 10 | 2782 | 515 | 441 | 144 |
  | `minimum` | six values | 191 | 141 | 6 | 0 |
  | `multiply` | 13 and 11 | 179 | 210 | 0 | 0 |
  | `sort` | twelve values | 1078 | 219 | 32 | 16 |
  | `swap` | five values, positions 0 and 4 | 206 | 122 | 7 | 0 |
  | `times_table` | 7 | 1221 | 215 | 60 | 16 |
  | `triangle` | 5 rows | 762 | 122 | 45 | 16 |

  "Stack bytes" is how far below its first value `sp` went, in frames of 16 bytes. The instruction count is
  one above that of the `ic` option of RARS, since the trace also has the last `ecall`.
- **A check of the calling convention.** `call_checked`, in the unit tests, catches a routine that
  changes an `s` register or `sp` even when its result is right.
- **A scripted demo**, `./run computer-organization/riscv demo`, with village bake-offs, racing pigeons
  and a hen league, which plays ten runs, says what each one shows and stops if one ends otherwise than
  expected. `--no-color` or `NO_COLOR` turns off its colours.
- **Programs that explain themselves.** `multiply` prints each addition with the bit of $b$ that caused
  it, and `fibonacci` prints how many calls it took.

## References

- PATTERSON, David A.; HENNESSY, John L. Computer organization and design RISC-V edition: the hardware
  software interface. 2nd ed. Morgan Kaufmann/Elsevier, 2021.
- RISC-V International. The RISC-V unprivileged ISA, version 20260120.
- RISC-V International. RISC-V ELF psABI, "RISC-V Calling Conventions".
- RARS 1.6, the RISC-V Assembler and Runtime Simulator.

See the [computer organization references](../../docs/references/computer-organization.md).
