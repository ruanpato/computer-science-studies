**English** · [Português](README.pt-BR.md)

# Competitive programming

Solutions to problems of online judges, written while training for programming contests such as the ICPC,
and an index of them by technique. Each language of the URI Online Judge solutions is a work of its own, with
its solutions, the inputs kept for them and the outputs recorded from them; a script builds every solution and
runs it on its inputs.

| Work | What it shows | Runs in |
|---|---|---|
| [uri-online-judge/c](uri-online-judge/c/README.md) | 27 solutions in C: conditions and loops, strings, number theory | `c-cpp` |
| [uri-online-judge/cpp](uri-online-judge/cpp/README.md) | 22 solutions in C++ to the first problems of the judge: input, output and arithmetic | `c-cpp` |
| [uri-online-judge/pascal](uri-online-judge/pascal/README.md) | 17 solutions in Free Pascal to the same first problems | `c-cpp` |
| [uri-online-judge/python](uri-online-judge/python/README.md) | 30 solutions in Python to the first problems of the judge, with conditions and formulas | `python` |
| [techniques](techniques/README.md) | the solutions of this area and of advanced programming techniques, indexed by technique | `python` |

Each solution is named after the number of its problem on the judge, and its table links that number to the
page of the problem. The [URI Online Judge README](uri-online-judge/README.md) lists the four works together.
The solutions to the twelve problem lists of advanced programming techniques are in
[algorithms and data structures](../algorithms-and-data-structures/advanced-programming-techniques/README.md).
`brazilian-finals/` and `codeforces/` hold a README each and no solutions yet.

From the root of the repository:

```sh
./run competitive-programming/uri-online-judge/c test     # build every C solution and run it on its inputs
./run competitive-programming/techniques test             # check that the index covers every solution
./run --all test                                          # test every work of the repository
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The README of each work gives the native
commands.

## Concepts

| Note | What it explains |
|---|---|
| [Solving judge problems](notes/judge-problems.md) | the shapes of a judge's input, the exact output and binary fractions, integer division and the greedy split into banknotes, the sum of the digits and the remainder by 3, and testing a solution on inputs of one's own |

The books are in the [competitive programming references](../docs/references/competitive-programming.md).
