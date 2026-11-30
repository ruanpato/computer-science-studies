**English** · [Português](README.pt-BR.md)

# URI Online Judge solutions in Free Pascal

17 solutions in Free Pascal to problems of the URI Online Judge, now beecrowd, written while training for
programming contests. Each file is named after the number of its problem, and a script builds every solution
and runs it on the inputs kept next to it.

| | |
|---|---|
| Area | [Competitive programming](../../README.md) |
| Language and tools | Free Pascal, Make |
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

- `<problem>.pas`: the solution of the problem with that number.
- `in/<problem>in<n>`: an input of the problem, numbered from 0.
- `out/<problem>out<n>`: the output recorded for the input with the same number. A problem that reads nothing
  has an output and no input.

The number is the one the judge gives the problem, so the same problem has the same number in every language
of the [URI Online Judge works](../README.md) and in the [technique index](../../techniques/README.md).

### The problems

The name is the one written in the comment of the solution, and was not checked against the site of the judge;
"What the solution does" is read from the code. The last two columns count the inputs and the recorded
outputs.

| Problem | File | Name | What the solution does | Technique | Inputs | Outputs |
|---|---|---|---|---|---|---|
| [1001](https://judge.beecrowd.com/en/problems/view/1001) | [`1001.pas`](1001.pas) | Extremely Basic | adds two integers | [Input, output and arithmetic](../../techniques/README.md#input-output-and-arithmetic) | 3 | 3 |
| [1002](https://judge.beecrowd.com/en/problems/view/1002) | [`1002.pas`](1002.pas) | Area of a circle | the area of a circle from its radius, with $\pi = 3.14159$ | [Geometry](../../techniques/README.md#geometry) | 3 | 3 |
| [1003](https://judge.beecrowd.com/en/problems/view/1003) | [`1003.pas`](1003.pas) | Simple Sum | adds two integers, in another output format | [Input, output and arithmetic](../../techniques/README.md#input-output-and-arithmetic) | 3 | 3 |
| [1004](https://judge.beecrowd.com/en/problems/view/1004) | [`1004.pas`](1004.pas) | Simple product | multiplies two integers | [Input, output and arithmetic](../../techniques/README.md#input-output-and-arithmetic) | 3 | 3 |
| [1005](https://judge.beecrowd.com/en/problems/view/1005) | [`1005.pas`](1005.pas) | Average 1 | the mean of two numbers with weights 3.5 and 7.5 | [Input, output and arithmetic](../../techniques/README.md#input-output-and-arithmetic) | 3 | 3 |
| [1006](https://judge.beecrowd.com/en/problems/view/1006) | [`1006.pas`](1006.pas) | Average 2 | the mean of three numbers with weights 2, 3 and 5 | [Input, output and arithmetic](../../techniques/README.md#input-output-and-arithmetic) | 3 | 3 |
| [1007](https://judge.beecrowd.com/en/problems/view/1007) | [`1007.pas`](1007.pas) | Difference | the difference of two products, $AB - CD$ | [Input, output and arithmetic](../../techniques/README.md#input-output-and-arithmetic) | 3 | 3 |
| [1008](https://judge.beecrowd.com/en/problems/view/1008) | [`1008.pas`](1008.pas) | Salary | a pay from the hours worked and the pay per hour | [Input, output and arithmetic](../../techniques/README.md#input-output-and-arithmetic) | 3 | 3 |
| [1009](https://judge.beecrowd.com/en/problems/view/1009) | [`1009.pas`](1009.pas) | Salary with bonus | a fixed salary plus 15% of the sales | [Input, output and arithmetic](../../techniques/README.md#input-output-and-arithmetic) | 3 | 3 |
| [1010](https://judge.beecrowd.com/en/problems/view/1010) | [`1010.pas`](1010.pas) | Simple calculate | the total of two items, each a quantity times a unit price | [Input, output and arithmetic](../../techniques/README.md#input-output-and-arithmetic) | 3 | 3 |
| [1011](https://judge.beecrowd.com/en/problems/view/1011) | [`1011.pas`](1011.pas) | Sphere | the volume of a sphere from its radius | [Geometry](../../techniques/README.md#geometry) | 3 | 3 |
| [1012](https://judge.beecrowd.com/en/problems/view/1012) | [`1012.pas`](1012.pas) | Area | five areas from three numbers: triangle, circle, trapezium, square and rectangle | [Geometry](../../techniques/README.md#geometry) | 2 | 2 |
| [1014](https://judge.beecrowd.com/en/problems/view/1014) | [`1014.pas`](1014.pas) | Consumption | a distance divided by the fuel spent, in km/l | [Input, output and arithmetic](../../techniques/README.md#input-output-and-arithmetic) | 3 | 3 |
| [1015](https://judge.beecrowd.com/en/problems/view/1015) | [`1015.pas`](1015.pas) | Distance between two points | the distance between two points of the plane | [Geometry](../../techniques/README.md#geometry) | 3 | 3 |
| [1016](https://judge.beecrowd.com/en/problems/view/1016) | [`1016.pas`](1016.pas) | Distance | a distance times two, in minutes | [Input, output and arithmetic](../../techniques/README.md#input-output-and-arithmetic) | 3 | 3 |
| [1017](https://judge.beecrowd.com/en/problems/view/1017) | [`1017.pas`](1017.pas) | Fuel spent | the fuel of a trip from its time and speed, at 12 km/l | [Input, output and arithmetic](../../techniques/README.md#input-output-and-arithmetic) | 3 | 3 |
| [2808](https://judge.beecrowd.com/en/problems/view/2808) | [`2808.pas`](2808.pas) |  | whether a move from one square of a chessboard to another is a knight's move | [Geometry](../../techniques/README.md#geometry) | 2 | 2 |

- 1009 has a comment that records the verdict the judge gave it, Wrong Answer 5%.
- 2808 takes the same inputs as the C solution of 2808.
- The inputs of 1013 and 1018 to 1021 have no Pascal solution in this folder; the check lists them as notes.

What a solution prints is the output format its problem asks for, so the words it prints stay in Portuguese
where the problem is in Portuguese; the names in the code are in English.

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run competitive-programming/uri-online-judge/pascal test     # build every solution and run it on its inputs
./run competitive-programming/uri-online-judge/pascal shell    # open a shell in the same image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments.

### Natively

In this folder:

| System | Requirements | Build and run |
|---|---|---|
| Linux | `fpc` and `make` from the package manager | `make test` |
| macOS | Free Pascal (`brew install fpc`) and GNU coreutils, for `timeout` | `make test` |
| Windows | WSL, with the Linux requirements | `make test` |

One solution with one of its inputs: `make build/1001 && build/1001 < in/1001in0`.

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

### Example

With inputs written for this README, in this folder:

```text
$ make -s build/1001
$ printf '7\n-2\n' | build/1001
X = 5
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
output passes when the solution ends without an error. The script prints one line per solution and a summary:

```text
== pascal
ok      1001.pas: built; ran on 3 inputs, 3 recorded outputs matched
...
ok      2808.pas: built; ran on 2 inputs, 2 recorded outputs matched
note    in/1013in0: an input of problem 1013, which has no solution here
note    in/1013in1: an input of problem 1013, which has no solution here
...
pascal: 17 of 17 solutions built, 17 ran on 49 cases, 0 failed.
```

A line that starts with `FAILED` names the solution and the case, and shows the difference between the
recorded output and what the solution printed; a line that starts with `note` is an input with no solution
here.

```sh
./run competitive-programming/uri-online-judge/pascal test
```

## Limitations

- The recorded outputs describe what each solution prints today; they were not checked against the judge.
- The links point to the pages of the problems on beecrowd; they were written from the number of each problem
  and not opened one by one.
- The solutions read their input as the problem gives it and do not check it, so an input in another format
  gives results that make no sense.
- The Pascal solutions do not run under Valgrind.

## References

- SKIENA, Steven S.; REVILLA, Miguel A. Programming challenges: the programming contest training manual. New
  York: Springer, 2003. See the [competitive programming
  references](../../../docs/references/competitive-programming.md).
