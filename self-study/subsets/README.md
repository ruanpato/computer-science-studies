**English** · [Português](README.pt-BR.md)

# Subsets

A C program that reads a line, keeps the set of letters in it and prints every subset of that set, from the
empty set to the whole set, counting in binary. It also writes the subsets to a file named after the
letters. It shows the power set as the numbers from $0$ to $2^n - 1$.

| | |
|---|---|
| Area | [Self-study](../README.md) |
| Language and tools | C (GNU C11), GCC, Make, Valgrind (Memcheck), AddressSanitizer, clang-format |
| Runs in | `c-cpp` |

## What it asks

Given a line of text, list all the subsets of the letters that appear in it.

- read one line from standard input and print its length;
- keep each letter once, in either case, in alphabetical order, and print that set;
- print every subset of the set, one per line, and write the same lines to `<letters>.txt` in the folder
  where the program runs.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run self-study/subsets test                        # build, check the format and run the checks
echo "Ana Banana" | ./run self-study/subsets run     # run the program on one line
./run self-study/subsets shell                       # open a shell in the c-cpp image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The program writes its file, `ABN.txt` for
"Ana Banana", into `self-study/subsets/`; `./run self-study/subsets clean` removes `build/`, not that file.

### Natively

In this folder:

| System | Requirements | Build and run |
|---|---|---|
| Linux | `gcc` and `make` from the package manager; `valgrind` and `clang-format` for the tests | `make && echo "Ana Banana" \| build/subsets`, and `make test` |
| macOS | the Xcode Command Line Tools (`xcode-select --install`) | `make && echo "Ana Banana" \| build/subsets` |
| Windows | WSL, with the Linux requirements | the Linux commands |

The commands were checked on Linux, inside the container, and not on macOS or Windows.

### Example

```text
$ echo "Gato" | build/subsets
4
Letters: { A G O T }
AGOT.txt
{ }
{A}
{G}
{AG}
{O}
{AO}
{GO}
{AGO}
{T}
{AT}
{GT}
{AGT}
{OT}
{AOT}
{GOT}
{AGOT}
```

The first line is the length of the line read, the third the name of the file written.

## Concepts

- **The power set.** A set of $n$ elements has $2^n$ subsets, and each one matches an $n$-bit number whose
  bit $j$ says whether element $j$ is in it. The program counts from 1 to $2^n - 1$ and, for each number,
  takes the letters whose bits are set; the empty set is printed first.
- **A set from a line.** An array of 26 flags marks the letters that appear, in either case; writing the
  flagged letters in order gives the set without repeats.
- **Cost.** $\Theta(n \cdot 2^n)$ time, and an output of the same size: the 26 letters give 67108864 lines.

The full explanation, with a worked example, is in
[subsets, sequences and fair shares](../notes/subsets-sequences-and-shares.md#the-subsets-of-a-set-counted-in-binary).

## Tests

`tests/run-tests.sh`, which `make test` runs, compares with `tests/expected/`:

- `build`: the build with `gcc -std=gnu11 -Wall -Wextra -Wpedantic` prints no warning;
- `format`: `subsets.c` follows the [.clang-format](../../.clang-format) of the repository;
- `memcheck`: under Memcheck, the subsets of "Ana Banana" read only memory that was written;
- `long-line`: a line of 12000 letters stays inside the buffer of the line, under AddressSanitizer;
- `all-letters`: the 26 letters and the name of their file fit in their buffers, under AddressSanitizer;
- `ana-banana`, `empty-line` and `gato`: for each line in `tests/cases/`, what the program prints, its exit
  status and the name and content of the file it writes, in an empty folder.

```sh
./run self-study/subsets test
```

A failed check prints the difference between the expected file and what the program printed.

## Limitations

- Only the letters A to Z count: accented letters, digits and spaces are skipped.
- The line is read up to 11233 characters; the rest of a longer line is ignored.
- With $n$ letters the program prints $2^n$ lines and writes them again to the file: for the 26 letters,
  67108864 lines and about 1.07 GB each time.
- The file is written in the folder where the program runs, and a line with no letter writes a file named
  `.txt`.
- The function that lists the subsets is named `permutations`, although it lists subsets.

## References

- KNUTH, D. E. The Art of Computer Programming, Volume 4A: Combinatorial Algorithms, Part 1. Addison-Wesley,
  2011.
- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier,
  2012.

Where and when each entry was checked is in the [self-study references](../../docs/references/self-study.md).
