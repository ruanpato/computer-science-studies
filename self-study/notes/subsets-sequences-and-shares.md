**English** · [Português](subsets-sequences-and-shares.pt-BR.md)

# Subsets, sequences and fair shares

Three small programs of this area each rest on one idea of discrete mathematics: the subsets of a set,
counted in binary; a sequence defined by a recurrence; and integer division with its remainder. This note
explains each idea and follows it through the program that uses it.

**Before reading:** loops, arrays in C or lists in Python, and binary numbers.
**In this repository:** [subsets](../subsets/README.md), [iterative Fibonacci](../iterative-fibonacci/README.md)
and [troop splitter](../troop-splitter/README.md).

## The subsets of a set, counted in binary

Each element of a set is either in a subset or out of it, and the choice for one element does not limit
the choice for another. A set with $n$ elements therefore has $2^n$ subsets, its **power set**:

$$
|\mathcal{P}(S)| = 2^{|S|}
$$

Number the elements from $0$ to $n - 1$. A subset is then an $n$-bit number whose bit $j$ is 1 when
element $j$ is in it, and counting from $0$ to $2^n - 1$ visits every subset exactly once.

### How it works

```text
for number from 0 to 2^n - 1:
    subset = empty
    for j from 0 to n - 1:
        if bit j of number is 1:
            add element j to subset
    print subset
```

Bit $j$ of `number` is 1 when `number & (1 << j)` is not zero: the shifted 1 is a **mask** that keeps only
that bit.

### Worked example

The letters of "Gato" form the set $`\{A, G, O, T\}`$, so $n = 4$ and there are $2^4 = 16$ subsets. Element 0
is A and element 3 is T; the bits are written with bit 3 on the left.

| number | bits (T O G A) | subset |
|---:|---|---|
| 0 | 0000 | `{ }` |
| 1 | 0001 | `{A}` |
| 2 | 0010 | `{G}` |
| 3 | 0011 | `{AG}` |
| 4 | 0100 | `{O}` |
| 5 | 0101 | `{AO}` |
| 9 | 1001 | `{AT}` |
| 14 | 1110 | `{GOT}` |
| 15 | 1111 | `{AGOT}` |

The program prints the sixteen subsets in this order, from `{ }` to `{AGOT}`.

### From a line to a set

A line may repeat letters and mix cases, and a set may not. Before it counts, the program keeps one flag per
letter of the alphabet, sets the flag of each letter it reads in either case and then writes the flagged
letters in alphabetical order. "Ana Banana" becomes $`\{A, B, N\}`$: the repeats, the case and the space are
gone. Anything outside A to Z, accented letters included, is skipped.

### Cost

There are $2^n$ subsets and each one is built in $n$ steps, so the time is $\Theta(n \cdot 2^n)$. The output
grows as fast. A subset of $k$ letters takes $k + 3$ characters (the braces and the line break), and there
are $\binom{n}{k}$ such subsets, so the subsets take

$$
\sum_{k=0}^{n} \binom{n}{k}(k + 3) = n \cdot 2^{n-1} + 3 \cdot 2^n
$$

characters, plus one for the space of `{ }`. For the 26 letters that is $2^{30} + 1$ bytes, about 1.07 GB, on
the screen and again in the file.

### In the code

`permutations` in [subsets.c](../subsets/subsets.c) counts with `number` from 1 and stops with this test:

```c
max = ~(1 << strlen(name));
while (max & number) {
```

`max` has every bit set except bit $n$. While `number` is below $2^n$, one of its bits below $n$ is set, and
`max & number` is not zero; at $2^n$ only bit $n$ is set and the loop ends. The inner loop moves `mask` one
bit to the left at each step with the same test. The empty set is printed before the loop. `letters_used`
sets the flags, and `set_letters` writes the set back into `name`.

## A sequence defined by a recurrence

The Fibonacci numbers start with 0 and 1, and each following number is the sum of the two before it:

$$
F_0 = 0, \qquad F_1 = 1, \qquad F_n = F_{n-1} + F_{n-2} \quad (n \ge 2)
$$

### How it works

A function that follows the definition literally calls itself twice for each number, and the same calls
come back again and again. The tree of calls for $F_4$ computes $F_2$ twice and $F_1$ three times:

```mermaid
flowchart TD
    F4[F4] --> F3[F3]
    F4 --> F2a[F2]
    F3 --> F2b[F2]
    F3 --> F1a[F1]
    F2a --> F1b[F1]
    F2a --> F0a[F0]
    F2b --> F1c[F1]
    F2b --> F0b[F0]
```

The number of calls grows like $\varphi^n$, with $\varphi = \frac{1 + \sqrt{5}}{2} \approx 1.618$. The
iterative version keeps the numbers it already has and adds the last two to get the next one:

```text
sequence = [0, 1]
while the sequence has fewer than count numbers:
    append sequence[-1] + sequence[-2]
print the first count numbers
```

### Worked example

For a count of 10 the list starts as `[0, 1]` and grows by one number at each turn of the loop:

| length before | last two | appended |
|---:|---|---:|
| 2 | 0, 1 | 1 |
| 3 | 1, 1 | 2 |
| 4 | 1, 2 | 3 |
| 5 | 2, 3 | 5 |
| 6 | 3, 5 | 8 |
| 7 | 5, 8 | 13 |
| 8 | 8, 13 | 21 |
| 9 | 13, 21 | 34 |

The program prints `0 1 1 2 3 5 8 13 21 34`. For a count of 1 the loop does not run, and only the first
number, 0, is printed; for 0 or less nothing is.

### Cost

$n - 2$ additions for $n$ numbers, so $\Theta(n)$ additions instead of the exponential number of calls, and
$\Theta(n)$ memory for the list. Python integers have no fixed size, so the numbers stay exact as they grow.

### In the code

[iterative_fibonacci.py](../iterative-fibonacci/iterative_fibonacci.py) reads the count with `input()`,
appends `sequence[len(sequence) - 1] + sequence[len(sequence) - 2]` while the list is shorter than the
count, and prints each number followed by a space.

## Sharing by integer division

Dividing $a$ items among $k$ people gives each one the **quotient** $q$, and what does not divide evenly is
the **remainder** $r$:

$$
a = k \cdot q + r, \qquad q = \left\lfloor \frac{a}{k} \right\rfloor, \qquad 0 \le r < k
$$

In Python, `a // k` is the quotient and `a % k` the remainder, and the language guarantees that
`a == (a // k) * k + a % k`.

### How it works

The troop splitter gives the first commander $q + r$ of each troop and every other commander $q$. Nothing is
lost, because

$$
(q + r) + (k - 1) \cdot q = k \cdot q + r = a ,
$$

and the first commander has at most $k - 1$ more of each troop than the others.

### Worked example

`troops.in` has 17132 Guerreiros, 15687 Tropeiros and 18427 Atiradores at level 1. Shared by three
commanders:

| troop | $a$ | $q$ | $r$ | first | each other |
|---|---:|---:|---:|---:|---:|
| Guerreiro | 17132 | 5710 | 2 | 5712 | 5710 |
| Tropeiro | 15687 | 5229 | 0 | 5229 | 5229 |
| Atirador | 18427 | 6142 | 1 | 6143 | 6142 |

Over the twelve troops of the file, the first commander gets 111421 and each other one 111411, and
$111421 + 2 \cdot 111411 = 334243$, the total of the file.

### Cost

One division per troop and commander: $\Theta(t \cdot k)$ for $t$ troops and $k$ commanders.

### In the code

The loop under `# Splitting` in [troops.py](../troop-splitter/troops.py) appends to each commander a new
`Troop` with `troops[i].get_quantity() // count`, plus `troops[i].get_quantity() % count` for commander 0.

## Common mistakes

- **Counting one step too far.** Counting the subsets up to $2^n$ instead of $2^n - 1$ adds a number whose
  bits are all outside the set, and the empty set comes out twice.
- **Shifting past the width of the type.** In C, `1 << n` on an `int` is undefined when $n$ reaches the
  width of the type. The subsets program shifts at most 26 places, which fits.
- **Recursion that recomputes.** The literal recursive Fibonacci takes about 1.5 s for $F_{35}$ in the
  `python` image, and about $\varphi^5 \approx 11$ times as long for each 5 added to $n$; keeping the last
  values makes it linear.
- **Dropping the remainder.** Giving everyone `a // k` and nothing else loses $r$ items of each troop.

## Check yourself

1. How many subset lines does the program print for "Ana Banana", and why does its first line say 10?
2. Which number stands for the subset $`\{A, T\}`$ in the "Gato" example, and which for $`\{G, O\}`$?
3. Change `iterative_fibonacci.py` so that it keeps only the last two numbers. How much memory does it
   need then?
4. Write a split that gives the $r$ leftover items one each to the first $r$ commanders, and check against
   `troops.in` that no two shares of a troop differ by more than 1.

## References

The ISBNs, the DOI and where each entry was checked are in the
[self-study references](../../docs/references/self-study.md).

- KNUTH, D. E. The Art of Computer Programming, Volume 4A: Combinatorial Algorithms, Part 1. Addison-Wesley,
  2011. Section 7.2, on generating all possibilities, for the subsets as $n$-bit numbers.
- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. 2012. For
  the asymptotic notation and the cost of the algorithms.
- Python 3.14 documentation: the bitwise operations on integers, and the floor division and the modulo
  of the expressions reference.
