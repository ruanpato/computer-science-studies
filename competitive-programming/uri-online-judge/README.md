**English** · [Português](README.pt-BR.md)

# URI Online Judge

Solutions to problems of the URI Online Judge, now beecrowd, written while training for programming
contests such as the ICPC. Each language is a work of its own, with its solutions, its inputs and the
outputs recorded from them.

| Work | Solutions | Recorded outputs | Runs in |
|---|---|---|---|
| [c](c/README.md) | 27 in C | 43 | `c-cpp` |
| [cpp](cpp/README.md) | 22 in C++ | 61 | `c-cpp` |
| [pascal](pascal/README.md) | 17 in Free Pascal | 49 | `c-cpp` |
| [python](python/README.md) | 30 in Python | 80 | `python` |

From the root of the repository:

```sh
./run competitive-programming/uri-online-judge/c test
./run competitive-programming/uri-online-judge/cpp test
./run competitive-programming/uri-online-judge/pascal test
./run competitive-programming/uri-online-judge/python test
```

Each file is named after the number of its problem on the judge, so the same problem in two languages has
the same number: 1001 to 1021 are solved in C++, in Python and, most of them, in Pascal. The table of each work
links the number to the page of the problem, and the inputs and outputs of problem `<p>` are
`in/<p>in<n>` and `out/<p>out<n>`.

[`check-solutions.sh`](check-solutions.sh) builds every solution and runs it on the inputs of its problem; each
work runs it on its own folder in its test. With no arguments it checks the four folders, which needs GCC,
Free Pascal, Make and Python 3, all of them in the `c-cpp` image:

```sh
./run competitive-programming/uri-online-judge/c shell    # then, in the shell:
sh ../check-solutions.sh                                  # the four folders, one line per solution
```

Natively, with those tools installed, run `sh check-solutions.sh` in this folder.

The [technique index](../techniques/README.md) lists these solutions, and those of advanced programming
techniques, by the technique each one uses.
