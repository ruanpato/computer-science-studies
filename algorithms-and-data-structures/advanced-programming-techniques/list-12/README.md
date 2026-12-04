**English** · [Português](README.pt-BR.md)

# List 12

The twelfth problem list of [advanced programming techniques](../README.md), which names no topic. Each number
links to the page of the problem on its judge, where its text is; a file is named after its judge and the
number of its problem.

| Judge | Problem | Title on the list | File | State | Test cases |
|---|---|---|---|---|---|
| URI | [1127](https://judge.beecrowd.com/en/problems/view/1127) | Plágio Musical | [`uri_1127.cpp`](uri_1127.cpp) | solution | 1 |
| URI | [1284](https://judge.beecrowd.com/en/problems/view/1284) | Digitando no Telefone Celular | [`uri_1284.cpp`](uri_1284.cpp) | solution | 1 |
| URI | [1406](https://judge.beecrowd.com/en/problems/view/1406) | Jukebox | [`uri_1406.cpp`](uri_1406.cpp) | solution | 1 |
| URI | [1491](https://judge.beecrowd.com/en/problems/view/1491) | Linguagem de Blogger | [`uri_1491.cpp`](uri_1491.cpp) | solution | 1 |
| URI | [1859](https://judge.beecrowd.com/en/problems/view/1859) | Arqueologia Congelante | [`uri_1859.cpp`](uri_1859.cpp) | solution | 3 |
| URI | [1904](https://judge.beecrowd.com/en/problems/view/1904) |  | [`list-11/uri_1904.cpp`](../list-11/uri_1904.cpp) | solution | 5 |

- A **solution** solves its problem; a **stub** is a `main` that returns at once; a file that **does not
  compile** is skipped by the Makefile, which names it; **no file** means the list names the problem and this
  folder has no file for it.
- A row with no title is a problem the list does not name; its solution is in [list 11](../list-11/README.md).
- The links were written from the number of each problem; those of UVa open the PDF of the problem, and those
  of beecrowd were not opened one by one.

## The problems

What each problem asks, in words of this repository; the judge has the full text.

### URI 1127: Plágio Musical

A song has up to 100 000 sounds and an excerpt up to 10 000, each one named by a letter from A to G, with #
for half a tone up or b for half a tone down. The question is whether the excerpt is somewhere in the song, in
the same key or in another one, where every sound moves by the same distance.

**Technique:** Knuth, Morris and Pratt's search over the steps between neighbouring sounds, modulo 12, which
are the same in every key; O(m + t) for a song of m sounds and an excerpt of t.

### URI 1284: Digitando no Telefone Celular

A telephone with a dictionary of up to 100 000 words types a letter by itself whenever all the words that
begin with what is already there go on with that same letter. The first letter always takes a key. The answer
is the average number of keys for the words of the dictionary, with two decimal places.

**Technique:** trie with counts: each word pays a key at the prefixes after which there is more than one way
to go; O(26 s) for s letters. The text does not say how to round an average in the middle, such as 1.125: the
program prints the even neighbour, 1.12, and the test accepts both.

### URI 1406: Jukebox

A search finds the songs with a piece of text in the title or in the name of the artist. There are up to 30
songs and 6 artists, and the artist can be taken off any of the songs. For each song there is a shortest piece
that finds only that song, and the answer is the lowest sum of the lengths of those pieces.

**Technique:** every set of artists that stay, each in a single song, since an artist of two songs finds
neither alone; for each set, the song that saves the most letters keeps its artist. O(n^2 l^4 + 2^a n l^2) for
n songs, a artists and names of l letters.

### URI 1491: Linguagem de Blogger

A text of up to 100 000 letters mixes upper and lower case, and a word T has up to 5 letters. Each of up to
100 000 selections takes a stretch of the text, and the answer is the most letters in the wrong case among the
places of the stretch where T occurs in any case, or -1 where it does not occur. Then the case of the whole
stretch is inverted.

**Technique:** segment tree with the fewest and the most wrong letters, which swap when an occurrence is
inverted as a whole, and a Fenwick tree for the occurrences that an end of the stretch cuts; O((p + n t^2) log
p) for p letters, n selections and t letters in T.

### URI 1859: Arqueologia Congelante

Up to 50 people have genetic codes of the same length, up to 10 000 letters, read as circles. Two people are
relatives when their codes share a piece with at least P% of that length. The people go into two families,
neither of them empty, and the answer is the fewest pairs of relatives in different families.

**Technique:** minimum cut of the graph of relatives with Stoer and Wagner's algorithm; the relatives come
from sorting a pair of hashes of each piece with the smallest length allowed. O(n l log(n l) + n^3) for n
people and codes of l letters. Two different pieces could have the same pair of hashes, which is very unlikely
and is not checked.

The [README of the work](../README.md) describes the twelve lists and the lessons, and the [technique
index](../../../competitive-programming/techniques/README.md) lists these files by technique. From the root of
the repository, the tests of the work run with:

```sh
./run algorithms-and-data-structures/advanced-programming-techniques test
```
