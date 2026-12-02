**English** · [Português](bottom-up-parsing.pt-BR.md)

# Bottom-up parsing: LR(0) items and SLR tables

A parser reads the tokens that the lexer produces and finds the structure the grammar gives them: which
tokens make an expression, which expressions make a statement, which statements make a function. A
bottom-up parser builds that structure from the leaves up. It keeps a stack, pushes tokens on it, and each
time the top of the stack is the right side of a production, it may replace it by the left side. A table
says, from what is on the stack and the next token, whether to push or to replace, and which production to
use. This note builds that table for the SLR(1) method, step by step, and shows where it fails.

**Before reading:** [Lexical analysis with finite automata](../../theory-of-computation/notes/lexical-analysis.md),
for tokens, and [Finite automata](../../theory-of-computation/notes/finite-automata.md), because the heart
of an LR parser is a DFA.
**In this repository:** the [compiler front end](../front-end/README.md), whose command `slr` prints every
table and trace below. The file names under `examples/` are those of the front end.

## Grammars and derivations

A *context-free grammar* has terminals (the tokens), non-terminals, a start symbol and productions
$A \to \alpha$, where $A$ is a non-terminal and $\alpha$ a string of symbols, possibly empty ($\varepsilon$).
A *derivation* starts from the start symbol and replaces one non-terminal at a time by the right side of
one of its productions; the strings of terminals it reaches form the language of the grammar.

This note works on the grammar of sums and products that every book uses, in `examples/expr.grammar`:

```text
  0  E' → E              the augmented production, added by the parser
  1  E → E "+" T
  2  E → T
  3  T → T "*" F
  4  T → F
  5  F → "(" E ")"
  6  F → id
```

Production 0 gives the grammar a new start symbol, so that the parser knows it is done when it reduces by
it with the input at its end ($`\$`$).

A *rightmost derivation* always replaces the rightmost non-terminal. For `id * id`:

```math
E \Rightarrow T \Rightarrow T * F \Rightarrow T * \mathit{id} \Rightarrow F * \mathit{id} \Rightarrow \mathit{id} * \mathit{id}
```

A bottom-up parser finds this derivation backwards: it starts from `id * id` and *reduces* until only $E$
is left. Each reduction undoes one step: the string it replaces is called the *handle*. The whole difficulty
is to recognise the handle, and the LR(0) automaton does that.

## Nullable, FIRST and FOLLOW

Three functions of the grammar tell the parser what tokens may come where.

- $\mathit{nullable}(X)$ is true when $X$ derives the empty string.
- $\mathrm{FIRST}(\alpha)$ is the set of terminals that can begin a string derived from $\alpha$.
- $\mathrm{FOLLOW}(A)$ is the set of terminals that can come right after $A$ in some sentential form,
  with $`\$`$ when $A$ can end one.

### How it works

Each one is the smallest solution of a set of equations, found by iterating until nothing changes:

```text
nullable: for each production A → X1 … Xn: if every Xi is nullable, A is nullable
FIRST:    FIRST(a) = { a } for a terminal a
          for each production A → X1 … Xn: FIRST(A) takes FIRST(X1);
                                           and FIRST(X2) when X1 is nullable, and so on
FOLLOW:   $ ∈ FOLLOW(S')
          for each production A → α B β:  FOLLOW(B) takes FIRST(β);
                                          and FOLLOW(A) when β is nullable (or empty)
```

In formulas, with $\mathrm{FIRST}(X_1 \dots X_n)$ the union of $\mathrm{FIRST}(X_i)$ up to the first $X_i$
that is not nullable:

$$
\mathrm{FOLLOW}(B) \supseteq \mathrm{FIRST}(\beta) \quad\text{and}\quad
\mathit{nullable}(\beta) \implies \mathrm{FOLLOW}(B) \supseteq \mathrm{FOLLOW}(A)
\qquad\text{for each } A \to \alpha B \beta
$$

### Worked example

The expressions written without left recursion, in `examples/expr-ll.grammar`, need $\varepsilon$:

```text
E  → T E'        E' → "+" T E' | ε
T  → F T'        T' → "*" F T' | ε
F  → "(" E ")" | id
```

`slr sets examples/expr-ll.grammar` prints:

```text
  non-terminal  nullable  FIRST        FOLLOW
  ─────────────────────────────────────────────────────────
  E             no        { "(", id }  { ")", $ }
  E'            yes       { "+", ε }   { ")", $ }
  T             no        { "(", id }  { "+", ")", $ }
  T'            yes       { "*", ε }   { "+", ")", $ }
  F             no        { "(", id }  { "+", "*", ")", $ }
```

Take $\mathrm{FOLLOW}(T)$. In $`E \to T\,E'`$, $T$ is followed by $E'$, so it takes
$`\mathrm{FIRST}(E') = \{+\}`$; and since $E'$ is nullable, it also takes $`\mathrm{FOLLOW}(E) = \{),\$\}`$. The
same happens in $E' \to + T E'$. Hence $`\{+, ), \$\}`$. $F$ is followed by $T'$, which gives `*`, and $T'$ is
nullable, so $F$ also takes all of $\mathrm{FOLLOW}(T)$.

### Cost

Each round of the iteration goes over the productions once and can only add terminals, so there are at most
$|N| \cdot |T|$ useful rounds; with sets kept as bit vectors, small grammars settle in a handful of rounds.

### In the code

[grammar/sets.go](../front-end/grammar/sets.go): `computeSets` iterates the three equations, and `FirstOf`
computes FIRST of a string. The test `TestFirstAndFollowByHand` in
[grammar/grammar_test.go](../front-end/grammar/grammar_test.go) checks the table above.

## LR(0) items and the canonical collection

An *item* is a production with a dot somewhere in its right side, such as $`T \to T \cdot * F`$. It says
how much of a production the parser has seen: here a $T$, and it hopes for `*` and then an $F$. An item
with the dot at the end, such as $`F \to \mathit{id}\,\cdot`$, is *complete*: the handle is on the stack.

### How it works

Two operations build sets of items:

```text
closure(I):   repeat: for each item A → α · B β in I, with B a non-terminal,
                      add B → · γ for every production B → γ
              until nothing is added
goto(I, X):   closure of { A → α X · β  for each A → α · X β in I }
```

Closure says: if the parser hopes to see a $B$, it may be at the start of any production of $B$. Goto moves
the dot over one symbol. The *canonical collection* starts from $`I_0 = \mathrm{closure}(\{S' \to \cdot S\})`$
and applies goto on every symbol to every new set until no new set appears. The sets are the states of a
DFA whose transitions are the gotos, and that DFA recognises the *viable prefixes*: the strings that can
be on the stack of a parser that has made no mistake.

### Worked example

`slr items examples/expr.grammar` builds twelve states. The first three:

```text
I0                                    I1                     I2
  E' → · E                              E' → E ·               E → T ·
  E → · E "+" T                         E → E · "+" T          T → T · "*" F
  E → · T                               goto: "+" → I6         goto: "*" → I7
  T → · T "*" F
  T → · F
  F → · "(" E ")"
  F → · id
  goto: E → I1, T → I2, F → I3, "(" → I4, id → I5
```

$I_0$ starts with $E' \to \cdot E$; the dot is before $E$, so closure adds both productions of $E$; the
dot of $E \to \cdot T$ is before $T$, which adds the productions of $T$, and those add $F$'s. Goto on $E$
takes the two items with $E$ after the dot and moves it: that is $I_1$. The whole automaton:

```mermaid
flowchart LR
    I0["I0: E' → ·E"] -->|E| I1["I1: E' → E· ; E → E·+T"]
    I0 -->|T| I2["I2: E → T· ; T → T·*F"]
    I0 -->|F| I3["I3: T → F·"]
    I0 -->|"("| I4["I4: F → (·E)"]
    I0 -->|id| I5["I5: F → id·"]
    I1 -->|"+"| I6["I6: E → E+·T"]
    I2 -->|"*"| I7["I7: T → T*·F"]
    I4 -->|E| I8["I8: F → (E·) ; E → E·+T"]
    I4 -->|T| I2
    I4 -->|F| I3
    I4 -->|"("| I4
    I4 -->|id| I5
    I6 -->|T| I9["I9: E → E+T· ; T → T·*F"]
    I6 -->|F| I3
    I6 -->|"("| I4
    I6 -->|id| I5
    I7 -->|F| I10["I10: T → T*F·"]
    I7 -->|"("| I4
    I7 -->|id| I5
    I8 -->|")"| I11["I11: F → (E)·"]
    I8 -->|"+"| I6
    I9 -->|"*"| I7
```

Each box shows the kernel of its state, the items it was reached with; `slr dot` draws the full sets for
Graphviz.

### Cost

The number of states can grow exponentially with the grammar in the worst case, as in the subset
construction, but grammars of programming languages stay small: the 60 productions of Tatu give 111 states.
Each state is built once, and goto on each symbol looks at each of its items once.

### In the code

[lr/lr0.go](../front-end/lr/lr0.go): `Closure`, `GotoKernel` and `LR0`. States are identified by their
kernel, and numbered in the order they are found, symbols taken in the order they appear after the dots,
which gives the numbering of the books. `TestLR0ItemsByHand` in [lr/lr_test.go](../front-end/lr/lr_test.go)
checks the twelve kernels.

## The SLR(1) table

### How it works

The table has one row per state. Its *action* part has a column per terminal; its *goto* part a column
per non-terminal:

```text
for each state i and each item in it:
  A → α · a β, with a a terminal, and goto(i, a) = j:  action[i, a] = shift j
  A → α ·, with A ≠ S':                                action[i, b] = reduce A → α  for each b in FOLLOW(A)
  S' → S ·:                                            action[i, $] = accept
for each non-terminal A with goto(i, A) = j:          goto[i, A] = j
```

The key is the second line. A complete item says that the handle may be on the stack; reducing is right
only if the next token can follow $A$. SLR uses FOLLOW(A) as that test: the "simple" in Simple LR.

### Worked example

`slr table examples/expr.grammar`:

```text
  state  +   *   (   )    id  $    E  T  F
  ─────────────────────────────────────────
  0              s4       s5       1  2  3
  1      s6                   acc
  2      r2  s7      r2       r2
  3      r4  r4      r4       r4
  4              s4       s5       8  2  3
  5      r6  r6      r6       r6
  6              s4       s5          9  3
  7              s4       s5             10
  8      s6          s11
  9      r1  s7      r1       r1
  10     r3  r3      r3       r3
  11     r5  r5      r5       r5
```

Row 2 holds $`E \to T\,\cdot`$ and $`T \to T \cdot * F`$. The second gives `s7` under `*`. The first reduces by
production 2 on $`\mathrm{FOLLOW}(E) = \{+, ), \$\}`$, and `*` is not there: no clash.

### The parsing loop

```text
push state 0
loop:
  s = state on top; a = next token
  action[s, a] = shift j:    push a and j; read the next token
  action[s, a] = reduce A → β: pop 2·|β| entries; t = state now on top; push A and goto[t, A]
  action[s, a] = accept:     done
  empty:                     syntax error at a
```

`slr parse --trace examples/expr.grammar --text 'id * ( id + id )'` prints each move; the first ones:

```text
  step  stack                       input               action
  1     0                           id * ( id + id ) $  shift id, go to 5
  2     0 id 5                      * ( id + id ) $     reduce by 6: F → id
  3     0 F 3                       * ( id + id ) $     reduce by 4: T → F
  4     0 T 2                       * ( id + id ) $     shift *, go to 7
  5     0 T 2 * 7                   ( id + id ) $       shift (, go to 4
```

In step 4 the parser is in state 2 with `*` next, and does not reduce $T$ to $E$, because of the FOLLOW test
above. Each reduction makes a node of the parse tree whose children are the nodes of the handle.

### Cost

Each token is shifted once, and each reduction builds one node of the tree, so parsing takes time linear
in the length of the input. The table has $|\text{states}| \times (|T| + |N|)$ cells.

### In the code

[lr/table.go](../front-end/lr/table.go): `SLR` and `build` fill the table; [parser/parser.go](../front-end/parser/parser.go):
`Parse` is the loop. `TestSLRTableByHand` and `TestTraceByHand` compare the table and the moves on
`id * id + id` with the ones worked out by hand.

## Conflicts

When two rules of the construction want different actions in one cell, the table has a *conflict*, and the
grammar is not SLR(1).

### Shift/reduce: the dangling else

`examples/dangling-else.grammar` allows bodies without braces:

```text
stmt → "if" cond "then" stmt | "if" cond "then" stmt "else" stmt | "dig" | "nap"
```

In `if rain then if sun then dig else nap`, the `else` could close either `if`. `slr check` finds the state
where both are possible:

```text
  I9 on "else": shift/reduce
    s10   stmt → "if" cond "then" stmt · "else" stmt   shift "else" and go to I10
    r1    stmt → "if" cond "then" stmt ·               reduce by 1, since "else" is in FOLLOW(stmt)
```

The grammar is ambiguous, so no method can fix it. Parser generators settle it by shifting, which gives the
`else` to the nearest `if`; the front end does the same and says so. Tatu avoids the question: the bodies
of `if`, `else` and `while` are always blocks, and `else` is not in FOLLOW of a statement.

### Reduce/reduce

On planet Zorg, `zib` is a drink and a snack (`examples/zib.grammar`). After `zib`, the state holds
$`\mathit{drink} \to \texttt{zib}\,\cdot`$ and $`\mathit{snack} \to \texttt{zib}\,\cdot`$, and both reductions want
`please`. Again the grammar is ambiguous; the front end takes the production written first.

### When FOLLOW is too coarse

Not every conflict comes from ambiguity. `examples/pointers.grammar` describes assignments through pointers:

```text
S → L "=" R | R        L → "*" R | id        R → L
```

State 2 holds $S \to L \cdot = R$ and $`R \to L\,\cdot`$. Since `*x = y` puts an $R$ before `=`,
$= \in \mathrm{FOLLOW}(R)$, and SLR reduces on `=` too:

```text
  I2 on "=": shift/reduce
    s6    S → L · "=" R   shift "=" and go to I6
    r5    R → L ·         reduce by 5, since "=" is in FOLLOW(R)
```

But in state 2 the parser has just read an $L$ at the start of a statement: an $R$ produced here would be a
whole statement, which only $`\$`$ may follow. FOLLOW mixes every place where $R$ appears.

**LR(1) items** fix that by carrying their own lookahead: $[A \to \alpha \cdot \beta,\ a]$ says that $a$ may
follow this $A$ here. Closure computes it: for $[A \to \alpha \cdot B \beta,\ a]$ it adds
$[B \to \cdot \gamma,\ b]$ for each $b \in \mathrm{FIRST}(\beta a)$. A complete item reduces only on its
own lookaheads. `slr items --lr1 examples/pointers.grammar` shows the state:

```text
I2
  S → L · "=" R  { $ }
  R → L ·        { $ }
```

**LALR(1)** merges the LR(1) states that have the same items without their lookaheads, and unites the
lookaheads. It keeps the LR(0) automaton, and here keeps the fix:

```text
$ slr compare examples/pointers.grammar
  method   states  shift/reduce  reduce/reduce  action cells
  LR(0)    10      1             0              31
  SLR(1)   10      1             0              17
  LALR(1)  10      0             0              17
  LR(1)    14      0             0              22
```

The methods form a chain: each grammar that is LR(0) is SLR(1), each SLR(1) is LALR(1), each LALR(1) is
LR(1). The tables grow the other way: for Tatu, SLR(1) and LALR(1) have 111 states and canonical LR(1) has
306, for the same result.

### In the code

[lr/lr1.go](../front-end/lr/lr1.go): `Closure1`, `LR1`, `Canonical` and `LALR`. Conflicts are collected in
`Table.Conflicts` with the items behind each action; `lr_test.go` checks the four grammars above.

## Syntax errors and the expected tokens

A table cell with no action is a syntax error: the token does not fit. To say what would have fitted, the
front end does not read the row of the state where the error was found. SLR may make reductions on a token
in FOLLOW that turn out wrong before it finds the empty cell, and that state knows less. So the parser
keeps the stack as it was when the token was read and, for each terminal, replays the reductions the table
asks for on a copy: the terminal is expected when a shift or accept comes at the end.

```text
$ slr parse examples/tatu.grammar examples/oops.tatu
examples/oops.tatu:3:10: syntax error: unexpected "+"; expected "(" or "="
      ants + 1;
           ^
```

## From the parse tree to the abstract tree

The parse tree has one node per reduction, with its production: the shape that a syntax-directed
translation annotates, one semantic rule per production. Most of its nodes, though, are chains such as
$E \to T \to F \to \mathit{id}$ and punctuation. The front end derives an abstract tree from it with three
marks in the grammar: quoted terminals leave no node, `@Name` names the node of a production, and
non-terminals of a `%list` are spliced into their parent, so that a list written with left recursion comes
out flat. `id * ( id + id )` becomes `Mul(id, Add(id, id))`.

## Common mistakes

- Using FIRST where FOLLOW is needed, or forgetting that FOLLOW of $B$ in $A \to \alpha B$ takes all of
  FOLLOW(A). The table then reduces where it should not, or never reduces.
- Building goto from the closure items only, or comparing states by all their items in a different order:
  the same state is created twice and the automaton never ends, or ends larger.
- Reading a shift/reduce conflict as "the grammar is ambiguous". The pointer grammar is not; it needs more
  lookahead than FOLLOW gives.
- Writing the comparisons of a language as a left-recursive level, as for sums: `a < b < c` then parses as
  `(a < b) < c`, which compares a boolean with a number. Tatu makes them non-associative, an error.

## Check yourself

1. Why does the augmented production $S' \to S$ exist? What would the parser not know without it?
2. Compute FIRST and FOLLOW of `examples/pointers.grammar` by hand and check with `slr sets`.
3. In the table of `examples/expr.grammar`, why does state 9 reduce on `+` but shift on `*`? Which rule of
   the construction gives each cell?
4. Add `| E "-" T` to `examples/expr.grammar` in a copy. How many states does the automaton gain, and is it
   still SLR(1)?
5. Write a grammar that is LR(1) but not LALR(1), and confirm with `slr compare`.

## References

- AHO, A. V.; LAM, M. S.; SETHI, R.; ULLMAN, J. D. *Compiladores: princípios, técnicas e ferramentas*. 2.
  ed. Pearson Addison Wesley, 2008. Chapter 4, on syntax analysis: FIRST and FOLLOW, LR(0) items, the SLR,
  canonical LR and LALR tables, conflicts and the dangling else.
- KNUTH, D. E. On the translation of languages from left to right. *Information and Control*, 8(6), 1965.
  DOI 10.1016/S0019-9958(65)90426-2. LR(k) parsing, where the canonical collection comes from.
- DEREMER, F. L. Simple LR(k) grammars. *Communications of the ACM*, 14(7), 1971. DOI
  10.1145/362619.362625. The LR(0) automaton with lookahead from FOLLOW.
- DEREMER, F.; PENNELLO, T. Efficient Computation of LALR(1) Look-Ahead Sets. *ACM Transactions on
  Programming Languages and Systems*, 4(4), 1982. DOI 10.1145/69622.357187. LALR(1) lookaheads without
  building the LR(1) collection.

The full list is in the [compilers references](../../docs/references/compilers.md).
