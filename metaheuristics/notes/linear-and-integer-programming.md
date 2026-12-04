**English** · [Português](linear-and-integer-programming.pt-BR.md)

# Linear and integer programming

How much of each thing to make, when everything needs the same few resources? If each thing needs and earns in proportion to how
much there is of it, this is a linear program, and there is a method that finds the best answer and proves it. If half a thing is
worth nothing, it is an integer program, which is much harder, and the linear one is what makes it bearable. This text explains
the simplex method, its two phases, what can go wrong, the proof that comes with the answer, and branch and bound.

**Before reading:** systems of linear equations, and the idea of a local search in [Search heuristics](search-heuristics.md).
**In this repository:** [linear and integer programming](../linear-programming/README.md), whose commands run the examples below,
and whose README follows one more problem tableau by tableau.

## A linear program

Choose numbers $`x_1, \dots, x_n \ge 0`$ that make a linear function as large as possible, under linear constraints:

```math
\text{maximise } c^T x \quad \text{subject to } A x \le b, \; x \ge 0
```

Everything else is the same thing in other clothes: minimising $f$ is maximising $-f$; a constraint with $\ge$ is one with $\le$
multiplied by $-1$; an equality is two of them; and a variable without a sign is the difference of two that have one.

Each constraint keeps one side of a plane, so the feasible region has flat sides and no dents. Two facts follow:

- *A local optimum is the best point.* From a point that is not the best, the straight line to a better one stays in the region,
  and the objective grows all along it. So a search that goes uphill cannot get stuck, unlike the ones of the travelling salesman.
- *If there is a best point, a corner is one.* A level line of the objective pushed outwards leaves the region at a corner, or
  along a side, which has corners too.

There are finitely many corners, but a cube in 50 dimensions has $2^{50}$ of them, so they are not listed. The simplex method
walks from one to a neighbour that is not worse.

## The simplex method

### How it works

Give each constraint a *slack* variable, what is left of it. Then every constraint is an equation, and no variable is below zero.
With $m$ equations, choose $m$ columns that are independent, the *basis*, and set the other variables to 0. The equations give the
values of the basis, and if none is negative, this is a corner.

A *tableau* keeps the equations solved for the basis: each basic variable has a 1 in its row and a 0 in the others. One row more
has $z_j - c_j$ for each column, the change of the objective, with the sign changed, when the variable $j$ grows by 1 and the
basis makes room for it.

```text
while some entry of the z row is negative:
    entering = a column with a negative entry
    if no entry of this column is positive: stop, there is no best point
    leaving = the row with the least right side / entry, over the positive entries
    pivot: divide the row by its entry, and take it from the others until the rest of the column is 0
the basis is optimal
```

The test of the ratios keeps the right side from becoming negative: the first basic variable that falls to 0 is the one that
leaves.

### Worked example

Maximise $2a + 3b$ with $a + b \le 4$ and $a + 3b \le 6$. With the slacks $s$ and $t$ as the first basis:

| basis | $a$ | $b$ | $s$ | $t$ | right | ratio |
|---|---|---|---|---|---|---|
| $s$ | **1** | 1 | 1 | 0 | 4 | 4 |
| $t$ | 1 | 3 | 0 | 1 | 6 | 6 |
| $z$ | -2 | -3 | 0 | 0 | 0 | |

Both $a$ and $b$ would help. Take the first one, $a$. The ratios are 4 and 6, so $s$ leaves. Subtract the first row from the
second, and add it twice to the last:

| basis | $a$ | $b$ | $s$ | $t$ | right | ratio |
|---|---|---|---|---|---|---|
| $a$ | 1 | 1 | 1 | 0 | 4 | 4 |
| $t$ | 0 | **2** | -1 | 1 | 2 | 1 |
| $z$ | 0 | -1 | 2 | 0 | 8 | |

Now $b$ enters and $t$ leaves. Divide the second row by 2, and clear the column:

| basis | $a$ | $b$ | $s$ | $t$ | right |
|---|---|---|---|---|---|
| $a$ | 1 | 0 | 3/2 | -1/2 | 3 |
| $b$ | 0 | 1 | -1/2 | 1/2 | 1 |
| $z$ | 0 | 0 | 3/2 | 1/2 | 9 |

No entry of the last row is negative: the best point is $a = 3$, $b = 1$, with 9.

### Cost

A pivot writes the whole tableau, $O(mn)$ numbers. The number of pivots is small on most programs that people meet, often a few
times $m$. There are programs, built for it, where the common rules visit exponentially many corners. No rule is known that is
always fast. Other methods, which go through the inside of the region, have a polynomial bound.

### In the code

`solve` in [`lp/simplex.py`](../linear-programming/lp/simplex.py) has the two phases and the rules, and `Tableau.pivot` the pivot.
`standardise` in [`lp/standard.py`](../linear-programming/lp/standard.py) turns the bounds, the relations and the signs into
columns.

## Going round in circles

When two ratios are the same, one basic variable leaves and the other one stays with the value 0. At such a corner, which is
called *degenerate*, the next ratio can be 0: the pivot changes the basis and not the point. A few of these in a row are harmless.
But the bases can also come back to the first one, and then the method never ends. Beale published an example with three
constraints in 1955:

```text
$ python -m lp solve beale --rule largest
beale: maximise z = 3/4 x4 - 20 x5 + 1/2 x6 - 6 x7
  first:  1/4 x4 - 8 x5 - x6 + 9 x7 <= 0
  second: 1/2 x4 - 12 x5 - 1/2 x6 + 3 x7 <= 0
  third:  x6 <= 1
  x4 >= 0, x5 >= 0, x6 >= 0, x7 >= 0

No answer: after 0 pivots in phase 1 and 6 in phase 2, the last 6 bases repeat for ever.
The rule of Bland never does that: use --rule bland.
```

The rule there was to take the most negative entry of the $z$ row, which looks like the natural choice. Bland's rule of 1977 takes
the *first* column with a negative entry and, when ratios are the same, the basic variable that comes first. With it no basis
comes back, and as there are finitely many of them, the method ends:

```text
$ python -m lp solve beale
beale: maximise z = 3/4 x4 - 20 x5 + 1/2 x6 - 6 x7
  first:  1/4 x4 - 8 x5 - x6 + 9 x7 <= 0
  second: 1/2 x4 - 12 x5 - 1/2 x6 + 3 x7 <= 0
  third:  x6 <= 1
  x4 >= 0, x5 >= 0, x6 >= 0, x7 >= 0

The best z is 5/4 = 1.25, found with 0 pivots in phase 1 and 6 in phase 2.
  variable  value
  x4        1
  x5        0
  x6        1
  x7        0

  constraint  left side      right side  apart
  first            -3/4  <=           0    3/4
  second              0  <=           0      0
  third               1  <=           1      0
Proof: the constraints added up as 3/2 second + 5/4 third and the bounds of x5, x7 say that z is 5/4 at most.
```

Both rules need that a tie is seen as a tie. In floating point $0.1 + 0.2$ is not $0.3$, and a solver has to decide what is nearly
zero. The work of this repository uses fractions, which are slow and have no such question.

## The first basis: two phases

With $x = 0$ and $b \ge 0$ the slacks are a basis. A constraint with $\ge$, or an equality, has no slack to begin with. Give each
such row an *artificial* variable, which says by how much it is broken, and solve another problem first:

```mermaid
flowchart TD
    A[rows with slacks<br/>and artificial variables] --> B[phase 1: maximise w,<br/>minus the sum of the artificial ones]
    B --> C{w = 0?}
    C -- no --> D[there is no<br/>feasible point]
    C -- yes --> E[take the artificial<br/>variables out of the basis]
    E --> F[phase 2: the real objective,<br/>from this basis]
    F --> G{an entering column<br/>without positive entries?}
    G -- yes --> H[there is no<br/>best point]
    G -- no --> I[the best point]
```

The second phase starts where the first one ended. An artificial variable may stay in the basis with the value 0. If its row has
another entry that is not 0, one more pivot takes it out. If not, the row says $0 = 0$, and the constraint was a combination of
the others.

### Worked example

A sand castle has to be at least 12 high, at most 7 wide, and made of 14 buckets:

```text
$ python -m lp solve castle --steps
castle: maximise pride = 3 towers + walls
  flag: 2 towers + walls >= 12
  tide: towers + walls <= 7
  sand: 3 towers + walls <= 14
  towers >= 0, walls >= 0

The columns of the tableau
  slack, what is left of a <=: s2 of tide, s3 of sand
  surplus, what is above a >=: s1 of flag
  artificial, for a first basis: a1 of flag

Phase 1, tableau 1
  basis  towers  walls  s1  s2  s3  a1  right  ratio
  a1          2      1  -1   0   0   1     12      6
  s2          1      1   0   1   0   0      7      7
  s3        [3]      1   0   0   1   0     14   14/3
  w          -2     -1   1   0   0   0    -12
  towers enters: the first column with a negative entry in w. s3 leaves: 14/3 is the least ratio.

Phase 1, tableau 2
  basis   towers  walls  s1  s2    s3  a1  right  ratio
  a1           0    1/3  -1   0  -2/3   1    8/3      8
  s2           0  [2/3]   0   1  -1/3   0    7/3    7/2
  towers       1    1/3   0   0   1/3   0   14/3     14
  w            0   -1/3   1   0   2/3   0   -8/3
  walls enters: the first column with a negative entry in w. s2 leaves: 7/2 is the least ratio.

Phase 1, tableau 3
  basis   towers  walls  s1    s2    s3  a1  right
  a1           0      0  -1  -1/2  -1/2   1    3/2
  walls        0      1   0   3/2  -1/2   0    7/2
  towers       1      0   0  -1/2   1/2   0    7/2
  w            0      0   1   1/2   1/2   0   -3/2
  No entry of w is negative and w = -3/2: an artificial variable stays above 0.

There is no feasible point, found with 2 pivots in phase 1 and 0 in phase 2.
Proof: the constraints added up as -flag + 1/2 tide + 1/2 sand, with the bounds, say that 0 <= -3/2.
```

$w$ stops at $-3/2$. Nothing that enters makes it better, so the three constraints have no point in common. The last line is the
proof, which is what the next section is about.

## The proof that comes with the answer

Multiply each constraint $i$ by a number $y_i \ge 0$ and add them up: $`(y^T A)\, x \le y^T b`$ for every feasible $x$. If
$`y^T A \ge c^T`$, then, because $x \ge 0$,

```math
c^T x \;\le\; (y^T A)\, x \;\le\; y^T b
```

So each such $y$ is an upper bound for the objective at *every* feasible point. The best bound is another linear program, the
*dual*: minimise $y^T b$ with $`y^T A \ge c^T`$ and $y \ge 0$. No value of the first is above any value of the second. The simplex
method ends with a point and a $y$ with the same value, which proves both: the $y$ are the entries of the last $z$ row below the
slacks.

In the worked example they are $3/2$ and $1/2$:

```math
\tfrac{3}{2}\,(a + b) + \tfrac{1}{2}\,(a + 3b) = 2a + 3b \;\le\; \tfrac{3}{2} \cdot 4 + \tfrac{1}{2} \cdot 6 = 9
```

Anybody can check this line without knowing how it was found. The other answers have such a line too:

- **No feasible point**: multipliers that add the constraints up to something impossible. For the castle, half of `tide` and half
  of `sand` less `flag` is $0 \le -3/2$.
- **No best point**: a feasible point, and a direction that breaks no constraint and improves the objective.

With equalities, $y_i$ may have any sign, and with $\ge$ it is at most 0.

### Prices

$y_i$ is also a price. If the right side of the constraint $i$ grows by a little, $t$, the best value grows by $y_i t$, as long as
the same basis stays feasible. A constraint with something left has the price 0, since more of it is of no use. How far the right
side can move is read in the last tableau too: the basic variables change by $t$ times the column of the slack, and the range ends
where the first of them is 0.

In the worked example, with $4 + t$ in the first constraint, $a = 3 + 3t/2$ and $b = 1 - t/2$, so the price $3/2$ holds from
$t = -2$ to $t = 2$.

## Whole numbers

### Why rounding does not do

The best point of a linear program usually has fractions. Rounding it may leave the region, and the best whole point may be
nowhere near. In the workshop of the README, the relaxation makes $37/4$ umbrellas and $3/2$ hats, and the best whole plan has 10
umbrellas and no hats.

Integer programming is NP-hard. A [satisfiability problem](../../theory-of-computation/notes/np-completeness.md) is one, with a
variable that is 0 or 1 for each proposition, and for each clause a constraint that asks for at least one true literal.

### Branch and bound

Forget that the numbers have to be whole. The *relaxation* has every whole point, and others, so its best value is a bound: no
whole point is better. If its best point is whole, it is the answer. If not, some $x_j$ has a value $v$ between two whole numbers,
and every whole point has either $`x_j \le \lfloor v \rfloor`$ or $`x_j \ge \lfloor v \rfloor + 1`$:

```mermaid
flowchart TD
    A[open part with the best bound] --> B[solve its relaxation]
    B --> C{feasible?}
    C -- no --> D[close it: empty]
    C -- yes --> E{does its bound beat<br/>the best whole point?}
    E -- no --> F[close it: nothing better]
    E -- yes --> G{whole?}
    G -- yes --> H[the new best whole point]
    G -- no --> I[divide it in two<br/>by a variable]
    I --> A
```

The fractional point is in neither half, so the bounds go down as the tree grows. A part closes for one of three reasons: it is
empty, its best point is whole, or its bound does not beat the best whole point. When no part is open, the best whole point is the
answer.

When every variable of the objective is whole and its coefficients are whole, the value is whole too. Then a bound of $90.5$ is a
bound of 90, and the work uses the greatest common divisor of the coefficients in the same way.

### Worked example

```text
$ python -m lp tree workshop
workshop: maximise acorns = 9 umbrellas + 7 hats
  felt:  2 umbrellas + 3 hats <= 23
  glue:  2 umbrellas + hats <= 20
  stall: umbrellas + hats >= 2
  umbrellas >= 0, hats >= 0
  whole: umbrellas, hats

#1 acorns = 375/4 at umbrellas = 37/4, hats = 3/2: divide hats
+- #2 hats <= 1: acorns = 185/2 at umbrellas = 19/2, hats = 1: divide umbrellas
|  +- #4 umbrellas <= 9: acorns = 88 at umbrellas = 9, hats = 1: whole
|  `- #5 umbrellas >= 10: acorns = 90 at umbrellas = 10: whole, the best
`- #3 hats >= 2: acorns = 181/2 at umbrellas = 17/2, hats = 2: divide umbrellas
   +- umbrellas <= 8: not solved: acorns <= 181/2 from above
   `- umbrellas >= 9: not solved: acorns <= 181/2 from above

The best acorns is 90, found with 5 relaxations and 12 pivots.
  variable   value
  umbrellas  10
  hats       0

  constraint  left side      right side  apart
  felt               20  <=          23      3
  glue               20  <=          20      0
  stall              10  >=           2      8
Proof: the 4 boxes of the tree cover every whole point, and each one has a proof that nothing in it is better.
```

`#1` is the relaxation. The variable that is the farthest from a whole number is `hats`, with $3/2$. `#2` and `#3` are its halves,
and their bounds, $185/2$ and $181/2$, are both below $375/4$. `#2` has the better one and is divided next. `#4` gives 88, whole,
and `#5` gives 90. The halves of `#3` can have 90 at most, and are closed without a relaxation.

### Cost

Each node is a linear program, and the tree may have exponentially many. What decides is how tight the bounds are. The travelling
salesman shows it: with two roads at each city and nothing else, the relaxation of 13 cafes is 2,725 long, and the shortest tour
3,482. With one constraint more for each of 12 sets of cities, the relaxation *is* the shortest tour, and there is nothing to
divide:

```text
$ python -m lp tour ../travelling-salesman/examples/cafes.tsp
13 cities, 78 roads, two roads at each city.
  program  sets  length  broken sets  pivots
  1           0    2725           31     111
  2           6    3195           15     147
  3          11    3254            1     167
  4          12    3482            0     170
The last one breaks none of the 4,082 sets, with a constraint for 12 of them.
Whole roads: 1 relaxation.
The shortest tour has length 3482: 1 2 13 8 3 5 4 9 6 10 12 7 11.
```

### When it does not end

With bounds on every whole variable the tree is finite. Without them it may not be. $2a - 2b = 1$ has no whole point, because the
left side is even, but the relaxation of every part that goes on for ever has a point, and it is divided again:

```text
$ python -m lp tree socks --nodes 30 --lines 12
socks: maximise joy = 0
  odd: 2 left - 2 right = 1
  left >= 0, right >= 0
  whole: left, right

#1 joy = 0 at left = 1/2: divide left
+- #2 left <= 0: empty
`- #3 left >= 1: joy = 0 at left = 1, right = 1/2: divide right
   +- #4 right <= 0: empty
   `- #5 right >= 1: joy = 0 at left = 3/2, right = 1: divide left
      +- #6 left <= 1: empty
      `- #7 left >= 2: joy = 0 at left = 2, right = 3/2: divide right
         +- #8 right <= 1: empty
         `- #9 right >= 2: joy = 0 at left = 5/2, right = 2: divide left
            +- #10 left <= 2: empty
            `- #11 left >= 3: joy = 0 at left = 3, right = 5/2: divide right
               +- #12 right <= 2: empty
... and 19 lines more; see --lines.

Stopped at the limit of nodes, after 30 relaxations and 30 pivots, with parts of the tree open.
No whole point was found, and nothing says that there is none. Try more with --nodes.
```

A solver needs a limit, and an honest answer when it reaches it. With a best point so far and a bound, the answer is still worth
something: it says how far from the best one it can be at most.

## Common mistakes

- **Choosing the row with the least ratio among all.** Only the rows with a positive entry in the entering column count. A row
  with a negative entry gives a variable that grows.
- **Reading a price as if it held for any change.** It holds in its range, and for one right side at a time.
- **Reading a price of the relaxation as one of the integer program.** One bale more may change nothing at all, or let in one show
  more.
- **Asking two solvers for the same point.** A program can have many best points. What has to agree is the value.
- **Closing a part because its bound is equal to the best value, when all the best points are wanted.** It is right when one of
  them is enough.
- **Believing "infeasible" without a proof.** The README of the work has a program that a good solver calls infeasible with its
  presolve on, and that has feasible points.

## Check yourself

1. In the worked example, what happens if $b$ enters first? Count the pivots.
2. Change the right side of the second constraint to 12. Two ratios are the same on the way. Which basic variable has the value 0
   at the end?
3. Add up the constraints of the castle yourself, with $-1$, $1/2$ and $1/2$. Why may `flag` have a negative multiplier?
4. Write a knapsack with three things as an integer program, and solve it with `python -m lp tree`. How many relaxations does it
   need?
5. Why is the bound of a part never better than the one of the part that it came from?

## References

- BAZARAA, M. S.; JARVIS, J. J.; SHERALI, H. D. Linear Programming and Network Flows. 2. ed. Wiley, 1990. The simplex method, the
  two phases, duality and sensitivity.
- CHVÁTAL, V. Linear Programming. W. H. Freeman, 1983. The same from the beginning, with duality as a proof.
- BLAND, R. G. New Finite Pivoting Rules for the Simplex Method. Mathematics of Operations Research, 2(2), 1977. DOI
  10.1287/moor.2.2.103. The rule that ends.
- BEALE, E. M. L. Cycling in the dual simplex algorithm. Naval Research Logistics Quarterly, 2(4), 1955. DOI
  10.1002/nav.3800020406. The example that goes round.
- LAND, A. H.; DOIG, A. G. An Automatic Method of Solving Discrete Programming Problems. Econometrica, 28(3), 1960. DOI
  10.2307/1910129. Branch and bound.
- DANTZIG, G.; FULKERSON, R.; JOHNSON, S. Solution of a Large-Scale Traveling-Salesman Problem. Journal of the Operations Research
  Society of America, 2(4),
  1954. DOI 10.1287/opre.2.4.393. The constraints for sets of cities, added when they are needed.

See the [metaheuristics references](../../docs/references/metaheuristics.md).
