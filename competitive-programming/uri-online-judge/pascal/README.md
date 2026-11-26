**English** · [Português](README.pt-BR.md)

# URI Online Judge solutions in Pascal

Solutions in Pascal to problems of the URI Online Judge, now beecrowd, written while training for programming
contests. Each file is named after the number of its problem.

| | |
|---|---|
| Area | Competitive programming |
| Language and tools | Free Pascal, Make |
| Runs in | `c-cpp` |

## Layout

- `<problem>.pas`: the solution.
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
| 1009 | Salary with bonus | 3 | 3 | a comment in the code records the verdict Wrong Answer 5% of the judge |
| 1010 | Simple calculate | 3 | 3 |  |
| 1011 | Sphere | 3 | 3 |  |
| 1012 | Area | 2 | 2 |  |
| 1014 | Consumption | 3 | 3 |  |
| 1015 | Distance between two points | 3 | 3 |  |
| 1016 | Distance | 3 | 3 |  |
| 1017 | Fuel spent | 3 | 3 |  |
| 2808 |  | 2 | 2 | takes the same inputs as the C solution of 2808 |

The inputs of 1013 and 1018 to 1021 have no Pascal solution in this folder. The names are the ones written in
the comments of the C++ solutions of the same problems. They were not checked against the site of the judge.
What a solution prints is the output format its problem asks for, so the words it prints stay in Portuguese
where the problem is in Portuguese; the names in the code are in English.

## How to run

`make` builds every solution into `build/` with warnings on and stops on any warning, and `make test` also
runs each solution that has a recorded output, compares what it prints with that output.

In a container, from the root of the repository:

```sh
./run competitive-programming/uri-online-judge/pascal test
```

Natively, in this folder:

| System | Requirements | Build and run |
|---|---|---|
| Linux | `fpc` and `make` from the package manager | `make test` |
| macOS | Free Pascal (`brew install fpc`) and GNU coreutils, for `timeout` | `make test` |
| Windows | WSL, with the Linux requirements | `make test` |

One solution with its input: `make build/1001 && build/1001 < in/1001in0`.

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

## Limitations

- The recorded outputs describe what each solution prints today; they were not checked against the judge.
- The solutions read their input as the problem gives it and do not check it, so an input in another format
  gives results that make no sense.
