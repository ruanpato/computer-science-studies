**English** · [Português](README.pt-BR.md)

# List 10

The tenth problem list of [advanced programming techniques](../README.md), which names no topic. Each number
links to the page of the problem on its judge, where its text is; a file is named after its judge and the
number of its problem.

| Judge | Problem | Title on the list | File | State | Test cases |
|---|---|---|---|---|---|
| URI | [1323](https://judge.beecrowd.com/en/problems/view/1323) | Feynman | [`uri_1323.cpp`](uri_1323.cpp) | solution | 1 |
| URI | [1474](https://judge.beecrowd.com/en/problems/view/1474) | Ônibus | [`uri_1474.cpp`](uri_1474.cpp) | solution | 2 |
| URI | [1580](https://judge.beecrowd.com/en/problems/view/1580) | Quid Est Veritas? Est Vir Qui Adest! | [`uri_1580.cpp`](uri_1580.cpp) | solution | 1 |
| URI | [1687](https://judge.beecrowd.com/en/problems/view/1687) | Destrave o celular | [`uri_1687.cpp`](uri_1687.cpp) | solution | 2 |
| URI | [1839](https://judge.beecrowd.com/en/problems/view/1839) | A Câmara Secreta | [`uri_1839.cpp`](uri_1839.cpp) | solution | 2 |
| URI | [1475](https://judge.beecrowd.com/en/problems/view/1475) |  | [`list-05/uri_1475.cpp`](../list-05/uri_1475.cpp) | solution | 1 |

- A **solution** solves its problem; a **stub** is a `main` that returns at once; a file that **does not
  compile** is skipped by the Makefile, which names it; **no file** means the list names the problem and this
  folder has no file for it.
- A row with no title is a problem the list does not name; its solution is in [list 5](../list-05/README.md).
- The links were written from the number of each problem; those of UVa open the PDF of the problem, and those
  of beecrowd were not opened one by one.

## The problems

What each problem asks, in words of this repository; the judge has the full text.

### URI 1323: Feynman

The answer is how many squares, of every side, can be seen in a grid of N x N squares, with N up to 100.

**Technique:** the sum of the first N squares, with its closed formula; O(1).

### URI 1474: Ônibus

A line N metres long is made of minibuses of 5 metres, in K colours, and buses of 10 metres, in L colours. The
answer is the last six digits of the number of different lines. The three numbers go up to 10^15.

**Technique:** a linear recurrence on the last vehicle, f(n) = K f(n - 1) + L f(n - 2), computed with the
power of a matrix of 2 x 2; O(log N).

### URI 1580: Quid Est Veritas? Est Vir Qui Adest!

The answer is the number of different words made with all the letters of a word of up to 1000 capital letters,
modulo 10^9 + 7.

**Technique:** permutations with repetition, n! divided by the factorial of how many times each letter
appears, where the division is a product by the inverse modulo the prime; O(n + log p) for n letters and the
prime p.

### URI 1687: Destrave o celular

A phone is unlocked by a pattern over a grid of N x N points, N up to 15, that goes through exactly P points,
P up to 100 000. A point can come again, but not twice in a row, and the finger goes straight from a point to
another only when no other point lies between them. The answer is the number of patterns modulo 1 300 031.

**Technique:** the power of the matrix of the moves between points, where the points that a turn or a
reflection of the grid takes to each other share a row: 36 rows for N = 15; O(c^3 log P) for c rows, close to
N^2 / 8.

### URI 1839: A Câmara Secreta

A plan of up to 50 x 50 squares marks each one as wall or free. For each region given by two corners, the
answer is in how many other ways its wall squares can be arranged inside it, modulo 10^9 + 7.

**Technique:** combinations, minus the arrangement of today, with sums from the corner of the plan to count
the walls of a region; O(s + log p) for a plan of s squares and the prime p, and O(1) for each region.

The [README of the work](../README.md) describes the twelve lists and the lessons, and the [technique
index](../../../competitive-programming/techniques/README.md) lists these files by technique. From the root of
the repository, the tests of the work run with:

```sh
./run algorithms-and-data-structures/advanced-programming-techniques test
```
