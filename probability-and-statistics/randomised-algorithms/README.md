**English** · [Português](README.pt-BR.md)

# Randomised algorithms

Quicksort with a random pivot, the Miller-Rabin primality test, a Bloom filter and reservoir sampling. Each one throws dice, each
one comes with a promise about its luck, and each promise is checked: first on every outcome of a small run, with fractions, and
then by measuring, with a tolerance that was computed and not guessed. The primes become keys for the RSA program of this
repository, and the Bloom filter is a format that a C program fills bit by bit.

| | |
|---|---|
| Area | [Probability and statistics](../README.md) |
| Language and tools | Python 3.12 or newer, with the standard library for the algorithms, NumPy for the exact laws and matplotlib for the charts; SciPy in the tests; ruff; unittest; C (C11) in [c-checks](c-checks/README.md) |
| Runs in | `python` |

It is written in Python because its integers have no size, which a primality test needs, and because its fractions make the exact
means exact. `randomised/miller_rabin.py` uses only the standard library, so other works can import it.

## What it asks

- implement quicksort with a random pivot, count its comparisons and compare the mean with the expected number;
- implement the Miller-Rabin test with a chosen number of rounds, and use it to draw primes that fit the RSA program of this
  repository;
- implement a Bloom filter, and compare its measured rate of false positives with the formula;
- implement reservoir sampling, and show that every item is chosen with the same frequency;
- explain the analysis of each algorithm with its formulas.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run probability-and-statistics/randomised-algorithms test                 # ruff and the 97 tests
./run probability-and-statistics/randomised-algorithms run sort             # the comparisons of quicksort against the formula
./run probability-and-statistics/randomised-algorithms run spread           # how they vary, with the exact law
./run probability-and-statistics/randomised-algorithms run prime 561 97     # tests numbers, and shows the reasons
./run probability-and-statistics/randomised-algorithms run liars            # the bases that deceive the test
./run probability-and-statistics/randomised-algorithms run race             # against trial division, counted and timed
./run probability-and-statistics/randomised-algorithms run rsa              # keys for security/rsa; --lines prints its input
./run probability-and-statistics/randomised-algorithms run bloom            # false positives against the exact rate
./run probability-and-statistics/randomised-algorithms run bits             # a filter of 32 bits, drawn
./run probability-and-statistics/randomised-algorithms run hashing          # two ways to make the positions, against ideal ones
./run probability-and-statistics/randomised-algorithms run reservoir        # how often each place of a queue wins
ls | ./run probability-and-statistics/randomised-algorithms run pick 3      # three lines of any input, at random
./run probability-and-statistics/randomised-algorithms run plot             # five SVG charts in build/plots
./run probability-and-statistics/randomised-algorithms demo                 # eight scenes, each one checked
./run probability-and-statistics/randomised-algorithms shell                # a shell in the python image
./run probability-and-statistics/randomised-algorithms/c-checks test        # the keys and the filter beside C programs
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. `--seed` changes the dice, and `--runs`, `--sizes` and `--queries`
the size of an experiment. `--no-color` (before the command) or the `NO_COLOR` variable turns the colours off, and
`python -m randomised --help` lists the commands.

### Natively

| System | Requirements | Commands, from this folder |
|---|---|---|
| Linux | Python 3.12 or newer and `pip install numpy`; `pip install scipy matplotlib` for the tests and `plot`; ruff for the format and lint checks | `python3 -m randomised sort`, `python3 -m randomised demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | the same | the same |
| Windows | the same, in PowerShell, or `uv` | `uv run --no-project --with numpy python -m randomised demo` and `uv run --no-project --with numpy --with scipy --with matplotlib python -m unittest discover -s tests -v` |

`sort`, `prime`, `liars`, `race`, `rsa`, `bits`, `reservoir` and `pick` need no library. The tests and every command of this README
ran in the container (Python 3.14.10, NumPy 2.5.5, SciPy 1.18.1, matplotlib 3.11.2, ruff 0.17.6). Nothing was run natively with
NumPy: the Windows machine of this work has Python only through `uv`, without it.

### Example

Four numbers, with the reason of each answer (`run prime`):

```text
561 is composite: round 1 found a witness, 123.
  n - 1 = 2^4 * 35
  123^35 = 285 -> 441 -> 375 -> 375
  The fixed bases, which are proven here: composite.
3,215,031,751 is composite: round 1 found a witness, 1,372,175,474.
  n - 1 = 2^1 * 1,607,515,875
  1,372,175,474^1,607,515,875 = 1,085,871,652
  The fixed bases, which are proven here: composite.
2,147,483,647 passed 20 rounds. A composite does so with probability 9.1e-13 at most.
  n - 1 = 2^1 * 1,073,741,823
  2^1,073,741,823 = 1
  The fixed bases, which are proven here: prime.
1,433,895,289 is composite: round 1 found a witness, 1,054,209,174.
  n - 1 = 2^3 * 179,236,911
  1,054,209,174^179,236,911 = 221,466,124 -> 1,117,746,132 -> 343,196,090
  The fixed bases, which are proven here: composite.
```

A key and a message of `run rsa --lines`, read by the C program of [security/rsa](../../security/rsa/README.md), which breaks the
key and prints the message:

```sh
./run probability-and-statistics/randomised-algorithms run rsa --lines --keys 1
echo "1308309473 65537 88686178" | ./run security/rsa run     # prints 1112369116
```

## Concepts

The derivations, with worked examples and charts, are in the note [Randomised algorithms](../notes/randomised-algorithms.md). In
short:

### Quicksort

The pivot is each of the $n$ items with probability $1/n$. The $i$-th and the $j$-th smallest items are compared only if one of the
two is the first pivot among the $j - i + 1$ items from one to the other, so the probability is $2/(j - i + 1)$, and the expected
number of comparisons is

```math
\mathrm{E}\,C_n = \sum_{i<j} \frac{2}{j - i + 1} = 2(n + 1)H_n - 4n \approx 1.39\, n \log_2 n , \qquad H_n = \sum_{k=1}^{n} \frac1k .
```

It holds for $n$ different items in any order, because the dice are in the algorithm and not in the input. The standard deviation
grows like $`0.65\,n`$, more slowly than the mean, and the worst case, $n(n-1)/2$, has probability $2^{n-1}/n!$.

### Miller-Rabin

Write $n - 1 = 2^s d$ with $d$ odd. For a prime $n$ and any base $a$, the sequence $a^d, a^{2d}, a^{4d}, \dots$ modulo $n$ starts at
1 or has $n - 1$ among its first $s$ terms, because 1 has no other square root modulo a prime. A base that does neither proves that
$n$ is composite. An odd composite with $r$ different primes has

```math
S(n) = \left(1 + \frac{2^{rv} - 1}{2^r - 1}\right) \prod_{p \mid n} \gcd(d, p - 1) \le \frac{n - 1}{4}
```

bases that fail to prove it, where $2^v$ is the largest power of two that divides $p - 1$ for all its primes. So $t$ rounds with
random bases are wrong with probability at most $4^{-t}$, for every $n$, and only for composites. Below
3,317,044,064,679,887,385,961,981 fixed bases are never wrong, and `is_prime` uses them.

### Bloom filter

$n$ keys turn on $k$ of $m$ bits each, and a key that was never added passes when its $k$ bits are on:

```math
f \approx \left(1 - e^{-kn/m}\right)^k , \qquad \text{the smallest at } k = \frac mn \ln 2 , \text{ where } f \approx 2^{-k} \approx 0.6185^{m/n} .
```

The formula takes the bits as independent, and they are not. With $X$ bits on, the exact rate is $\mathrm{E}(X/m)^k$, which
`laws.py` computes by adding one throw at a time. A key that was added always passes.

### Reservoir sampling

Keep the first $k$ items. The item number $t$ draws a whole number below $t$, and if it is below $k$ it takes that place. By
induction every group of $k$ items has probability $`1/\binom tk`$ after $t$ items:

```math
\underbrace{\frac{1}{\binom{t-1}{k}} \cdot \frac{t - k}{t}}_{\text{a group without the item } t}
= \underbrace{(t - k) \cdot \frac{1}{\binom{t-1}{k}} \cdot \frac1t}_{\text{a group with it}} = \frac{1}{\binom tk} .
```

About $k \ln(n/k)$ items enter after the first $k$. Algorithm L draws random numbers only for them.

## The format of the filter

Another program, in another language, can read and fill the same bits. The hash functions are part of the format:

1. $h$ is the 64-bit FNV-1a hash of the bytes of the key (RFC 9923). It starts at `0xcbf29ce484222325`, and each byte is XORed into
   it before a multiplication by `0x100000001b3` modulo $2^{64}$.
2. $h$ is mixed by the last step of MurmurHash3: `h ^= h >> 33`, times `0xff51afd7ed558ccd`, `h ^= h >> 33`, times
   `0xc4ceb9fe1a85ec53`, `h ^= h >> 33`.
3. $a$ is the lower 32 bits of $h$, and $b$ the upper 32 bits with the lowest of them on. Both are whole numbers below $2^{32}$.
4. The positions are $(a + i b) \bmod m$ for $i = 0, 1, \dots, k - 1$, with sums of 64 bits, and $1 \le m \le 2^{32}$.
5. Bit $j$ is bit $j \bmod 8$, counted from the lowest, of byte $\lfloor j/8 \rfloor$, and there are $\lceil m/8 \rceil$ bytes.

A small case, with $m = 32$, $k = 3$ and the keys in UTF-8 (`run bits`):

| Key | FNV-1a | mixed | positions |
|---|---|---|---|
| `pastel` | `488f80deb9ff5c0c` | `132d2c2fc4af358c` | 12, 27, 10 |
| `coxinha` | `0a9f027f9a48cc91` | `582e3812be178d4c` | 12, 31, 18 |
| `pamonha` | `b99a1006cb984dcb` | `bd07c60df20574fc` | 28, 9, 22 |
| `brigadeiro` | `4cd5c0731c487ed1` | `5eb4dcfbb4326143` | 3, 30, 25 |

The bytes are `08 16 44 da`, with 11 bits on. `quibe` (3, 4, 5) and `sushi` (24, 15, 6) are not in it, and `pudim` (27, 18, 9) is a
false positive. `bloom.BloomFilter.array` holds the bytes, and [c-checks](c-checks/README.md) has the same format in C.
The [key-value store on an LSM-tree](../../databases/lsm-store/README.md) keeps one of these filters in each of its files.

## Results

1,000 keys, 50,000 strangers, and the best $k$ for each size:

| bits per key | $k$ | measured | exact rate | allowed |
|---:|---:|---:|---:|:---|
| 2 | 1 | 0.3958 | 0.39355 | 0.36558 to 0.42094 |
| 4 | 3 | 0.1486 | 0.14696 | 0.12764 to 0.16774 |
| 6 | 4 | 0.0571 | 0.056087 | 0.04712 to 0.0659 |
| 8 | 6 | 0.02302 | 0.021594 | 0.01692 to 0.0269 |
| 10 | 7 | 0.00864 | 0.008201 | 0.00586 to 0.0109 |
| 12 | 8 | 0.00362 | 0.0031454 | 0.00188 to 0.00464 |
| 16 | 11 | 0.00044 | 0.00045931 | 8.00e-05 to 0.00102 |

The usual formula is within 0.11% of the exact rate in all of them.

The operations that it takes to be sure of a prime, by trial division and by 20 rounds of Miller-Rabin (`run race`). They are the
same in every run:

| Prime | divisions | products modulo $n$ |
|---:|---:|---:|
| 6,577 | 41 | 295 |
| 803,053 | 448 | 490 |
| 70,563,109 | 4,200 | 688 |
| 3,889,816,061 | 31,184 | 989 |
| 645,150,880,961 | 401,606 | 1,123 |

The last prime took 98 ms by trial division and 0.5 ms by the test, each the median of five tries in the container, on a machine
that was also doing other things.

## Tests

`tests/run-tests.sh` runs three checks: `ruff format --check`, `ruff check` with the rules of `ruff.toml`, and the 97 tests of
`tests/` with unittest, each named after what it shows:

- `test_quicksort.py`: 3,000 lists against `sorted`; the mean, the variance and the law of the comparisons from every choice of the
  pivots, up to 6 items; each order of 4 items; the measured means;
- `test_miller_rabin.py`: trial division below 60,000; the Carmichael numbers below 30,000; the smallest strong pseudoprimes of each
  list of fixed bases; the number of liars against trying every base; how often the test is fooled; the primes drawn and the keys;
- `test_bloom.py`: the hash against the test vectors of the RFC; the small case above; 300 filters that never forget; the measured
  rates; the exact law against the Stirling numbers of the second kind and against SciPy;
- `test_reservoir.py`: every outcome of algorithm R for up to 8 items; the frequencies of both algorithms; a stream that can be read
  only once;
- `test_chance.py`: the tolerances against SciPy, and three wrong programs that the same checks reject;
- `test_note.py`: the numbers and the charts of the concept note and of this README, in both languages;
- `test_cli.py`: the interface from end to end, the reports against `tests/expected/`, the messages for wrong values, the colours,
  the demo and the charts.

```sh
./run probability-and-statistics/randomised-algorithms test
```

### How far a measured value may be

The tolerances are computed in `randomised/chance.py`. Each statistical check has an interval that a right program leaves with
probability at most $10^{-6}$, over all the seeds:

- a count of independent successes has the exact tails of the binomial, with half of the $10^{-6}$ on each side;
- the counts of many places or groups share the $10^{-6}$ among them;
- the false positives of one filter are a mixture of binomials, one for each number of bits that may be on;
- the mean of 200 sorts has Chernoff's bound, with the exact moment generating function of the number of comparisons.

The seeds are fixed, so the tests give the same answer in every run. There are 38 such checks, so a right program fails one of them
with another seed in at most 38 of a million cases. The filters are the exception: their keys are fixed, the guarantee is for ideal
hash functions, and the measurements of `run hashing` say how close to ideal these ones are. Checks like these, with smaller
experiments, were also run once with 100 other seeds, 2,100 checks in all, and none failed.

## Limitations

- The numbers come from the generator of Python, the Mersenne Twister, and nothing here tests it. Without a seed, the primes and the
  samples use the operating system.
- The keys have primes of 16 bits, because the C program reads whole numbers below $2^{31}$. They teach, and they protect nothing:
  that program breaks them by trial division.
- `random_prime` gives every prime of the range the same chance, and does not look for the other properties that a key in use needs.
- $4^{-t}$ is for a composite that was there before the bases were drawn. A seed that somebody knows takes that away.
- The positions of a key come from one hash of 64 bits. In small filters this is worse than ideal hash functions: about 40% more
  false positives with 10 keys and 80 bits, 5% with 100 keys and 800 bits, and nothing that could be measured with 1,000 keys and
  8,000 bits. With 16 bits for each key there may be a few percent more.
- The hash is not keyed. Somebody who chooses the keys can fill the filter or find false positives on purpose.
- The filter has no removal, does not grow, and does not count its keys. The program does not write it to a file: the format is the
  bytes in memory.
- Algorithm R and algorithm L choose a group, and its order is not random.
- The expected numbers of `sort` are for different items. Repeated ones cost less.
- The exact law of quicksort goes up to 100 items, and the one of the filter up to $2 \times 10^9$ throws times bits.
- The tests compare seeded runs with saved reports. Python and NumPy do not promise the same draws in every future version. If they
  change, `tests/expected/` and some numbers of the note have to be made again.

## Beyond the assignment

- **The exact laws beside the measured values**: the number of comparisons for every count, the false positives without the
  approximation, and the liars of each composite. `run spread`, `run bloom` and `run liars`.
- **Charts**: the false positives against the number of bits, the spread of quicksort, the liars, the race and the reservoir, as SVG
  files: `run plot`.
- **Miller-Rabin against trial division**, in operations and in time: `run race`.
- **Every outcome of a small run**, with fractions: `randomised/exhaustive.py` answers each question of a program in all the ways.
- **Wrong programs** that the tests must reject, and a hash without its mixing step: `run bloom --scheme raw`.
- **Algorithm L**, which skips the items that do not enter: `run reservoir`.
- **Fixed bases** with a proven limit, and the probability that a number that passed is composite, which is not $4^{-t}$.
- **Lines of any input, at random**: `run pick`.
- **The same keys and the same bits in C**: [c-checks](c-checks/README.md).
- **A scripted demo** in eight scenes, each one checked: `demo`.

## References

- MOTWANI, R.; RAGHAVAN, P. Randomized algorithms. Cambridge University Press, 1995.
- MITZENMACHER, M.; UPFAL, E. Probability and computing: randomized algorithms and probabilistic analysis. Cambridge University
  Press, 2005.
- HOARE, C. A. R. Quicksort. The Computer Journal, 5(1), 10-16, 1962.
- RABIN, M. O. Probabilistic algorithm for testing primality. Journal of Number Theory, 12(1), 128-138, 1980.
- MONIER, L. Evaluation and comparison of two efficient probabilistic primality testing algorithms. Theoretical Computer Science,
  12(1), 97-108, 1980.
- SORENSON, J.; WEBSTER, J. Strong pseudoprimes to twelve prime bases. Mathematics of Computation, 86(304), 985-1003, 2016.
- BLOOM, B. H. Space/time trade-offs in hash coding with allowable errors. Communications of the ACM, 13(7), 422-426, 1970.
- BOSE, P. et al. On the false-positive rate of Bloom filters. Information Processing Letters, 108(4), 210-213, 2008.
- KIRSCH, A.; MITZENMACHER, M. Less hashing, same performance: building a better Bloom filter. Random Structures & Algorithms,
  33(2), 187-218, 2008.
- VITTER, J. S. Random sampling with a reservoir. ACM Transactions on Mathematical Software, 11(1), 37-57, 1985.
- LI, K.-H. Reservoir-sampling algorithms of time complexity O(n(1 + log(N/n))). ACM Transactions on Mathematical Software, 20(4),
  481-493, 1994.
- RFC 9923. The FNV non-cryptographic hash algorithm. 2026.

Where and when each entry was checked, and the papers on the other lists of fixed bases, are in the
[probability and statistics references](../../docs/references/probability-and-statistics.md).
