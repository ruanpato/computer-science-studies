**English** · [Português](judge-problems.pt-BR.md)

# Solving judge problems

An online judge holds problems, each with a task, an input format and an exact output format, and a set of
inputs it never shows. A solution is accepted when, on every hidden input, it prints the expected output
byte for byte within the time limit. Most of the work is the problem itself, but a solution also fails for
smaller reasons: it reads the input in the wrong shape, prints one decimal place too many, or overflows an
integer. This note covers those smaller reasons, and the few ideas that the first problems of a judge use again
and again.

**Before reading:** a first programming course: reading from standard input, loops, integer and floating-point
types.
**In this repository:** the [URI Online Judge works](../uri-online-judge/README.md), in C, C++, Pascal and
Python, and the [technique index](../techniques/README.md).

## Reading the input in its shape

The judge sends the whole input on standard input and closes it. A problem gives the input in one of three
shapes, and the loop that reads it follows the shape:

| Shape | How the reader knows when to stop | Example in this repository |
|---|---|---|
| one case | after one case | [`1001.cpp`](../uri-online-judge/cpp/1001.cpp) reads two integers |
| a count first | after the number of cases given in the first line | [`1165.c`](../uri-online-judge/c/1165.c) |
| a closing value | when it reads a value the problem marks as the end, often 0 | [`1437.c`](../uri-online-judge/c/1437.c) |
| up to the end | when reading fails because the input ended | [`1987.c`](../uri-online-judge/c/1987.c) |

### How it works

```text
count first:       read t; repeat t times: read a case, solve it, print
closing value:     loop: read n; if n is the closing value, stop; read the rest of the case, solve, print
up to the end:     while reading a case succeeds: solve it, print
```

In C, `scanf` returns the number of values it read, or `EOF` when the input ended before any; in Python,
`input()` raises `EOFError` and `sys.stdin` can be read line by line in a `for` loop.

### Worked example

`1987.c` reads up to the end: `while (scanf("%d %s", &n, m) != EOF)`. With the input below, the loop runs
twice, and the third call of `scanf` returns `EOF`:

```text
$ printf '4 1236\n3 1001\n' | build/1987
12 sim
2 nao
```

`1437.c` stops at a closing 0. Each case is a count and a string of turns, `D` to the right and `E` to the
left, from north:

```text
$ printf '3\nDDE\n5\nEEEEE\n0\n' | build/1437
L
O
```

```mermaid
stateDiagram-v2
    direction LR
    N --> L: D
    L --> S: D
    S --> O: D
    O --> N: D
    N --> O: E
    O --> S: E
    S --> L: E
    L --> N: E
```

`DDE` goes N, L, S and back to L; five turns to the left go N, O, S, L, N and O.

### Cost

Reading is linear in the size of the input, and on large inputs the way of reading counts: in C++, `cin` kept
in step with the C standard I/O is slower than `scanf`. The two versions of 1633 in
[advanced programming techniques](../../algorithms-and-data-structures/advanced-programming-techniques/README.md)
read the same input with `cin` and with `scanf`.

### In the code

`1165.c` is the count-first shape: `scanf("%d", &count); while (count--) { ... }`. `1234.c` and `1239.c` read
lines up to the end with `while (fgets(v, 51, stdin) != NULL)`.

## Printing the exact output

The judge compares bytes: `X = 5` and `X=5` are different answers, and so are `0.5` and `0.50`. The problem
gives the words, the spaces, the line breaks and the number of decimal places. Two things need care.

**Decimal places.** `printf("%.2f", x)` rounds `x` to two places; `setprecision(4)` after `fixed` does the same
in C++, and `f"{x:.4f}"` in Python. Truncating instead of rounding gives a different last digit half of the
time.

**Binary fractions.** A `double` holds a sum of powers of two, so most decimal fractions are stored as the
nearest such sum, not exactly:

$$
0.1 = \frac{1}{10} \approx 0.1000000000000000055511151231257827\ldots
$$

So `0.1 + 0.2 == 0.3` is false (the sum is `0.30000000000000004`), and `f"{2.675:.2f}"` prints `2.67`, because
the stored value is $2.67499999999999982\ldots$, a little below the halfway point. A comparison such as
`mean >= 7` or `x == 4.9` on a computed value can go either way near the limit.

### Worked example

[`1005.py`](../uri-online-judge/python/1005.py) prints a weighted mean with five places:

```math
\text{mean} = \frac{3.5\,a + 7.5\,b}{11}
```

For $a = 5$ and $b = 7$, the mean is $70/11 = 6.363636\ldots$, printed as `MEDIA = 6.36364`: the fifth place
is rounded up from the 3 that follows it.

### In the code

[`1040.py`](../uri-online-judge/python/1040.py) compares a computed mean with limits and has a comment saying
that one input value had to be handled apart for the judge to accept it, which is the kind of failure a
comparison of floating-point values near a limit gives. Comparing with a small tolerance, such as
`x >= 7 - 1e-9`, or working in integer tenths, avoids it.

## Integer division and the remainder

Many first problems split a quantity into units: seconds into hours, minutes and seconds
([`1019.cpp`](../uri-online-judge/cpp/1019.cpp)), days into years, months and days
([`1020.cpp`](../uri-online-judge/cpp/1020.cpp)), or an amount into banknotes and coins
([`1018.cpp`](../uri-online-judge/cpp/1018.cpp), [`1021.cpp`](../uri-online-judge/cpp/1021.cpp)). With integer
division $\lfloor\cdot\rfloor$ and the remainder $\bmod$, each unit $d_i$, from the largest, takes

$$
q_i = \left\lfloor \frac{r_{i-1}}{d_i} \right\rfloor, \qquad r_i = r_{i-1} \bmod d_i, \qquad r_0 = n.
$$

### Worked example

$3725$ seconds: $\lfloor 3725 / 3600 \rfloor = 1$ hour, remainder $125$; $\lfloor 125 / 60 \rfloor = 2$
minutes, remainder $5$ seconds. `1019` prints `1:2:5`.

An amount of 576 in banknotes of 100, 50, 20, 10, 5, 2 and 1:

| Banknote $d_i$ | Remainder before | Banknotes $q_i$ | Remainder after |
|---|---|---|---|
| 100 | 576 | 5 | 76 |
| 50 | 76 | 1 | 26 |
| 20 | 26 | 1 | 6 |
| 10 | 6 | 0 | 6 |
| 5 | 6 | 1 | 1 |
| 2 | 1 | 0 | 1 |
| 1 | 1 | 1 | 0 |

Nine banknotes in all.

### Why taking the largest first works here

Taking as many of the largest unit as fit is a greedy algorithm, and it gives the fewest banknotes only for
some sets of units. For 100, 50, 20, 10, 5, 2 and 1 it does. With units 4, 3 and 1, it does not: for 6 it takes
$4 + 1 + 1$, three pieces, when $3 + 3$ uses two. A set of units for which the greedy choice is always best is
called canonical; for any other set, the fewest pieces come from dynamic programming over the amounts from
0 to $n$.

### Cost

One division and one remainder per unit: $O(k)$ for $k$ units. `1018.cpp` subtracts each banknote in a loop
instead, which takes $O(n / d_i)$ steps for unit $d_i$ and prints the same output.

## The sum of the digits and the remainder by 3

[`1987.c`](../uri-online-judge/c/1987.c) adds the digits of a number that can be too long for any integer type,
and says whether the number is a multiple of 3 from that sum alone. It works because $10 \equiv 1 \pmod 3$, so
every power of 10 leaves remainder 1:

```math
n = \sum_i a_i\,10^i \equiv \sum_i a_i \pmod 3.
```

For 1236, $1 + 2 + 3 + 6 = 12$, a multiple of 3, and $1236 = 3 \times 412$. For 1001 the sum is 2, and
$1001 = 3 \times 333 + 2$. The same holds for 9, since $10 \equiv 1 \pmod 9$.

## Testing a solution before sending it

The judge says only whether a solution was accepted, and on which kind of error it failed. Testing on inputs
of one's own, before sending, finds most errors sooner:

1. the inputs of the problem's own example;
2. the limits: the smallest and the largest values, an empty line, a single case;
3. values where the answer changes, such as a mean exactly at a limit.

In this repository, each work keeps inputs and the outputs recorded from them, and
[`check-solutions.sh`](../uri-online-judge/check-solutions.sh) builds every solution and compares:

```mermaid
flowchart LR
    S[source file] --> B{builds?}
    B -- no --> F[FAILED: does not build]
    B -- yes --> C[each in/&lt;p&gt;in&lt;n&gt;]
    C --> R[run with a time limit]
    R --> O{out/&lt;p&gt;out&lt;n&gt; recorded?}
    O -- yes --> D{same bytes?}
    D -- yes --> OK[ok]
    D -- no --> F2[FAILED: shows the difference]
    O -- no --> E{ended without an error?}
    E -- yes --> OK
    E -- no --> F3[FAILED: exit status]
```

A recorded output says what the solution printed when it was recorded, not that the judge accepts it; it
protects the solution against changes, as a characterisation test does.

## Common mistakes

- **A missing or extra line break or space.** The output looks right and is refused. Compare with `diff`, as
  the check does, not by eye.
- **Overflow.** [`1151.c`](../uri-online-judge/c/1151.c) keeps Fibonacci numbers in an `int` and in an array
  of 47: the 47th number, $`F_{46} = 1\,836\,311\,903`$, is the last that fits below $2^{31} - 1$, and a 48th
  would be written past the end of the array.
- **Comparing floating-point values for equality.** See the section on binary fractions above.
- **A buffer too small for the longest line.** `fgets(v, 51, stdin)` keeps at most 50 characters; a longer line
  is read in two pieces.
- **Not checking what `scanf` returns.** On an input in another format, the variables keep old or unset
  values, and the program prints nonsense instead of stopping.

## Check yourself

1. Which of the three input shapes does [`1272.c`](../uri-online-judge/c/1272.c) read? Check by running it on
   an input of your own in `competitive-programming/uri-online-judge/c`: `make build/1272 && build/1272`.
2. Split 289 into the banknotes of `1018`, by hand with the table above, and check with
   `printf '289\n' | python3 1018.py` in `competitive-programming/uri-online-judge/python`.
3. Give an amount for which units 4, 3 and 1 need fewer pieces than the greedy choice uses, other than 6.
4. Why is 123456789 a multiple of 9? Check with `printf '9 123456789\n' | build/1987`, which answers for 3.

## References

- SKIENA, S. S.; REVILLA, M. A. Programming challenges: the programming contest training manual. Springer,
  2003. How online judges work and what they expect of a solution, with problems to train on.
- DASGUPTA, S.; PAPADIMITRIOU, C.; VAZIRANI, U. Algoritmos. 1. ed. McGraw-Hill Brasil, 2009. The chapter on
  algorithms with numbers, for modular arithmetic, and the chapter on greedy algorithms.
- KLEINBERG, J.; TARDOS, É. Algorithm design. Pearson/Addison-Wesley, 2006. The chapter on greedy algorithms,
  and how to prove that a greedy choice is the best one.

The ISBN of each book is in the [references of the area](../../docs/references/competitive-programming.md).
