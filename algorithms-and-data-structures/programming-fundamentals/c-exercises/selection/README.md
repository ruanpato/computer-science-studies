**English** · [Português](README.pt-BR.md)

# Selection

Three programs that choose what to print with `if` and `else`: the difference of two numbers, the parity and
sign of one, and the larger of two.

| | |
|---|---|
| Area | [Programming fundamentals](../../README.md) |
| Language and tools | C11; GCC and Make |
| Runs in | `c-cpp` |

## What it asks

| File | What it asks |
|---|---|
| `absolute_difference.c` | Reads two integers and prints the larger minus the smaller. |
| `parity_and_sign.c` | Reads an integer and says whether it is even or odd, and positive or negative. |
| `larger_of_two.c` | Reads two integers and prints the larger, or says that they are equal. |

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
| Linux | `gcc` and `make` from the package manager | `make build/c-exercises/selection/absolute_difference && build/c-exercises/selection/absolute_difference` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make build/c-exercises/selection/absolute_difference && build/c-exercises/selection/absolute_difference` |
| Windows | WSL, with the Linux requirements | `make build/c-exercises/selection/absolute_difference && build/c-exercises/selection/absolute_difference` |

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

### Examples

Each command builds the program and runs it on a sample input, in the folder of the area. `head`, `tail` and
`cut` only shorten long outputs.

`absolute_difference.c`:

```text
$ make -s build/c-exercises/selection/absolute_difference && echo "3 10" | build/c-exercises/selection/absolute_difference
7
```

`parity_and_sign.c`:

```text
$ make -s build/c-exercises/selection/parity_and_sign && echo "-7" | build/c-exercises/selection/parity_and_sign
Odd number and negative
```

`larger_of_two.c`:

```text
$ make -s build/c-exercises/selection/larger_of_two && echo "4 9" | build/c-exercises/selection/larger_of_two
9 is the larger number
```

## Concepts

- **Chains of conditions.** `if`, `else if` and `else` test the conditions in order and run the first branch
  whose condition holds:

  ```c
  if (a == b) {
      printf("Equal numbers\n");
  } else if (a > b) {
      printf("%d is the larger number\n", a);
  } else {
      printf("%d is the larger number\n", b);
  }
  ```

- **Independent tests.** `parity_and_sign.c` runs two separate `if`s, one for the parity and one for the sign,
  and prints one part of the sentence in each.

## Tests

Each program has its recorded output in `tests/c-exercises/selection/<file>.expected`, and the ones that read
input have it in `tests/c-exercises/selection/<file>.in`. `make test` runs every program of the area on its
input, compares the output and runs the C and C++ programs under Valgrind; the [README of the
area](../../README.md#how-to-run) describes it.

```sh
./run algorithms-and-data-structures/programming-fundamentals test
```

## Limitations

- `parity_and_sign.c` says that 0 is negative.
- The programs read with `scanf` and do not check what it returns, so an input that is not a number gives
  results that make no sense.
