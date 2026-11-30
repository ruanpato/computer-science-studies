**English** · [Português](README.pt-BR.md)

# Binomial calculator in the terminal

Two programs, one in C and one in Fortran, that ask for the number of trials $n$, the number of successes
$x$ and the probability of success $p$, and print the binomial probability of exactly $x$ successes, of at
most $x$, of at least $x$, or all five probabilities around $x$ at once. Both ask the same questions, reject
the same inputs and print the same lines, byte for byte.

| | |
|---|---|
| Area | [Probability and statistics](../../README.md) |
| Language and tools | C (GNU C11), GCC, Make, clang-format, Valgrind (Memcheck); Fortran 2018, gfortran, fprettify; Python 3 for the shared cases |
| Runs in | `c-cpp` |

## What it asks

A calculator of the binomial distribution in the terminal, in C and in Fortran. It reads four values, one
after the other, and prints the probability that was asked for, as a fraction and as a percentage.

- $n$, the number of trials, a whole number from 1 to 20;
- $x$, the number of successes, a whole number from 0 to $n$;
- $p$, the probability of success in one trial, in the interval $[0, 1]$; the program prints $q = 1 - p$;
- a condition: `0` for $P(X = x)$, `1` for $P(X \le x)$, `2` for $P(X \ge x)$, or `-1` for all five of
  $P(X = x)$, $P(X \le x)$, $P(X < x)$, $P(X \ge x)$ and $P(X > x)$;
- an input out of range, or one that is not a number, stops the program with a message in red and exit
  status 1.

| Version | File | Numbers |
|---|---|---|
| C | `binomial_distribution.c` | `long double` for $n$, $x$, $p$ and the probabilities; the factorials in `long long int` |
| Fortran | `binomial_distribution.f90` | `real(16)`, quadruple precision, for $n$, $x$, $p$ and the probabilities; the factorials in 64-bit integers |

The [web version](../web/README.md) offers the same probabilities in the browser, for $n$ up to 1000.

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run probability-and-statistics/binomial-distribution/cli test              # build both, check the format and run the 39 checks
./run probability-and-statistics/binomial-distribution/cli run               # run the calculator in C
./run probability-and-statistics/binomial-distribution/cli run --fortran     # run the calculator in Fortran
./run probability-and-statistics/binomial-distribution/cli demo              # play four scenes through both programs
./run probability-and-statistics/binomial-distribution/cli build             # only build build/binomial-distribution and build/binomial-distribution-fortran
./run probability-and-statistics/binomial-distribution/cli shell             # open a shell in the c-cpp image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The input can also come from a pipe, one
value per line:

```sh
printf '5\n2\n0.1\n0\n' | ./run probability-and-statistics/binomial-distribution/cli run --fortran
```

### Natively

| System | Requirements | Build and run |
|---|---|---|
| Linux | `gcc`, `gfortran` and `make` from the package manager; `clang-format`, `valgrind`, `fprettify` and Python 3 for the tests | `make`, then `build/binomial-distribution` or `build/binomial-distribution-fortran`; `make test`; `sh demo.sh` |
| macOS | the Xcode command line tools (`xcode-select --install`) and gfortran (for example `brew install gcc`) | the Linux commands |
| Windows | WSL, with the Linux requirements | the Linux commands |

The commands were checked on Linux, inside the container (GCC 14.2, gfortran 14.2, clang-format 19.1,
Valgrind 3.24, fprettify 0.3.7, Python 3.13), and not on macOS or Windows.

### Example

The test case `at-least-3-of-5`, given through a pipe and shown without its colours; the Fortran program prints
exactly the same. The prompts follow each other on one line, because the values come from the pipe and are not
echoed:

```text
$ printf '5\n3\n0.55\n2\n' | ./run probability-and-statistics/binomial-distribution/cli run --fortran
Please enter the values:
{n} Number of trials (e.g. 10) -> {x} Number of successes desired (e.g. 5) -> {p} Probability of getting success in one trial (e.g. 0.5) -> {q} Probability of getting a failure in one trial -> 0.450000

Choose a condition [0 for = | 1 for <= | 2 for >= | -1 for 'all'] (e.g. 0) 
-> 
P(x>=3.000000) = 0.593127 = 59.31%

-------------------------
- n: 5.000000
- x: 3.000000
- p: 0.550000
- q: 0.450000
```

`./run probability-and-statistics/binomial-distribution/cli demo` plays four scenes with invented data (an
office cat that breaks mugs, a goalkeeper, a lottery ticket that never wins and a bakery that asks for too
many croissants), shows what the C program prints for each, checks that the Fortran program prints the same
and ends with `All 4 scenes passed: the C and Fortran versions agree.`

## Concepts

- **Binomial distribution.** The number of successes $X$ in $n$ independent trials, each with probability
  of success $p$, has $P(X = x) = \binom{n}{x} p^x (1-p)^{n-x}$. Both programs compute the binomial
  coefficient from three factorials, as an exact division of integers, and multiply it by the two powers.
- **Cumulative probabilities.** $P(X \le x)$ and $P(X \ge x)$ are sums of the formula over $0..x$ and over
  $x..n$; the strict ones leave out the term of $x$. One sum takes $O(n^2)$ multiplications, because each
  term computes its factorials again.
- **The limit $n \le 20$.** $20! \approx 2.43 \times 10^{18}$ is the largest factorial that fits in a 64-bit
  integer; $21!$ does not.
- **Same output in two languages.** The Fortran program writes each prompt with `advance='no'`, each number
  with the edit descriptor `F48.6` trimmed on the left, as C's `%Lf` writes it, and stops with
  `stop 1, quiet = .true.`, which sets the exit status without printing anything.

The full explanation, with the examples worked from these test cases, is in
[binomial distribution](../../notes/binomial-distribution.md).

## Tests

`tests/run-tests.sh`, which `make test` runs, gives each file of `tests/cases/` to both programs as their
input and compares what each prints, with its exit status, with the file of the same name in
`tests/expected/`: one expected file serves both. There are 39 checks:

- `build` and `build-fortran`: the builds with `gcc -std=gnu11 -Wall -Wextra -Wpedantic` and with
  `gfortran -std=f2018 -Wall -Wextra -pedantic` print no warning;
- `format` and `format-fortran`: `binomial_distribution.c` follows the `.clang-format` of the repository, and
  `binomial_distribution.f90` follows fprettify with an indentation of 4;
- `memcheck-all` and `memcheck-n-not-a-number`: under Memcheck, the C program reads no memory it did not set,
  with the five probabilities and with an input that is rejected;
- six cases of probabilities, for each program: $P(X = 2)$, $P(X \le 2)$ and $P(X \ge 2)$ for $n = 5$ and
  $p = 0.1$, $P(X \ge 3)$ for $n = 5$ and $p = 0.55$, the five probabilities of $x = 13$ for $n = 20$ and
  $p = 0.42$, and of $x = 20$ for $n = 20$ and $p = 1$;
- ten cases of input that is rejected, for each program: an $n$ above 20, an $x$ above $n$ or below zero, a
  $p$ above 1, an unknown condition, an $n$, $x$ or $p$ that is not a number, and an $n$ or $x$ that is not
  whole;
- `shared-cases`: [`../tests/compare.py`](../README.md#shared-cases) checks both programs against exact
  rational arithmetic on the 13 shared cases of the three versions and on 690 more inputs, every $x$ of every
  $n$ up to 20 for three values of $p$, within half of the sixth decimal.

```sh
./run probability-and-statistics/binomial-distribution/cli test
```

Each check prints `ok` or `FAILED` with a sentence that says what it shows; a failed check prints the
difference between the expected file and what the program printed. `sh tests/run-tests.sh --record` writes
the expected files again from what the C program prints now.

## Limitations

- $n$ goes only up to 20, because the factorials are computed in 64-bit integers; the web version, which
  adds logarithms, goes up to 1000.
- The condition offers $=$, $\le$ and $\ge$ on their own; $<$ and $>$ come only with the condition `-1`, and
  there is no probability of a range $x_1 \le X \le x_2$.
- The probabilities are printed with six decimals, so one below $5 \times 10^{-7}$ shows as `0.000000`; $n$,
  $x$, $p$ and $q$ are printed with six decimals too, as in `5.000000`.
- The programs do not print the mean $np$ or the variance $np(1-p)$; the web version does.
- The colours are always on: the programs do not read `--no-color` or the `NO_COLOR` variable. The demo
  removes them from what it shows when the output is not a terminal or `NO_COLOR` is set.
- Each run computes one set of values; there is no menu to compute another.
- The Fortran program reads each value from a line of its own, and reads the condition as a whole number:
  a condition of `1.5` is rejected, where the C program reads it as `1`.

## Beyond the assignment

- **A Fortran program that prints what the C one prints, byte for byte**, colours included, so that one set
  of expected files tests both: `sh tests/run-tests.sh` runs each case twice.
- **Exact arithmetic as the judge**: the shared cases and a sweep of 690 inputs are compared with fractions
  computed by Python's `math.comb` and `Fraction`, not with the output of either program:
  `python3 ../tests/compare.py --versions c,fortran`.
- **A scripted demo**: `./run probability-and-statistics/binomial-distribution/cli demo`.

## References

- MAGALHÃES, M. N.; LIMA, A. C. P. Noções de probabilidade e estatística. 7. ed. Edusp, 2011.
- BUSSAB, W. O.; MORETTIN, P. A. Estatística básica. 5. ed. Saraiva, 2002.
- BARBETTA, P. A.; REIS, M. M.; BORNIA, A. C. Estatística para cursos de engenharia e informática. 2. ed. Atlas, 2008.
- FELLER, W. An introduction to probability theory and its applications. 3. ed. Wiley, 1968. v. 1.

Where and when each entry was checked is in the
[probability and statistics references](../../../docs/references/probability-and-statistics.md).
