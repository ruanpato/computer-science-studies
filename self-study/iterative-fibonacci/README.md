**English** · [Português](README.pt-BR.md)

# Iterative Fibonacci

A Python script that reads a count $n$ and prints the first $n$ Fibonacci numbers on one line. It builds
the sequence in a list, each new number the sum of the last two, and shows how iteration avoids the
repeated work of the recursive definition.

| | |
|---|---|
| Area | [Self-study](../README.md) |
| Language and tools | Python 3, ruff |
| Runs in | `python` |

## What it asks

Print the start of the Fibonacci sequence, $0, 1, 1, 2, 3, 5, \dots$, where each number after the first two
is the sum of the two before it.

- read an integer $n$ from standard input;
- print the first $n$ numbers of the sequence, separated by spaces.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run self-study/iterative-fibonacci test             # check the format, the lint and six counts
echo 10 | ./run self-study/iterative-fibonacci run    # print the first ten numbers
./run self-study/iterative-fibonacci shell            # open a shell in the python image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments.

### Natively

In this folder:

| System | Requirements | Run |
|---|---|---|
| Linux | Python 3 from the package manager; `ruff` for the tests | `echo 10 \| python3 iterative_fibonacci.py`, and `sh tests/run-tests.sh` |
| macOS | Python 3 from [python.org](https://www.python.org/downloads/) or Homebrew | `echo 10 \| python3 iterative_fibonacci.py` |
| Windows | Python 3 from [python.org](https://www.python.org/downloads/) | `echo 10 \| py iterative_fibonacci.py` |

The script uses only the standard library. The tests call the interpreter as `python`. The commands were
checked on Linux, inside the container, and not on macOS or Windows.

### Example

```text
$ echo 10 | python3 iterative_fibonacci.py
0 1 1 2 3 5 8 13 21 34
```

## Concepts

- **The recurrence.** $F_0 = 0$, $F_1 = 1$ and $F_n = F_{n-1} + F_{n-2}$. Followed literally by a recursive
  function, it computes the same numbers again and again, and the number of calls grows like $\varphi^n$.
- **Iteration.** The script keeps the numbers it already has in a list and appends the sum of the last two
  until the list has $n$ numbers: $n - 2$ additions and $\Theta(n)$ memory.

The full explanation, with the tree of calls and a worked example, is in
[subsets, sequences and fair shares](../notes/subsets-sequences-and-shares.md#a-sequence-defined-by-a-recurrence).

## Tests

`tests/run-tests.sh` compares with `tests/expected/`:

- `format` and `lint`: the script follows `ruff format` and passes `ruff check` with the settings of
  [ruff.toml](ruff.toml);
- `count-0`, `count-1`, `count-2`, `count-10`, `count-20` and `count-minus-3`: for each count in
  `tests/cases/`, the numbers printed and the exit status. Each line is shown with a `|` at its end, so that
  the space after the last number can be seen, and a last line says that the output does not end with a
  line break.

```sh
./run self-study/iterative-fibonacci test
```

A failed check prints the difference between the expected file and what the script printed.

## Limitations

- A count of 0 or less prints nothing, and a count of 1 prints only `0`.
- The line ends with a space and no line break.
- Input that is not an integer stops the script with a `ValueError`.
- The whole sequence stays in memory, although only the last two numbers are needed to go on.

## References

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier,
  2012.

Where and when it was checked is in the [self-study references](../../docs/references/self-study.md).
