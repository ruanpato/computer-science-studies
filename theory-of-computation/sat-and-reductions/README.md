**English** · [Português](README.pt-BR.md)

# SAT solver and reductions

A Go package and a command-line tool, `sat`, that decide whether a formula can be made true, and that turn
formulas into graphs. SAT, 3-SAT, clique and vertex cover are four problems that look different and are the
same one: the tool takes an instance of the first, makes one of each of the others, solves them all, and
brings the solution of the last one back to the first.

| | |
|---|---|
| Area | [Theory of computation](../README.md) |
| Language and tools | Go 1.27, standard library only; `gofmt`, `go vet`, `go test` |
| Runs in | `go` |

The work is in Go, like the other works of the area, and a compiled language takes the measurements to
formulas that are hard enough to be interesting.

## What it asks

Write a solver for SAT and the reductions that show that other problems are as hard, as programs that can be
run in both directions.

- a reader of formulas in the DIMACS format, and a DPLL solver with unit propagation and the elimination of
  pure literals;
- the reduction from SAT to 3-SAT;
- the reductions from 3-SAT to clique and from clique to vertex cover;
- solvers that try everything for clique and for vertex cover, on small graphs;
- random instances from a seed, some with a solution and some without;
- an explanation of P, NP, NP-completeness and each reduction, with a small instance drawn.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run theory-of-computation/sat-and-reductions test                                    # gofmt, go vet and every test
./run theory-of-computation/sat-and-reductions demo                                    # the scripted tour, without input
./run theory-of-computation/sat-and-reductions run help                                # the commands of sat
./run theory-of-computation/sat-and-reductions run solve --trace examples/party.cnf    # every step of a search
./run theory-of-computation/sat-and-reductions run chain examples/breakfast.cnf        # SAT → 3-SAT → clique → cover and back
./run theory-of-computation/sat-and-reductions run sudoku examples/puzzle.sudoku
./run theory-of-computation/sat-and-reductions shell                                   # a shell in the go image
```

After `run`, the first word is the command of `sat`; paths are relative to this folder. On Windows
PowerShell, use `.\run.ps1` with the same arguments.

### Natively

With Go 1.27 or newer, from this folder:

| System | Requirements | Build and run |
|---|---|---|
| Linux | Go from [go.dev/dl](https://go.dev/dl/) or the package manager | `go test ./...`, `go run ./cmd/sat demo`, `go build -o build/sat ./cmd/sat` |
| macOS | Go from go.dev/dl or Homebrew (`brew install go`) | the Linux commands |
| Windows | Go from go.dev/dl or `winget install GoLang.Go` | `go test ./...`, `go run ./cmd/sat demo`, `go build -o build\sat.exe ./cmd/sat` |

The commands were checked inside the container, and not natively on any system. `dot -Tsvg`, to draw the
output of `sat dot`, comes from [Graphviz](https://graphviz.org/), which the container does not have.

### Commands

```text
solve FILE.cnf              a model, or that there is none (--trace, --branch RULE, --no-unit, --no-pure, --limit N)
compare FILE.cnf            the same formula by every variant of the search, and by brute force when it is small
reduce TO FILE              write the instance of another problem: 3sat, clique or cover; from a graph, cover or sat
chain FILE.cnf              SAT to 3-SAT to clique to vertex cover: solve each one, and bring each solution back
dot FILE.cnf                the graph of the clique, for Graphviz
clique FILE.col K           K vertices joined two by two
cover FILE.col K            K vertices at most with an end of every edge
color FILE.col K            a colouring with K colours, as a formula
sudoku FILE                 the solution of a puzzle of 4×4 or 9×9, as a formula
generate KIND               random, sat, unsat, pigeons or sudoku, from a --seed
sweep                       random formulas with more and more clauses per variable
```

`-` in the place of a file is the standard input, so that commands can be joined:
`sat generate unsat --seed 7 | sat solve -`. A command that looks for a solution exits with status 0 when it
finds one and 1 when it does not; a mistake in the command line or in a file exits with status 2. Colours
turn off with `--no-color` or the `NO_COLOR` variable.

### Example

Who comes to the party of Café Quântico? Each clause is a demand, and one of its literals has to be true.

```text
$ sat solve --trace examples/party.cnf
    1 armadillo ∨ macaw ∨ capybara ∨ sloth
    2 ¬armadillo ∨ ¬macaw
    3 ¬capybara ∨ sloth
    4 ¬sloth ∨ armadillo ∨ macaw
    5 ¬macaw ∨ capybara
    6 parrot ∨ ¬armadillo

  parrot is pure
  try ¬macaw
  │ armadillo is pure
  │ ¬capybara is pure
  │ ✔ every clause is true

  ✔ satisfiable: 5 variables, 6 clauses
  1 decision, 0 units, 3 pure literals, 0 conflicts
  true   armadillo parrot
  false  macaw capybara sloth
```

`./run theory-of-computation/sat-and-reductions demo` plays a tour of fifteen steps through the commands.

## The file formats

A formula is a file in the DIMACS format: a header with the numbers of variables and of clauses, and the
clauses, each with a 0 at its end. The literal 3 is the variable 3 and -3 is its negation.

```text
c Small enough to draw
c var 1 tea            the name of a variable: a comment for other programs
c var 2 coffee
c var 3 cake
p cnf 3 3
1 2 0
-1 2 0
-2 3 0
```

Some of what a reader has to get right is in [awkward.cnf](examples/awkward.cnf). A clause can go over
several lines. A repeated literal counts once, a repeated clause changes nothing, a clause with a variable
and its negation is always true, and a clause with nothing before its 0 is always false. Other things are
mistakes, and the tool says which and on what line: no header or two, a literal beyond the variables of the
header, a number of clauses that is not the one announced, a last clause without its 0.

A graph is a file in the DIMACS format for colouring, `p edge VERTICES EDGES` and a line `e 1 2` for each
edge. A line `c k 3` keeps the size that is asked about. A sudoku is its digits, with dots for the empty
cells.

| File | What it is |
|---|---|
| [party.cnf](examples/party.cnf), [no-party.cnf](examples/no-party.cnf) | guests with demands: five models, and none when the sloth sleeps |
| [breakfast.cnf](examples/breakfast.cnf) | three clauses, small enough to draw |
| [conflict.cnf](examples/conflict.cnf) | a guess that fails, followed by one that does not |
| [awkward.cnf](examples/awkward.cnf) | clauses with everything that a reader can get wrong |
| [tables.col](examples/tables.col) | guests who must not share a table |
| [puzzle.sudoku](examples/puzzle.sudoku) | a puzzle with one solution, made by `sat generate sudoku --seed 5` |

## Concepts

### P, NP and NP-complete

A problem is in **P** when a program answers it in a time bounded by a polynomial in the size of the
instance. It is in **NP** when a yes can be *checked* in such a time, given the right certificate: a model
for a formula, the vertices for a clique. Finding a certificate seems to be harder than checking one, and
nobody has proved it.

A **reduction** from $A$ to $B$ is a program that takes polynomial time and turns an instance of $A$ into one
of $B$ with the same answer. A problem of NP is **NP-complete** when every problem of NP reduces to it. Cook
proved that SAT is. From there on, one reduction is enough for each new problem, and that is what this work
does, as programs:

```mermaid
flowchart LR
    S[SAT] -- ToThreeSAT --> T[3-SAT]
    T -- ToClique --> C[clique]
    C -- ToCover --> V[vertex cover]
    V -. Back .-> C
    C -. Back .-> T
    T -. Back .-> S
    C -- CliqueToSAT --> S
```

Each reduction also has two functions for the solutions: `Extend` goes with the arrow and `Back` against it.
They are the two halves of the proof that the answers agree, and the tests check what they return.

### SAT to 3-SAT

Every clause gets three literals, with the help of new variables:

$$
\begin{aligned}
(a \lor b \lor c \lor d \lor e) &\quad\leadsto\quad (a \lor b \lor y)\ (\lnot y \lor c \lor z)\ (\lnot z \lor d \lor e) \\
(a \lor b) &\quad\leadsto\quad (a \lor b \lor y)\ (a \lor b \lor \lnot y)
\end{aligned}
$$

In the chain, $y$ says "the literal that is true comes later". If none of $a \dots e$ is true, the links
force each other until the last clause is false.

### 3-SAT to clique

Each literal of each clause is a vertex. Two of them are joined when they are in different clauses and do not
contradict each other. With $m$ clauses, a clique of $m$ vertices is a choice of one literal per clause that
can be true together.

The construction does not depend on the three, and a drawing is easier with two. For `breakfast.cnf`,
(tea ∨ coffee) ∧ (¬tea ∨ coffee) ∧ (¬coffee ∨ cake), the graph has six vertices and nine edges. The thick
ones are a clique of three, which says: coffee, no tea, cake.

```mermaid
flowchart LR
    subgraph one["clause 1"]
        a1[tea]
        b1[coffee]
    end
    subgraph two["clause 2"]
        a2[¬tea]
        b2[coffee]
    end
    subgraph three["clause 3"]
        b3[¬coffee]
        c3[cake]
    end
    a1 --- b2
    a1 --- b3
    a1 --- c3
    b1 --- b2
    a2 --- b3
    b2 --- c3
    b1 === a2
    b1 === c3
    a2 === c3
```

### Clique to vertex cover

Take the complement: the edges that are missing. In it, the vertices of a clique have no edge among them, so
the others touch every edge. A graph with $n$ vertices has a clique of $k$ if and only if its complement has
a vertex cover of $n - k$. In the drawing above the missing edges are tea–coffee and ¬tea–coffee and
¬coffee–cake inside the clauses, and tea–¬tea and the two coffee–¬coffee between them: six, and the other
three vertices, tea, the coffee of clause 2 and ¬coffee, touch them all.

### The search

The DPLL procedure sets what is forced and guesses the rest:

1. a clause with one free literal forces it (*unit propagation*);
2. a literal whose negation is in no open clause can be true at no cost (*pure literal*);
3. when neither is left, try a literal, and its negation if that fails.

In the worst case it takes a time that is exponential in the number of variables, and the next section shows
formulas where it does. The full explanation, with the proofs and a worked example of each reduction, is in
[NP-completeness, SAT and reductions](../notes/np-completeness.md).

## What the search costs

The decisions below are the same on every machine, and the times are from one run in the container.

**More clauses per variable.** `sat sweep --vars 100 --from 3 --to 6 --step 0.5` solves 100 random formulas
per line, each clause with three literals:

| Clauses per variable | With a model | Decisions (median) | Most | Mean time |
|---:|---:|---:|---:|---:|
| 3.0 | 100% | 22 | 31 | 0.2 ms |
| 3.5 | 100% | 23 | 102 | 0.2 ms |
| 4.0 | 94% | 48 | 1,939 | 2.5 ms |
| 4.5 | 25% | 575 | 1,635 | 6.9 ms |
| 5.0 | 0% | 368 | 856 | 4.9 ms |
| 5.5 | 0% | 220 | 555 | 3.3 ms |
| 6.0 | 0% | 141 | 352 | 3.5 ms |

With few clauses there are many models, and with many a contradiction shows up soon. The hard formulas are in
between, where the chance of having a model falls. Crawford and Auton measured that point with more
variables.

**More variables.** At 4.3 clauses per variable, about half of the formulas have a model at every size:

| Variables | 20 | 40 | 60 | 80 | 100 | 120 | 140 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Decisions (median of 100) | 8 | 23 | 57 | 160 | 387 | 1,456 | 4,176 |

Twenty variables more multiply the work by about three.

**Pigeons.** `sat generate pigeons --vars 8 | sat solve -` asks to put nine pigeons in eight holes. With $n$
holes the search has exactly $n!$ conflicts: 5,040 for seven, 40,320 for eight and 362,880 for nine. That is
not a weakness of one branching rule. Haken proved that any proof by resolution of these formulas is
exponentially long, and a search that fails is a proof of that kind.

**What the rules are worth.** `sat compare` runs the twelve variants on one formula. On
`sat generate unsat --vars 60 --clauses 258 --seed 2`, the weighted rule needs 3 decisions with unit
propagation and 2,508 without any of the two rules; taking the variables in order needs 123 with it, and had
not finished after two million without it.

## Using the package

```go
f, err := sat.ParseCNF(text)
r := sat.Solve(f, sat.Options{})
r.Status    // Satisfiable or Unsatisfiable
r.Model     // Model[v] is the value of variable v
r.Decisions // and Units, Pures, Conflicts, Depth

three := sat.ToThreeSAT(f)
clique := sat.ToClique(three.Formula)
cover := sat.ToCover(clique.Graph, clique.K)
set, found, err := cover.Graph.FindCover(cover.K)
model := three.Back(clique.Back(cover.Back(set))) // a model of f
```

[doc.go](doc.go) has the overview and [example_test.go](example_test.go) this example as a test.

## Tests

```sh
./run theory-of-computation/sat-and-reductions test
```

- **The solver** ([sat_test.go](sat_test.go), [property_test.go](property_test.go)): formulas with known
  answers, empty, repeated and contradictory clauses among them, and 3,000 random ones. The twelve variants
  of the search must give the answer of the brute force on each, and every model is checked on the clauses.
- **The reductions** ([reduce_test.go](reduce_test.go)), on random instances with both answers. Each side is
  solved by its own brute force and the answers are compared. Then the solutions travel: every assignment of
  a formula is a model of it exactly when its extension is a model of the 3-SAT formula, and cliques, covers
  and models are turned into each other and checked again.
- **The generators:** the formulas that are unsatisfiable by construction have no model by brute force, a
  seed always gives the same instance, and the pigeons need $n!$ conflicts.
- **Files with mistakes,** each with the line that the message has to name.
- **End to end** ([internal/cli/cli_test.go](internal/cli/cli_test.go)): the scripted tour plays to the end,
  and what `reduce` writes is read by `solve`, `clique` and `cover`, which give the same answer.

A failing property test prints the seed and the formula that broke it.

## Limitations

- The search does not learn from its conflicts and does not jump back over several decisions, as the solvers
  in use today do. Random formulas at the hard ratio take seconds from about 200 variables on, and each 20 more
  multiply the time by about three.
- The weight of a literal is computed again at each decision, in a time proportional to the formula.
- A yes comes with a model that can be checked. A no comes without a proof: the tests compare it with brute
  force, on small formulas only.
- `clique` and `cover` try every set when there are at most fifty million of them and 63 vertices. Beyond
  that they grow a clique with a bound, also for the cover, so that in `chain` the last two answers then come
  from the same algorithm.
- The formulas of `generate unsat` are unsatisfiable by construction, and easier than random ones of the same
  size that happen to be unsatisfiable.
- `chain` stops at 300 vertices, which is 100 clauses with three literals.

## Beyond the assignment

- **Solutions in both directions.** Each reduction turns a solution into one of the other problem, and back:
  `sat chain examples/party.cnf`.
- **The search, step by step,** with the clause behind each forced literal:
  `sat solve --trace examples/no-party.cnf`.
- **Clique, colouring and sudoku as formulas.** Clique to SAT closes the circle of reductions. A sudoku is
  729 variables and 12,000 clauses, and a second formula proves that its solution is the only one:
  `sat sudoku examples/puzzle.sudoku`.
- **Measurements:** the sweep of clauses per variable, the pigeons, and the comparison of the variants of the
  search, all from the command line.
- **Unsatisfiable formulas by construction:** `sat generate unsat` starts from the empty clause and takes
  resolution steps backwards, so nothing has to be solved to know the answer.
- **Drawings** for Graphviz, with a clique filled in: `sat dot examples/breakfast.cnf`.
- **A scripted tour:** `./run theory-of-computation/sat-and-reductions demo`, which stops with an error if a
  step does not show what it says.

The search here is exact: it answers for sure and may take too long. The
[search heuristics for the travelling salesman problem](../../metaheuristics/travelling-salesman/README.md) take the
other way out, and give a good answer within a fixed budget without proving that it is the best.

## References

- COOK, S. A. The complexity of theorem-proving procedures. STOC '71, 151–158, 1971. DOI
  10.1145/800157.805047.
- KARP, R. M. Reducibility among Combinatorial Problems. In: Complexity of Computer Computations, 85–103.
  Springer, 1972. DOI 10.1007/978-1-4684-2001-2_9.
- DAVIS, M.; PUTNAM, H. A Computing Procedure for Quantification Theory. Journal of the ACM, 7(3), 1960. DOI
  10.1145/321033.321034.
- DAVIS, M.; LOGEMANN, G.; LOVELAND, D. A machine program for theorem-proving. Communications of the ACM,
  5(7), 1962. DOI 10.1145/368273.368557.
- JEROSLOW, R. G.; WANG, J. Solving propositional satisfiability problems. Annals of Mathematics and
  Artificial Intelligence, 1, 1990. DOI 10.1007/BF01531077.
- HAKEN, A. The intractability of resolution. Theoretical Computer Science, 39, 1985. DOI
  10.1016/0304-3975(85)90144-6.
- CRAWFORD, J. M.; AUTON, L. D. Experimental results on the crossover point in random 3-SAT. Artificial
  Intelligence, 81(1–2), 1996. DOI 10.1016/0004-3702(95)00046-1.
- TOMITA, E.; SEKI, T. An Efficient Branch-and-Bound Algorithm for Finding a Maximum Clique. In: Discrete
  Mathematics and Theoretical Computer Science, 278–289. Springer, 2003. DOI 10.1007/3-540-45066-1_22.
- SIPSER, M. Introduction to the Theory of Computation. 3. ed. Cengage Learning, 2012.
- PAPADIMITRIOU, C. H. Computational Complexity. Addison-Wesley, 1994.

See the [theory of computation references](../../docs/references/theory-of-computation.md).
