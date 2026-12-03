**English** · [Português](randomised-algorithms.pt-BR.md)

# Randomised algorithms

An algorithm that throws dice gives up a promise and gets another one. Quicksort stops promising a fast sort for lucky inputs, and
promises a fast sort, on average, for every input. The Miller-Rabin test stops being always right, and is wrong as rarely as one
asks. A Bloom filter keeps a few bits for each key, and says yes to a few keys that it never saw. The analysis says how much each
one gives up, and this note does it for four of them.

**Before reading:** expectation, variance and the [binomial distribution](binomial-distribution.md); modular exponentiation, in
[RSA](../../security/notes/rsa.md).
**In this repository:** [randomised-algorithms](../randomised-algorithms/README.md) runs every experiment below. The primes become
keys for [security/rsa](../../security/rsa/README.md).

## Two kinds of randomised algorithm

- A **Las Vegas** algorithm is always right, and its time is random. Quicksort with a random pivot is one.
- A **Monte Carlo** algorithm has a bounded time, and its answer is wrong with a probability that can be computed. The Miller-Rabin
  test and the Bloom filter are of this kind, and both are wrong on one side only.

In both, the probability is over the random numbers of the algorithm, and the input can be the worst there is. The sentence
"quicksort is fast on average" has two meanings: on average over the inputs, for a fixed pivot, and on average over the dice, for
each input. Only the second one protects from an enemy who chooses the input.

## Quicksort with a random pivot

### How it works

1. Choose one of the $n$ items, each with probability $1/n$: the pivot.
2. Compare the other $n - 1$ with it, and put the smaller ones before it and the larger ones after it.
3. Sort both sides in the same way.

### The expected number of comparisons

Call the items in order $z_1 < z_2 < \dots < z_n$, wherever they are in the input. Two of them, $z_i$ and $z_j$ with $i < j$, are
compared at most once, because one of them is the pivot then, and the pivot is never seen again. Are they compared at all? As long
as no pivot came from $z_i, z_{i+1}, \dots, z_j$, these items stay together. The first pivot that comes from them decides: if it is
$z_i$ or $z_j$, the two are compared, and if it is one in the middle, they go to different sides and never meet. Each of the
$j - i + 1$ items is the first one with the same probability, so

$$
P(z_i \text{ and } z_j \text{ are compared}) = \frac{2}{j - i + 1} .
$$

The expectation of a sum is the sum of the expectations, even when the terms depend on each other. With $k = j - i + 1$, there are
$n + 1 - k$ pairs for each $k$:

```math
\mathrm{E}\,C_n = \sum_{i < j} \frac{2}{j - i + 1} = \sum_{k=2}^{n} (n + 1 - k) \frac{2}{k} = 2(n + 1) H_n - 4n ,
\qquad H_n = 1 + \frac12 + \dots + \frac1n .
```

$H_n$ is close to $\ln n + 0.5772$, so $`\mathrm{E}\,C_n \approx 2 n \ln n \approx 1.39\, n \log_2 n`$, and the order of the input
is nowhere in the formula.

### Worked example

Five items: $`H_5 = 137/60`$, and the formula gives $12 \cdot 137/60 - 20 = 37/5 = 7.4$ comparisons, between a minimum of 6 and a
maximum of 10. The tests go through every way to choose the pivots of up to 6 items, with fractions, and find these means exactly,
and the same probabilities for each of the 24 orders of 4 items.

200 sorts of inputs that were already in order, the worst there is for the first item as the pivot:

| $n$ | mean measured | expected | interval of one failure in a million |
|---:|---:|---:|:---|
| 10 | 24.48 | 24.437 | 23.029 to 26.045 |
| 100 | 642.26 | 647.85 | 626.41 to 672.11 |
| 1,000 | 10,950.9 | 10,985.9 | 10,754.3 to 11,245.2 |

With the first item as the pivot, 1,000 items in order take 499,500 comparisons, the $n(n - 1)/2$ of the worst case.

### The luck

A mean alone does not say how often a sort is slow. The number of comparisons has variance

$$
\sigma_n^2 = 7n^2 - 4(n + 1)^2 H_n^{(2)} - 2(n + 1)H_n + 13n , \qquad H_n^{(2)} = \sum_{k=1}^{n} \frac{1}{k^2} .
$$

$H_n^{(2)}$ tends to $\pi^2/6$, so $\sigma_n$ grows like $`0.65\,n`$, and the mean like $n \ln n$: the larger the input, the closer
to the mean. The whole law comes from a recurrence on the rank of the first pivot. With 30 items the mean is 127.69, the standard
deviation 15.66, and twice the mean or more happens with probability $9.46 \times 10^{-7}$. The worst case needs the smallest or the
largest item in every choice, which has probability $2/n \cdot 2/(n-1) \cdots 2/2 = 2^{n-1}/n!$. That is $2.02 \times 10^{-24}$ for
30 items.

20,000 sorts of 30 items, and the exact law. The two lines are almost one:

```mermaid
xychart-beta
    title "20,000 sorts of 30 items"
    x-axis "comparisons, from" ["96", "104", "112", "120", "128", "136", "144", "152", "160", "168", "176", "184", "192", "200"]
    y-axis "% of the sorts"
    line [0.98, 11.94, 22.12, 22.49, 16.06, 11.64, 6.86, 4.00, 1.96, 0.99, 0.50, 0.26, 0.10, 0.04]
    line [0.95, 11.57, 22.39, 21.96, 16.76, 11.32, 6.90, 3.93, 2.12, 1.09, 0.54, 0.25, 0.12, 0.05]
```

### In the code

`randomised/quicksort.py`, `partition`. The comparison is a function like the one of `qsort` in C, and that is where the comparisons
are counted. Items equal to the pivot go to a third part in the middle, so a list of $n$ equal items takes one pass of $n - 1$
comparisons.

## The Miller-Rabin test

### How it works

Trial division finds a factor of $n$ after up to $\sqrt n$ steps, and a number of 600 digits has no hope. A primality test can do
without the factor: it needs only something that is true for every prime, and false for $n$.

Fermat's theorem is the first idea: if $n$ is prime and $a$ is not a multiple of it, $a^{n-1} \equiv 1 \pmod n$. But there are
composites for which this holds for every $a$ that has no factor in common with $n$: the **Carmichael numbers**, and the first one
is $561 = 3 \cdot 11 \cdot 17$.

The second idea is about square roots. Modulo a prime, if $x^2 \equiv 1$, the prime divides $(x - 1)(x + 1)$, so it divides one of
the two, and $x \equiv \pm 1$. A number with another square root of 1 is composite. The test looks for one on the way to $a^{n-1}$:

```text
write n - 1 = 2^s d, with d odd
draw a from 2 to n - 2
x = a^d mod n
if x is 1 or n - 1: n passes
repeat s - 1 times:
    x = x^2 mod n
    if x is n - 1: n passes
n is composite, and a is the witness
```

A prime always passes. Its last term $a^{n-1}$ is 1, so the sequence $a^d, a^{2d}, a^{4d}, \dots$ reaches 1, and the term before the
first 1 is a square root of 1 other than 1, so it is $n - 1$, unless the sequence starts at 1.

### Worked example

$561 - 1 = 2^4 \cdot 35$, and $a = 2$:

```mermaid
flowchart LR
    A["2^35 = 263"] -->|squared| B["166"] -->|squared| C["67"] -->|squared| D["1"]
```

The next square would be $2^{560} = 1$, and Fermat's test is satisfied. But $67^2 \equiv 1$, and 67 is neither 1 nor 560, so 561 is
composite. The strange root even gives a factor: $\gcd(67 - 1, 561) = 33$.

For $91 = 7 \cdot 13$, $90 = 2 \cdot 45$ and there is only one term. $2^{45} \equiv 57$, so 2 is a witness. $9^{45} \equiv 1$ and
$10^{45} \equiv 90$, so 9 and 10 are **strong liars**: 91 passes with them.

### How many liars there are

Let $n$ be odd and composite, with $r$ different primes $p$, and $n - 1 = 2^s d$. By the Chinese remainder theorem, a base is a
choice of one residue for each prime power in $n$, and an equation modulo $n$ is the same equation modulo each of them. Modulo $p^k$
the residues without the factor $p$ are the powers of one of them, and in such a group with $g$ elements, $x^m = 1$ has $\gcd(m, g)$
solutions. Here $g = p^{k-1}(p - 1)$. As $p$ divides $n$, it does not divide $n - 1$, so only $p - 1$ matters:

- $a^d \equiv 1$ has $\gcd(d, p - 1)$ solutions for each prime;
- $a^{2^j d} \equiv -1$ has $2^j \gcd(d, p - 1)$ solutions when $2^{j+1}$ divides $p - 1$, and none otherwise.

With $2^v$ the largest power of two that divides $p - 1$ for all the primes of $n$, the second equation has solutions modulo every
prime only for $j < v$. Adding up, the number of liars from 1 to $n - 1$ is

$$
S(n) = \left(1 + \sum_{j=0}^{v-1} 2^{jr}\right) \prod_{p \mid n} \gcd(d, p - 1)
     = \left(1 + \frac{2^{rv} - 1}{2^r - 1}\right) \prod_{p \mid n} \gcd(d, p - 1) .
$$

This is the formula of Monier. Rabin and he proved that it is never above a quarter of the bases that have no factor in common with
$n$, for $n > 9$. The bases 1 and $n - 1$ always lie, and the program never draws them.

| $n$ | factors | $S(n)$ | share of the $n - 1$ bases |
|---:|:---|---:|---:|
| 91 | $7 \cdot 13$ | 18 | 20.00% |
| 561 | $3 \cdot 11 \cdot 17$ | 10 | 1.79% |
| 2,047 | $23 \cdot 89$ | 242 | 11.83% |
| 88,831 | $211 \cdot 421$ | 22,050 | 24.82% |

The last one has primes $p$ and $2p - 1$, which is how a composite comes close to the quarter. Fermat's test has 320 liars for 561,
all the bases without a common factor.

### The error

Each round draws a new base, so a composite passes $t$ rounds with probability at most $4^{-t}$, whatever $n$ is. For $t = 20$ this
is $9.1 \times 10^{-13}$.

It is not the probability that a number that passed is composite. That one depends on where the number came from: if all the
candidates are composite, every one that passes is a mistake. For a candidate drawn from a range with $\pi$ primes and the
composites $c$,

$$
P(\text{composite} \mid \text{it passed } t \text{ rounds}) = \frac{\sum_c \ell_c^t}{\pi + \sum_c \ell_c^t} ,
$$

where $\ell_c$ is the share of the liars of $c$. For the odd numbers from 32,768 to 46,340, the candidates for the keys below, it is
0.264% after one round, far below the quarter, because most composites have few liars. Damgård, Landrock and Pomerance proved bounds
of this kind for large numbers.

### Fixed bases

For small numbers the dice are not needed. The smallest composite that deceives the base 2 is 2,047, the smallest one that deceives
2 and 3 is 1,373,653, and so on. All the primes up to 41 together are right below 3,317,044,064,679,887,385,961,981. These limits
came out of searches by computer, and each row of `PROVEN` in `randomised/miller_rabin.py` names its paper. A list of fixed bases is
proven only up to its limit. Above it somebody may have prepared a composite for exactly those bases, and random bases are the
answer.

### Primes for RSA

Among the numbers near $x$ about one in $\ln x$ is prime, so one odd number in $\ln(x)/2$. The search for a prime draws odd numbers
until one passes. The program of [security/rsa](../../security/rsa/README.md) reads a modulus below $2^{31}$, so the primes are
drawn between $2^{15}$ and 46,340, the largest number whose square is below $2^{31}$. Both have 16 bits and the modulus has 31. The
6,786 odd numbers of the range have 1,280 primes, one in 5.3.

### Cost

A round makes at most $2 \log_2 n$ multiplications modulo $n$, and trial division makes $\sqrt n / 2$ divisions for a prime. Each
line is one of the two, for the same primes. Trial division wins up to about six digits, and then loses by another factor of ten for
every two digits:

```mermaid
xychart-beta
    title "Operations to be sure of a prime"
    x-axis "digits of the prime" ["4", "6", "8", "10", "12"]
    y-axis "log10 of the operations"
    line [1.61, 2.65, 3.62, 4.49, 5.60]
    line [2.47, 2.69, 2.84, 3.00, 3.05]
```

### In the code

`randomised/miller_rabin.py`, `sequence`: the terms above, until the test knows the answer.

```python
s, d = decompose(n)
terms = [pow(base, d, n)]
while terms[-1] not in (1, n - 1) and len(terms) < s:
    terms.append(terms[-1] * terms[-1] % n)
```

## The Bloom filter

### How it works

A set that answers "was this key added?" in a few bits for each key, whatever the size of the keys. It is an array of $m$ bits, all
off, and $k$ hash functions that send a key to $k$ positions. To add a key, turn on its $k$ bits. To ask for a key, look at its $k$
bits: if one is off, the key was never added, for sure. If all are on, it may have been added, or other keys turned them on: a **false
positive**.

### Worked example

32 bits and 3 positions for each key. `pastel` goes to 12, 27 and 10, `coxinha` to 12, 31 and 18, `pamonha` to 28, 9 and 22, and
`brigadeiro` to 3, 30 and 25. They share the bit 12, so 11 bits are on:

```text
bits   ...#.....##.#.....#...#..#.##.##  (11 on, bit 0 first)
bytes  08 16 44 da
```

`quibe` goes to 3, 4 and 5. Bit 4 is off, so it was never added. `pudim` goes to 27, 18 and 9: the first is on because of `pastel`,
the second because of `coxinha` and the third because of `pamonha`. The filter says maybe, and it is wrong.

### The rate of false positives

Say that the positions are uniform and independent. Adding $n$ keys is $kn$ throws at $m$ bits, and one bit is missed by all of them
with probability $(1 - 1/m)^{kn} \approx e^{-kn/m}$. The usual formula takes the $k$ bits of a stranger as independent:

$$
f = \left(1 - \left(1 - \frac1m\right)^{kn}\right)^k \approx \left(1 - e^{-kn/m}\right)^k .
$$

More hash functions ask for more bits that are on, and also turn more of them on. The best $k$ is where half of the bits are on.
Write $q = e^{-kn/m}$. Then $k = -(m/n) \ln q$ and $`\ln f \approx -(m/n) \ln q \, \ln(1 - q)`$, which does not change when $q$ and
$1 - q$ trade places and is the smallest at $q = 1/2$:

```math
k = \frac mn \ln 2 , \qquad f \approx 2^{-k} , \qquad \frac mn = \frac{\log_2 (1/f)}{\ln 2} \approx 1.44 \log_2 \frac1f .
```

For 1% this is 9.59 bits for each key, so 1,000 names take 1,199 bytes, however long the names are.

### The exact rate

The bits of the array are not independent, because the same throws decide all of them. Let $X$ be the number of bits that are on. A
stranger passes with probability $(X/m)^k$, and the rate is

```math
\mathrm{E} \left(\frac Xm\right)^k = \sum_{x} \binom mx \frac{x! \, S(kn, x)}{m^{kn}} \left(\frac xm\right)^k ,
```

where $S(kn, x)$, a Stirling number of the second kind, counts the ways to split the $kn$ throws into $x$ groups, one for each bit
that is on. The usual formula is $`(\mathrm{E}\, X/m)^k`$, which is smaller, because $x^k$ is convex. The smallest case shows it: 2
bits, one key and 2 hash functions. Both throws hit the same bit with probability 1/2, so the rate is
$\frac12 \cdot \frac14 + \frac12 \cdot 1 = \frac58$, and the formula says $\left(\frac34\right)^2 = \frac{9}{16}$. With thousands of
bits the difference is gone: 8,000 bits for 1,000 keys have rate 0.021594, and the formula 0.021583.

1,000 keys and 50,000 strangers, with the best $k$ for each size. One line is measured and the other is exact:

```mermaid
xychart-beta
    title "False positives with the best k"
    x-axis "bits per key" ["2", "4", "6", "8", "10", "12"]
    y-axis "% of the strangers"
    line [39.58, 14.86, 5.71, 2.30, 0.86, 0.36]
    line [39.35, 14.69, 5.61, 2.16, 0.82, 0.31]
```

### The hash functions

The analysis asks for $k$ uniform and independent functions. The program computes one 64-bit hash of the key and cuts it in two
halves $a$ and $b$, with $b$ made odd, and the positions are $(a + i b) \bmod m$ for $i = 0, \dots, k - 1$. Kirsch and Mitzenmacher
proved that with two hashes instead of $k$ the rate tends to the same value as the filter grows with $m/n$ fixed. For small filters
it does not: with 10 keys and 80 bits the rate is about 40% above the ideal one, and with 1,000 keys and 8,000 bits no difference
can be measured.

The hash is FNV-1a, whose last bytes barely reach the upper bits, followed by a mixing step. Without this step, names that end in
different digits land in patterns: for 2 bits and 1 position for each key, 23% of the strangers pass where the theory says 39.4%. It
looks better, and it is a sign that the theory says nothing about this filter: for 12 bits, the rate is twice the one of the theory.

### In the code

`randomised/bloom.py` has the filter and the formulas, and `c-checks/bloom.c` fills the same bits in C.

## Reservoir sampling

### How it works

Choose $k$ items of a stream, every group of $k$ with the same probability, reading it once and without knowing how many there are. **Algorithm
R**:

1. Keep the first $k$ items.
2. For the item number $t > k$, draw a whole number from 0 to $t - 1$. If it is below $k$, the item replaces the one in that place.

### Why it is fair

By induction on the number of items. After $k$ items there is only one group. Suppose that after $t - 1$ items every group of $k$
has probability $1/\binom{t-1}{k}$, and let the item $t$ arrive, which enters with probability $k/t$:

- A group without the item $t$ has to be there already, and the new one has to stay out:

  $`\displaystyle \frac{1}{\binom{t-1}{k}} \cdot \frac{t - k}{t} = \frac{1}{\binom tk} .`$

- A group with the item $t$ is there when the other $k - 1$ were, with one of the $t - k$ other items in the place that is replaced:

  $`\displaystyle (t - k) \cdot \frac{1}{\binom{t-1}{k}} \cdot \frac1t = \frac{1}{\binom tk} .`$

Both steps use $\binom tk = \frac{t}{t - k} \binom{t-1}{k}$. Each item is then in the sample with probability $k/n$, the first and
the last alike. This is more than the same chance for each item: choosing $k$ neighbours at random also gives every item the same
chance when the stream is a circle, and it is not a random group.

### Worked example

$k = 2$ and the items A, B, C, D. After B the sample is {A, B}. C enters with probability 2/3, in the place of A or of B, so {A, B},
{B, C} and {A, C} have 1/3 each. D enters with probability 2/4. {A, B} stays with probability $\frac13 \cdot \frac12 = \frac16$, and
{A, D} comes from {A, B} or {A, C}, with $2 \cdot \frac13 \cdot \frac14 = \frac16$. There are six groups, and each has 1/6. The
tests count all the outcomes like this for up to 8 items.

### Cost

R draws a random number for each item after the first $k$, and almost all of them say no. The item $t$ enters with probability
$k/t$, so the expected number of changes is

```math
\sum_{t=k+1}^{n} \frac kt = k\,(H_n - H_k) \approx k \ln \frac nk ,
```

60.5 for 5 of 1,000,000 items. **Algorithm L**, of Li, draws only for those. Give each item a uniform number between 0 and 1 and
keep the $k$ items with the smallest numbers, which is a fair sample. All that has to be known is $w$, the largest number in the
reservoir. The next item enters with probability $w$, so the number of items to skip is geometric, and one uniform number $u$ gives
it: $\lfloor \ln u / \ln(1 - w) \rfloor$. The new $w$ is the largest of $k$ uniform numbers below the old one, which is $w u^{1/k}$.
For 5 of 1,000,000 items, R drew 999,995 numbers, and L 173. Both still read the whole stream.

### In the code

`randomised/reservoir.py`. The numbers $w$ become tiny in a long stream, so the program keeps $\ln w$ and not $w$.

## How to test a program that throws dice

A test that compares a measured frequency with a probability has to accept some distance. A distance that was guessed is either so
small that a right program fails now and then, or so large that a wrong one passes. The distance can be computed instead:

1. Choose how often a right program may fail. Here it is one time in a million for each check.
2. Find the interval that the measured value leaves with that probability. A count of successes in $N$ independent runs is binomial,
   and its two tails are added up, value by value, until half of the million-th is used on each side.
3. With many counts in one check, such as the 20 places of a queue, the probability that any of them leaves its interval is at most
   the sum. So each one gets a twentieth.

The mean number of comparisons of 200 sorts is not binomial, and its exact law takes too long for 1,000 items. Chernoff's bound
gives an interval that is a little wider: for every $t > 0$,

```math
P(\bar C - \mathrm{E}\,C \ge x) \le e^{-N \left(t x - \ln \mathrm{E}\, e^{t (C - \mathrm{E}\,C)}\right)} ,
```

and the same recurrence that gives the mean gives $`\mathrm{E}\, e^{tC}`$. The false positives of one filter are not binomial
either: all the questions go to the same filter, with the same $X$, so their count is a mixture of binomials.

The other half of the test is a wrong program. A reservoir that draws from one place too few, a pivot from the first tenth of the
input and a filter without the mixing step are all rejected by the same checks.

## Common mistakes

- **Saying that quicksort is slow for an input in order.** It is, for a fixed pivot. With a random one no input is worse than
  another.
- **Reading $4^{-t}$ as the probability that the number is composite.** It is the probability that a composite passes.
- **Using Fermat's test alone.** A Carmichael number passes with every base that has no common factor.
- **Using fixed bases above their limit**, or a generator with a known seed for a number that somebody else chose.
- **Removing a key from a Bloom filter** by turning off its bits. They may belong to other keys, and the filter starts to forget.
- **Adding more keys than the filter was made for.** Nothing fails, and the rate grows in silence.
- **Keeping an item of a stream with probability $k/n$ each.** The size of the sample is then random, and $n$ has to be known.
- **Raising the tolerance of a test until it passes.**

## Check yourself

1. Why is the probability that $z_1$ and $z_n$ are compared $2/n$, and why is it 1 for neighbours?
2. How many comparisons are expected for 100 items? Check with `python -m randomised sort --sizes 100`. (647.85.)
3. Find the sequence of 341 for $a = 2$. Is 2 a liar for Fermat's test, and for this one? (340 = 4 · 85, and $2^{85} \equiv 32$,
   $32^2 \equiv 1$: only for Fermat's.)
4. How many bits for each key does a rate of 0.1% need, and how many hash functions? (14.4 and 10.)
5. In the filter of 32 bits, which of `pudim`, `quibe` and `sushi` would still be answered right after adding a key at the positions
   4 and 5? Try `python -m randomised bits`. (Only `sushi`.)
6. Why does the sample of algorithm R keep its first item in its first place, if it stays at all? What would make the order random
   too?

## References

- MOTWANI, R.; RAGHAVAN, P. Randomized algorithms. Cambridge University Press, 1995. Las Vegas and Monte Carlo algorithms, and
  quicksort in the first chapter.
- MITZENMACHER, M.; UPFAL, E. Probability and computing: randomized algorithms and probabilistic analysis. Cambridge University
  Press, 2005. Chernoff bounds, the analysis of quicksort and Bloom filters.
- HOARE, C. A. R. Quicksort. The Computer Journal, 5(1), 10-16, 1962. The algorithm, by its author.
- MCDIARMID, C. J. H.; HAYWARD, R. B. Large deviations for quicksort. Journal of Algorithms, 21(3), 476-507, 1996. How unlikely a
  slow sort is.
- MILLER, G. L. Riemann's hypothesis and tests for primality. Journal of Computer and System Sciences, 13(3), 300-317, 1976. The
  test, with fixed bases that are enough if the extended Riemann hypothesis holds.
- RABIN, M. O. Probabilistic algorithm for testing primality. Journal of Number Theory, 12(1), 128-138, 1980. The random bases and
  the quarter.
- MONIER, L. Evaluation and comparison of two efficient probabilistic primality testing algorithms. Theoretical Computer Science,
  12(1), 97-108, 1980.
  The number of liars.
- DAMGÅRD, I.; LANDROCK, P.; POMERANCE, C. Average case error estimates for the strong probable prime test. Mathematics of
  Computation, 61(203), 177-194, 1993. The error for a random candidate.
- BLOOM, B. H. Space/time trade-offs in hash coding with allowable errors. Communications of the ACM, 13(7), 422-426, 1970. The
  filter.
- BOSE, P. et al. On the false-positive rate of Bloom filters. Information Processing Letters, 108(4), 210-213, 2008. The exact
  rate.
- KIRSCH, A.; MITZENMACHER, M. Less hashing, same performance: building a better Bloom filter. Random Structures & Algorithms,
  33(2), 187-218, 2008.
  Two hash functions in the place of $k$.
- VITTER, J. S. Random sampling with a reservoir. ACM Transactions on Mathematical Software, 11(1), 37-57, 1985. Algorithm R, and
  faster ones.
- LI, K.-H. Reservoir-sampling algorithms of time complexity O(n(1 + log(N/n))). ACM Transactions on Mathematical Software, 20(4),
  481-493, 1994. Algorithm L.

Where and when each entry was checked is in the
[probability and statistics references](../../docs/references/probability-and-statistics.md), with the papers on the fixed bases and
the document of the FNV hash.
