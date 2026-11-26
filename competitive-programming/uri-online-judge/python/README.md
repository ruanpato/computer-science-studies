**English** · [Português](README.pt-BR.md)

# URI Online Judge solutions in Python

Solutions in Python to problems of the URI Online Judge, now beecrowd, written while training for programming
contests. Each file is named after the number of its problem.

| | |
|---|---|
| Area | Competitive programming |
| Language and tools | Python 3, ruff |
| Runs in | `python` |

## Layout

- `<problem>.py`: the solution.
- `in/<problem>in<n>`: an input for the solution, numbered from 0.
- `out/<problem>out<n>`: the output the solution prints for the input with the same number.

## The solutions

| Problem | Name | Inputs | Outputs recorded | Notes |
|---|---|---|---|---|
| 1001 | Extremely Basic | 3 | 3 |  |
| 1002 | Area of a circle | 3 | 3 |  |
| 1003 | Simple Sum | 3 | 3 |  |
| 1004 | Simple product | 3 | 3 |  |
| 1005 | Average 1 | 3 | 3 |  |
| 1006 | Average 2 | 3 | 3 |  |
| 1007 | Difference | 3 | 3 |  |
| 1008 | Salary | 3 | 3 |  |
| 1009 | Salary with bonus | 3 | 3 |  |
| 1010 | Simple calculate | 3 | 3 |  |
| 1011 | Sphere | 3 | 3 |  |
| 1012 | Area | 2 | 2 |  |
| 1013 | The greatest | 2 | 2 |  |
| 1014 | Consumption | 3 | 3 |  |
| 1015 | Distance between two points | 2 | 2 |  |
| 1016 | Distance | 3 | 3 |  |
| 1017 | Fuel spent | 3 | 3 |  |
| 1018 | Banknotes | 3 | 3 |  |
| 1019 | Time conversion | 3 | 3 |  |
| 1020 | Age in days | 3 | 3 |  |
| 1021 | Banknotes and coins | 3 | 3 |  |
| 1035 |  | 2 | 2 |  |
| 1036 |  | 2 | 2 |  |
| 1037 |  | 3 | 3 |  |
| 1038 |  | 2 | 2 |  |
| 1040 |  | 4 | 4 | a comment in the code says that the case 4.9 had to be handled to pass |
| 1041 |  | 3 | 3 |  |
| 2717 |  | 2 | 2 |  |
| 2749 |  | 0 | 1 | reads nothing; its output is recorded without an input |
| 2765 |  | 1 | 1 |  |

The names of 1001 to 1021 are the ones written in the comments of the C++ solutions of the same problems; the
other solutions have none. They were not checked against the site of the judge. What a solution prints is the
output format its problem asks for, so the words it prints stay in Portuguese where the problem is in
Portuguese; the names in the code are in English.

## How to run

`sh check-outputs.sh` runs each solution that has a recorded output and compares what it prints with that
output, and `ruff check .` and `ruff format --check .` check the code; `./run` runs all three.

In a container, from the root of the repository:

```sh
./run competitive-programming/uri-online-judge/python test
```

Natively, in this folder:

| System | Requirements | Run |
|---|---|---|
| Linux | `python3` and `ruff` from the package manager or from `uv tool install ruff` | `sh check-outputs.sh && ruff check . && ruff format --check .` |
| macOS | Python 3, `ruff` and GNU coreutils, for `timeout` | `sh check-outputs.sh && ruff check . && ruff format --check .` |
| Windows | WSL, with the Linux requirements | `sh check-outputs.sh && ruff check . && ruff format --check .` |

One solution with its input: `python3 1001.py < in/1001in0`.

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

## Limitations

- The recorded outputs describe what each solution prints today; they were not checked against the judge.
- The solutions read their input as the problem gives it and do not check it, so an input in another format
  gives results that make no sense.
