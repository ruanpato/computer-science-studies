**English** · [Português](README.pt-BR.md)

# Memory-access traces

The traces that the [cache simulator](../README.md) replays, the format they share, and two RISC-V
programs whose runs in RARS were recorded as traces. Any program of this repository that runs in the
`riscv` image can be recorded the same way and replayed through the cache.

| | |
|---|---|
| Area | [Computer organization](../../README.md) |
| Language and tools | RV32I assembly, RARS 1.6 and `rars-trace` |
| Runs in | `riscv` |

## What it asks

A trace is the list of memory accesses of one run of a program, in order. It is what a cache sees:
the program, its data and its output do not matter, only which addresses are read, written or fetched.
This work fixes one plain-text format for traces and keeps the programs that produce the sample
traces of the simulator, so that the traces can be recorded again and checked.

### The format

One access per line:

```text
<kind> <address> [<size>]   # comment
```

| Field | What it holds |
|---|---|
| kind | `I` for an instruction fetch, `R` for a data read, `W` for a data write; upper or lower case |
| address | the byte address, in hexadecimal with `0x` or in decimal |
| size | the number of bytes accessed; optional, 4 by default |

Everything after `#` is a comment, and blank lines are skipped. A trace recorded by `rars-trace` writes
every field, with eight hexadecimal digits:

```text
I 0x00400000 4
R 0x10010000 4
W 0x10010400 4
R 0x10010400 1
```

`rars-trace` is part of the `riscv` image (see [containers/README.md](../../../containers/README.md)). It
runs a program in RARS and writes one line per access: the instruction fetches of the text segment,
the loads and stores, and the bytes that system calls read, such as the characters of a printed string.

## Contents

| File | What it holds |
|---|---|
| [programs/matrix_rows.s](programs/matrix_rows.s) | fills a 16 x 16 matrix of words with $i + j$ and adds it up, both row by row |
| [programs/matrix_columns.s](programs/matrix_columns.s) | the same work, column by column: each access is 64 bytes after the one before |
| `matrix-rows.trace`, `matrix-columns.trace` | the accesses of a run of each program, recorded by `rars-trace` |
| `snack-drawer.trace`, `ping-pong.trace` | small traces written by hand, with a comment on each access |
| [record.sh](record.sh) | records the traces of `programs/` again, or checks them with `--check` |
| `expected/` | what each program prints |

The matrix holds the pancakes served at the Sleepy Walrus diner, one row per table; both programs
print `pancakes = 3840`.

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run computer-organization/cache-simulator/traces test    # record every trace in build/ and compare
./run computer-organization/cache-simulator/traces shell   # a shell with rars and rars-trace
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. In the shell, `sh record.sh` writes the
traces again, and `rars-trace my.trace my_program.s` records any other program.

### Natively

`rars-trace` is a small Java class built against the RARS jar when the image is built; outside the
container, RARS runs a program but does not write a trace. With Java and `rars1_6.jar`:

| System | Requirements | Run a program |
|---|---|---|
| Linux | a Java runtime from the package manager | `java -jar rars1_6.jar nc programs/matrix_rows.s` |
| macOS | a Java runtime | `java -jar rars1_6.jar nc programs/matrix_rows.s` |
| Windows | a Java runtime | `java -jar rars1_6.jar nc programs/matrix_rows.s` |

The commands were checked inside the container, and not natively on any system.

### Example

```text
$ sh record.sh --check
ok      matrix-columns: 3262 accesses, prints pancakes = 3840
ok      matrix-rows: 3200 accesses, prints pancakes = 3840
```

## Concepts

- **Row-major order.** RARS, like C, stores a matrix row after row, so element $(i, j)$ of an
  $n \times n$ matrix of words is at $\text{base} + 4(i \cdot n + j)$. Walking by rows touches
  consecutive words; walking by columns jumps $4n$ bytes each time.
- **Locality in a trace.** The fetches of a loop repeat the same few addresses (temporal locality),
  and the row walk reads the four words of each 16-byte block one after another (spatial locality).

The full explanation is in [cache memory](../../notes/cache-memory.md).

## Tests

`record.sh --check` runs each program in RARS, compares what it prints with `expected/`, and compares
the trace it records with the one in this folder byte by byte. A program that changes, or a RARS that
records differently, makes the check fail.

```sh
./run computer-organization/cache-simulator/traces test
```

## Limitations

- RARS reports the bytes a system call reads one access at a time, so printing a string of 11
  characters adds 12 one-byte reads (the characters and the final zero) to the trace.
- The trace has no timing: it says in which order accesses happen, not when.
- `rars-trace` records one run with one input; another input gives another trace.

## References

- PATTERSON, David A.; HENNESSY, John L. Organização e projeto de computadores. 3. ed. Rio de Janeiro:
  Campus, 2005. See [computer organization references](../../../docs/references/computer-organization.md).
