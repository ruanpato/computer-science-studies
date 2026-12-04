**English** · [Português](README.pt-BR.md)

# Linear and integer programming

A linear program asks for the best point of a region with straight sides, and an integer program for the best whole point in it.
This work solves both from scratch: the simplex method in tableau form, with Bland's rule and two phases, and branch and bound on
top of it. Every number is an exact fraction, every answer comes with a proof that is checked without the search, and the same
programs are solved by HiGHS to compare.

| | |
|---|---|
| Area | [Metaheuristics](../README.md) |
| Language and tools | Python 3.12 or newer, with the standard library alone for the solver; SciPy for the comparison with HiGHS, and matplotlib for the charts; ruff; unittest |
| Runs in | `python` |

It is written in Python because its `fractions.Fraction` keeps the tableaux exact and readable, and because SciPy brings an
open-source solver to compare with.

## What it asks

- the simplex method in a tableau, with Bland's rule, which says so when a program has no feasible point or no best one;
- the two-phase method, for the programs that do not show a first basis;
- branch and bound over the relaxation without whole numbers;
- a small allocation problem, modelled as a linear and as an integer program;
- the same models in an open-source solver, with the values and the solutions compared;
- one problem solved step by step, tableau by tableau.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run metaheuristics/linear-programming test                          # ruff and the 43 tests
./run metaheuristics/linear-programming demo                          # ten scenes, each one checked
./run metaheuristics/linear-programming run list                      # the seven programs of examples/
./run metaheuristics/linear-programming run solve workshop --steps    # every tableau, and the best whole plan
./run metaheuristics/linear-programming run solve circus --relax      # without the demand for whole numbers
./run metaheuristics/linear-programming run tree circus               # the tree of branch and bound
./run metaheuristics/linear-programming run sensitivity circus        # prices, and how far each number can move
./run metaheuristics/linear-programming run solve beale --rule largest   # a program that goes round in circles
./run metaheuristics/linear-programming run compare                   # every example, here and in HiGHS
./run metaheuristics/linear-programming run plot workshop             # two SVG charts in build/plots
./run metaheuristics/linear-programming run cost                      # what the fractions cost, on random programs
./run metaheuristics/linear-programming run tour ../travelling-salesman/examples/cafes.tsp   # the shortest tour of 13 cities
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. `--no-color` (before the command) or the `NO_COLOR` variable turns
the colours off, and `python -m lp --help` lists the commands.

### Natively

| System | Requirements | Commands, from this folder |
|---|---|---|
| Linux | Python 3.12 or newer; `pip install scipy matplotlib` for `compare`, `cost`, `plot` and the tests; ruff for the format and lint checks | `python3 -m lp solve workshop --steps`, `python3 -m lp demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | the same | the same |
| Windows | the same, in PowerShell, or `uv` | `uv run --no-project python -m lp solve workshop --steps` and `uv run --no-project --with scipy --with matplotlib python -m unittest discover -s tests -v` |

The tests and every command of this README ran in the container (Python 3.14.10, SciPy 1.18.1, matplotlib 3.11.2, ruff 0.17.6).
Nothing was run natively.

### Example

A circus shares out its week. It has 57 hours of tent, 46 bales of hay and 47 kilos of glitter. It promised 5 quiet shows, and the
posters say that the llamas perform once more than the ducks:

```text
$ python -m lp solve circus
circus: maximise coins = 325 llamas + 385 ducks + 140 bear + 345 snails
  tent:    4 llamas + 4 ducks + 3 bear + 4 snails <= 57
  hay:     4 llamas + ducks + 5 bear + 4 snails <= 46
  glitter: llamas + 4 ducks + 3 bear + 7 snails <= 47
  quiet:   bear + snails >= 5
  poster:  llamas - ducks = 1
  llamas >= 0, ducks >= 0, bear >= 0, snails >= 0
  whole: llamas, ducks, bear, snails

The best coins is 3975, found with 7 relaxations and 29 pivots.
  variable  value
  llamas    4
  ducks     3
  bear      1
  snails    4

  constraint  left side      right side  apart
  tent               47  <=          57     10
  hay                40  <=          46      6
  glitter            47  <=          47      0
  quiet               5  >=           5      0
  poster              1   =           1      0
Proof: the 4 boxes of the tree cover every whole point, and each one has a proof that nothing in it is better.
```

The program is in [examples/circus.lp](examples/circus.lp). The format is close to what one writes on paper, with numbers such as
`4`, `2.5` or `7/3`:

```text
maximise
  acorns: 9 umbrellas + 7 hats
subject to
  felt:  2 umbrellas + 3 hats <= 23      # one line for each constraint: <=, >= or =, and a number on the right
bounds
  hats <= 5                              # also -1 <= x <= 4, x = 2 and x free; without a line, x >= 0
integer
  umbrellas hats                         # binary is the same, with the bounds 0 and 1
```

`solve`, `tree`, `sensitivity`, `compare` and `plot` take the name of an example or the path of a file.

## One problem, tableau by tableau

A workshop makes umbrellas for ducks and hats for snails. An umbrella takes 2 metres of felt and 2 pots of glue, and earns 9
acorns. A hat takes 3 metres and 1 pot, and earns 7. There are 23 metres and 20 pots, and the stall needs at least 2 things on it:

```text
$ python -m lp solve workshop --steps
workshop: maximise acorns = 9 umbrellas + 7 hats
  felt:  2 umbrellas + 3 hats <= 23
  glue:  2 umbrellas + hats <= 20
  stall: umbrellas + hats >= 2
  umbrellas >= 0, hats >= 0
  whole: umbrellas, hats

The columns of the tableau
  slack, what is left of a <=: s1 of felt, s2 of glue
  surplus, what is above a >=: s3 of stall
  artificial, for a first basis: a3 of stall

Phase 1, tableau 1
  basis  umbrellas  hats  s1  s2  s3  a3  right  ratio
  s1             2     3   1   0   0   0     23   23/2
  s2             2     1   0   1   0   0     20     10
  a3           [1]     1   0   0  -1   1      2      2
  w             -1    -1   0   0   1   0     -2
  umbrellas enters: the first column with a negative entry in w. a3 leaves: 2 is the least ratio.

Phase 1, tableau 2
  basis      umbrellas  hats  s1  s2  s3  a3  right
  s1                 0     1   1   0   2  -2     19
  s2                 0    -1   0   1   2  -2     16
  umbrellas          1     1   0   0  -1   1      2
  w                  0     0   0   0   0   1      0
  w = 0: every artificial variable is 0, and the basis is feasible.

Phase 2, tableau 3
  basis      umbrellas  hats  s1  s2   s3  right  ratio
  s1                 0     1   1   0    2     19   19/2
  s2                 0    -1   0   1  [2]     16      8
  umbrellas          1     1   0   0   -1      2      -
  z                  0     2   0   0   -9     18
  s3 enters: the first column with a negative entry in z. s2 leaves: 8 is the least ratio.

Phase 2, tableau 4
  basis      umbrellas  hats  s1   s2  s3  right  ratio
  s1                 0   [2]   1   -1   0      3    3/2
  s3                 0  -1/2   0  1/2   1      8      -
  umbrellas          1   1/2   0  1/2   0     10     20
  z                  0  -5/2   0  9/2   0     90
  hats enters: the first column with a negative entry in z. s1 leaves: 3/2 is the least ratio.

Phase 2, tableau 5
  basis      umbrellas  hats    s1    s2  s3  right
  hats               0     1   1/2  -1/2   0    3/2
  s3                 0     0   1/4   1/4   1   35/4
  umbrellas          1     0  -1/4   3/4   0   37/4
  z                  0     0   5/4  13/4   0  375/4
  No entry of z is negative: the basis is optimal.

Without whole numbers
The best acorns is 375/4 = 93.75, found with 1 pivot in phase 1 and 2 in phase 2.
  variable   value
  umbrellas  37/4 = 9.25
  hats       3/2 = 1.5

  constraint  left side      right side  apart
  felt               23  <=          23      0
  glue               20  <=          20      0
  stall            43/4  >=           2   35/4
Proof: the constraints added up as 5/4 felt + 13/4 glue say that acorns is 375/4 at most.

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

**The columns.** A `<=` gets a *slack*, what is left of it, and a `>=` a *surplus*, what is above it. Felt and glue have their
slacks to begin with: with no umbrellas and no hats, all of both is left. That is not a feasible point, because the stall is
empty. So the third row gets an *artificial* variable, `a3`, which says by how much the promise is broken.

**Tableau 1.** Each row is an equation, and each basic variable is in one of them alone, so the values of the basis are on the
right: `s1` = 23, `s2` = 20, `a3` = 2. The first phase forgets the acorns and maximises $w = -a_3$. An entry $-1$ in the row of
$w$ says that one umbrella more makes $w$ grow by 1. So `umbrellas` enters. How many can there be? The ratios answer: 23/2 before
the felt is over, 20/2 before the glue is, and 2/1 before `a3` is 0. The least one wins, and `a3` leaves.

**The pivot.** The entry in brackets becomes 1, by a division of its row, and the rest of its column becomes 0: the row of `s1`
less 2 times the pivot row, the row of `s2` less 2 times, and the row of $w$ plus once. The equations are others, and their
solutions are the same.

**Tableau 2.** $w = 0$: nothing is broken, and the basis is feasible, with 2 umbrellas. The column of `a3` is not shown any more.

**Tableau 3.** The same basis, now with the row of the real objective, $z_j - c_j$ for each column. The 2 umbrellas earn 18
acorns. The only negative entry is in the column of `s3`: more things on the stall than promised, 9 acorns for each. The ratio of
the row of `umbrellas` is missing, because an entry that is not positive sets no limit. The glue does, after 8.

**Tableau 4.** 10 umbrellas, 90 acorns, and no glue. A hat would earn $5/2$ more than what it takes away: it needs the pot of half
an umbrella. The felt allows $3/2$ hats.

**Tableau 5.** No entry of the $z$ row is negative, so nothing that enters helps: $375/4$ acorns, with $37/4$ umbrellas and $3/2$
hats. The entries below the slacks are the prices: a metre of felt more is worth $5/4$ acorns, and a pot of glue $13/4$. They are
also a proof that needs no tableau. Take $5/4$ of the line of felt and $13/4$ of the line of glue, and add them up:

```math
\tfrac{5}{4}\,(2u + 3h) + \tfrac{13}{4}\,(2u + h) = 9u + 7h \;\le\; \tfrac{5}{4} \cdot 23 + \tfrac{13}{4} \cdot 20 = \tfrac{375}{4}
```

**Whole things.** Nobody buys a quarter of an umbrella. Rounded to the nearest, 9 umbrellas and 2 hats take 24 metres of felt, and
there are 23. Rounded down, 9 and 1 earn 88. The best whole plan earns 90 and has no hats at all, and branch and bound finds it:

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

The relaxation says $h = 3/2$. No whole plan is between 1 and 2 hats, so the region is divided in two, and each part has a
relaxation of its own. The numbers with `#` are the order. After `#5` has 90 acorns, the two boxes at the bottom are closed
without being solved: above them the bound is $181/2$, and $9u + 7h$ is a whole number, so they have 90 at most.

`run plot workshop` draws the region with the path of the simplex method over it, and what is left of the region at each `#`.

## The allocation problem

`circus.lp` is the same question with four acts, three things that run out, and two promises. As a linear program the best week
has $124/25$ llama shows, $99/25$ duck operas, $11/5$ games of the bear and $14/5$ snail races, for 4,410.6 coins. The best whole
week earns 3,975, with 4, 3, 1 and 4:

- the nearest whole plan, 5, 4, 2 and 3, needs 48 kilos of glitter, and there are 47;
- of the 16 ways to round each number up or down, 3 are feasible, and the best of them earns 3,910;
- the best whole week has one bear show, and the fractions had more than two. It is not a rounding of them.

The prices belong to the linear program:

```text
$ python -m lp sensitivity circus
circus: maximise coins = 325 llamas + 385 ducks + 140 bear + 345 snails
  tent:    4 llamas + 4 ducks + 3 bear + 4 snails <= 57
  hay:     4 llamas + ducks + 5 bear + 4 snails <= 46
  glitter: llamas + 4 ducks + 3 bear + 7 snails <= 47
  quiet:   bear + snails >= 5
  poster:  llamas - ducks = 1
  llamas >= 0, ducks >= 0, bear >= 0, snails >= 0
  whole: llamas, ducks, bear, snails

This is about the program without whole numbers, which is the one that has prices.

The best coins is 22053/5 = 4410.6.

  constraint  left side  right side    price     from       to
  tent          1337/25          57        0  1337/25      any
  hay                46          46    363/5       35  1330/27
  glitter            47          47    347/5       33   699/13
  quiet               5           5  -2156/5     37/9   214/23
  poster              1           1   -174/5   -67/21     14/3
One unit more on the right side changes coins by the price, while the right side stays between
'from' and 'to' and the rest does not change.

  variable   value  factor    from   to
  llamas    124/25     325  -515/4  any
  ducks      99/25     385  -275/4  any
  bear        11/5     140    -223  487
  snails      14/5     345      -2  708
The point stays the best while its factor in coins is between 'from' and 'to'.
```

An hour more of tent is worth nothing, because some hours are left. A bale of hay is worth 72.6 coins, up to 49.2 bales. Each
quiet show that the circus promised costs 431.2 coins. `any` is no limit.

## The same programs in HiGHS

HiGHS is the solver behind `scipy.optimize.linprog` and `scipy.optimize.milp`, and works in floating point:

```text
$ python -m lp compare workshop circus beale picnic castle kettle
  program   kind          here        HiGHS
  workshop  linear       375/4    93.750000  same point
  workshop  whole           90    90.000000  same point
  circus    linear     22053/5  4410.600000  same point
  circus    whole         3975  3975.000000  same point
  beale     linear         5/4     1.250000  same point
  picnic    linear          21    21.000000  same point
  castle    linear  infeasible   infeasible
  kettle    linear   unbounded    unbounded
  kettle    whole    unbounded    unbounded
```

The values agree to a millionth, and so they do in the tests, on 800 random linear programs and 400 integer ones. When a program
has many best points the two may give different ones, and the test asks only that the point here is feasible and has the same
value.

Two answers of HiGHS could not be taken as they came, with SciPy 1.18.1:

- for this program the answer with presolve is "infeasible", and without it "unbounded". It has feasible points, and the ray that
  proves the second answer is checked in fractions, so `highs.py` asks again without presolve when the answer is "infeasible":

  ```text
  minimise
    4 a + 6 b + 0 c - 3 d
  subject to
    2 b + 4 c = 14
    a - b + 9 c + 2 d <= 17
    a + 4 b + 6 c + 3 d >= 14
  bounds
    a free
    c >= -5
  ```

- maximising $7x$ with a whole $x \le 7/2$, no lower bound and $-3x \le 14$ gave $x = 3.5$. `highs.py` rounds the bounds of the
  whole variables before it asks.

## What the fractions cost

`run cost` solves random programs with as many constraints as variables, with whole numbers from 1 to 99. In one run, in the
container, on a machine that was doing other things too:

| Variables | Pivots, Bland | Time | Pivots, largest coefficient | Time | Longest number | HiGHS |
|---|---|---|---|---|---|---|
| 5 | 3 | 1 ms | 2 | 1 ms | 7 digits | 3 ms |
| 10 | 5 | 2 ms | 4 | 2 ms | 12 digits | 2 ms |
| 20 | 4 | 6 ms | 4 | 12 ms | 9 digits | 3 ms |
| 40 | 24 | 186 ms | 13 | 90 ms | 11 digits | 4 ms |
| 60 | 59 | 1,150 ms | 10 | 191 ms | 22 digits | 7 ms |

The fractions take the question of rounding away: zero is zero, a tie is a tie, and a proof is a proof. The price is that each
operation reduces a fraction, that the numbers get longer with each pivot, and that the whole tableau is written again each time.
HiGHS keeps a factorisation of the basis and uses the zeros of the matrix. Bland's rule never needs fewer pivots than the rule of
the largest coefficient in this table, and it is the one that always ends.

## Concepts

**The simplex method.** The best value of a linear program, if there is one, is at a corner of the region. A corner is a *basis*:
as many columns as rows, with the other variables at zero. The method goes from one corner to a neighbour that is not worse, by a
pivot, until no neighbour is better. Each pivot writes $O(mn)$ numbers, for $m$ rows and $n$ columns. The number of pivots is
small on most programs, and exponential on some.

**Bland's rule.** When several ratios are the same, a basic variable is 0 and a pivot may change the basis and not the point. Then
the method can come back to a basis, and go round for ever. Taking the first column that improves, and the first variable among
the ties, never does.

**Two phases.** Artificial variables give a first basis to any program. Maximising minus their sum either brings them to 0, and
the basis is feasible, or stops below 0, and then there is no feasible point.

**Duality.** A multiplier for each constraint adds them up into one inequality. If its left side is the objective, its right side
is a bound for every feasible point. At the optimum the two meet, and the multipliers are read in the last tableau.

**Branch and bound.** The relaxation of a part of the region is a bound for every whole point in it. A part is closed when it is
empty, when its best point is whole, or when its bound does not beat the best whole point so far. Otherwise it is divided in two
by a variable that is not whole.

The full explanation is in [Linear and integer programming](../notes/linear-and-integer-programming.md).

## Proofs for each answer

[`lp/certificate.py`](lp/certificate.py) and `check` in [`lp/branch.py`](lp/branch.py) do not solve anything. They take the
program as it was written and the numbers that came with the answer, and every command that prints an answer runs them before:

| Answer | Proof |
|---|---|
| a best point | the point is feasible, and the multipliers give a bound with the same value |
| no feasible point | multipliers that add the constraints up to $0 \le$ a negative number |
| no best point | a feasible point, and a direction that breaks nothing and improves the objective |
| a best whole point | a tree whose boxes cover every whole point; each box that is not divided has multipliers that prove that it is empty, or that nothing in it is better |
| no best whole point | a whole point, and a direction with whole steps |

Whole numbers have an answer without a proof too: `socks.lp` asks for $2a - 2b = 1$. No whole point solves it, and every half of
the region looks like the whole, so the tree never ends. The search stops at `--nodes`, 2,000 relaxations by default, says that it
does not know, and gives the best point and the bound that it has.

When the relaxation has no best point, the search looks for any whole point. If there is one, the ray, made longer until its steps
are whole, starts there, and the integer program has no best point either.

## Thirteen cafes

[travelling-salesman](../travelling-salesman/README.md) looks for short tours with searches that do not know how good they are.
The same problem is an integer program: a variable for each road, and two roads at each city. That allows several small tours
instead of one, so each set of cities gets a constraint against having too many roads inside. There are thousands of them, and
only those that a solution breaks are added, as Dantzig, Fulkerson and Johnson did in 1954:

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

Three rounds of constraints are enough, and the fourth linear program has a whole solution by itself. 3,482 is also the length
that the dynamic programming of `tsp exact` finds. Seven of the eight searches there find tours of this length, and this says that
there is no shorter one.

## Tests

`tests/run-tests.sh` runs three checks: `ruff format --check`, `ruff check` with the rules of `ruff.toml`, and the 43 tests of
`tests/` with unittest, each named after what it shows:

- `test_reader.py`: every part of the format, 22 texts that are wrong, and the standard form of a program with each kind of bound,
  by hand;
- `test_simplex.py`: the tableaux above; 19 small programs (no feasible point, no end, redundant rows, equalities, free variables,
  negative numbers on the right, no constraints), with both rules; the example of Beale; Bland's rule on 400 programs where every
  pivot is a tie; 800 random programs beside HiGHS; wrong proofs, which are refused; the ranges by hand, by solving again at their
  ends, and the prices of SciPy;
- `test_branch.py`: 300 programs against every whole point of their box, 400 beside HiGHS, and 300 without bounds; rounding; rays;
  the limit of nodes; trees with something missing; tours of small maps against every order of the cities;
- `test_cli.py`: 18 sessions against `tests/expected/`, wrong values, colours, the demo, the charts, and the blocks of this README
  and of the concept note, which are run again in both languages.

The random programs come from fixed seeds. When one fails, its number is in the message.

```sh
./run metaheuristics/linear-programming test
```

## Limitations

- It is for small programs: 200 variables and 200 constraints at most, and slow long before that, as the table above says.
- A variable with two bounds costs a row of the tableau. Solvers treat the bounds apart.
- Each node of the tree is solved from the beginning, with both phases. Starting from the basis of the node above, with the dual
  simplex method, would take a few pivots.
- There are no cutting planes, except the constraints for sets of `tour`, and no heuristics for a first whole point. The node with
  the best bound is always the next one.
- The tree is only finite for sure when the whole variables have two bounds. Otherwise the limit of nodes is what ends the search.
- The ranges of `sensitivity` are about one number that changes at a time, and about the basis that was found. At a corner with a
  zero in the basis, other bases have other ranges, and the command says when that can be.
- The comparison with HiGHS has a limit of 20 seconds for each integer program, and then says that one of them gave up.
- The example of Beale is the published one, and its numbers were checked against tableaux of it on a public page. The paper
  itself was not read.

## Beyond the assignment

- **Each pivot printed**, with the reason for the column and the row: `run solve picnic --steps`.
- **Charts** of the region, of the path of the simplex method, and of what each relaxation leaves: `run plot workshop`.
- **Sensitivity analysis** from the last tableau: `run sensitivity workshop`.
- **The other rule**, the largest coefficient, which notices when it goes round: `run solve beale --rule largest`.
- **Proofs** for every answer, also for "there is none".
- **The shortest tour** of a small map, with a proof: `run tour`.
- **What the fractions cost**: `run cost 10 30 60`.
- **A scripted demo** in ten scenes, each one checked: `demo`.

## References

- BAZARAA, M. S.; JARVIS, J. J.; SHERALI, H. D. Linear Programming and Network Flows. 2. ed. Wiley, 1990.
- CHVÁTAL, V. Linear Programming. W. H. Freeman, 1983.
- BLAND, R. G. New Finite Pivoting Rules for the Simplex Method. Mathematics of Operations Research, 2(2), 1977. DOI
  10.1287/moor.2.2.103.
- BEALE, E. M. L. Cycling in the dual simplex algorithm. Naval Research Logistics Quarterly, 2(4), 1955. DOI
  10.1002/nav.3800020406.
- LAND, A. H.; DOIG, A. G. An Automatic Method of Solving Discrete Programming Problems. Econometrica, 28(3), 1960. DOI
  10.2307/1910129.
- DANTZIG, G.; FULKERSON, R.; JOHNSON, S. Solution of a Large-Scale Traveling-Salesman Problem. Journal of the Operations Research
  Society of America, 2(4), 1954. DOI 10.1287/opre.2.4.393.
- HUANGFU, Q.; HALL, J. A. J. Parallelizing the dual revised simplex method. Mathematical Programming Computation, 10(1), 2018.
  DOI 10.1007/s12532-017-0130-5.

See the [metaheuristics references](../../docs/references/metaheuristics.md).
