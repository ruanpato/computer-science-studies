**English** · [Português](README.pt-BR.md)

# List 1: ad hoc problems

The first problem list of [advanced programming techniques](../README.md), on ad hoc problems. Each number
links to the page of the problem on its judge, where its text is; a file is named after its judge and the
number of its problem.

| Judge | Problem | Title on the list | File | State | Test cases |
|---|---|---|---|---|---|
| URI | [1107](https://judge.beecrowd.com/en/problems/view/1107) | Escultura à Laser | [`uri_1107.cpp`](uri_1107.cpp) | solution | 1 |
| URI | [1266](https://judge.beecrowd.com/en/problems/view/1266) | Tornado! | [`uri_1266.cpp`](uri_1266.cpp) | solution | 1 |
| URI | [1467](https://judge.beecrowd.com/en/problems/view/1467) | Zerinho ou Um | [`uri_1467.cpp`](uri_1467.cpp) | solution | 1 |
| URI | [1578](https://judge.beecrowd.com/en/problems/view/1578) | Matriz de Quadrados | [`uri_1578.cpp`](uri_1578.cpp) | solution | 1 |
| URI | [2066](https://judge.beecrowd.com/en/problems/view/2066) | amelborP mU | [`uri_2066.cpp`](uri_2066.cpp) | solution | 2 |
| UVa | [161](https://onlinejudge.org/external/1/161.pdf) | Traffic Lights | [`uva_161.cpp`](uva_161.cpp) | solution | 1 |
| UVa | [573](https://onlinejudge.org/external/5/573.pdf) | The Snail | [`uva_573.cpp`](uva_573.cpp) | solution | 1 |
| UVa | [10284](https://onlinejudge.org/external/102/10284.pdf) | Chessboard in FEN | [`uva_10284.cpp`](uva_10284.cpp) | solution | 1 |
| UVa | [11221](https://onlinejudge.org/external/112/11221.pdf) | Magic square palindromes | [`uva_11221.cpp`](uva_11221.cpp) | solution | 1 |
| UVa | [11498](https://onlinejudge.org/external/114/11498.pdf) | Division of Nlogonia | [`uva_11498.cpp`](uva_11498.cpp) | solution | 1 |

- A **solution** solves its problem; a **stub** is a `main` that returns at once; a file that **does not
  compile** is skipped by the Makefile, which names it; **no file** means the list names the problem and this
  folder has no file for it.
- The links were written from the number of each problem; those of UVa open the PDF of the problem, and those
  of beecrowd were not opened one by one.

## The problems

What each problem asks, in words of this repository; the judge has the full text.

### URI 1107: Escultura à Laser

A laser carves a block one millimetre of height at a time. In each pass it moves along the block and is on
only where that layer has to go. Given the height and the length of the block, up to 10 000 each, and the
final height at each millimetre of the length, the answer is how many times the laser is turned on.

**Technique:** ad hoc: at each position the laser starts a new piece in the layers that the position before
kept, so the answer adds the descents of the final shape; O(c) for a block of length c.

### URI 1266: Tornado!

The posts of a circular fence stand every two metres, and some of them fell. A wooden post takes the place of
a fallen one only where the wire would otherwise go more than four metres without a post. The answer is the
smallest number of wooden posts, for fences of 5 to 5000 posts.

**Technique:** ad hoc: a gap of g fallen posts takes floor(g / 2) wooden ones, and a fence with none standing
takes ceil(n / 2); O(n) for n posts.

### URI 1467: Zerinho ou Um

Three players show zero or one at the same time, and the one whose value nobody else shows wins. The answer is
the initial of the winner, or an asterisk when the three values are equal.

**Technique:** ad hoc: each player is compared with the other two; O(1) for a round.

### URI 1578: Matriz de Quadrados

Each value of a matrix of up to 20 x 20 is squared on its own, and the result is printed in columns aligned to
the right, each one as wide as its widest value. The values fit in 32 bits without a sign, the titles of the
matrices start at number 4, and an empty line separates them.

**Technique:** input and output: the squares go up to (2^32 - 1)^2, in unsigned integers of 64 bits, and the
width of a column is known only after its last row; O(m^2) for a matrix of m rows.

### URI 2066: amelborP mU

The reverse of a number has its digits from right to left, without the zeros that end up in front. The answer
is how many numbers with exactly K digits are smaller than their reverse, for K up to 18.

**Technique:** combinatorics: reversing pairs the numbers whose two ends are not zero, so half of those that
are not palindromes are smaller; O(K).

### UVa 161: Traffic Lights

Several traffic lights turn green at the same instant. A light with cycle c spends c - 5 seconds green, 5
orange and c red, and starts again. The answer is the first time, after some light has left the green, when
all of them are green again, as hours, minutes and seconds, or a fixed message when that takes more than five
hours. There are 2 to 100 lights with cycles of 10 to 90 seconds.

**Technique:** simulation of each second, with the remainder by 2c telling the colour; O(18 000 n) for n
lights.

### UVa 573: The Snail

A snail climbs a well of H feet: U feet on the first day, and each day F% of that first climb less, never
below zero. Every night it slides D feet. The answer is the day on which it gets past the top, or the day on
which it ends below the bottom. All the numbers go from 1 to 100.

**Technique:** simulation of each day in hundredths of a foot, so that every height is a whole number; O(d)
for d days, a few hundred at most.

### UVa 10284: Chessboard in FEN

Each line describes a chessboard in the Forsyth-Edwards notation: the rows from the top, a letter for each
piece and a digit for a run of empty squares. The answer is the number of empty squares that no piece of
either colour attacks. The position does not have to be a legal one.

**Technique:** simulation: each piece marks the squares it attacks, and the lines of a bishop, a rook and a
queen stop at the first piece; O(1) for a board.

### UVa 11221: Magic square palindromes

The letters of a sentence, without spaces and punctuation, are written row by row in a K x K table. The
sentence is a magic square palindrome when reading the table by rows, by columns, and both ways backwards from
the last cell always gives it back. The answer is K, or a message when the sentence is not one. A sentence has
fewer than 10 000 characters.

**Technique:** each cell is compared with the one at the same distance from the end and with the one across
the diagonal; O(n) for n characters.

### UVa 11498: Division of Nlogonia

A division point splits a plane into four countries by a north-south line and an east-west line. For each
residence, the answer says in which country it is, by its initials in Portuguese, or that it is on a border.

**Technique:** the signs of the two differences to the division point; O(1) for a residence.

The [README of the work](../README.md) describes the twelve lists and the lessons, and the [technique
index](../../../competitive-programming/techniques/README.md) lists these files by technique. From the root of
the repository, the tests of the work run with:

```sh
./run algorithms-and-data-structures/advanced-programming-techniques test
```
