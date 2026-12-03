**English** · [Português](unification-and-resolution.pt-BR.md)

# Unification and resolution

A logic program says what is true, and a query asks what follows. Nothing in the program says how to find out. Two ideas
do that for every program: **unification**, which makes two terms equal, and **resolution**, which replaces a goal with the
conditions of a rule. This note works both by hand, and shows where the search for answers shows through: rules in a circle, the
cut, and negation.

**Before reading:** recursion and trees, from
[algebraic data types, pattern matching and recursion](algebraic-data-types-and-recursion.md). Backward chaining without variables is in
[rule-based systems](../../artificial-intelligence/notes/rule-based-systems.md).
**In this repository:** the [mini-Prolog](../mini-prolog/README.md), whose sessions are the examples here.

## Programs that say what is true

Everything in a program is a **term**:

- an **atom** or a number, such as `jaci` or `3`;
- a **variable**, whose name starts with a capital letter or `_`;
- a **compound term**, a name with terms inside, such as `parent(jaci, bento)`. A list is one too: `[a, b]` is a head `a` and a tail
  `[b]`, and `[X|Xs]` is any list with a head `X` and a tail `Xs`.

A **clause** is a head and a body. `grandparent(G, C) :- parent(G, P), parent(P, C).` reads "for all `G`, `P` and `C`, if `G` is a parent of `P` and
`P` is a parent of `C`, then `G` is a grandparent of `C`". A **fact** is a clause with nothing to check. A **query** is a list of goals, and asks
for values of its variables that make all of them follow from the program.

In logic, that clause is a formula with an implication:

```math
\forall G\, \forall P\, \forall C\; \bigl(\mathit{parent}(G, P) \land \mathit{parent}(P, C) \rightarrow \mathit{grandparent}(G, C)\bigr)
```

## Unification

A goal `parent(Who, jilo)` and a fact `parent(hortensia, jilo)` are not equal, and one value makes them so: `Who = hortensia`. A
**substitution** $\theta$ is a set of such values, and $t\theta$ is the term $t$ with them in place. A **unifier** of $s$ and $t$ is a substitution with
$s\theta = t\theta$.

`f(X)` and `f(Y)` have many unifiers: `X = 1, Y = 1`, or `X = a, Y = a`. `X = Y` is better than both, because it decides nothing that was not
needed. It is a **most general unifier**: every other one is this one with something added. Two terms that have a unifier have a most general one, and
all the most general ones are the same, but for the names of variables.

### How it works

Write the question as an equation and keep a list of equations. Take one at a time, with the values known so far in place:

| Equation | What to do |
|---|---|
| `a = a`, the same atom, number or variable | drop it |
| `f(s1, …, sn) = f(t1, …, tn)` | put `s1 = t1`, …, `sn = tn` in its place |
| `f(…) = g(…)`, or with another number of arguments | there is no unifier |
| `X = t`, where `X` is inside `t` | there is no unifier: the **occurs check** |
| `X = t`, otherwise, or `t = X` | store the value `t` for `X` |

When the list is empty, the stored values are a most general unifier. It always ends: each step takes a variable away from the rest of the problem or
makes the terms that are left smaller.

### Worked example

`p(X, g(Y, a))` and `p(g(b, Z), X)`:

| Equations | Values | Step |
|---|---|---|
| `p(X, g(Y, a)) = p(g(b, Z), X)` | | same name and number of arguments |
| `X = g(b, Z)`, `g(Y, a) = X` | | `X` is not inside `g(b, Z)` |
| `g(Y, a) = X` | `X = g(b, Z)` | `X` has a value, so this is `g(Y, a) = g(b, Z)` |
| `Y = b`, `a = Z` | `X = g(b, Z)` | a value for `Y` |
| `a = Z` | `X = g(b, Z)`, `Y = b` | a value for `Z` |
| | `X = g(b, Z)`, `Y = b`, `Z = a` | done |

The value of `X` still has a `Z` in it. Reading the answer follows it, and gives `g(b, a)`. The second query below fails when `X = a` meets `b = X`:

```text
?- p(X, g(Y, a)) = p(g(b, Z), X).
X = g(b, a), Y = b, Z = a.
?- f(X, Y, b) = f(Y, a, X).
false.
?- X = f(X).
false.
```

### The occurs check

What if `X = f(X)` were stored? The value of `X` would be `f(X)`, with `X` inside, and reading it would go on for ever. No finite term is a part of
itself, so there is no unifier. Looking for the variable takes time, and most programs never need it, so many Prologs skip it in `=`. Then a proof
can use a value that does not exist, and the program proves something that does not follow. The mini-Prolog always checks.

### Cost

When no variable is there twice, each symbol is looked at a fixed number of times, by an equation or by the occurs check, so two terms with $n$ symbols take $O(n)$
steps. When variables repeat, the values can share their parts, and going through them in full can be exponential: after

```math
X_1 = f(X_0, X_0), \quad X_2 = f(X_1, X_1), \quad \dots, \quad X_n = f(X_{n-1}, X_{n-1})
```

there are $n$ stored values, and $X_n$ written out has $2^n$ copies of $X_0$. The algorithm of Martelli and Montanari groups equations to avoid the
repeated work. The mini-Prolog does not, and is simple instead.

### In the code

`solve` in [Unify.hs](../mini-prolog/src/Prolog/Unify.hs) is the table above, with a case for each line. A substitution is a map from the number of a variable to
its term, and `walk` follows a variable to its value. As the map does not change in place, the search can keep an old one and go back to it.

## Resolution

A query is a list of goals $G_1, G_2, \dots, G_m$. A **resolution step** takes the first goal and a clause $H \leftarrow B_1, \dots, B_k$ with new
variables. If $\theta$ is a most general unifier of $G_1$ and $H$, the query becomes

```math
(B_1, \dots, B_k, G_2, \dots, G_m)\,\theta
```

With the body in front, each condition of the rule is settled before the next goal of the query. When no goals are left, the values given to the variables of the
query are an answer. This is **SLD resolution**: linear, because each step works on the query that the last one left, with a rule that selects the goal, for
definite clauses. Here the rule selects the first one.

### Why the variables are new

`join/3` says that its third list is the first one followed by the second:

```prolog
join([], Ys, Ys).
join([X|Xs], Ys, [X|Zs]) :- join(Xs, Ys, Zs).
```

The second clause calls itself. If both uses had the same `X`, the first item of the list would have to be equal to the second. A clause holds **for all** values, so
each use takes its own copy. The mini-Prolog writes the number of the step after the name, as in `Zs_1` and `Zs_2`:

```text
?- ,add join([], Ys, Ys).
?- ,add join([X|Xs], Ys, [X|Zs]) :- join(Xs, Ys, Zs).
?- ,trace join([a, b], [c], L).
Call  1  join([a, b], [c], L)
Call  2    join([b], [c], Zs_1)
Call  3      join([], [c], Zs_2)
Exit  3      join([], [c], [c])
Exit  2    join([b], [c], [b, c])
Exit  1  join([a, b], [c], [a, b, c])
L = [a, b, c].
```

The result is built from the outside to the inside: after the first step `L` is `[a|Zs_1]`, after the second `Zs_1` is `[b|Zs_2]`, and the third step gives `Zs_2` its value.
An answer with a hole is a normal term, and later steps fill the hole.

### The tree

Several clauses may unify with a goal. Each one is a branch, and all the ways to go on make the **resolution tree**. Nothing says which arguments of `join/3` are known, so it also
finds every way to split a list:

```text
?- ,tree join(Front, Back, [a, b]).
join(Front, Back, [a, b])
├── [clause 1, Front = [], Back = [a, b]]  solution: Front = [], Back = [a, b]
└── [clause 2, Front = [a|Xs_1]]  join(Xs_1, Back, [b])
    ├── [clause 1, Xs_1 = [], Back = [b]]  solution: Front = [a], Back = [b]
    └── [clause 2, Xs_1 = [b|Xs_2]]  join(Xs_2, Back, [])
        └── [clause 1, Xs_2 = [], Back = []]  solution: Front = [a, b], Back = []
```

## The order of the search

The answers are the leaves with no goals left. Any way to walk through the tree that gets everywhere finds them all. Prolog goes **depth first**: the leftmost branch to its
end, and then back to the last choice. That takes little memory, as only the current branch and its open choices are kept. But it does not get everywhere when
a branch has no end.

`path/2` and `way/2` say the same about the edges from `a` to `b` and from `b` to `c`. In logic, they are equal. The second rule of `path/2` calls `path/2` first, and the search finds
both answers and then goes down for ever:

```text
?- ,add edge(a, b). edge(b, c).
?- ,add path(X, Y) :- edge(X, Y).
?- ,add path(X, Y) :- path(X, Z), edge(Z, Y).
?- ,limit 1000
?- path(a, Who).
Who = b ;
Who = c ;
error: stopped after 1,000 steps without an answer; the rules may go round in a circle
  the next goals were path(a, Z_252), edge(Z_252, Z_251), edge(Z_251, Z_250), ...
```

`way/2` crosses an edge first, so each call is about another place, and the search ends:

```text
?- ,add way(X, Y) :- edge(X, Y).
?- ,add way(X, Y) :- edge(X, Z), way(Z, Y).
?- way(a, Who).
Who = b ;
Who = c ;
false.
?- ,tree way(a, Who).
way(a, Who)
├── [clause 1]  edge(a, Who)
│   └── [clause 1, Who = b]  solution: Who = b
└── [clause 2]  edge(a, Z_1), way(Z_1, Who)
    └── [clause 1, Z_1 = b]  way(b, Who)
        ├── [clause 1]  edge(b, Who)
        │   └── [clause 2, Who = c]  solution: Who = c
        └── [clause 2]  edge(b, Z_3), way(Z_3, Who)
            └── [clause 2, Z_3 = c]  way(c, Who)
                ├── [clause 1]  edge(c, Who)  fails
                └── [clause 2]  edge(c, Z_5), way(Z_5, Who)  fails
```

With an edge from `c` back to `a`, `way/2` would not end either. A list of the places already visited, as in `knows/2` in
[gossip.pl](../mini-prolog/examples/gossip.pl), fixes that. The
[expert system](../../artificial-intelligence/expert-system/README.md) finds its circles by itself, because it has no variables and can compare goals.

### From the facts up

There is another way to say what a program means, without a search. Start with nothing known. Add every head whose body is already known, with every value for the variables, and
repeat until nothing is new. For a program $P$ and a set $I$ of known facts, with a clause counted once for each way to replace its variables:

```math
T_P(I) = \{\, H \mid (H \leftarrow B_1, \dots, B_k) \text{ is an instance of a clause of } P \text{ and } B_1, \dots, B_k \in I \,\}
```

What this gets to is the **least model** of the program: for `way/2`, the facts `way(a, b)`, `way(b, c)` and `way(a, c)`. Van Emden and Kowalski showed that it is
what resolution can prove. The tests of the mini-Prolog use this: they compute the model of 1,500 random programs and compare. Going up from the facts is forward chaining, and
resolution goes backwards from the goal.

## The cut

`!` always succeeds, and throws away the choices made since the clause was entered, with the other clauses of the predicate. Two uses look alike and are not:

- A **green** cut drops only branches that would fail. The answers are the same, with less work.
- A **red** cut drops answers. The program means something else without it, and its clauses cannot be read one by one any more.

In `size/2` below, the second clause says "anything is small", and it is only right because the cut of the first keeps the heavy ones away. A query that gives the second argument gets past it:
the head `size(X, big)` does not unify with `size(emu, small)`, so the cut never runs. In `measure/2`, the head takes any value, the cut runs, and the value is compared after it:

```text
?- ,add heavy(emu). heavy(penguin).
?- ,add size(X, big) :- heavy(X), !.
?- ,add size(_, small).
?- size(emu, What).
What = big.
?- size(sparrow, What).
What = small.
?- size(emu, small).
true.
?- ,add measure(X, What) :- heavy(X), !, What = big.
?- ,add measure(_, small).
?- measure(emu, small).
false.
```

The rule is to put the test before the cut, and what the clause gives after it.

### In the code

In [Machine.hs](../mini-prolog/src/Prolog/Machine.hs), the choices are a stack that does not change in place. Each goal carries the stack of the moment when its clause was entered, and a cut takes that stack
again. So a cut in a predicate that another one calls, or that a negation calls, cannot reach the choices of the caller.

## Negation as failure

The clauses here only say what is true. Nothing in them proves that something is false. Prolog takes "there is no proof" in its place: `\+ G` runs a search for `G`, fails if it has an answer, and succeeds
if it ends without one. That is right when everything true about the subject is in the program, which is called the **closed-world assumption**. A list of the capybaras of a lake can be complete, and a list of
the symptoms that somebody remembered usually is not. The expert system has no negation for that reason.

### With values first

`\+ heavy(X)` with an `X` that has no value asks "is nothing heavy?", and not "which `X` is not heavy?". A negation never gives a value. So a variable needs its value before:

```text
?- ,add bird(sparrow). bird(emu). bird(penguin).
?- ,add flies(X) :- bird(X), \+ heavy(X).
?- flies(X).
X = sparrow .
?- ,add wrong(X) :- \+ heavy(X), bird(X).
?- wrong(X).
false.
?- wrong(sparrow).
true.
?- ,tree flies(X).
flies(X)
└── [clause 1]  bird(X), \+ heavy(X)
    ├── [clause 1, X = sparrow]  \+ heavy(sparrow)
    │   ├── [not]  heavy(sparrow), fail  fails
    │   └── [it has no solution]  solution: X = sparrow
    ├── [clause 2, X = emu]  \+ heavy(emu)
    │   └── [not]  heavy(emu), fail
    │       └── [clause 1]  fail  fails
    └── [clause 3, X = penguin]  \+ heavy(penguin)
        └── [not]  heavy(penguin), fail
            └── [clause 2]  fail  fails
```

`wrong/1` has the same goals in another order, fails when asked for birds, and succeeds for a bird that is given. Goals that can be put in any order without changing the meaning are the ones with no
negation, no cut and no arithmetic.

## Common mistakes

- **Taking `=` for a computation.** `X = 1 + 2` gives `X` the term `1+2`. `X is 1 + 2` gives 3.
- **Calling the predicate itself first** in a recursive rule, as in `path/2`.
- **Using `\+` or a comparison of numbers before the value is there.** The first gives a wrong answer in silence, and the second is an error.
- **Writing the answer in the head of a clause with a cut**, as in `size/2`.
- **Two `_` for the same thing.** Each `_` is another variable.
- **A name with a capital letter.** `parent(Jaci, bento)` asks for any parent of `bento`.

## Check yourself

1. Unify `q(f(A), B, A)` with `q(B, f(c), D)` by hand, with the table. What is the value of `D`?
2. Which line of the table ends `f(X, Y) = f(g(Y), g(X))`?
3. Draw the resolution tree of `join(X, [b], [a, b])`, and compare with `,tree`. Why does the search go on after the answer?
4. Swap the two clauses of `way/2`. Which answers come, and in what order? And if the two goals of its second clause are swapped too?
5. Put a cut at the end of the first clause of `join/3`. Which of the queries of this note gives fewer answers now?
6. What does `\+ \+ X = a, X = b` answer, and why?

## References

- ROBINSON, J. A. A machine-oriented logic based on the resolution principle. Journal of the ACM, 12(1), p. 23-41, 1965. Unification, and why the
  most general unifier is enough.
- MARTELLI, A.; MONTANARI, U. An efficient unification algorithm. ACM Transactions on Programming Languages and Systems, 4(2), p. 258-282, 1982. Unification as
  a set of equations, and how to do it faster.
- VAN EMDEN, M. H.; KOWALSKI, R. A. The semantics of predicate logic as a programming language. Journal of the ACM, 23(4), p. 733-742, 1976. The meaning of a
  program from the facts up.
- CLARK, K. L. Negation as failure. In: Logic and data bases. Springer, 1978. p. 293-322. What "there is no proof" means.
- NILSSON, U.; MAŁUSZYŃSKI, J. Logic, programming and Prolog. 2. ed. Wiley, 1995. Unification, SLD resolution, negation and the cut, as a textbook.

Where and when each entry was checked is in the
[programming languages references](../../docs/references/programming-languages.md).
