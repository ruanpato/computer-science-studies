**English** · [Português](README.pt-BR.md)

# List 5: dynamic programming

The fifth problem list of [advanced programming techniques](../README.md), on dynamic programming. Each number
links to the page of the problem on its judge, where its text is; a file is named after its judge and the
number of its problem.

| Judge | Problem | Title on the list | File | State | Test cases |
|---|---|---|---|---|---|
| URI | [1203](https://judge.beecrowd.com/en/problems/view/1203) | Pontes de São Petersburgo | [`uri_1203.cpp`](uri_1203.cpp) | solution | 1 |
| URI | [1210](https://judge.beecrowd.com/en/problems/view/1210) | Produção Ótima de Ótima Vodka | [`uri_1210.cpp`](uri_1210.cpp) | solution | 1 |
| URI | [1475](https://judge.beecrowd.com/en/problems/view/1475) | Remendo | [`uri_1475.cpp`](uri_1475.cpp) | solution | 1 |
| URI | [1838](https://judge.beecrowd.com/en/problems/view/1838) | A Pedra Filosofal | [`uri_1838.cpp`](uri_1838.cpp) | solution | 2 |
| URI | [2017](https://judge.beecrowd.com/en/problems/view/2017) | Seis Strings | [`uri_2017.cpp`](uri_2017.cpp) | solution | 2 |
| URI | [2017](https://judge.beecrowd.com/en/problems/view/2017) | Seis Strings | [`uri_2017_band.cpp`](uri_2017_band.cpp) | solution | 2 |
| UVa | [10131](https://onlinejudge.org/external/101/10131.pdf) | Is Bigger Smarter? | [`uva_10131.cpp`](uva_10131.cpp) | solution | 2 |

- Every problem has a **solution**. Those of this folder have test cases written for this repository and a
  comparison with brute force on random inputs, and were not sent to the judges.
- The links of UVa open the PDF of the problem, and the pages of beecrowd ask for a sign-in.

## The problems

What each problem asks, in words of this repository; the judge has the full text.

### URI 1203: Pontes de São Petersburgo

A city has up to 100 regions and K bridges, each between two of them. The question is whether some regions can
be chosen so that the numbers of bridges that touch each one add up to exactly K, where a bridge between two
chosen regions counts twice.

**Technique:** dynamic programming, as in the subset sum: a bitset holds the sums the regions seen so far can
make, and a shift adds the next region to all of them; O(R K / w) for R regions and words of w bits.

### URI 1210: Produção Ótima de Ótima Vodka

A factory uses one still, whose upkeep for a year and whose resale price depend on its age. At the start of a
year it can be sold for a new one, and at its age limit it has to be. The answer is the lowest cost of N
years, up to 2000, and the years of the replacements; among the plans that tie, the one that replaces as early
as possible and as often as possible.

**Technique:** dynamic programming over the year and the age of the still, from the last year back; going
forward, the still is replaced whenever that costs no more than keeping it; O(N M) for stills that last M
years.

### URI 1475: Remendo

A tyre with a circumference of C centimetres has up to 1000 holes, and patches come in two lengths that cannot
be cut. A patch covers every hole under it, with both ends included. The answer is the smallest total length
of the patches that cover all the holes.

**Technique:** dynamic programming on a circle: each patch can start at a hole, the circle is opened at each
hole in turn, and two pointers find the first hole beyond each patch; O(n^2) for n holes.

### URI 1838: A Pedra Filosofal

Up to 1000 requests ask to use one object from a minute to another, within the 3600 minutes of a week, and two
requests that overlap cannot both be accepted. One may start in the minute the other ends. The answer is the
largest number of minutes in use.

**Technique:** dynamic programming over the minutes: the best up to a minute is the best up to the one before,
or a request that ends now and the best up to its start; O(n + t) for n requests in t minutes.

### URI 2017: Seis Strings

A string x and a limit k of up to 100 come before five strings of up to 100 000 characters. The answer is the
number of the string with the smallest edit distance to x, and that distance, or -1 when even that one is
farther than k.

**Technique:** dynamic programming by diagonals: for each number of edits, how far each diagonal of the usual
table gets, until one reaches the last cell; O(k n) for strings of n characters, where the whole table would
have n^2 cells. Between tied strings the first one is the answer, which the text does not say.

**Second solution:** [uri_2017_band.cpp](uri_2017_band.cpp) uses the usual table of the edit distance, kept to
the 2k + 1 cells of each row that are at most k from the main diagonal. It is shorter to follow and also O(k
n), but it always fills the whole band, while the diagonals stop at the first answer. On the largest input it
took 1.75 s, and uri_2017.cpp 0.04 s: the median of five runs, in the container and on a busy laptop, so only
the proportion says something.

### UVa 10131: Is Bigger Smarter?

Each elephant has a weight and an IQ, and there are up to 1000 of them. The answer is a longest sequence of
elephants in which the weights strictly increase and the IQs strictly decrease, as its length and the numbers
of the elephants. Any longest sequence is accepted.

**Technique:** dynamic programming, as in the longest increasing subsequence: the elephants are sorted by
weight, and each one extends the longest sequence that ends at a lighter one with a higher IQ; O(n^2) for n
elephants.

The [README of the work](../README.md) describes the twelve lists and the lessons, and the [technique
index](../../../competitive-programming/techniques/README.md) lists these files by technique. From the root of
the repository, the tests of the work run with:

```sh
./run algorithms-and-data-structures/advanced-programming-techniques test
```
