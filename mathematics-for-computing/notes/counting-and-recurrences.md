**English** · [Português](counting-and-recurrences.pt-BR.md)

# Counting, recurrences and induction

How many ways are there, how fast does the number grow, and does the formula hold for every size? Counting gives the numbers without
a list, a recurrence gives each one from smaller ones, a closed form jumps straight to it, and induction proves that they agree for
every $n$, which no program can do by trying.

**Before reading:** sums, powers and factorials. The last section on recurrences uses the roots of an equation of the second degree.
**In this repository:** [discrete-mathematics](../discrete-mathematics/README.md) lists, counts and checks everything below.
[stirling-triangles](../../computer-organization/stirling-triangles/README.md) computes the Stirling numbers in RISC-V assembly, and
[randomised-algorithms](../../probability-and-statistics/randomised-algorithms/README.md) uses them and the recurrence of quicksort.

## Counting without listing

### Two rules

- **Product.** When a choice has $a$ options, and whatever was chosen the next one has $b$, there are $ab$ ways to make both.
- **Division.** When a list shows each thing exactly $d$ times, the number of things is the length of the list divided by $d$.

### Four ways to take $k$ of $n$ things

| The order | Repeating | How many | Why |
|---|---|---|---|
| matters | allowed | $n^k$ | $n$ options, $k$ times |
| matters | not allowed | $n(n-1)\cdots(n-k+1) = \frac{n!}{(n-k)!}$ | one option less each time |
| does not matter | not allowed | $`\binom nk = \frac{n!}{k!\,(n-k)!}`$ | the line above shows each group in its $k!$ orders |
| does not matter | allowed | $\binom{n+k-1}{k}$ | stars and bars, below |

**Stars and bars.** Write each choice as the positions of its kinds, from the smallest to the largest, and add
$0, 1, 2, \dots, k - 1$ to them. The sums are $k$ different positions from 1 to $n + k - 1$, and subtracting the same numbers brings
the choice back. So the two sides are as many. In the usual picture, each thing is a star and $n - 1$ bars separate the kinds:
$\star\star\mid\mid\star\mid$ takes two of the first kind and one of the third.

### Worked example

Two snacks out of coxinha, esfiha, pamonha and pastel. In order, $4 \cdot 3 = 12$. Each pair appears in $2! = 2$ orders, so there
are $12/2 = 6$ pairs. With repetition, $\binom{5}{2} = 10$: the six pairs and two of each of the four. `count` lists them, and
compares the length of the list with the formula.

### Pascal's triangle

To choose $k$ of $n$ things, look at the last one. Without it, the $k$ come from the other $n - 1$. With it, only $k - 1$ do. No
group is in both cases and none is in neither:

$$
\binom nk = \binom{n-1}{k} + \binom{n-1}{k-1} \qquad (n \ge 1,\ k \ge 1) .
$$

With $\binom n0 = 1$ and $\binom 0k = 0$ for $k \ge 1$, this makes the whole triangle out of sums. For example,
$\binom 94 = \binom 84 + \binom 83 = 70 + 56 = 126$. The row $n$ adds up to $2^n$, because both sides count the groups of any size:
each of the $n$ things is in the group or not.

### Listing

To check a count, the program lists the things, always in the order of a dictionary, and makes each one from the one before:

- the **next permutation** keeps the longest beginning it can. From the right, it finds the first item that is smaller than its
  neighbour on the right, exchanges it with the smallest larger item after it, and turns the rest around. After `0 3 2 1` comes
  `1 0 2 3`;
- the **next group** moves the last position that can still move, and puts the others right behind it. Among 5 things, `0 3 4` goes
  to `1 2 3`.

### Cost

$\binom nk$ takes $\min(k, n - k)$ products and as many divisions, always in whole numbers: after $i$ steps the value is
$\binom{n-k+i}{i}$. Listing takes at least one step for each thing, and there are $10! = 3{,}628{,}800$ orders of 10 items. This is
why the lists are only for small cases.

## Recurrences

A recurrence gives a term from smaller ones. A closed form gives it without them. The work has six, each with both:

| Recurrence | What it counts | Rule | Closed form |
|---|---|---|---|
| `hanoi` | moves for $n$ discs | $T_n = 2T_{n-1} + 1$, $T_0 = 0$ | $2^n - 1$ |
| `pizza` | most pieces after $n$ straight cuts | $P_n = P_{n-1} + n$, $P_0 = 1$ | $\frac{n(n+1)}{2} + 1$ |
| `fibonacci` | ways to climb $n - 1$ steps by one or by two | $F_n = F_{n-1} + F_{n-2}$, $F_0 = 0$, $F_1 = 1$ | $\frac{\varphi^n - \psi^n}{\sqrt 5}$ |
| `derangements` | ways to give $n$ hats back, all to the wrong heads | $D_n = (n-1)(D_{n-1} + D_{n-2})$, $D_0 = 1$, $D_1 = 0$ | $\sum_{i=0}^{n} (-1)^i \frac{n!}{i!}$ |
| `catalan` | ways to match $n$ pairs of brackets | $C_n = \sum_{i=0}^{n-1} C_i C_{n-1-i}$, $C_0 = 1$ | $\frac{1}{n+1}\binom{2n}{n}$ |
| `merge` | most comparisons of merge sort for $n$ items | $M_n = M_{\lfloor n/2 \rfloor} + M_{\lceil n/2 \rceil} + n - 1$, $M_0 = M_1 = 0$ | $nL - 2^L + 1$, with $L = \lceil \log_2 n \rceil$ |

Here $\varphi = \frac{1 + \sqrt 5}{2}$ and $\psi = \frac{1 - \sqrt 5}{2}$, and the closed form of `merge` is for $n \ge 1$.

### Unrolling

Put the rule inside itself until the pattern shows. For the towers of Hanoi, the $n - 1$ smaller discs move away, the largest one
moves, and the others come back on top of it:

$$
T_n = 2T_{n-1} + 1 = 4T_{n-2} + 2 + 1 = 8T_{n-3} + 4 + 2 + 1 = \dots = 2^n T_0 + 2^{n-1} + \dots + 2 + 1 = 2^n - 1 .
$$

The dots are a guess, and an induction makes it a proof: $2(2^{n-1} - 1) + 1 = 2^n - 1$.

### Looking at the differences

Going from $n$ to $n + 1$ items, only one of the halves of merge sort gets one more item, and it had $\lfloor n/2 \rfloor$. So the
differences follow a simpler rule:

$$
M_{n+1} - M_n = \left(M_{\lfloor n/2 \rfloor + 1} - M_{\lfloor n/2 \rfloor}\right) + 1, \qquad M_2 - M_1 = 1 .
$$

Halving $n$ takes one bit away, so $M_{n+1} - M_n$ is the number of bits of $n$, and $M_n$ is the number of bits of
$1, 2, \dots, n - 1$ together. Let $L$ be the number of bits of $n - 1$. For each $j$ from 1 to $L$, the numbers with at least $j$
bits are the ones from $2^{j-1}$ to $n - 1$, and

$$
M_n = \sum_{j=1}^{L} \left(n - 2^{j-1}\right) = nL - 2^L + 1 .
$$

### Including and excluding

All the hats go to the wrong heads in how many of the $n!$ ways? Take from all the ways those that fix the hat 1, and those that fix
the hat 2, and so on. The ways that fix two hats were taken twice, so put them back, and go on. There are $\binom ni$ groups of $i$
hats and $(n - i)!$ orders for the others:

$$
D_n = \sum_{i=0}^{n} (-1)^i \binom ni (n-i)! = n! \sum_{i=0}^{n} \frac{(-1)^i}{i!} .
$$

The sum is the beginning of the series of $1/e$, and what is missing is below $\frac{1}{n+1}$ after the product by $n!$. So $D_n$ is
the whole number nearest to $n!/e$ for $n \ge 1$. Of the 40,320 orders of 8 hats, 14,833 have nobody with the right one, or 36.8%,
and the share is almost the same for 80 hats. In floating point, `round(n! / e)` is right up to $n = 18$ and wrong from $n = 19$ on,
and the sum in whole numbers has no such limit.

The rule of the table looks at the last hat, which goes to one of the $n - 1$ other heads. If the hat of that head goes to the last
one, the two made an exchange, and the others are a case with $n - 2$. If not, forbid that hat from the last head, as if it were its
own, and there is a case with $n - 1$.

### Stirling numbers

Both kinds look at the last of $n$ things, as Pascal's triangle does.

- The **second kind**, $`{n \brace k}`$, counts the ways to split $n$ things into $k$ groups with none empty. The last thing is
  alone, or joins one of the $k$ groups of the others: $`{n \brace k} = {n-1 \brace k-1} + k {n-1 \brace k}`$.
- The **first kind**, $`{n \brack k}`$, counts the ways to seat $n$ people at $k$ round tables with none empty. The last person
  opens a table, or sits to the right of one of the $n - 1$ others: $`{n \brack k} = {n-1 \brack k-1} + (n - 1) {n-1 \brack k}`$.

Both have the value 1 for $n = k = 0$, and 0 when only one of the two is 0. The second kind has a closed form. By including and
excluding, the ways to send $n$ things to $k$ groups *with names* and leave none empty are the sum below, and the names make each
split appear $k!$ times:

```math
{n \brace k} = \frac{1}{k!} \sum_{j=0}^{k} (-1)^{k-j} \binom kj j^n , \qquad {4 \brace 2} = \frac{0 - 2 \cdot 1 + 16}{2} = 7 .
```

The first kind has nothing as short for every $k$. The first columns are $`{n \brack 1} = (n-1)!`$ and
$`{n \brack 2} = (n-1)!\, H_{n-1}`$, with $H_m = 1 + \frac12 + \dots + \frac1m$, and the whole row has the product of the
[last proof](#the-rising-product).

The note on [Stirling numbers in RISC-V](../../computer-organization/notes/stirling-recursion-and-wide-integers.md) has the same
triangles and how they are computed in registers of 32 bits. Every triangle that those programs recorded is equal, line by line, to
the one computed here, up to the last rows that fit in 64 bits: 21 of the first kind and 26 of the second.

### A term without the ones before

The rule of Fibonacci says that $x^2$ may be replaced by $x + 1$ in a polynomial whose powers stand for terms. Then $x^n$ becomes
$a + bx$, and $F_n = a F_0 + b F_1$. Squaring the polynomial doubles $n$, so about $\log_2 n$ squares reach $x^n$, with the same
[square-and-multiply](modular-arithmetic.md#powers) of the modular powers. `linear_term` does this for any rule
$t_n = c_1 t_{n-1} + \dots + c_k t_{n-k}$, and finds $F_{5000}$, of 1,045 digits, in 13 squares.

### In the code

Each entry of `RECURRENCES` in [recurrences.py](../discrete-mathematics/discrete/recurrences.py) has the rule and the closed form as
two functions that share nothing. `golden_power` computes $\varphi^n$ as $\frac{a + b\sqrt 5}{2}$ with whole $a$ and $b$, so the
closed form of Fibonacci is exact too.

## Generating functions

The **generating function** of a sequence is the series that has its terms as coefficients, $A(x) = a_0 + a_1 x + a_2 x^2 + \dots$.
Nobody gives a value to $x$. The powers are the places where the terms are written, and the product of two series adds $a_i b_{n-i}$
in the place $n$. A rule that shifts the sequence becomes a product by $x$, and a recurrence becomes an equation.

### Worked example: Fibonacci

Multiply $F_n = F_{n-1} + F_{n-2}$ by $x^n$, and add for every $n \ge 2$:

$$
F(x) - x = x F(x) + x^2 F(x) \quad \Longrightarrow \quad F(x) = \frac{x}{1 - x - x^2} .
$$

The long division of $x$ by $1 - x - x^2$ gives $x + x^2 + 2x^3 + 3x^4 + 5x^5 + \dots$, and each step of the division *is* the
recurrence. For the closed form, $\varphi + \psi = 1$ and $\varphi\psi = -1$, so $1 - x - x^2 = (1 - \varphi x)(1 - \psi x)$. The
fraction splits into two, and each one is a geometric series:

```math
\frac{x}{1 - x - x^2} = \frac{1}{\sqrt 5}\left(\frac{1}{1 - \varphi x} - \frac{1}{1 - \psi x}\right) = \sum_{n \ge 0} \frac{\varphi^n - \psi^n}{\sqrt 5}\, x^n .
```

This is the formula of the table. Since $\left|\psi^n / \sqrt 5\right| < \frac12$, $F_n$ is the whole number nearest to
$\varphi^n/\sqrt 5$.

### The same for the others

- Hanoi: $`\frac{x}{(1-x)(1-2x)} = \frac{1}{1-2x} - \frac{1}{1-x}`$, whose coefficients are $2^n - 1$.
- A column of the second kind: the rule turns into $S_k(x) = x S_{k-1}(x) + kx S_k(x)$, so

  $`\displaystyle S_k(x) = \frac{x}{1 - kx} S_{k-1}(x) = \frac{x^k}{(1-x)(1-2x)\cdots(1-kx)} .`$

- Catalan: the sum of products is a square, $C(x) = 1 + x C(x)^2$. `series.catalan` starts with zeros and applies the right side
  again and again. The product by $x$ makes each pass fix one more coefficient.

### In the code

In [series.py](../discrete-mathematics/discrete/series.py) a series is the list of its first coefficients. `quotient` is the long
division, for a divisor that starts with 1:

```python
for n in range(terms):
    back = sum(below[i] * found[n - i] for i in range(1, min(n, len(below) - 1) + 1))
    found.append((above[n] if n < len(above) else 0) - back)
```

## Proofs by induction

A statement $P(n)$ about every whole number from $n_0$ on has infinitely many cases. Induction proves them all with two facts:

1. the **base**: $P(n_0)$ is true;
2. the **step**: for every $n \ge n_0$, *if* $P(n)$ is true, then $P(n + 1)$ is true.

The step does not say that $P(n)$ is true. It says that the truth goes from each case to the next one, and the base is where it
starts. A program can check the base and as many cases as it has time for, and it never reaches the word *every*. So each proof
below has a program beside it (`check`), that compares both sides for small $n$. This is good for finding a mistake in the formula,
and it proves nothing about the next case.

### The hockey stick

**Statement.** For every $n \ge 0$ and every $k$ from 0 to $n$,

$$
\binom kk + \binom{k+1}{k} + \dots + \binom nk = \binom{n+1}{k+1} .
$$

In Pascal's triangle, the sum goes down along a diagonal, and the answer is one row below to the side, like the blade of a stick.

**Base.** For $n = 0$ there is only $k = 0$, and $\binom 00 = 1 = \binom 11$.

**Step.** Suppose it is true for $n$ and every $k$ up to $n$. For $n + 1$ and $k \le n$, the sum has one more term. The other terms
are $\binom{n+1}{k+1}$ by the hypothesis, and Pascal's rule joins the two:

$$
\binom{n+1}{k+1} + \binom{n+1}{k} = \binom{n+2}{k+1} .
$$

For $k = n + 1$ the sum has the single term $\binom{n+1}{n+1} = 1$, and $\binom{n+2}{n+2} = 1$. So it is true for $n + 1$ and every
$k$ up to $n + 1$. ∎

Check it with `check hockey-stick`: $\binom 22 + \binom 32 + \binom 42 + \binom 52 = 1 + 3 + 6 + 10 = 20 = \binom 63$.

### Cassini's identity

**Statement.** For every $n \ge 1$, $F_{n-1}F_{n+1} - F_n^2 = (-1)^n$.

**Base.** For $n = 1$, $F_0 F_2 - F_1^2 = 0 \cdot 1 - 1 = -1$.

**Step.** Suppose it is true for $n$. Replace $F_{n+2}$ by $F_{n+1} + F_n$, take $F_{n+1}$ out as a factor, and replace
$F_{n+1} - F_n$ by $F_{n-1}$:

$$
F_n F_{n+2} - F_{n+1}^2 = F_n^2 + F_n F_{n+1} - F_{n+1}^2 = F_n^2 - F_{n+1}\left(F_{n+1} - F_n\right) = F_n^2 - F_{n+1}F_{n-1} = -(-1)^n = (-1)^{n+1} .
$$

∎

Check it with `check cassini`: $13 \cdot 34 - 21^2 = 442 - 441 = 1$. The identity also says that two neighbours in the sequence have
no common factor, because it would divide 1.

### The rising product

**Statement.** For every $n \ge 0$, as polynomials in $x$,

```math
x(x+1)(x+2)\cdots(x+n-1) = \sum_{k=0}^{n} {n \brack k} x^k .
```

**Base.** For $n = 0$ the product has no factors and is 1, and $`{0 \brack 0} = 1`$.

**Step.** Suppose it is true for $n$. The product for $n + 1$ has one more factor, $x + n$:

```math
(x + n)\sum_{k=0}^{n} {n \brack k} x^k = \sum_{k=1}^{n+1} {n \brack k-1} x^k + \sum_{k=0}^{n} n {n \brack k} x^k .
```

For $k$ from 1 to $n$, the coefficient of $x^k$ is $`{n \brack k-1} + n {n \brack k}`$, the rule for $`{n+1 \brack k}`$. For
$k = n + 1$ it is $`{n \brack n} = 1 = {n+1 \brack n+1}`$, where the rule makes each $`{n \brack n}`$ equal to the one before, and
the first one is 1. For $k = 0$ it is $`n {n \brack 0}`$, which is 0: for $n = 0$ because of the factor, and for the others because
$`{n \brack 0} = 0`$. And $`{n+1 \brack 0} = 0`$. ∎

With $x = 1$, the row adds up to $n!$: every permutation is a way to seat the people, where each one sits beside the one to whom it
is sent. Check it with `check rising`, which compares both sides for $2n + 2$ values of $x$. Two polynomials of degree $n$ that
agree for more than $n$ values are the same one, so for each $n$ this is a whole check, and still only for that $n$.

### A guess that is false

Put $n$ points on a circle and draw all the chords, with no three of them through one point. Into how many regions do they cut the
circle? For 1 to 5 points: 1, 2, 4, 8, 16. The guess is $2^{n-1}$, and `check chords` stops at the sixth case, with 31.

Draw the chords one at a time. Each one adds a region, and one more for each chord that it crosses, so the regions are 1, plus the
chords, plus the crossings. A chord is two points. A crossing is four points, because only one of the three ways to pair four points
of a circle crosses. So the number is

$$
R_n = 1 + \binom n2 + \binom n4 = \binom{n-1}{0} + \binom{n-1}{1} + \binom{n-1}{2} + \binom{n-1}{3} + \binom{n-1}{4} ,
$$

where Pascal's rule splits both coefficients, for $n \ge 1$. These are the first five numbers of the row $n - 1$. Up to $n = 5$ the
row has no others, and it adds up to $2^{n-1}$. From $n = 6$ on it has more, and the guess fails.

```mermaid
xychart-beta
    title "Regions of a circle: the guess (above) and the truth (below)"
    x-axis "points" 1 --> 8
    y-axis "regions" 0 --> 130
    line [1, 2, 4, 8, 16, 32, 64, 128]
    line [1, 2, 4, 8, 16, 31, 57, 99]
```

Where would an induction for the guess break? In the step: nothing makes the point $n + 1$ double the regions. Five cases that agree
do not repair it.

## Common mistakes

- **Counting an order that does not matter.** A list with each group in all its orders is $k!$ times too long. Listing a case with 3
  or 4 things shows it.
- **A step that needs two cases before.** The rule of Fibonacci goes two terms back, so a proof that uses $P(n)$ and $P(n - 1)$
  needs two bases. Cassini's proof uses only $P(n)$, and one is enough.
- **A step that fails for the first cases.** The step has to work from the base on, with no exception. Many false proofs break
  exactly there.
- **Dividing too early.** $\binom nk$ as $n/k \cdot (n-1)/(k-1) \cdots$ leaves the whole numbers. Multiplying first, in the order of
  `binomial`, always divides exactly.
- **Believing floating point.** $\varphi^n/\sqrt 5$ and $n!/e$ round to the right number only while it has fewer digits than the
  type keeps.
- **Computing a recurrence by calling itself.** The
  [note on the Stirling numbers](../../computer-organization/notes/stirling-recursion-and-wide-integers.md) counts the repeated
  calls. Keeping the terms, as `follow` does, computes each of them once.

## Check yourself

1. In how many ways can the letters of BANANA be arranged? (Division: $`\frac{6!}{3!\,2!} = 60`$.)
2. Three scoops of ice cream from 5 flavours, repeated or not: how many cups? Try `count --way multisets --take 3` with five names.
   ($\binom 73 = 35$.)
3. Prove by induction that $F_1 + F_2 + \dots + F_n = F_{n+2} - 1$ for $n \ge 1$. (Base: $1 = 2 - 1$. Step: add $F_{n+1}$ to both
   sides.)
4. Which sequence has the generating function $\frac{1}{(1-x)^2}$? (The product of $1 + x + x^2 + \dots$ with itself:
   $1, 2, 3, 4, \dots$)
5. Compute $`{5 \brace 2}`$ in both ways. (Rule: $`{4 \brace 1} + 2 {4 \brace 2} = 1 + 14 = 15`$. Closed form:
   $\frac{32 - 2}{2} = 15$.)
6. How many regions do 7 points make? ($1 + 21 + 35 = 57$.)

## References

- GRAHAM, R. L.; KNUTH, D. E.; PATASHNIK, O. Matemática concreta: fundamentos para a ciência da computação. 2. ed. LTC, 1995.
  Recurrences, binomial coefficients, Stirling numbers and generating functions, at length.
- ROSEN, K. H. Matemática discreta e suas aplicações. 6. ed. McGraw-Hill, 2009. Counting, induction, recurrences and generating
  functions, with many exercises.
- GERSTING, J. L. Fundamentos matemáticos para a ciência da computação: um tratamento moderno de matemática discreta. 5. ed. LTC, 2004.
  Proofs, induction, recurrences and counting, for computing.
- KNUTH, D. E. Two notes on notation. The American Mathematical Monthly, 99(5), 403-422, 1992. The braces and the brackets of the
  Stirling numbers.

Where and when each entry was checked is in the
[mathematics for computing references](../../docs/references/mathematics-for-computing.md).
