**English** · [Português](README.pt-BR.md)

# URI Online Judge solutions in Python

30 solutions in Python to problems of the URI Online Judge, now beecrowd, written while training for
programming contests. Each file is named after the number of its problem, and a script builds every solution
and runs it on the inputs kept next to it.

| | |
|---|---|
| Area | [Competitive programming](../../README.md) |
| Language and tools | Python 3, ruff |
| Runs in | `python` |

## What it asks

A problem of an online judge describes a task, the format of its input and the exact format of its output. The
judge runs a solution on inputs it keeps hidden and accepts it when every output is the expected one, byte for
byte. The text of each problem is on the site of the judge, linked from its number in the table below.

- Read the input in the format the problem gives, which may be one case, a count of cases or cases up to the
  end of the input.
- Print exactly what the problem asks for, with its words, its spaces and its number of decimal places.
- Answer within the time limit of the judge.

### Files

- `<problem>.py`: the solution of the problem with that number.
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
| [1001](https://judge.beecrowd.com/en/problems/view/1001) | [`1001.py`](1001.py) | Extremely Basic | adds two integers | [Input, output and arithmetic](../../techniques/README.md#input-output-and-arithmetic) | 3 | 3 |
| [1002](https://judge.beecrowd.com/en/problems/view/1002) | [`1002.py`](1002.py) | Area of a circle | the area of a circle from its radius, with $\pi = 3.14159$ | [Geometry](../../techniques/README.md#geometry) | 3 | 3 |
| [1003](https://judge.beecrowd.com/en/problems/view/1003) | [`1003.py`](1003.py) | Simple Sum | adds two integers, in another output format | [Input, output and arithmetic](../../techniques/README.md#input-output-and-arithmetic) | 3 | 3 |
| [1004](https://judge.beecrowd.com/en/problems/view/1004) | [`1004.py`](1004.py) | Simple product | multiplies two integers | [Input, output and arithmetic](../../techniques/README.md#input-output-and-arithmetic) | 3 | 3 |
| [1005](https://judge.beecrowd.com/en/problems/view/1005) | [`1005.py`](1005.py) | Average 1 | the mean of two numbers with weights 3.5 and 7.5 | [Input, output and arithmetic](../../techniques/README.md#input-output-and-arithmetic) | 3 | 3 |
| [1006](https://judge.beecrowd.com/en/problems/view/1006) | [`1006.py`](1006.py) | Average 2 | the mean of three numbers with weights 2, 3 and 5 | [Input, output and arithmetic](../../techniques/README.md#input-output-and-arithmetic) | 3 | 3 |
| [1007](https://judge.beecrowd.com/en/problems/view/1007) | [`1007.py`](1007.py) | Difference | the difference of two products, $AB - CD$ | [Input, output and arithmetic](../../techniques/README.md#input-output-and-arithmetic) | 3 | 3 |
| [1008](https://judge.beecrowd.com/en/problems/view/1008) | [`1008.py`](1008.py) | Salary | a pay from the hours worked and the pay per hour | [Input, output and arithmetic](../../techniques/README.md#input-output-and-arithmetic) | 3 | 3 |
| [1009](https://judge.beecrowd.com/en/problems/view/1009) | [`1009.py`](1009.py) | Salary with bonus | a fixed salary plus 15% of the sales | [Input, output and arithmetic](../../techniques/README.md#input-output-and-arithmetic) | 3 | 3 |
| [1010](https://judge.beecrowd.com/en/problems/view/1010) | [`1010.py`](1010.py) | Simple calculate | the total of two items, each a quantity times a unit price | [Input, output and arithmetic](../../techniques/README.md#input-output-and-arithmetic) | 3 | 3 |
| [1011](https://judge.beecrowd.com/en/problems/view/1011) | [`1011.py`](1011.py) | Sphere | the volume of a sphere from its radius | [Geometry](../../techniques/README.md#geometry) | 3 | 3 |
| [1012](https://judge.beecrowd.com/en/problems/view/1012) | [`1012.py`](1012.py) | Area | five areas from three numbers: triangle, circle, trapezium, square and rectangle | [Geometry](../../techniques/README.md#geometry) | 2 | 2 |
| [1013](https://judge.beecrowd.com/en/problems/view/1013) | [`1013.py`](1013.py) | The greatest | the largest of three integers, with $\max(a, b) = (a + b + \lvert a - b \rvert) / 2$ | [Input, output and arithmetic](../../techniques/README.md#input-output-and-arithmetic) | 2 | 2 |
| [1014](https://judge.beecrowd.com/en/problems/view/1014) | [`1014.py`](1014.py) | Consumption | a distance divided by the fuel spent, in km/l | [Input, output and arithmetic](../../techniques/README.md#input-output-and-arithmetic) | 3 | 3 |
| [1015](https://judge.beecrowd.com/en/problems/view/1015) | [`1015.py`](1015.py) | Distance between two points | the distance between two points of the plane | [Geometry](../../techniques/README.md#geometry) | 2 | 2 |
| [1016](https://judge.beecrowd.com/en/problems/view/1016) | [`1016.py`](1016.py) | Distance | a distance times two, in minutes | [Input, output and arithmetic](../../techniques/README.md#input-output-and-arithmetic) | 3 | 3 |
| [1017](https://judge.beecrowd.com/en/problems/view/1017) | [`1017.py`](1017.py) | Fuel spent | the fuel of a trip from its time and speed, at 12 km/l | [Input, output and arithmetic](../../techniques/README.md#input-output-and-arithmetic) | 3 | 3 |
| [1018](https://judge.beecrowd.com/en/problems/view/1018) | [`1018.py`](1018.py) | Banknotes | splits an amount into the fewest banknotes, from 100 down to 1 | [Greedy algorithms](../../techniques/README.md#greedy-algorithms) | 3 | 3 |
| [1019](https://judge.beecrowd.com/en/problems/view/1019) | [`1019.py`](1019.py) | Time conversion | seconds as hours, minutes and seconds | [Input, output and arithmetic](../../techniques/README.md#input-output-and-arithmetic) | 3 | 3 |
| [1020](https://judge.beecrowd.com/en/problems/view/1020) | [`1020.py`](1020.py) | Age in days | days as years of 365 days, months of 30 and days | [Input, output and arithmetic](../../techniques/README.md#input-output-and-arithmetic) | 3 | 3 |
| [1021](https://judge.beecrowd.com/en/problems/view/1021) | [`1021.py`](1021.py) | Banknotes and coins | splits an amount with cents into banknotes and coins | [Greedy algorithms](../../techniques/README.md#greedy-algorithms) | 3 | 3 |
| [1035](https://judge.beecrowd.com/en/problems/view/1035) | [`1035.py`](1035.py) |  | accepts four integers when a set of conditions on them holds | [Ad hoc: conditions and loops](../../techniques/README.md#ad-hoc-conditions-and-loops) | 2 | 2 |
| [1036](https://judge.beecrowd.com/en/problems/view/1036) | [`1036.py`](1036.py) |  | the roots of a quadratic equation, or that they cannot be computed | [Mathematics: sequences, formulas and counting](../../techniques/README.md#mathematics-sequences-formulas-and-counting) | 2 | 2 |
| [1037](https://judge.beecrowd.com/en/problems/view/1037) | [`1037.py`](1037.py) |  | which of four intervals of $[0, 100]$ a number falls in | [Ad hoc: conditions and loops](../../techniques/README.md#ad-hoc-conditions-and-loops) | 3 | 3 |
| [1038](https://judge.beecrowd.com/en/problems/view/1038) | [`1038.py`](1038.py) |  | the price of an order from an item code and a quantity | [Ad hoc: conditions and loops](../../techniques/README.md#ad-hoc-conditions-and-loops) | 2 | 2 |
| [1040](https://judge.beecrowd.com/en/problems/view/1040) | [`1040.py`](1040.py) |  | a weighted mean of four numbers and its band; in the middle band it reads a fifth number and prints the mean of the two | [Ad hoc: conditions and loops](../../techniques/README.md#ad-hoc-conditions-and-loops) | 4 | 4 |
| [1041](https://judge.beecrowd.com/en/problems/view/1041) | [`1041.py`](1041.py) |  | the quadrant or the axis of a point of the plane | [Geometry](../../techniques/README.md#geometry) | 3 | 3 |
| [2717](https://judge.beecrowd.com/en/problems/view/2717) | [`2717.py`](2717.py) |  | whether the sum of two numbers fits in a limit | [Ad hoc: conditions and loops](../../techniques/README.md#ad-hoc-conditions-and-loops) | 2 | 2 |
| [2749](https://judge.beecrowd.com/en/problems/view/2749) | [`2749.py`](2749.py) |  | prints a fixed frame of text; reads nothing | [Input, output and arithmetic](../../techniques/README.md#input-output-and-arithmetic) | 0 | 1 |
| [2765](https://judge.beecrowd.com/en/problems/view/2765) | [`2765.py`](2765.py) |  | splits a line at the comma | [Strings](../../techniques/README.md#strings) | 1 | 1 |

- The names of 1001 to 1021 are the ones written in the comments of the C++ solutions of the same problems;
  the other Python solutions name no problem.
- 1040 has a comment saying that one value of the fifth number had to be handled apart for the judge to accept
  the solution.
- 2749 reads nothing; its output is recorded without an input.

What a solution prints is the output format its problem asks for, so the words it prints stay in Portuguese
where the problem is in Portuguese; the names in the code are in English.

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run competitive-programming/uri-online-judge/python test     # build every solution and run it on its inputs
./run competitive-programming/uri-online-judge/python shell    # open a shell in the same image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments.

### Natively

In this folder:

| System | Requirements | Build and run |
|---|---|---|
| Linux | `python3` and `ruff` from the package manager or from `uv tool install ruff` | `sh ../check-solutions.sh . && ruff check . && ruff format --check .` |
| macOS | Python 3, `ruff` and GNU coreutils, for `timeout` | `sh ../check-solutions.sh . && ruff check . && ruff format --check .` |
| Windows | WSL, with the Linux requirements | `sh ../check-solutions.sh . && ruff check . && ruff format --check .` |

One solution with one of its inputs: `python3 1001.py < in/1001in0`.

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

### Example

With inputs written for this README, in this folder:

```text
$ printf '3 -4\n' | python3 1041.py
Q4
$ printf '0 0\n' | python3 1041.py
Origem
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
output passes when the solution ends without an error. Then `ruff check` and `ruff format --check` check the
code. The script prints one line per solution and a summary:

```text
== python
ok      1001.py: built; ran on 3 inputs, 3 recorded outputs matched
...
ok      2749.py: built; ran on no input, 1 recorded output matched
ok      2765.py: built; ran on 1 input, 1 recorded output matched
python: 30 of 30 solutions built, 30 ran on 80 cases, 0 failed.
```

A line that starts with `FAILED` names the solution and the case, and shows the difference between the
recorded output and what the solution printed; a line that starts with `note` is an input with no solution
here.

```sh
./run competitive-programming/uri-online-judge/python test
```

## Limitations

- The recorded outputs describe what each solution prints today; they were not checked against the judge.
- The links point to the pages of the problems on beecrowd; they were written from the number of each problem
  and not opened one by one.
- The solutions read their input as the problem gives it and do not check it, so an input in another format
  gives results that make no sense.

## References

- SKIENA, Steven S.; REVILLA, Miguel A. Programming challenges: the programming contest training manual. New
  York: Springer, 2003. See the [competitive programming
  references](../../../docs/references/competitive-programming.md).
