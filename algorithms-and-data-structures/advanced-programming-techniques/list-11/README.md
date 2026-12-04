**English** · [Português](README.pt-BR.md)

# List 11

The eleventh problem list of [advanced programming techniques](../README.md), which names no topic. Each
number links to the page of the problem on its judge, where its text is; a file is named after its judge and
the number of its problem.

| Judge | Problem | Title on the list | File | State | Test cases |
|---|---|---|---|---|---|
| URI | [1356](https://judge.beecrowd.com/en/problems/view/1356) | Júpiter Ataca! | [`uri_1356.cpp`](uri_1356.cpp) | solution | 1 |
| URI | [1602](https://judge.beecrowd.com/en/problems/view/1602) | Hiperprimos | [`uri_1602_bitset.cpp`](uri_1602_bitset.cpp) | solution | 4 |
| URI | [1602](https://judge.beecrowd.com/en/problems/view/1602) | Hiperprimos | [`uri_1602_bool_array.cpp`](uri_1602_bool_array.cpp) | solution | 4 |
| URI | [1634](https://judge.beecrowd.com/en/problems/view/1634) | Outra Loteria | [`uri_1634.cpp`](uri_1634.cpp) | solution | 1 |
| URI | [1904](https://judge.beecrowd.com/en/problems/view/1904) | Par ou Ímpar 2.0 | [`uri_1904.cpp`](uri_1904.cpp) | solution | 5 |

- A **solution** solves its problem; a **stub** is a `main` that returns at once; a file that **does not
  compile** is skipped by the Makefile, which names it; **no file** means the list names the problem and this
  folder has no file for it.
- The links were written from the number of each problem; those of UVa open the PDF of the problem, and those
  of beecrowd were not opened one by one.

## The problems

What each problem asks, in words of this repository; the judge has the full text.

### URI 1356: Júpiter Ataca!

A memory of up to 100 000 bytes starts with zeros, and a byte has B possible values. Commands change one byte
or ask for the hash of a portion, which is the number that its bytes write in base B, modulo a prime P greater
than B. B and P go up to 10^9, and there are up to 100 000 commands.

**Technique:** Fenwick tree modulo P with each byte times the power of B of its position, where a power of the
inverse of B corrects the sum of a portion; O((L + N) log L) for L bytes and N commands.

### URI 1904: Par ou Ímpar 2.0

Alice and Bob each show a number from 0 to 10 million, A and B. They take turns, Alice first, writing a new
number that is a product of |A - B| primes from the interval between A and B, where a prime can repeat.
Whoever cannot write one loses, and equal numbers are a draw. The answer is who wins.

**Technique:** sieve of Eratosthenes and the parity of a binomial coefficient: with p primes and d factors
there are C(d + p - 1, d) numbers, an odd count exactly when d and p - 1 share no binary digit 1; O(m log log
m) for numbers up to m.

The [README of the work](../README.md) describes the twelve lists and the lessons, and the [technique
index](../../../competitive-programming/techniques/README.md) lists these files by technique. From the root of
the repository, the tests of the work run with:

```sh
./run algorithms-and-data-structures/advanced-programming-techniques test
```
