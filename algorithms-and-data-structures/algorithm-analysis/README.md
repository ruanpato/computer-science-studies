**English** · [Português](README.pt-BR.md)

# Algorithm analysis

What the analysis of algorithms predicts for merge sort, quick sort, binary search and a dynamic array, next to what
was measured. The program solves the recurrences by computing them, sets the formulas against the comparisons counted by
the [sorting bench](../data-structures/sorting-bench/README.md), finds the growth that fits each measurement and draws the
charts. Its tests compute again every number of the concept note on the subject.

| | |
|---|---|
| Area | [Algorithms and data structures](../README.md) |
| Language and tools | Python 3.12 or newer with the standard library; matplotlib, only for the SVG charts; ruff; unittest |
| Runs in | `python` |

Python has integers of any size, so the counts are exact, and its standard library is enough for the sums.

## What it asks

A text that teaches the notation of growth, recurrences with the master theorem, and amortised analysis, and checks
each one against measurements.

- $O$, $\Omega$ and $\Theta$ with their definitions and worked cases;
- the recurrences of merge sort, quick sort and binary search by substitution, by the recursion tree and by the master
  theorem;
- the aggregate, the accounting and the potential methods on a dynamic array;
- each prediction next to the measurements of the sorting bench, with the measured curve beside the predicted one;
- the charts drawn from the CSV file of the bench by one command, and each formula checked by a computation.

The text is [Analysis of algorithms](../notes/algorithm-analysis.md), and this folder has the computations:

| File | What it does |
|---|---|
| `recurrences.py` | the comparisons of the three algorithms, by the recurrence and by the formula that solves it |
| `master.py` | the case of the master theorem for $T(n) = aT(n/b) + n^k \lg^p n$, its recursion tree, and the answer where the theorem says nothing |
| `amortized.py` | a dynamic array that counts its writes, and the three methods |
| `measurements.py`, `predictions.py` | the CSV file of the bench, and the sixteen series that have a predicted count |
| `growth.py` | the growth that fits a series best |
| `figures.py`, `plots.py` | the numbers of the Mermaid charts of the note, and the SVG charts |
| `cli.py`, `reports.py`, `formatting.py`, `demo.py` | the terminal |

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run algorithms-and-data-structures/algorithm-analysis test                       # ruff and the 63 tests
./run algorithms-and-data-structures/algorithm-analysis demo                       # seven scenes, each checked
./run algorithms-and-data-structures/algorithm-analysis run                        # compare, fit and draw, from the recorded CSV file
./run algorithms-and-data-structures/algorithm-analysis run compare                # the predicted comparisons next to the measured ones
./run algorithms-and-data-structures/algorithm-analysis run fit --metric time      # the growth that fits each time best
./run algorithms-and-data-structures/algorithm-analysis run plot                   # five SVG charts in build/plots
./run algorithms-and-data-structures/algorithm-analysis run figures                # the numbers of the charts of the note
./run algorithms-and-data-structures/algorithm-analysis run master 2 2 1 1         # solve T(n) = 2 T(n/2) + n lg n
./run algorithms-and-data-structures/algorithm-analysis run array 100 --step 16    # append to an array that grows by 16 places
./run algorithms-and-data-structures/algorithm-analysis shell                      # a shell in the python image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. `--no-color` (before the command) or the `NO_COLOR`
variable turns the colours off, and `--help` after a command lists its options.

`compare`, `fit`, `plot` and `figures` read the recorded
[measurements.csv](../data-structures/sorting-bench/measurements.csv). To use a new run of the bench, give its file,
with the path seen from this folder:

```sh
./run algorithms-and-data-structures/data-structures run
./run algorithms-and-data-structures/algorithm-analysis run plot --csv ../data-structures/build/sorting-bench/measurements.csv
```

### Natively

| System | Requirements | Commands, from this folder |
|---|---|---|
| Linux | Python 3.12 or newer; `pip install matplotlib` for the charts; ruff for the format and lint checks | `python3 -m algorithm_analysis compare`, `python3 -m algorithm_analysis demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | the same | the same |
| Windows | the same, in PowerShell | `python -m algorithm_analysis compare`, `python -m algorithm_analysis demo`, `python -m unittest discover -s tests -v` |

Everything was run in the container (Python 3.14.10, matplotlib 3.11.2, ruff 0.17.6). On Windows, with Python 3.12,
only the commands that draw nothing were run. The native commands were not tried on Linux or macOS.

### Example

```text
$ ./run algorithms-and-data-structures/algorithm-analysis run compare
sort and input             comparisons                      kind         items     measured    predicted   worst
insertion sorted           n - 1                            exact    1,048,576    1,048,575    1,048,575   0.00%  ok
insertion reversed         n(n - 1)/2                       exact       16,384  134,209,536  134,209,536   0.00%  ok
insertion random           n(n - 1)/4 + n - H_n             average     16,384   66,831,193   67,121,142   3.13%  ok
selection random           n(n - 1)/2                       exact       16,384  134,209,536  134,209,536   0.00%  ok
list-insertion sorted      n(n - 1)/2                       exact       16,384  134,209,536  134,209,536   0.00%  ok
list-insertion reversed    n(n - 1)                         exact       16,384  268,419,072  268,419,072   0.00%  ok
list-insertion random      3n(n - 1)/4                      average     16,384  201,024,352  201,314,304   1.05%  ok
binary-insertion sorted    sum of floor(lg(i + 1))          exact    1,048,576   18,874,390   18,874,390   0.00%  ok
binary-insertion reversed  n ceil(lg n) - 2^ceil(lg n) + 1  exact       16,384      212,993      212,993   0.00%  ok
binary-insertion random    by the recurrence                average     16,384      206,641      206,671   0.41%  ok
merge sorted               (n/2) lg n                       exact    1,048,576   10,485,760   10,485,760   0.00%  ok
merge reversed             (n/2) lg n                       exact    1,048,576   10,485,760   10,485,760   0.00%  ok
merge random               by the recurrence                average  1,048,576   19,645,476   19,645,598   0.74%  ok
quick sorted               n(n - 1)/2                       exact       16,384  134,209,536  134,209,536   0.00%  ok
quick reversed             n(n - 1)/2                       exact       16,384  134,209,536  134,209,536   0.00%  ok
quick random               2(n + 1)H_n - 4n                 average  1,048,576   26,918,405   26,088,935  -8.24%  ok

Measured and predicted are at the largest size, and "worst" is the largest difference at any size.
The quick sort on random items is from -1.61 to +1.38 standard deviations of its average.
```

An exact prediction is for that very input, and one comparison of difference at any size is a `FAILED` and the exit
status 1. An average is for all the orders of the items, and the bench has one of them for each size: it passes within
four standard deviations of the average, or within 5% where there is no formula for the deviation.

### The charts

`run plot` writes them to `build/plots/`, with the measurements as marks and the predictions as lines:

| Chart | What it shows |
|---|---|
| `sorts` | the comparisons per item of the merge sort, with its three cases, and of the quick sort, with two standard deviations around the average |
| `quick-sort` | the worst case of the quick sort and its average, on log-log axes |
| `binary-search` | the comparisons of one search, between the best and the worst case |
| `time-fit` | the time of three sorts divided by the growth that fits it best, which is flat where the fit is good |
| `dynamic-array` | the cost and the potential of 66 appends, and the writes per append when the array doubles and when it grows by 64 places |

## Concepts

- **Growth.** $f(n) = O(g(n))$ says that $f$ stays below a multiple of $g$ from some size on, $\Omega$ that it stays
  above one, and $\Theta$ that it does both.
- **Recurrences.** The cost of a program that calls itself, written with itself. Merge sort takes
  $M(n) = M(\lfloor n/2 \rfloor) + M(\lceil n/2 \rceil) + n - 1$ comparisons in the worst case, which is
  $n \lg n - n + 1$ for a power of two. `recurrences.py` computes each recurrence as it is written, and also its
  solution.
- **The master theorem.** For $T(n) = aT(n/b) + f(n)$, it compares $f(n)$ with the $n^{\log_b a}$ leaves of the
  recursion tree. It says nothing when the two differ by less than a power of $n$, and `master.py` then adds up the
  tree.
- **Amortised analysis.** The cost of a whole sequence, divided by its operations. A dynamic array that doubles writes
  less than 3 items per append, though one append can copy the whole array. The potential
  $2 \cdot \text{size} - \text{capacity}$ rises by 2 in each cheap append, and falls by what an expensive one costs.
- **Fitting a growth.** For each candidate $g$, $\ln c = \frac{1}{m}\sum \ln \frac{y_i}{g(n_i)}$ gives the closest
  $c g(n)$ in logarithms, and the best candidate is the one with the smallest distance to the points.

The full explanation is in [Analysis of algorithms](../notes/algorithm-analysis.md).

## Tests

`tests/run-tests.sh` runs ruff and then the 63 tests with unittest. They compare counts and recorded numbers, and
never take a time.

- `test_recurrences.py` sorts every order of up to 7 items and searches every place among up to 200, and finds the
  minimum, the maximum and the mean of the recurrences; then it compares each recurrence with its formula.
- `test_master.py` computes twelve recurrences up to $2^{80}$ or $3^{80}$ and checks that they settle on the growth that
  `master` gives.
- `test_amortized.py` compares the array with a Python list, and the three methods with the writes that the array
  made, also with items removed in random orders.
- `test_bench.py` checks the sixteen predictions and the growth of the 36 series of the bench, and that the fit finds each
  candidate in points with 5% of noise.
- `test_note.py` computes every formula, table, tree and chart of the concept note, and checks that the two languages
  have the same formulas.
- `test_cli.py` runs every command, the demonstration and the messages for what cannot be computed.

```sh
./run algorithms-and-data-structures/algorithm-analysis test
```

When a test of the note fails, either the note or the measurements changed. `run figures` prints the numbers that the
charts should have.

## Limitations

- The measurements are the ones of the bench: one random input for each size, from one seed. The quadratic sorts stop
  at 16,384 items, and the sizes are powers of two.
- The heap sort, the selection sort of the list and the inputs with many duplicates have no predicted count here, only
  a fitted growth.
- The fit has nine candidates and one constant. A cost with a smaller term, such as $1.386 n \lg n - 2.846 n$, fits
  $n \lg n$ with a constant that changes with the sizes. The time of the two sorts of the list on random items fits
  $n^2 \lg n$, which is not what they do.
- `master` takes $f(n) = n^k \lg^p n$ only, and it decides that $k$ is equal to $\log_b a$ when they differ by less than
  $10^{-9}$.
- The dynamic array counts writes, and not the time of an allocation or the memory that stays empty.

## Beyond the assignment

- The fit of the measurements to the candidate growths: `run fit`, and `run fit --metric time` for the times.
- The standard deviation of the quick sort, which says how far from the average one input can be: the band of the
  chart `sorts`.
- A solver that shows the recursion tree of a recurrence, also where the master theorem does not apply:
  `run master 2 2 1 1`.
- An array that gives places back, and the rule that makes it copy everything at each step: scene 6 of `demo`.

## References

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. See [algorithms and data structures references](../../docs/references/algorithms-and-data-structures.md).
- DASGUPTA, S.; PAPADIMITRIOU, C.; VAZIRANI, U. Algoritmos. 1. ed. McGraw-Hill Brasil, 2009. See [algorithms and data structures references](../../docs/references/algorithms-and-data-structures.md).
- GREENE, D. H.; KNUTH, D. E. Mathematics for the analysis of algorithms. 3. ed. Birkhäuser, 2007. See [algorithms and data structures references](../../docs/references/algorithms-and-data-structures.md).
- The papers on the notation, the master theorem, the quick sort and amortised analysis are in the
  [concept note](../notes/algorithm-analysis.md#references).
