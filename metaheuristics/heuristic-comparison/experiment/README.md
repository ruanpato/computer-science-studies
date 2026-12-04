**English** · [Português](README.pt-BR.md)

# The runs behind the comparison

The experiment that the [folder above](../README.md) analyses: eight searches, 24 maps, 15 runs of each, and three CSV files with what
happened. One command makes them again, and the test compares every byte.

| | |
|---|---|
| Area | [Metaheuristics](../../README.md) |
| Language and tools | Python 3.11 or newer, with the standard library only; the `tsp` command of [travelling-salesman](../../travelling-salesman/README.md), in C++17; Make |
| Runs in | `c-cpp` |

It is a work of its own because `tsp` needs a C++ compiler, and the image of the Python work has none.

## What it asks

- one file that says what is run, written before the runs;
- one command that runs it;
- raw results that anybody can make again and analyse in another way.

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run metaheuristics/heuristic-comparison/experiment test      # run everything again, and compare with the stored files
./run metaheuristics/heuristic-comparison/experiment run       # run everything, and write the files
./run metaheuristics/heuristic-comparison/experiment shell     # a shell in the c-cpp image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The 2,880 runs take about a minute on 16 processors that were also doing
other things. There is no `demo`: the interface is the one of the folder above.

### Natively

| System | Requirements | Commands, from this folder |
|---|---|---|
| Linux | G++ with C++17, Make and Python 3.11 or newer | `make`, then `python3 record.py --check` |
| macOS | the command-line tools of Xcode and Python 3.11 or newer | the same |
| Windows | WSL, with the packages of Linux | the same |

The commands ran in the container, with GCC 14 and Python 3.13. Nothing was run natively.

### Example

```text
$ python3 record.py --check
ok      instances.csv: 24 lines, the same again
ok      runs.csv: 2,880 lines, the same again
ok      curves.csv: 4,800 lines, the same again
```

## The files

`plan.toml` has the instances, the techniques, the budget, the runs, the instances with curves and the rules of the analysis. Its
comments say what each one means. The name of an instance is how to make it: `uniform-50-101` is `tsp generate uniform 50 --seed 101`.
The maps themselves are not stored, and `record.py` writes them in `build/instances/`.

| File | Lines | Columns |
|---|---:|---|
| `instances.csv` | 24 | `instance,kind,cities,seed,bound`, where no tour is shorter than the bound (`tsp bound`) |
| `runs.csv` | 2,880 | `instance,cities,technique,seed,budget,reads,candidates,cost,reference,reference_from`, as `tsp compare --csv` writes them; the last two are empty, because the shortest tours are not known |
| `curves.csv` | 4,800 | `instance,technique,seed,budget_used,cost`, as `tsp compare --curves` writes them: the best cost after each twentieth of the budget, for two instances |

Another plan goes in another folder:

```sh
python3 record.py --plan my-plan.toml --out build/mine
```

## Concepts

- **A plan that comes first.** Whoever sees the results can always find an analysis that likes them. The plan is a file, and the history of
  the repository has it before the results.
- **Runs that can be repeated.** A run depends on its instance, its technique, its budget and its seed, and on nothing else: not on
  the number of threads, nor on the order.

The note of both works is [Comparing heuristics](../../notes/comparing-heuristics.md).

## Tests

`record.py --check` builds `tsp` from the sources of `travelling-salesman`, makes the instances, runs everything in `build/again/` and
compares each file with the stored one. When a file differs, it says how many lines of each technique do.

```sh
./run metaheuristics/heuristic-comparison/experiment test
```

If `tsp` changes what a search does, this test fails, and the files, the reports and the READMEs of the folder above have to be made again.

## Limitations

- `annealing` and `ants` call `exp` and `pow`, whose last bit may depend on the processor and on the mathematical library. On x86-64
  the check wants every line to be the same, and it was, also with the fused multiply-add instructions of glibc turned off by
  `GLIBC_TUNABLES`. On other processors, lines of only these two techniques may differ, and the check says how many. It was not run on one.
- The files have no times. The budget is counted in looks at a distance, and the README of `tsp` says why.

## References

- REINELT, G. TSPLIB—A Traveling Salesman Problem Library. ORSA Journal on Computing, 3(4), 1991. DOI 10.1287/ijoc.3.4.376. The
  format of the instances.
- HOOKER, J. N. Testing heuristics: We have it all wrong. Journal of Heuristics, 1(1), 1995. DOI 10.1007/BF02430364.

See the [metaheuristics references](../../../docs/references/metaheuristics.md).
