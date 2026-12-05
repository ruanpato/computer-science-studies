**English** · [Português](README.pt-BR.md)

# URI Online Judge solutions in C++

22 solutions in C++ to problems of the URI Online Judge, now beecrowd, written while training for programming
contests. Each file is named after the number of its problem, and a script builds every solution and runs it
on the inputs kept next to it.

| | |
|---|---|
| Area | [Competitive programming](../../README.md) |
| Language and tools | C++17; GCC, Make, clang-format and Valgrind |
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

- `<problem>.cpp`: the solution of the problem with that number.
- `in/<problem>in<n>`: an input of the problem, numbered from 0.
- `out/<problem>out<n>`: the output recorded for the input with the same number. A problem that reads nothing
  has an output and no input.
- `known-warnings.txt` and `known-memory-errors.txt`: the files allowed to build with warnings and the
  problems allowed to fail under Valgrind; both are empty. `unfinished.txt` lists the problems whose solution
  is unfinished: 1022.

The number is the one the judge gives the problem, so the same problem has the same number in every language
of the [URI Online Judge works](../README.md) and in the [technique index](../../techniques/README.md).

### The problems

The name is the one written in the comment of the solution, and was not checked against the site of the judge;
"What the solution does" is read from the code. The last two columns count the inputs and the recorded
outputs.

| Problem | File | Name | What the solution does | Technique | Inputs | Outputs |
|---|---|---|---|---|---|---|
| [1001](https://judge.beecrowd.com/en/problems/view/1001) | [`1001.cpp`](1001.cpp) | Extremely Basic | adds two integers | [Input, output and arithmetic](../../techniques/README.md#input-output-and-arithmetic) | 3 | 3 |
| [1002](https://judge.beecrowd.com/en/problems/view/1002) | [`1002.cpp`](1002.cpp) | Area of a circle | the area of a circle from its radius, with $\pi = 3.14159$ | [Geometry](../../techniques/README.md#geometry) | 3 | 3 |
| [1003](https://judge.beecrowd.com/en/problems/view/1003) | [`1003.cpp`](1003.cpp) | Simple Sum | adds two integers, in another output format | [Input, output and arithmetic](../../techniques/README.md#input-output-and-arithmetic) | 3 | 3 |
| [1004](https://judge.beecrowd.com/en/problems/view/1004) | [`1004.cpp`](1004.cpp) | Simple product | multiplies two integers | [Input, output and arithmetic](../../techniques/README.md#input-output-and-arithmetic) | 3 | 3 |
| [1005](https://judge.beecrowd.com/en/problems/view/1005) | [`1005.cpp`](1005.cpp) | Average 1 | the mean of two numbers with weights 3.5 and 7.5 | [Input, output and arithmetic](../../techniques/README.md#input-output-and-arithmetic) | 3 | 3 |
| [1006](https://judge.beecrowd.com/en/problems/view/1006) | [`1006.cpp`](1006.cpp) | Average 2 | the mean of three numbers with weights 2, 3 and 5 | [Input, output and arithmetic](../../techniques/README.md#input-output-and-arithmetic) | 3 | 3 |
| [1007](https://judge.beecrowd.com/en/problems/view/1007) | [`1007.cpp`](1007.cpp) | Difference | the difference of two products, $AB - CD$ | [Input, output and arithmetic](../../techniques/README.md#input-output-and-arithmetic) | 3 | 3 |
| [1008](https://judge.beecrowd.com/en/problems/view/1008) | [`1008.cpp`](1008.cpp) | Salary | a pay from the hours worked and the pay per hour | [Input, output and arithmetic](../../techniques/README.md#input-output-and-arithmetic) | 3 | 3 |
| [1009](https://judge.beecrowd.com/en/problems/view/1009) | [`1009.cpp`](1009.cpp) | Salary with bonus | a fixed salary plus 15% of the sales | [Input, output and arithmetic](../../techniques/README.md#input-output-and-arithmetic) | 3 | 3 |
| [1010](https://judge.beecrowd.com/en/problems/view/1010) | [`1010.cpp`](1010.cpp) | Simple calculate | the total of two items, each a quantity times a unit price | [Input, output and arithmetic](../../techniques/README.md#input-output-and-arithmetic) | 3 | 3 |
| [1011](https://judge.beecrowd.com/en/problems/view/1011) | [`1011.cpp`](1011.cpp) | Sphere | the volume of a sphere from its radius | [Geometry](../../techniques/README.md#geometry) | 3 | 3 |
| [1012](https://judge.beecrowd.com/en/problems/view/1012) | [`1012.cpp`](1012.cpp) | Area | five areas from three numbers: triangle, circle, trapezium, square and rectangle | [Geometry](../../techniques/README.md#geometry) | 2 | 2 |
| [1013](https://judge.beecrowd.com/en/problems/view/1013) | [`1013.cpp`](1013.cpp) | The greatest | the largest of three integers, with $\max(a, b) = (a + b + \lvert a - b \rvert) / 2$ | [Input, output and arithmetic](../../techniques/README.md#input-output-and-arithmetic) | 2 | 2 |
| [1014](https://judge.beecrowd.com/en/problems/view/1014) | [`1014.cpp`](1014.cpp) | Consumption | a distance divided by the fuel spent, in km/l | [Input, output and arithmetic](../../techniques/README.md#input-output-and-arithmetic) | 3 | 3 |
| [1015](https://judge.beecrowd.com/en/problems/view/1015) | [`1015.cpp`](1015.cpp) | Distance between two points | the distance between two points of the plane | [Geometry](../../techniques/README.md#geometry) | 3 | 3 |
| [1016](https://judge.beecrowd.com/en/problems/view/1016) | [`1016.cpp`](1016.cpp) | Distance | a distance times two, in minutes | [Input, output and arithmetic](../../techniques/README.md#input-output-and-arithmetic) | 3 | 3 |
| [1017](https://judge.beecrowd.com/en/problems/view/1017) | [`1017.cpp`](1017.cpp) | Fuel spent | the fuel of a trip from its time and speed, at 12 km/l | [Input, output and arithmetic](../../techniques/README.md#input-output-and-arithmetic) | 3 | 3 |
| [1018](https://judge.beecrowd.com/en/problems/view/1018) | [`1018.cpp`](1018.cpp) | Banknotes | splits an amount into the fewest banknotes, from 100 down to 1 | [Greedy algorithms](../../techniques/README.md#greedy-algorithms) | 3 | 3 |
| [1019](https://judge.beecrowd.com/en/problems/view/1019) | [`1019.cpp`](1019.cpp) | Time conversion | seconds as hours, minutes and seconds | [Input, output and arithmetic](../../techniques/README.md#input-output-and-arithmetic) | 3 | 3 |
| [1020](https://judge.beecrowd.com/en/problems/view/1020) | [`1020.cpp`](1020.cpp) | Age in days | days as years of 365 days, months of 30 and days | [Input, output and arithmetic](../../techniques/README.md#input-output-and-arithmetic) | 3 | 3 |
| [1021](https://judge.beecrowd.com/en/problems/view/1021) | [`1021.cpp`](1021.cpp) | Banknotes and coins | splits an amount with cents into banknotes and coins | [Greedy algorithms](../../techniques/README.md#greedy-algorithms) | 3 | 3 |
| [1022](https://judge.beecrowd.com/en/problems/view/1022) | [`1022.cpp`](1022.cpp) | TDA Rational | unfinished: reads pairs of fractions and prints them back | [Mathematics: sequences, formulas and counting](../../techniques/README.md#mathematics-sequences-formulas-and-counting) | 1 | 0 |

- 1022 is unfinished and kept as it was written: its `scanf` has more conversions than arguments, and it
  prints a character that was never set. On its input it ends with a segmentation fault; the check reports
  that case as a note and goes on.

What a solution prints is the output format its problem asks for, so the words it prints stay in Portuguese
where the problem is in Portuguese; the names in the code are in English.

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run competitive-programming/uri-online-judge/cpp test     # build every solution and run it on its inputs
./run competitive-programming/uri-online-judge/cpp shell    # open a shell in the same image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments.

### Natively

In this folder:

| System | Requirements | Build and run |
|---|---|---|
| Linux | `g++`, `make` and `valgrind` from the package manager | `make test` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) and GNU coreutils, for `timeout`; Valgrind does not run on recent macOS, and the test skips it when it is missing | `make test` |
| Windows | WSL, with the Linux requirements | `make test` |

One solution with one of its inputs: `make build/1001 && build/1001 < in/1001in0`.

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

### Example

With inputs written for this README, in this folder:

```text
$ make -s build/1013
$ printf '7 -2 7\n' | build/1013
7 eh o maior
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
== cpp
ok      1001.cpp: built; ran on 3 inputs, 3 recorded outputs matched
...
note    1022.cpp (case 0): unfinished, ended with status 139
ok      1022.cpp: built; ran on 1 input, 0 recorded outputs matched, 1 failed (unfinished.txt)
cpp: 22 of 22 solutions built, 22 ran on 62 cases, 0 failed.
```

A line that starts with `FAILED` names the solution and the case, and shows the difference between the
recorded output and what the solution printed; a line that starts with `note` is an input with no solution
here, or a case of an unfinished solution.

```sh
./run competitive-programming/uri-online-judge/cpp test
```

## Limitations

- The recorded outputs describe what each solution prints today; they were not checked against the judge.
- The links point to the pages of the problems on beecrowd; they were written from the number of each problem
  and not opened one by one.
- The solutions read their input as the problem gives it and do not check it, so an input in another format
  gives results that make no sense.
- 1022 does not solve its problem.

## References

- SKIENA, Steven S.; REVILLA, Miguel A. Programming challenges: the programming contest training manual. New
  York: Springer, 2003. See the [competitive programming
  references](../../../docs/references/competitive-programming.md).
