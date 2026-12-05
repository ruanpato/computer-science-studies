**English** · [Português](README.pt-BR.md)

# URI Online Judge solutions in C

27 solutions in C to problems of the URI Online Judge, now beecrowd, written while training for programming
contests. Each file is named after the number of its problem, and a script builds every solution and runs it
on the inputs kept next to it.

| | |
|---|---|
| Area | [Competitive programming](../../README.md) |
| Language and tools | C11; GCC, Make, clang-format and Valgrind |
| Runs in | `c-cpp` |

## What it asks

A problem of an online judge describes a task, the format of its input and the exact format of its output. The
judge runs a solution on inputs it keeps hidden and accepts it when every output is the expected one, byte for
byte. The text of each problem is on the site of the judge, linked from its number in the table below.

- Read the input in the format the problem gives, which may be one case, a count of cases or cases up to the
  end of the input.
- Print exactly what the problem asks for, with its words, its spaces and its number of decimal places.
- Answer within the time limit of the judge.

### Files

- `<problem>.c`: the solution of the problem with that number. Two names add a word after the number:
  `1050DDD.c` and `1052Month.c`.
- `in/<problem>in<n>`: an input of the problem, numbered from 0.
- `out/<problem>out<n>`: the output recorded for the input with the same number. A problem that reads nothing
  has an output and no input.
- `known-warnings.txt` and `known-memory-errors.txt`: the files allowed to build with warnings and the
  problems allowed to fail under Valgrind; both are empty.

The number is the one the judge gives the problem, so the same problem has the same number in every language
of the [URI Online Judge works](../README.md) and in the [technique index](../../techniques/README.md).

### The problems

The name is the one written in the comment of the solution, and was not checked against the site of the judge;
"What the solution does" is read from the code. The last two columns count the inputs and the recorded
outputs.

| Problem | File | Name | What the solution does | Technique | Inputs | Outputs |
|---|---|---|---|---|---|---|
| [1024](https://judge.beecrowd.com/en/problems/view/1024) | [`1024.c`](1024.c) |  | encodes each line in three passes: shift the letters by 3, reverse, move the second half back by 1 | [Strings](../../techniques/README.md#strings) | 1 | 1 |
| [1050](https://judge.beecrowd.com/en/problems/view/1050) | [`1050DDD.c`](1050DDD.c) | DDD | the city of a Brazilian area code, from a list of eight | [Ad hoc: conditions and loops](../../techniques/README.md#ad-hoc-conditions-and-loops) | 1 | 1 |
| [1052](https://judge.beecrowd.com/en/problems/view/1052) | [`1052Month.c`](1052Month.c) | Month | the name of a month from its number | [Ad hoc: conditions and loops](../../techniques/README.md#ad-hoc-conditions-and-loops) | 1 | 1 |
| [1059](https://judge.beecrowd.com/en/problems/view/1059) | [`1059.c`](1059.c) | Even Numbers | the even numbers from 2 to 100; reads nothing | [Ad hoc: conditions and loops](../../techniques/README.md#ad-hoc-conditions-and-loops) | 0 | 1 |
| [1064](https://judge.beecrowd.com/en/problems/view/1064) | [`1064.c`](1064.c) | Positives and Average | counts the positive numbers among six and averages them | [Ad hoc: conditions and loops](../../techniques/README.md#ad-hoc-conditions-and-loops) | 1 | 1 |
| [1065](https://judge.beecrowd.com/en/problems/view/1065) | [`1065.c`](1065.c) | Even Between Five Numbers | counts the even numbers among five | [Ad hoc: conditions and loops](../../techniques/README.md#ad-hoc-conditions-and-loops) | 1 | 1 |
| [1067](https://judge.beecrowd.com/en/problems/view/1067) | [`1067.c`](1067.c) | Odd Numbers | the odd numbers from 1 to $N$ | [Ad hoc: conditions and loops](../../techniques/README.md#ad-hoc-conditions-and-loops) | 1 | 1 |
| [1078](https://judge.beecrowd.com/en/problems/view/1078) | [`1078.c`](1078.c) | Multiplication Table | the multiplication table of $N$, from 1 to 10 | [Ad hoc: conditions and loops](../../techniques/README.md#ad-hoc-conditions-and-loops) | 1 | 1 |
| [1115](https://judge.beecrowd.com/en/problems/view/1115) | [`1115.c`](1115.c) | S Sequence | adds $1/1 + 1/2 + \dots + 1/100$; reads nothing | [Mathematics: sequences, formulas and counting](../../techniques/README.md#mathematics-sequences-formulas-and-counting) | 0 | 1 |
| [1145](https://judge.beecrowd.com/en/problems/view/1145) | [`1145.c`](1145.c) | Logical Sequence 2 | the numbers from 1 to $N$, $K$ per line | [Ad hoc: conditions and loops](../../techniques/README.md#ad-hoc-conditions-and-loops) | 1 | 1 |
| [1150](https://judge.beecrowd.com/en/problems/view/1150) | [`1150.c`](1150.c) | Exceeding Z | how many integers, from $X$ on, it takes for the sum to pass $Z$ | [Ad hoc: conditions and loops](../../techniques/README.md#ad-hoc-conditions-and-loops) | 1 | 1 |
| [1151](https://judge.beecrowd.com/en/problems/view/1151) | [`1151.c`](1151.c) | Easy Fibonacci | the first $N$ Fibonacci numbers | [Mathematics: sequences, formulas and counting](../../techniques/README.md#mathematics-sequences-formulas-and-counting) | 1 | 1 |
| [1153](https://judge.beecrowd.com/en/problems/view/1153) | [`1153.c`](1153.c) | Simple Factorial | the factorial of $N$ | [Mathematics: sequences, formulas and counting](../../techniques/README.md#mathematics-sequences-formulas-and-counting) | 1 | 1 |
| [1165](https://judge.beecrowd.com/en/problems/view/1165) | [`1165.c`](1165.c) | Prime Number | whether each number is prime, by counting its divisors | [Number theory](../../techniques/README.md#number-theory) | 1 | 1 |
| [1234](https://judge.beecrowd.com/en/problems/view/1234) | [`1234.c`](1234.c) |  | alternates upper and lower case, letter by letter, in each line | [Strings](../../techniques/README.md#strings) | 1 | 1 |
| [1235](https://judge.beecrowd.com/en/problems/view/1235) | [`1235.c`](1235.c) |  | reverses each half of each line | [Strings](../../techniques/README.md#strings) | 1 | 1 |
| [1238](https://judge.beecrowd.com/en/problems/view/1238) | [`1238.c`](1238.c) |  | interleaves the characters of two strings | [Strings](../../techniques/README.md#strings) | 1 | 1 |
| [1239](https://judge.beecrowd.com/en/problems/view/1239) | [`1239.c`](1239.c) |  | turns pairs of `_` and `*` into the HTML tags `<i>` and `<b>` | [Strings](../../techniques/README.md#strings) | 3 | 3 |
| [1241](https://judge.beecrowd.com/en/problems/view/1241) | [`1241.c`](1241.c) |  | whether the second number is a suffix of the first | [Strings](../../techniques/README.md#strings) | 2 | 2 |
| [1272](https://judge.beecrowd.com/en/problems/view/1272) | [`1272.c`](1272.c) |  | the first letter of each word of a line | [Strings](../../techniques/README.md#strings) | 3 | 3 |
| [1437](https://judge.beecrowd.com/en/problems/view/1437) | [`1437.c`](1437.c) |  | the direction after a sequence of turns to the right and to the left, starting north | [Simulation](../../techniques/README.md#simulation) | 3 | 3 |
| [1930](https://judge.beecrowd.com/en/problems/view/1930) | [`1930.c`](1930.c) |  | adds four numbers and subtracts 3 | [Input, output and arithmetic](../../techniques/README.md#input-output-and-arithmetic) | 3 | 3 |
| [1987](https://judge.beecrowd.com/en/problems/view/1987) | [`1987.c`](1987.c) |  | the sum of the digits of a number and whether it is a multiple of 3 | [Number theory](../../techniques/README.md#number-theory) | 1 | 1 |
| [2242](https://judge.beecrowd.com/en/problems/view/2242) | [`2242.c`](2242.c) |  | whether the vowels of a word read the same in both directions | [Strings](../../techniques/README.md#strings) | 4 | 4 |
| [2252](https://judge.beecrowd.com/en/problems/view/2252) | [`2252.c`](2252.c) |  | the positions of the $N$ largest of ten numbers, from the largest | [Sorting and selection](../../techniques/README.md#sorting-and-selection) | 4 | 4 |
| [2766](https://judge.beecrowd.com/en/problems/view/2766) | [`2766.c`](2766.c) |  | the 3rd, 7th and 9th of ten names | [Ad hoc: conditions and loops](../../techniques/README.md#ad-hoc-conditions-and-loops) | 1 | 1 |
| [2808](https://judge.beecrowd.com/en/problems/view/2808) | [`2808.c`](2808.c) |  | whether a move from one square of a chessboard to another is a knight's move | [Geometry](../../techniques/README.md#geometry) | 2 | 2 |

- 1115 adds $1/1 + 1/2 + \dots + 1/100$; the number in its file name was not checked against the judge.
- 1153 also prints each factor before the factorial.
- `in/1120in0` and `in/2004in0` are inputs of problems that have no solution in this folder; the check lists
  them as notes.

What a solution prints is the output format its problem asks for, so the words it prints stay in Portuguese
where the problem is in Portuguese; the names in the code are in English.

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run competitive-programming/uri-online-judge/c test     # build every solution and run it on its inputs
./run competitive-programming/uri-online-judge/c shell    # open a shell in the same image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments.

### Natively

In this folder:

| System | Requirements | Build and run |
|---|---|---|
| Linux | `gcc`, `make` and `valgrind` from the package manager | `make test` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) and GNU coreutils, for `timeout`; Valgrind does not run on recent macOS, and the test skips it when it is missing | `make test` |
| Windows | WSL, with the Linux requirements | `make test` |

One solution with one of its inputs: `make build/2808 && build/2808 < in/2808in0`.

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

### Example

With inputs written for this README, in this folder:

```text
$ make -s build/2808 build/1987
$ printf 'a1 b3\n' | build/2808
VALIDO
$ printf 'c3 c5\n' | build/2808
INVALIDO
$ printf '4 1236\n3 1001\n' | build/1987
12 sim
2 nao
```

## Concepts

The solutions use a few ideas again and again: reading the input in the shape the problem gives it, printing
numbers with a fixed number of decimal places, splitting an amount with integer division and the remainder,
and testing a solution on inputs of one's own before sending it. The [technique
index](../../techniques/README.md) groups the solutions by technique.

The full explanation is in [Solving judge problems](../../notes/judge-problems.md).

## Tests

[`../check-solutions.sh`](../check-solutions.sh) builds each solution and runs it on every input of its
problem. A case with a recorded output passes when the solution prints that output; a case with no recorded
output passes when the solution ends without an error. When Valgrind is installed, each case also runs under
it with the leak check. The script prints one line per solution and a summary:

```text
== c
ok      1024.c: built; ran on 1 input, 1 recorded output matched
ok      1050DDD.c: built; ran on 1 input, 1 recorded output matched
...
ok      2808.c: built; ran on 2 inputs, 2 recorded outputs matched
note    in/1120in0: an input of problem 1120, which has no solution here
note    in/2004in0: an input of problem 2004, which has no solution here
c: 27 of 27 solutions built, 27 ran on 43 cases, 0 failed.
```

A line that starts with `FAILED` names the solution and the case, and shows the difference between the
recorded output and what the solution printed; a line that starts with `note` is an input with no solution
here.

```sh
./run competitive-programming/uri-online-judge/c test
```

## Limitations

- The recorded outputs describe what each solution prints today; they were not checked against the judge.
- The links point to the pages of the problems on beecrowd; they were written from the number of each problem
  and not opened one by one.
- Most solutions read with `scanf` and do not check what it returns, so an input in another format than the
  problem's gives results that make no sense.

## References

- SKIENA, Steven S.; REVILLA, Miguel A. Programming challenges: the programming contest training manual. New
  York: Springer, 2003. See the [competitive programming
  references](../../../docs/references/competitive-programming.md).
