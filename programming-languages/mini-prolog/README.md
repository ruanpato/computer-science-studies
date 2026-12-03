**English** · [Português](README.pt-BR.md)

# Mini-Prolog

An interpreter for a small Prolog, written in Haskell: a reader for facts, rules and queries, unification with the
occurs check, and a machine that looks for proofs, goes back to the last choice when one fails and shows one solution
at a time. The session can trace a query or draw its resolution tree. Reading it shows what a logic language does
with a program that only says what is true.

| | |
|---|---|
| Area | [Programming languages](../README.md) |
| Language and tools | Haskell, GHC 9.14.1 and Cabal, with the packages that come with GHC; ormolu, hlint |
| Runs in | `haskell` |

The work is in Haskell, like the rest of the area, because a search that nobody has looked at yet is a lazy value, and
going back to an older choice is using an older value again.

## What it asks

An interpreter that answers queries about a program made of facts and rules:

- A reader for facts, rules and queries with atoms, variables, compound terms and lists.
- Unification, with substitutions.
- SLD resolution, depth first, with backtracking and new variables for each use of a clause.
- A prompt that shows one solution and looks for the next one when asked.
- A family tree and a small expert system as samples.
- The cut, negation as failure, a trace and arithmetic with `is`.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run programming-languages/mini-prolog test                        # format, hints, and every test
./run programming-languages/mini-prolog run                         # start a session
./run programming-languages/mini-prolog run examples/family.pl      # start one with a program
./run programming-languages/mini-prolog run -g 'father(tonico, X)' examples/family.pl   # print every solution
./run programming-languages/mini-prolog demo                        # a tour in twelve steps, without input
./run programming-languages/mini-prolog shell                       # open a shell in the same image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. A program of your own goes anywhere under this
folder, such as `build/mine.pl`, with its path from here.

### Natively

| System | Requirements | Build and run |
|---|---|---|
| Linux | GHC 9.10 or newer and Cabal, from [GHCup](https://www.haskell.org/ghcup/) | `cabal run prolog`, `cabal run prolog -- examples/family.pl` and `cabal test` |
| macOS | the same | the same commands |
| Windows | the same, installed from PowerShell | the same commands |

The package needs nothing from Hackage, but Cabal looks for its index the first time it runs on a machine: `cabal update`
gets it. `sh tests/program.sh`, which tests the program from the outside, needs it in `build/prolog`. The commands were
checked on Linux with GHC 9.14.1, inside the container, and not on macOS or Windows.

### Example

```text
$ ./run programming-languages/mini-prolog run -g 'ancestor(Who, jilo), habit(Who, What)' examples/family.pl
Who = jaci, What = 'naps on the pedal boats'
Who = tonico, What = 'has been waiting for the same bus since spring'
```

In a session, `?- ` is the prompt and `|  ` asks for the rest of a query, which ends with a full stop. After a solution, `;`
looks for the next one and Enter stops:

```text
?- ,load examples/silent-car.pl
75 clauses from examples/silent-car.pl
?- fault(farofa, Fault).
Fault = 'an unplugged cable' .
?- said(Case, loudspeaker, silence).
Case = corn_cob ;
Case = farofa ;
Case = flat_battery.
?- said(two_faults, engine, Engine),
|  remedy(two_faults, Remedy).
Engine = coughs, Remedy = 'a hair dryer and patience' .
?- falt(farofa, Fault).
error: falt/2 is not defined; did you mean fault/2?
```

An answer that ends in `.` right after the value was the last one, and the search knows it. With a space before the
`.`, there were choices left when somebody stopped. They may or may not have given another solution.

| Command of the session | What it does |
|---|---|
| `,help` | lists the commands |
| `,load FILE` | reads a program; a file that was read before is replaced |
| `,add CLAUSES` | adds clauses to the program |
| `,list`, `,list NAME` | shows the program, or the clauses of one predicate, also of the library |
| `,trace QUERY` | runs a query and shows each call, exit, redo and failure |
| `,tree QUERY` | draws the resolution tree of a query, with all its solutions |
| `,limit`, `,limit NUMBER` | shows or changes how many steps a query can take without an answer |
| `,quit` | leaves, like Ctrl-D and `halt.` |

At a terminal, `;` and the space bar take effect without Enter, the arrows move in the line and in the lines before it,
Tab completes the name of a predicate, and Ctrl-C drops what is being typed or stops the query that runs. `--history FILE`
keeps the lines between sessions. `--no-color` and the `NO_COLOR` variable turn the colours off.

With `-g QUERY`, the exit status is 0 when there is a solution, 1 when there is none and 2 after an error. `--first NUMBER`
stops after some solutions, and `--tree QUERY` writes the resolution tree as a Mermaid diagram.

### Sample programs

| File in [examples/](examples/) | What it shows |
|---|---|
| [family.pl](examples/family.pl) | four generations of the capybaras of the municipal lake: relations that run in every direction, recursion, negation, counting, and a cut in how the ducks greet each one |
| [five-capybaras.pl](examples/five-capybaras.pl) | a corner of that family, for the tree below |
| [silent-car.pl](examples/silent-car.pl) | the car that sells pamonhas and went silent: the [rules of the expert system](../../artificial-intelligence/expert-system/knowledge/pamonha-car.rules) with the case as an argument, and an interpreter of this language in this language that explains a conclusion |
| [gossip.pl](examples/gossip.pl) | who knows about the surprise party: [rules that go round in a circle](../../artificial-intelligence/expert-system/knowledge/gossip.rules), and the list that gets out of it |

## One query, step by step

[five-capybaras.pl](examples/five-capybaras.pl) has four facts and this rule, which says that a grandparent is the
parent of a parent:

```prolog
parent(jaci, bento).
parent(goiaba, hortensia).
parent(bento, hortensia).
parent(hortensia, jilo).

grandparent(Grandparent, Child) :- parent(Grandparent, Parent), parent(Parent, Child).
```

A query is a list of **goals** to prove. Each step takes the first goal and a clause whose head unifies with it, and puts
the body of the clause in the place of the goal. A fact has no body, so the goal just goes away. When no goals are left,
the values of the variables of the query are a **solution**. For `grandparent(Who, jilo)`:

1. The only clause of `grandparent/2` gets new variables, `Grandparent_1`, `Parent_1` and `Child_1`. Its head unifies with the goal:
   `Grandparent_1` stands for `Who`, and `Child_1` is `jilo`. The goals are now `parent(Who, Parent_1), parent(Parent_1, jilo)`.
2. The first goal unifies with the first fact, with `Who = jaci` and `Parent_1 = bento`. What is left is `parent(bento, jilo)`,
   and no fact unifies with it. The search goes **back** to the last choice, where these two values did not exist yet.
3. The second fact gives `Who = goiaba` and `Parent_1 = hortensia`. `parent(hortensia, jilo)` is the fourth fact, no goals are
   left, and the solution is `Who = goiaba`.
4. A `;` goes back to the same choice. The third fact gives `Who = bento`, and another solution.
5. The fourth fact gives `Who = hortensia` and `Parent_1 = jilo`. `parent(jilo, jilo)` fails, there are no choices left, and the answer is `false`.

Each way to go on is a branch of the **resolution tree**. The search goes through it from left to right and from top to
bottom. This diagram is what `--tree 'grandparent(Who, jilo)'` writes:

```mermaid
flowchart TD
    n0["?- grandparent(Who, jilo)"]
    n1["parent(Who, Parent_1), parent(Parent_1, jilo)"]
    n0 -->|"clause 1"| n1
    n2["parent(bento, jilo)<br/><i>fails</i>"]
    n1 -->|"clause 1, Who = jaci, Parent_1 = bento"| n2
    n3["parent(hortensia, jilo)"]
    n1 -->|"clause 2, Who = goiaba, Parent_1 = hortensia"| n3
    n4(["Who = goiaba"])
    n3 -->|"clause 4"| n4
    n5["parent(hortensia, jilo)"]
    n1 -->|"clause 3, Who = bento, Parent_1 = hortensia"| n5
    n6(["Who = bento"])
    n5 -->|"clause 4"| n6
    n7["parent(jilo, jilo)<br/><i>fails</i>"]
    n1 -->|"clause 4, Who = hortensia, Parent_1 = jilo"| n7
```

The trace is the same walk with one line each time that a goal is entered or left, and its depth:

```text
?- ,load examples/five-capybaras.pl
6 clauses from examples/five-capybaras.pl
?- ,trace grandparent(Who, jilo).
Call  1  grandparent(Who, jilo)
Call  2    parent(Who, Parent_1)
Exit  2    parent(jaci, bento)
Call  2    parent(bento, jilo)
Fail  2    parent(bento, jilo)
Redo  2    parent(Who, Parent_1)
Exit  2    parent(goiaba, hortensia)
Call  2    parent(hortensia, jilo)
Exit  2    parent(hortensia, jilo)
Exit  1  grandparent(goiaba, jilo)
Who = goiaba ;
Redo  2    parent(Who, Parent_1)
Exit  2    parent(bento, hortensia)
Call  2    parent(hortensia, jilo)
Exit  2    parent(hortensia, jilo)
Exit  1  grandparent(bento, jilo)
Who = bento ;
Redo  2    parent(Who, Parent_1)
Exit  2    parent(hortensia, jilo)
Call  2    parent(jilo, jilo)
Fail  2    parent(jilo, jilo)
Fail  1  grandparent(Who, jilo)
false.
```

### The cut

`some_grandparent/2` in the same file is the same rule with a `!` at its end. A cut always succeeds, and forgets every
choice made since the clause was entered, with the other clauses of the predicate. The two branches on the right are not
failures any more: nobody looks at them.

```text
?- ,tree some_grandparent(Who, jilo).
some_grandparent(Who, jilo)
└── [clause 1]  parent(Who, Parent_1), parent(Parent_1, jilo), !
    ├── [clause 1, Who = jaci, Parent_1 = bento]  parent(bento, jilo), !  fails
    └── [clause 2, Who = goiaba, Parent_1 = hortensia]  parent(hortensia, jilo), !
        └── [clause 4]  !
            └── [cut]  solution: Who = goiaba
```

The choices of whoever called the predicate stay. [cut.session](tests/sessions/cut.session) has the cases that are easy to get
wrong, such as a cut in a predicate that a negation calls.

### Rules in a circle

In [gossip.pl](examples/gossip.pl), Clodoaldo knows what Neide knows, Neide knows what Clodoaldo knows, and only a third
rule says where the news came from. `informed(cake, zuleide)` follows from the rules, and the search never finds it: the first
branch of the tree goes down for ever, and the answer is to the right of it. A limit of steps ends the query:

```text
?- ,load examples/gossip.pl
20 clauses from examples/gossip.pl
?- informed(cake, zuleide).
error: stopped after 1,000,000 steps without an answer; the rules may go round in a circle
  the next goals were informed(cake, neide), informed(cake, neide)
?- knows(cake, zuleide).
true .
?- knows(bread, zuleide).
false.
```

`knows/2` has the same rules with a list of the goals that wait for the current one, and fails when a goal is in its own
list. The [expert system](../../artificial-intelligence/expert-system/README.md) does that by itself. There a fact has no variables,
so two goals are the same when they are equal, and the program can remember the ones under proof. Here a goal in a circle is often
not the same one: in `n(s(X)) :- n(X).` each call has another term. A limit of steps does not tell a circle from a long search, so
the message says "may".

| | Expert system | Here |
|---|---|---|
| Rules in the order of the gossip | finds that Zuleide knows | stops at the limit |
| A circle with nothing to find | fails | stops at the limit, or fails with a list as in `knows/2` |
| Solutions | one proof of each fact | all of them, one at a time |
| Variables | none; a rule for each case | a rule for all cases, and queries with the unknown in any place |

## The language

The programs are a part of standard Prolog, and most of them should run in other systems. No other Prolog was used to
check this one: the [expected answers](#tests) were worked out by hand or come from independent ways to compute them.

### What can be written

| Term | Examples |
|---|---|
| Atoms | `jaci`, `[]`, `+`, `:-`; with quotes, any characters: `'Dona Zuleide'`, `'it''s'`, `'two\nlines'`, `'\xe7\'` |
| Integers of any size | `42`, `-7` |
| Variables | `Who`, `_Who`, and `_`, a new one each time |
| Compound terms | `parent(jaci, bento)`, with no space before the `(` |
| Lists | `[a, b, c]`, `[First, Second\|Others]` |
| Operators | `1 + 2 * 3` is `+(1, *(2, 3))` |
| Comments | `%` to the end of the line, `/* … */` |

A clause is `head.` or `head :- goal, goal.`, and ends with a full stop and a space or a new line. These are the operators,
from the ones that bind least to the ones that bind most. Parentheses change the order.

| Priority | Operators |
|---|---|
| 1200 | `:-` between and before, `?-` before |
| 1150 | `dynamic` before |
| 1100 | `;`, to the right |
| 1050 | `->`, to the right |
| 1000 | `,`, to the right |
| 900 | `\+` before |
| 700 | `=` `\=` `==` `\==` `@<` `@=<` `@>` `@>=` `=..` `is` `=:=` `=\=` `<` `=<` `>` `>=` |
| 500 | `+` `-`, to the left |
| 400 | `*` `/` `//` `mod` `rem`, to the left |
| 200 | `^`, to the right; `-` and `+` before |

### What a goal can be

| Group | Predicates |
|---|---|
| Control | `,` `;` `->` with and without `;`, `!`, `\+`, `call/1` to `call/8`, `true`, `fail`, `false`, `halt` |
| Unification and comparison | `=` `\=` `unify_with_occurs_check/2`, and `==` `\==` `@<` `@=<` `@>` `@>=`, which give no values |
| Arithmetic | `is` `=:=` `=\=` `<` `=<` `>` `>=`, with `+` `-` `*` `//` `mod` `rem` `^` `min` `max` `abs` `sign` |
| Kinds of terms | `var` `nonvar` `atom` `integer` `number` `atomic` `compound` |
| Terms, programs and solutions | `=..`, `clause/2`, `findall/3`, `sort/2` |
| Output | `write/1`, `writeq/1`, `nl/0` |
| The library, in [lists.pl](library/lists.pl) | `append/3` `member/2` `select/3` `permutation/2` `reverse/2` `last/2` `length/2` `sum_list/2` `between/3` `once/1` `forall/2` `maplist/2` `maplist/3` |

A program that defines a predicate of the library uses its own. The others belong to the language, and defining one is an error.

### The occurs check

Is there a value of `X` that makes `X` and `f(X)` equal? No: it would be `f(f(f(…)))`, without an end, and a term is finite.
Unification has to look for `X` inside the other term before it gives `X` a value, which is the **occurs check**. It can cost
as much as the size of the term.

Standard Prolog does not ask for the check in `=`, and has `unify_with_occurs_check/2` for when it matters. SWI-Prolog skips
it by default and has a flag to turn it on. **Here the check is always on**, so `=` and `unify_with_occurs_check/2` are the
same, and what the search proves from facts and rules does follow from them:

```text
?- X = f(X).
false.
?- ,add younger(X, child(X)).
?- younger(Me, Me).
false.
```

Without the check, `younger(Me, Me)` would succeed, and nobody is their own child. The check is skipped in one place where it
cannot find anything: when a variable of the head of a clause appears for the first time, it is new and is nowhere else. That covers
most steps. Joining a list with `append/3`, for example, does not go through the rest of the list at each step.

### Where it differs from the standard

- **The occurs check is always on**, as above.
- **An error ends the query.** There is no `catch/3` or `throw/1`.
- **Numbers are integers.** `/` is an error that suggests `//`, which drops the fraction.
- **The program does not change while it runs.** There is no `assertz/1` or `retract/1`. `clause/2` reads the clauses of every predicate
  of the program, and not only of those declared `dynamic`.
- **The operators are fixed**, without `op/3`, and a name between quotes is never one.
- **The only directive is `:- dynamic`**, which says that a predicate may have no clauses. A goal of a predicate that is not defined or
  declared is an error.
- **A query has a limit of steps** between two answers, 1,000,000 unless `--limit` or `,limit` changes it.
- **What is missing**: strings between double quotes, character codes, braces and grammar rules (`-->`), `bagof/3`, `setof/3`,
  `functor/3`, `arg/3`, `copy_term/2`, input, files and modules.

## How it works

```mermaid
flowchart LR
    Text["text"] -->|Reader| Clauses["clauses"]
    Text -->|Reader| Query["query"]
    Clauses --> Machine
    Query --> Machine
    Machine -->|"one at a time"| Solutions["solutions"]
    Machine -->|"each step"| Views["trace and tree"]
    Solutions -->|Printer| Answers["answers as text"]
```

| Module of [src/Prolog/](src/Prolog/) | What it does |
|---|---|
| [Term](src/Prolog/Term.hs), [Operators](src/Prolog/Operators.hs), [Token](src/Prolog/Token.hs), [Reader](src/Prolog/Reader.hs), [Printer](src/Prolog/Printer.hs) | terms; text into terms, by the priority of each operator; terms into text that reads back as the same term |
| [Unify](src/Prolog/Unify.hs) | substitutions, unification and the occurs check |
| [Resolve](src/Prolog/Resolve.hs) | one step: a clause with new variables, and its head unified with a goal |
| [Program](src/Prolog/Program.hs), [library/lists.pl](library/lists.pl) | clauses by predicate, and the library, which goes inside the program |
| [Machine](src/Prolog/Machine.hs), [Builtins](src/Prolog/Builtins.hs) | the search, with its control constructs; the predicates that give one answer or none |
| [Tree](src/Prolog/Tree.hs), [Answer](src/Prolog/Answer.hs) | the resolution tree from the steps of a search; solutions as text |
| [Interpreter](src/Prolog/Interpreter.hs), [Session](src/Prolog/Session.hs), [Transcript](src/Prolog/Transcript.hs) | reads programs and describes errors; takes lines and commands; plays recorded sessions |

The machine has two things: the **goals** that are left, with the values so far, and a stack of **choices**, each with the goals
and the values of when it was made. Nothing changes in place. Going back is taking the choice on the top, and a cut is taking the stack
that there was when the clause was entered, which each goal carries with it.

`search` gives a lazy list of events: a step, a line of the trace, some output, a solution. The session reads the list up to a solution
and keeps the rest without computing it, which is the meaning of "more on request". The limit counts the steps, the trace shows the
lines, and the tree is made from the steps.

## Concepts

- **Unification.** Finds the most general values that make two terms equal. `f(X, b)` and `f(a, Y)` give `X = a, Y = b`. The
  equations that are left are a list, and each one is solved, split into smaller ones or impossible.
- **Substitutions.** A map from variables to terms whose variables can have values too. Adding a value costs $O(\log n)$ with $n$
  values, and leaves the old map as it was.
- **SLD resolution.** The first goal is replaced with the body of a clause whose head unifies with it. Each solution is a consequence of the
  program.
- **Depth-first search with backtracking.** Takes little memory, and can miss a solution that is to the right of an endless branch.
- **Renaming.** Each use of a clause has variables of its own. Without that, a recursive rule would mix the values of two calls.
- **Negation as failure.** `\+ G` succeeds when the search for `G` ends without a solution. It is safe to read it as "not" only when `G`
  has no variables without a value at that moment.
- **The cut.** Makes a program forget choices. It can save work, and it can change the meaning of a program too.

The full explanation is in [unification and resolution](../notes/unification-and-resolution.md), with an equation followed by hand.

## Tests

`./run … test` builds with `-Wall`, where a warning is an error, checks the format with ormolu and the hints of hlint,
and runs two sets of tests.

The expected answers were not taken from another Prolog, which the images of this repository do not have. The ones of the
tables and of the recorded sessions were **worked out by hand** from the program and the rules of the language. The random cases are
compared with another way to get the answer.

`cabal test` runs the ones of [tests/](tests/) that use the modules:

- the reader, with the term or the error, its line and its column for each text, and random terms that are printed and read again;
- unification by hand, with the occurs check, and on random pairs of terms: the result makes the terms equal, is the most general one,
  does not depend on the order of the two, and exists whenever trying every small value finds one;
- one step of the machine against renaming the clause and unifying, on random goals and clauses;
- the whole list of answers, in order, of small queries: the search, the library, 18 uses of the cut, negation, and the errors;
- 4,000 random programs with cuts, conditions and negations against an [interpreter with another design](tests/Reference.hs), in which a goal
  is the list of its answers; and 1,500 with facts and rules only against everything that follows from the facts up;
- 1,500 of those programs with the trace on, and 1,500 whose resolution tree has to have the same solutions;
- the whole set of solutions of queries to the [family](examples/family.pl);
- [silent-car.pl](examples/silent-car.pl) and [gossip.pl](examples/gossip.pl) against the rules and the cases of the expert system, which the tests
  read from there: the same conclusions in each case, and in 400 random ones;
- the recorded sessions of [tests/sessions/](tests/sessions/): what was typed and what the session answered, each group
  with a sentence that says what it shows. The demonstration and the sessions in this README and in the concept note
  are played too.

The random values come from a generator with a fixed seed ([tests/Generator.hs](tests/Generator.hs)), so every run
checks the same ones. [tests/program.sh](tests/program.sh) runs the program from the outside: queries on the command line and their exit
status, files with errors, a pipe, the limits of steps and of memory, an interruption, the diagram of this page, and a terminal with Tab, the
arrows and the colours.

```sh
./run programming-languages/mini-prolog test
```

A failed check prints what was expected and what came. `build/prolog --play FILE` shows a session up to the answer
that changed, and `build/prolog --record FILE` writes the answers of now in the file, to compare with `git diff`.

## Limitations

- The language is small, and [where it differs from the standard](#where-it-differs-from-the-standard) lists what is missing.
- A query in a circle ends at the limit of steps and not because the circle is found. There is no tabling.
- The values of the variables are kept to the end of a query, also the ones that nothing uses any more, unless the machine goes back. So a query that runs for long without
  going back needs more and more memory. A count to a million took 160 MiB, and one to ten million 1.2 GiB. The
  heap is limited to 2 GiB.
- A recursion with work left after each call also needs stack, which is limited to 64 MiB: the length of a list with a million items, written without an
  accumulator, was fine, and one with three million was not. `+RTS -K256m -M4g -RTS` at the end of the command gives a program more of both.
- It is slow next to a compiled Prolog. The count to a million took 2.1 seconds, the median of five runs in the container with other programs running on the
  machine.
- The clauses for a goal are tried one by one, after a look at the outermost name of each argument. There is no index, so a predicate with
  thousands of facts is slow.
- A tree is drawn up to 200 nodes.
- The lines of a session are kept between sessions only with `--history`.
- The session at the terminal was tried on Linux, inside the container, and not on macOS or Windows.

## Beyond the assignment

- **The cut and negation as failure**, also inside each other, `->` and `;`, and `findall/3`.
- **The trace**, with `,trace QUERY`, and **the resolution tree**, with `,tree QUERY` in the session and `--tree QUERY` for a diagram that GitHub shows.
- **Integers of any size** with `is`, where a value that is missing is an error that names the variable. [arithmetic.session](tests/sessions/arithmetic.session)
  has the cases.
- **A library in the language itself**, [library/lists.pl](library/lists.pl).
- **An explanation of a proof** in the language itself: `how/1` in [silent-car.pl](examples/silent-car.pl) reads the clauses with `clause/2`.
- **Errors with the line, a mark and a suggestion**, and a warning for a variable that a clause has only once.
- **Line editing, history and completion**, with haskeline, which comes with GHC.
- **A limit of steps and one of memory**, so that a rule in a circle is an error and not a machine that stops answering.
- **Recorded sessions** that are documentation and tests at once: `build/prolog --play demo/tour.session`.

## References

- ROBINSON, J. A. A machine-oriented logic based on the resolution principle. Journal of the ACM, 12(1), p. 23-41, 1965. Unification, and
  the resolution that uses it.
- MARTELLI, A.; MONTANARI, U. An efficient unification algorithm. ACM Transactions on Programming Languages and Systems, 4(2), p. 258-282,
  1982. Unification as equations that are solved one by one.
- VAN EMDEN, M. H.; KOWALSKI, R. A. The semantics of predicate logic as a programming language. Journal of the ACM, 23(4), p. 733-742, 1976. What a
  program means, as everything that follows from its facts.
- CLARK, K. L. Negation as failure. In: Logic and data bases. Springer, 1978. p. 293-322. When `\+` can be read as "not".
- NILSSON, U.; MAŁUSZYŃSKI, J. Logic, programming and Prolog. 2. ed. Wiley, 1995. Definite programs, SLD resolution, negation and the cut.
- SWI-PROLOG. Reference manual. The occurs check in a system that many people use.

Where and when each entry was checked is in the
[programming languages references](../../docs/references/programming-languages.md).
