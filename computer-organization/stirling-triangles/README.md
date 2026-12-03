**English** · [Português](README.pt-BR.md)

# Stirling number triangles

Programs that print the triangles of the Stirling numbers of the first and of the second kind, in RISC-V
assembly for the RARS simulator and in C. The numbers are unsigned 64-bit integers, computed by a recursion
that keeps its frames on the stack, by the same recursion with its results remembered, and by loops. For the
same input, the assembly and the C print the same bytes.

| | |
|---|---|
| Area | [Computer organization](../README.md) |
| Language and tools | RISC-V assembly (RV32IM), RARS 1.6; C11 for [the other version](c-version/README.md) |
| Runs in | `riscv`; the C version in `c-cpp` |

The programs use the M extension, for `mul`, `mulhu`, `divu` and `remu`; the compiler of this repository also
generates code for RV32IM ([back end](../../compilers/back-end/README.md)), and
[one of its works](../../compilers/tatu-language/README.md#compiled-and-written-by-hand) measures its Stirling numbers
against `lib/words.s`.

## What it asks

Both kinds count ways of splitting $n$ different things into $k$ groups, none of them empty:

- $S(n, k)$, the second kind, when the groups are plain: five odd socks in two equal drawers, 15 ways;
- $c(n, k)$, the first kind without signs, when each group is a cycle: five capybaras at two round tables, 50
  ways.

Each number comes from two of the row above it. For $n \ge 1$ and $k \ge 1$,

```math
S(n, k) = k\,S(n-1, k) + S(n-1, k-1), \qquad c(n, k) = (n-1)\,c(n-1, k) + c(n-1, k-1),
```

with $S(0, 0) = c(0, 0) = 1$ and 0 whenever only one of $n$ and $k$ is 0. The work asks for:

- both triangles in C, by recursion and by loops;
- both triangles in RISC-V assembly, with recursive routines that follow the calling convention and keep on
  the stack what they need after a call;
- results of 64 bits without a sign, and input that is checked before it is used;
- the same text from both programs, and a script that runs them and compares the two for several sizes.

## Contents

| File | What it holds |
|---|---|
| [lib/recursive.s](lib/recursive.s) | `stirling1` and `stirling2`, the recurrences in 64 bits, and the count of calls |
| [lib/table.s](lib/table.s) | the table of a triangle, `stirling_memo`, `fill_iterative` and `fill_triangle`, which picks the method |
| [lib/wide.s](lib/wide.s) | 64-bit numbers in pairs of registers: `mul_add` and `format_grouped` |
| [lib/words.s](lib/words.s) | `stirling1_word` and `stirling2_word`, the same recurrences in 32 bits and nothing else |
| [lib/output.s](lib/output.s) | `print_triangle`, with aligned columns |
| [programs/](programs/) | `triangle`, which asks for the kind, the method and the rows; `words`, which prints the values alone |
| [run-program.sh](run-program.sh) | runs one program with the routines of `lib/` |
| [traces.sh](traces.sh) | records memory traces and the table of counts |
| [compare.sh](compare.sh) | runs the C and the assembly programs and compares them line by line |
| [demo.sh](demo.sh) | the scripted session |
| [tests/](tests/) | `cases.txt`, the inputs and expected outputs, the published rows, `unit_tests.s` and the scripts |
| [c-version/](c-version/README.md) | the same programs in C, a work of its own |

The numbers of the input are read and checked by `read_int_between`, of the
[RISC-V assembly exercises](../riscv/README.md) ([lib/io.s](../riscv/lib/io.s)).

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run computer-organization/stirling-triangles test         # unit tests, every recorded case and the counts
./run computer-organization/stirling-triangles run          # the triangle, reading the input from the keyboard
./run computer-organization/stirling-triangles run words    # the values alone, one per line
./run computer-organization/stirling-triangles demo         # play a scripted session, without input
./run computer-organization/stirling-triangles shell        # open a shell in the riscv image
sh computer-organization/stirling-triangles/compare.sh      # the C and the assembly, compared line by line
```

On Windows PowerShell, use `.\run.ps1` with the same arguments; `compare.sh` needs a POSIX shell, such as Git
Bash or WSL. The input has one integer per line: the kind, the method and the rows for `triangle`, the kind
and the rows for `words`.

### Natively

RARS is a Java program: install a Java runtime and download `rars1_6.jar` from the
[RARS releases](https://github.com/TheThirdOne/rars/releases/tag/v1.6). Then, in this folder, list the program
first and the routines after it:

| System | Requirements | Run |
|---|---|---|
| Linux | a Java runtime from the package manager | `java -jar rars1_6.jar nc programs/triangle.s lib/output.s lib/recursive.s lib/table.s lib/wide.s lib/words.s ../riscv/lib/io.s` |
| macOS | a Java runtime | the Linux command |
| Windows | a Java runtime | the Linux command, in PowerShell or in the command prompt |

`nc` leaves out the copyright line that RARS prints first. The commands were checked inside the container, and
not natively on any system.

### In the window of RARS

`java -jar rars1_6.jar`, without arguments, opens the window, where a program runs step by step with the
registers and the stack in view. Open the program and the six files of the command above, tick *Settings →
Assemble all files currently open* and *Initialize Program Counter to global 'main' if defined*, and assemble
with the program in front. The names of the settings were read in the jar; the window was not opened for this
work.

[Ripes](https://github.com/mortbopet/Ripes) draws the datapath of the processor, but the
[list of system calls](https://github.com/mortbopet/Ripes/blob/master/docs/ecalls.md) of its version 2.0 has
none that reads an integer, so the programs do not run there as they are. The routines of `lib/` use only
calls of that list: 1, 4 and 11. The programs were not run in Ripes.

### Example

```text
$ printf '1\n2\n6\n' | ./run computer-organization/stirling-triangles run
Kind: 1 (first) or 2 (second)
Method: 1 (recursive), 2 (memoised) or 3 (iterative)
Rows: 1 to 21

Stirling numbers of the first kind, memoised: row n holds k = 1 to n
 1 |   1
 2 |   1   1
 3 |   2   3   1
 4 |   6  11   6  1
 5 |  24  50  35 10  1
 6 | 120 274 225 85 15 1
Recursive calls: 51

$ printf '1\n3\n22\n' | ./run computer-organization/stirling-triangles run
Kind: 1 (first) or 2 (second)
Method: 1 (recursive), 2 (memoised) or 3 (iterative)
Rows: 1 to 21
Expected a number from 1 to 21, got 22.
```

The second run ends with exit status 1.

## Concepts

- **Recursion on the stack.** `stirling1` and `stirling2` call themselves twice. Between the calls, $n - 1$,
  $k$ and the first result wait in `s` registers, whose old values are in the frame of the call. A value takes
  $2\binom{n}{k} - 1$ calls, but at most $n - 1$ frames are on the stack at a time.
- **Memoisation.** A triangle of $N$ rows has $N(N+1)/2$ values. With a table, each is computed once, and the
  whole triangle takes $N(3N-1)/2$ calls instead of $2^{N+2} - 4 - 2N - N(N+1)/2$.
- **64 bits in two registers.** The low word is in the lower register of the pair. The product takes `mul`
  and `mulhu`, and the carry of a sum is found with `sltu`.
- **Decimal text of a 64-bit number.** Each digit is the remainder of a division by 10, done in three pieces
  that fit the 32 bits of `divu`.

The full explanation is in
[Stirling numbers: recursion and 64-bit integers](../notes/stirling-recursion-and-wide-integers.md), after
[RISC-V: memory access, recursion and the stack](../notes/riscv-memory-and-recursion.md).

## Tests

`tests/run-tests.sh` runs everything in RARS, without its window, and compares with `tests/expected/`:

- `unit-tests`: `tests/unit_tests.s` calls the routines of `lib/` on fixed cases: products and sums that
  carry, texts from 0 to $2^{64} - 1$, rows 0 to 6 of both kinds, the number of calls against the two formulas,
  and the tables of the three methods, up to 21 and 26 rows. Every call goes through `call_checked`, which also
  fails a group when a routine does not give back `s0` to `s11` and `sp`;
- one check per line of [`tests/cases.txt`](tests/cases.txt), which names the case and says in one sentence
  what it demonstrates: the program reads `tests/input/<case>.in`, and its output, with the exit status when it
  is not 0, must equal `tests/expected/<case>.txt`. The C programs are checked against the same files;
- `known-rows`: the first six rows that each program and method printed are the published ones, in
  [`tests/known-rows.txt`](tests/known-rows.txt);
- `methods`: the three methods print the same numbers;
- `counts`: the table that `traces.sh` takes from the memory traces.

`compare.sh` runs the tests of the C programs and these, each in its own container, and then compares what the
two printed just now for every case. It ends with a line such as
`20 cases print the same 461 lines, 0 differ.`, or with the differences and exit status 1.

`sh tests/run-tests.sh --record`, in the shell of the image, writes the expected files again after a change
that is meant. A failure prints the diff under the name of the check.

## Limitations

- The triangles stop at 21 rows of the first kind and 26 of the second, the last that fit in 64 bits without a
  sign. The plain recursion stops at 16 rows, which take 261972 calls. The rows after them are in
  [discrete mathematics](../../mathematics-for-computing/discrete-mathematics/README.md), in Python, with the closed forms.
- `words` stops at 13 and 15 rows, the last that fit in a signed word.
- A number is read with the system call ReadInt, which wants one integer per line; anything else stops RARS
  with a runtime error, and the program prints no message of its own.
- The first kind is printed without signs; $(-1)^{n-k}$ gives the sign of the other definition.
- `fill_triangle` expects a table of zeros, as it is when a program starts. A program that fills it twice has
  to clear it in between, as the unit tests do.
- RARS starts `sp` at `0x7fffeffc`, which is not a multiple of 16; the frames keep their sizes multiples of 16
  anyway.
- Wide triangles have long lines: the last of the 26 rows of the second kind has 480 characters.
- `compare.sh` runs on the host, because no image has both a C compiler and RARS; in a container, each version
  is compared with the same expected files instead.

## Beyond the assignment

- **A memoised version and one with loops, in assembly too.** Ask `triangle` for method 2 or 3: the numbers are
  the same, and the last line says how many calls it took.
- **Instructions and stack per size.** `traces.sh`, which the tests and the demo run, takes this table from the
  memory traces. The instructions include reading the input and printing:

  | Program | Rows | Instructions | Data reads | Data writes | Stack bytes | Calls |
  |---|---:|---:|---:|---:|---:|---:|
  | `triangle`, recursive | 4 | 2322 | 394 | 184 | 128 | 42 |
  | `triangle`, recursive | 8 | 30816 | 3750 | 3521 | 256 | 968 |
  | `triangle`, recursive | 12 | 455278 | 57604 | 57363 | 384 | 16278 |
  | `triangle`, memoised | 4 | 2120 | 401 | 180 | 128 | 22 |
  | `triangle`, memoised | 8 | 8972 | 1173 | 861 | 256 | 92 |
  | `triangle`, memoised | 12 | 22544 | 2619 | 2159 | 384 | 210 |
  | `triangle`, iterative | 4 | 1398 | 314 | 65 | 32 | 0 |
  | `triangle`, iterative | 8 | 5182 | 598 | 226 | 32 | 0 |
  | `triangle`, iterative | 12 | 13286 | 1140 | 588 | 32 | 0 |
  | `words` | 4 | 619 | 64 | 64 | 48 | not counted |
  | `words` | 8 | 12939 | 1864 | 1864 | 112 | not counted |
  | `words` | 12 | 215867 | 32400 | 32400 | 176 | not counted |

  All of them are of the second kind. "Stack bytes" is how far below its first value `sp` went, in frames of 16
  bytes: $32(N-1)$ for the recursion in 64 bits, and 32 more of `fill_triangle`; $16(N-1)$ for `words`.
- **Memory traces for the cache simulator.** The traces stay in `build/traces/`, in the format that the
  [cache simulator](../cache-simulator/README.md) replays:
  `./run computer-organization/cache-simulator run run ../stirling-triangles/build/traces/words-second-8.trace`.
- **Cycles in a pipeline.** The [pipeline simulator](../pipeline-simulator/README.md) runs `words` and `triangle`, and
  next to them the same numbers compiled from Tatu: `./run computer-organization/pipeline-simulator run forwarding stirling-words tatu-stirling-second`.
- **A form to compare with a compiler.** `words` has the recursion alone: 32-bit integers, 27 instructions per
  routine, no count of calls, and one value per line. A program in any language that prints one number per line
  can be compared with it: its output with `tests/expected/words.first.txt` and `words.second.txt` (8 rows), and
  its cost with the traces `words-<kind>-<rows>.trace`, for 4, 8 and 12 rows.
- **Commas.** Numbers of up to 20 digits are printed in groups of three digits.
- **A scripted demo**, `./run computer-organization/stirling-triangles demo`, with odd socks and capybaras. It
  stops if a step ends otherwise than expected. `--no-color` or `NO_COLOR` turns off its colours.

## References

- GRAHAM, Ronald L.; KNUTH, Donald E.; PATASHNIK, Oren. Concrete mathematics: a foundation for computer
  science. 2nd ed. Reading: Addison-Wesley, 1994.
- PATTERSON, David A.; HENNESSY, John L. Computer organization and design RISC-V edition: the hardware
  software interface. 2nd ed. Morgan Kaufmann/Elsevier, 2021.
- RISC-V International. The RISC-V unprivileged ISA, version 20260120.
- RISC-V International. RISC-V ELF psABI, "RISC-V Calling Conventions".
- RARS 1.6, the RISC-V Assembler and Runtime Simulator.
- OEIS Foundation. The On-Line Encyclopedia of Integer Sequences, A132393 and A008277.

See the [computer organization references](../../docs/references/computer-organization.md).
