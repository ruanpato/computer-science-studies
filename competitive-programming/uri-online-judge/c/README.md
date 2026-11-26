**English** · [Português](README.pt-BR.md)

# URI Online Judge solutions in C

Solutions in C to problems of the URI Online Judge, now beecrowd, written while training for programming
contests. Each file is named after the number of its problem.

| | |
|---|---|
| Area | Competitive programming |
| Language and tools | C11; GCC, Make, clang-format and Valgrind |
| Runs in | `c-cpp` |

## Layout

- `<problem>.c`: the solution; a few names add a word after the number (`1050DDD.c`, `1052Month.c`).
- `in/<problem>in<n>`: an input for the solution, numbered from 0.
- `out/<problem>out<n>`: the output the solution prints for the input with the same number.
- `known-warnings.txt` and `known-memory-errors.txt`: files allowed to build with warnings, and problems
  allowed to fail under Valgrind; both are empty.

## The solutions of 2016

| Problem | Name | Language | Input and output recorded | Notes |
|---|---|---|---|---|
| 1050 | DDD | C | yes | |
| 1052 | Month | C | yes | |
| 1059 | Even Numbers | C | yes (no input) | |
| 1064 | Positives and Average | C | yes | |
| 1065 | Even Between Five Numbers | C | yes | |
| 1067 | Odd Numbers | C | yes | |
| 1078 | Multiplication Table | C | yes | |
| 1115 | S Sequence | C | yes (no input) | the program adds 1/1 + 1/2 + ... + 1/100; the number in the file name was not checked against the judge |
| 1145 | Logical Sequence 2 | C | yes | |
| 1150 | Exceeding Z | C | yes | |
| 1151 | Easy Fibonacci | C | yes | |
| 1153 | Simple Factorial | C | yes | it also prints each factor before the factorial |
| 1165 | Prime Number | C | yes | |

The names are the ones written in the comments of the solutions (and in the file names of 1050 and 1052).
They were not checked against the site of the judge.

The folder also holds the later solutions 1024, 1234, 1235, 1238, 1239, 1241, 1272, 1437, 1930, 1987, 2242,
2252, 2766 and 2808, each with at least one input and its recorded output. `in/1120in0` and `in/2004in0` are
inputs of problems that have no solution in this folder.

What a solution prints is the output format its problem asks for, so the words it prints, such as
`valores pares` or `VALIDO`, stay in Portuguese where the problem is in Portuguese; the names in the code
are in English.

## How to run

`make` builds every solution into `build/` with `-Wall -Wextra -Wpedantic` and stops on any warning, and
`make test` also runs each solution that has a recorded output, compares what it prints with that output
and, when Valgrind is installed, runs it under Valgrind with the leak check.

In a container, from the root of the repository:

```sh
./run competitive-programming/uri-online-judge/c test
```

Natively, in this folder, with GCC (or Clang) and Make installed:

| System | Requirements | Build and run |
|---|---|---|
| Linux | `gcc`, `make` and `valgrind` from the package manager | `make test` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) and GNU coreutils, for `timeout`; Valgrind does not run on recent macOS, and the test skips it when it is missing | `make test` |
| Windows | WSL, with the Linux requirements | `make test` |

One solution with its input: `make build/1064 && build/1064 < in/1064in0`.

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

## Limitations

- The recorded outputs describe what each solution prints today, including the extra lines of 1153; they
  were not checked against the judge.
- Most solutions read with `scanf` and do not check what it returns, so an input in another format than
  the problem's gives results that make no sense.
