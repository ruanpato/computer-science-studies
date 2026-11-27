**English** · [Português](README.pt-BR.md)

# DBMS simulator

The first file of a DBMS simulator in C, from 2019: it includes the standard headers for input and output,
strings and memory, and its `main` returns 0. Nothing else of the simulator is in the repository.

| | |
|---|---|
| Area | [Databases](../README.md) |
| Language and tools | C11, GCC and clang-format |
| Runs in | `c-cpp` |

## What it asks

The repository does not say what the simulator was meant to do: the file holds only its start.

## Contents

| File | What it holds |
|---|---|
| [dbms.c](dbms.c) | the includes of `stdio.h`, `string.h` and `stdlib.h`, and an empty `main` |

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run databases/dbms-simulator test     # build it, check its format and run it
./run databases/dbms-simulator run      # build it and run it
```

On Windows PowerShell, use `.\run.ps1` with the same arguments.

### Natively

In this folder:

| System | Requirements | Build and run |
|---|---|---|
| Linux | `gcc` from the package manager | `mkdir -p build && gcc -std=c11 -Wall -Wextra -Wpedantic -o build/dbms dbms.c && build/dbms` |
| macOS | the Xcode Command Line Tools (`xcode-select --install`) | the same |
| Windows | WSL, with the Linux requirements | the same |

These commands were checked inside the container, and not on macOS or Windows.

### Example

```text
$ ./run databases/dbms-simulator test
== databases/dbms-simulator: build
== databases/dbms-simulator: test
ok      dbms.c follows .clang-format
ok      build/dbms ran and exited with 0
```

## Concepts

The file uses no idea of databases yet. The concepts of the area are in
[DDL, triggers and PL/pgSQL](../notes/ddl-triggers-and-plpgsql.md).

## Tests

```sh
./run databases/dbms-simulator test
```

The test checks that `dbms.c` follows the [.clang-format](../../.clang-format) of the repository, that it
builds with `-Wall -Wextra -Wpedantic` and that the program exits with 0.

## Limitations

- The program does nothing: `main` returns as soon as it starts.
