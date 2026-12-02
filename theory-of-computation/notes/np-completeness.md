**English** · [Português](np-completeness.pt-BR.md)

# NP-completeness, SAT and reductions

Some decidable problems have no known program that is fast on every instance, although a solution, once
somebody has it, is easy to check. Thousands of them are the same problem in different clothes: a fast program
for one would give a fast program for all. This text defines that class, shows how a search for the first of
those problems works, and turns the problem into two others, with a proof and a worked example each time.

**Before reading:** [Turing machines, decidability and the halting problem](decidability.md), for machines,
languages and the idea of a reduction.
**In this repository:** the [SAT solver and reductions](../sat-and-reductions/README.md), whose command `sat`
runs every example below; the file names under `examples/` are those of that work.

## P and NP

A problem here is a question with the answer yes or no about an instance, as in the previous text, and the size
$n$ of an instance is the length of its description.

- **P** has the problems that some program decides in at most $p(n)$ steps, for a polynomial $p$.
- **NP** has the problems with certificates: there are a polynomial $p$ and a program $V$ in P such that the
  answer for $x$ is yes if and only if there is a certificate $c$, with $|c| \leq p(|x|)$, that makes
  $V(x, c)$ say yes.

| Problem | Question | Certificate |
|---|---|---|
| SAT | can this formula be true? | a value for each variable |
| clique | are there $k$ vertices joined two by two? | the $k$ vertices |
| vertex cover | do some $k$ vertices touch every edge? | the $k$ vertices |
| colouring | are $k$ colours enough? | the colour of each vertex |

Every problem of P is in NP: the program can ignore the certificate. Every problem of NP is decidable: try
every certificate, in a time of about $2^{p(n)}$. Whether NP has a problem that is not in P is not known.

The name comes from *nondeterministic polynomial*. A nondeterministic machine that guesses the certificate
and then checks it decides the problem in polynomial time.

### Worked example

`examples/party.cnf` has five variables, and so 32 assignments. Checking one costs a pass over the six
clauses. `sat compare` tries all 32 and finds 5 models. With 50 variables there would be $2^{50}$, more than
$10^{15}$, while the check would still be a pass over the clauses. The distance between the two numbers is the
subject of this text.

### A "no" is another matter

The definition gives certificates for yes only. To convince somebody that a formula has *no* model, there is
no short certificate known. The problems whose *no* has one are the class coNP, and whether it is the same as
NP is also an open question.

## Formulas

A *literal* is a variable $x$ or its negation $\lnot x$. A *clause* is a disjunction of literals, and a formula
in *conjunctive normal form* is a conjunction of clauses:

$$
(a \lor b) \land (\lnot a \lor b) \land (\lnot b \lor c)
$$

An assignment gives true or false to each variable. It is a *model* when every clause has a true literal, and
a formula with a model is *satisfiable*. **SAT** asks whether a formula is, and **3-SAT** asks the same about
formulas with three literals in each clause.

Two cases at the edge matter to a program. A formula without clauses is true, since nothing is asked. A clause
without literals is false, since nothing in it can be true; a search that shortens clauses fails when it gets
there.

## The DPLL search

Trying every assignment wastes the work on assignments with the same mistake. The procedure of Davis, Putnam,
Logemann and Loveland builds the assignment one literal at a time and stops at the first clause that is false.

### How it works

```text
search(formula under the literals that are set):
    repeat until nothing changes:
        if a clause is false, return "no model"
        if an open clause has one free literal, set it          # unit propagation
        if the negation of a literal is in no open clause, set it   # pure literal
    if every clause is true, return "model"
    pick a free literal l
    return search with l, or, if it has no model, search with ¬l
```

A clause is *open* when none of its literals is true yet.

**Unit propagation** loses nothing: any other value makes the clause false. **A pure literal** may lose
models, but not the last one. Take a model in which the pure literal $l$ is false and make it true. The
clauses with $l$ stay true, no open clause has $\lnot l$, and so the result is also a model.

### Worked example

`examples/conflict.cnf`, with the literals tried in the order of the variables:

```text
$ sat solve --trace --branch first examples/conflict.cnf
    1 ¬a ∨ b
    2 ¬a ∨ ¬b ∨ c
    3 ¬b ∨ ¬c
    4 a ∨ d
    5 ¬d ∨ b ∨ c

  try a
  │ b is forced by clause 1
  │ c is forced by clause 2
  │ ✘ clause 3 is false
  then ¬a
  │ d is forced by clause 4
  │ try b
  │ │ ¬c is forced by clause 3
  │ │ ✔ every clause is true
```

The guess $a$ fails after two forced steps, and that settles the eight assignments with $a$ at once.

### Which literal?

Any choice is right, and the time depends on it. The solver has three rules. *First* takes the variables in
order. *Frequent* takes the literal that is in the most open clauses. *Weighted*, from Jeroslow and Wang,
takes the largest

$$
J(l) = \sum_{\text{open } C \ni l} 2^{-|C|}
$$

with $|C|$ the number of free literals of $C$. A clause with two free literals is false in a quarter of the
assignments of its variables, and one with three in an eighth: the sum prefers the literals that remove the
most danger.

### Cost

Each decision has two branches, so there are at most $2^n$ leaves, and between two decisions the work is
polynomial. Two families of formulas show both ends:

- A formula in which each clause has at most one positive literal needs no second branch, when false is tried
  first. If propagation ends without a false clause, every open clause has a free negative literal, and false
  everywhere is a model of the rest. These are the *Horn formulas*, and their SAT is in P.
- Put $n + 1$ pigeons in $n$ holes, one per hole at most. The solver, with its usual rule, has $n!$
  conflicts on that formula, one for each way to fill the holes. Haken proved that every proof by resolution is exponentially long here, and
  the tree of a failed search can be turned into one.

### In the code

`(*solver).search` in [dpll.go](../sat-and-reductions/dpll.go) is the procedure above. For each clause the
solver keeps the number of its literals that are true and of those that are not false. Setting a literal
changes only the clauses that have it, and undoing it runs the same changes backwards.

## Reductions and completeness

A *polynomial reduction* from $A$ to $B$, written $A \leq_p B$, is a function $f$ that a program computes in
polynomial time, with

$$
x \in A \iff f(x) \in B
$$

If $B$ is in P, so is $A$: compute $f(x)$ and ask about it. Read backwards, if $A$ is hard, so is $B$. And
reductions can be chained: $A \leq_p B$ and $B \leq_p C$ give $A \leq_p C$.

$B$ is **NP-complete** when it is in NP and every problem of NP reduces to it. A program in P for one
NP-complete problem would put all of NP in P.

**The first one.** Cook proved that SAT is NP-complete. The idea: a problem of NP has a machine $V$ that checks
a certificate in $p(n)$ steps. Write the run as a table, with one line per step and one column per cell of the
tape. Introduce a variable for "cell $j$ has the symbol $s$ at step $i$", and others for the state and the
head. Clauses say that the first line is the start of $V$ on $x$ with some certificate, that each line follows
from the one before, which can be checked on groups of a few neighbouring cells, and that $V$ accepts. The
formula has polynomial size, and its models are the runs that accept. So it has a model exactly when there is
a certificate.

**The others.** To prove that a new problem $B$ is NP-complete:

1. give the certificate and its check, so that $B$ is in NP;
2. take a problem $A$ that is known to be NP-complete, and reduce **$A$ to $B$**;
3. prove both directions of "if and only if". Each is a way to turn one solution into another.

```mermaid
flowchart LR
    NP["every problem of NP"] -- Cook --> SAT --> T[3-SAT] --> C[clique] --> V[vertex cover]
```

The next three sections are the arrows after the first. They are among those of Karp, who gave a list of
twenty-one NP-complete problems a year after Cook.

## From SAT to 3-SAT

### How it works

Work on one clause at a time, with new variables that no other clause has.

| Literals | Becomes |
|---|---|
| none | the 8 clauses over three new variables with every combination of signs, which have no model |
| $a$ | $(a \lor y \lor z)(a \lor \lnot y \lor z)(a \lor y \lor \lnot z)(a \lor \lnot y \lor \lnot z)$ |
| $a, b$ | $(a \lor b \lor y)(a \lor b \lor \lnot y)$ |
| $a, b, c$ | itself |
| $l_1, \dots, l_k$ with $k > 3$ | $(l_1 \lor l_2 \lor y_1)(\lnot y_1 \lor l_3 \lor y_2) \cdots (\lnot y_{k-3} \lor l_{k-1} \lor l_k)$ |

**Why the answers agree.** For a short clause, the new variables take every combination of signs, so one of the
new clauses has only its old literals to make it true, whatever the values of the new ones. For the chain:

- If some $l_i$ is true, make true the links before it and false the ones after it. Each clause to the left of
  $l_i$ has a true link at its right end, each to its right has the negation of a false link, and $l_i$ takes
  care of its own.
- If no $l_i$ is true, the first clause forces $y_1$, the second forces $y_2$, and so on to $y_{k-3}$, and the
  last clause is false.

So the models of the old clause are exactly the parts of the models of the new ones.

### Worked example

$(a \lor b \lor c \lor d \lor e)$ with only $d$ true:

$$
(a \lor b \lor y_1)(\lnot y_1 \lor c \lor y_2)(\lnot y_2 \lor d \lor e)
\qquad y_1 = 1,\ y_2 = 1
$$

and with only $c$ true, $y_1 = 1$ and $y_2 = 0$. `sat reduce 3sat examples/party.cnf` does it to a whole
formula: 5 variables and 6 clauses become 10 and 11.

### Cost

A clause with $k > 3$ literals becomes $k - 2$ clauses and $k - 3$ variables, and a short one at most 8
clauses: the new formula is at most a constant times as long.

There is no such trick for two literals. 2-SAT is in P: $(a \lor b)$ is the pair of implications
$\lnot a \to b$ and $\lnot b \to a$, and a graph of implications is searched in linear time.

### In the code

`ToThreeSAT` in [reduce.go](../sat-and-reductions/reduce.go). `Extend` gives each link the value "the two
literals before me are false", which is the first half of the proof, and `Back` forgets the new variables,
which is the second.

## From 3-SAT to clique

### How it works

A formula with $m$ clauses becomes a graph. There is a vertex for each literal of each clause, and an edge
between two vertices when

- they are in different clauses, and
- one is not the negation of the other.

The question is whether the graph has a clique of $m$ vertices.

**Why the answers agree.**

- Given a model, choose one true literal in each clause. They are in different clauses, and two literals that
  are both true do not contradict each other, so their $m$ vertices are joined two by two.
- Given a clique of $m$ vertices, no two are in the same clause, so there is one in each. Make their literals
  true. No two contradict each other, so this can be done, and each clause has a true literal. The other
  variables may have any value.

### Worked example

`examples/breakfast.cnf`: (tea ∨ coffee) ∧ (¬tea ∨ coffee) ∧ (¬coffee ∨ cake). It has two literals per clause,
which the construction does not mind and which fits in a drawing:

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

There are $3 \cdot 4 = 12$ pairs of vertices in different clauses. Three of them contradict each other, tea
with ¬tea and the two coffees with ¬coffee, which leaves nine edges. The thick triangle is coffee, ¬tea, cake:
a model. There is another, coffee from both clauses and cake, which says nothing about tea.

### Cost

$3m$ vertices and fewer than $9m^2 / 2$ edges: polynomial. The *answer* is what is expensive. A graph of $n$
vertices has $\binom{n}{k}$ sets of $k$, and here $k$ grows with the formula. For a fixed $k$, trying every
set takes $O(n^k)$ steps and clique is in P.

### In the code

`ToClique` builds the graph, `Extend` and `Back` are the two items of the proof, and `(*Graph).FindClique` in
[brute.go](../sat-and-reductions/brute.go) tries every set.

## From clique to vertex cover

### How it works

A *vertex cover* is a set of vertices with at least one end of every edge. Let $\overline{G}$ be the complement
of $G$: the same vertices, and an edge where $G$ has none. Then

$$
S \text{ is a clique of } G
\iff
V \setminus S \text{ is a vertex cover of } \overline{G}
$$

**Why.** $S$ is a clique of $G$ when $\overline{G}$ has no edge with both ends in $S$. That is to say that
every edge of $\overline{G}$ has an end outside $S$, and this is what it means for $V \setminus S$ to be a
cover.

So $G$ has a clique of $k$ vertices if and only if $\overline{G}$ has a vertex cover of $n - k$. If the cover
found is smaller, there are more than $k$ vertices outside it, and any $k$ of them will do.

### Worked example

In the graph of the breakfast, the missing edges are the three pairs inside the clauses and the three
contradictions. The clique is coffee (1), ¬tea and cake. The other three vertices are tea, coffee (2) and
¬coffee:

| Missing edge | Touched by |
|---|---|
| tea – coffee (1) | tea |
| ¬tea – coffee (2) | coffee (2) |
| ¬coffee – cake | ¬coffee |
| tea – ¬tea | tea |
| coffee (1) – ¬coffee | ¬coffee |
| coffee (2) – ¬coffee | both |

### There and back

`sat chain` runs the whole way. The formula gets three literals per clause first, so the graphs are larger than
the drawing:

```text
$ sat chain examples/breakfast.cnf
  problem       instance                question                   answer  how
  ──────────────────────────────────────────────────────────────────────────────────────────
  SAT           3 variables, 3 clauses  a model?                   ✔ yes   0 decisions
  3-SAT         6 variables, 6 clauses  a model?                   ✔ yes   0 decisions
  clique        18 vertices, 120 edges  6 joined two by two?       ✔ yes   18,564 sets of 6
  vertex cover  18 vertices, 33 edges   12 that touch every edge?  ✔ yes   18,564 sets of 12

  from the cover back to a model of the first formula
  outside the cover  coffee.1 ¬x4.2 coffee.3 ¬x5.4 cake.5 ¬x6.6 of the 6 vertices, as literal.clause
  true   coffee cake
  false  tea
  ✔ the solution of each problem was turned into one of every other, and checked
```

### In the code

`ToCover` takes the complement. `Extend` and `Back` both return the vertices that are not in a set.

## Living with NP-completeness

"NP-complete" is about the worst case over every instance. It does not say that your instance is hard.

- **Exact search** often works. `sat sudoku` solves a puzzle with 729 variables in a few hundredths of a second, because
  propagation does almost everything.
- **Where the hard instances are.** Draw random clauses with three literals over 100 variables. Up to 3.5
  clauses per variable every formula that was drawn has a model, and from 5 on none has; the search is quick at
  both ends. Around 4.3 half of them have one, and the search takes the most steps. `sat sweep` measures it.
- **Special cases** can be in P: 2-SAT, Horn formulas, a clique of a fixed size, a vertex cover in a graph with
  two sides.
- **Giving up on the best answer.** For problems about the smallest or the largest, a program can settle for
  an answer that is good. Choose any edge, take both its ends, throw away the edges they touch, and repeat:
  that is a vertex cover at most twice as large as the smallest, since every cover needs an end of each
  chosen edge.

## Common mistakes

- Reading NP as "not polynomial". P is inside NP.
- Reducing in the wrong direction. To show that $B$ is hard, start from an instance of the problem that is
  *known* to be hard and produce one of $B$. Turning $B$ into SAT shows that $B$ is no harder than SAT, which is
  how one uses a solver.
- Proving one direction only. A reduction that turns every yes into a yes may also turn a no into a yes. The
  reduction that always produces the same satisfiable formula does.
- Joining the literals of the same clause in the graph of the clique. Then one clause can give three vertices,
  and another none.
- A chain of links without the negations, $(a \lor b \lor y)(y \lor c \lor d)$. With $y$ true, both are true
  and no literal has to be.
- Counting $n$ as the value of a number. A number $N$ has about $\log N$ digits, so a program that takes $N$
  steps takes an exponential time.
- Believing that a solver that is fast on a thousand formulas is fast on the next one. Try the pigeons.

## Check yourself

1. Follow `examples/party.cnf` by hand with the rule *first*, and check with
   `sat solve --trace --branch first`. Does the model depend on the rule?
2. How many models does $(a \lor b \lor c \lor d \lor e)$ have over its variables? And its three clauses, over
   theirs? Why are the numbers different, although the answers agree?
3. In the graph of 3-SAT to clique, how many edges does a formula with $m$ clauses have if no two literals
   contradict each other?
4. Draw the graph for $(a \lor b) \land (\lnot a) \land (\lnot b)$ and see why it has no clique of three.
5. An *independent set* is a set of vertices without edges among them. Reduce clique to it, and it to vertex
   cover, with one line each.
6. Write the three-colouring of a triangle as a formula, with one variable per vertex and colour. Check its
   size with `sat color`.
7. The reductions here keep the answer. Does the one from SAT to 3-SAT keep the number of models? Change the
   clauses of the chain so that it does.

## References

- SIPSER, M. Introduction to the Theory of Computation. 3. ed. Cengage Learning, 2012. Time complexity, the
  proof of Cook's theorem and the reductions to clique and vertex cover.
- PAPADIMITRIOU, C. H. Computational Complexity. Addison-Wesley, 1994. The classes and many more reductions.
- COOK, S. A. The complexity of theorem-proving procedures. *STOC '71*, 151–158, 1971. DOI
  10.1145/800157.805047. SAT is NP-complete.
- KARP, R. M. Reducibility among Combinatorial Problems. In: *Complexity of Computer Computations*, 85–103.
  Springer, 1972. DOI 10.1007/978-1-4684-2001-2_9. Twenty-one problems that are.
- DAVIS, M.; PUTNAM, H. A Computing Procedure for Quantification Theory. *Journal of the ACM*, 7(3), 1960. DOI
  10.1145/321033.321034. Unit clauses and pure literals.
- DAVIS, M.; LOGEMANN, G.; LOVELAND, D. A machine program for theorem-proving. *Communications of the ACM*,
  5(7), 1962. DOI 10.1145/368273.368557. The search that tries both values.
- JEROSLOW, R. G.; WANG, J. Solving propositional satisfiability problems. *Annals of Mathematics and
  Artificial Intelligence*, 1, 1990. DOI 10.1007/BF01531077. The weights of the literals.
- HAKEN, A. The intractability of resolution. *Theoretical Computer Science*, 39, 1985. DOI
  10.1016/0304-3975(85)90144-6. The pigeons.
- CRAWFORD, J. M.; AUTON, L. D. Experimental results on the crossover point in random 3-SAT. *Artificial
  Intelligence*, 81(1–2), 1996. DOI 10.1016/0004-3702(95)00046-1. Where half of the random formulas have a
  model.
