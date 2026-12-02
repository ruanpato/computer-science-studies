**English** · [Português](lexical-analysis.pt-BR.md)

# Lexical analysis with finite automata

A lexical analyser, or lexer, reads the characters of a program and groups them into tokens: keywords,
names, numbers, operators. It is the first pass of a compiler, and it is a finite automaton put to work:
each kind of token is a regular expression, all of them together become one DFA, and a short loop runs
that DFA again and again over the input. A lexer generator does the building, so that a language
designer writes the expressions and gets the loop and its table for free.

**Before reading:** [Finite automata](finite-automata.md), above all Thompson's construction, the subset
construction, minimisation and the product construction.
**In this repository:** the [lexical analyser generator](../lexer-generator/README.md), whose command
`lexgen` runs every example below, on the [automata toolkit](../automata/README.md). The file names under
`examples/` are those of the generator.

## Tokens and the specification

A *token* is a kind of word of a language, such as `IDENT` or `LE`; a *lexeme* is one occurrence of it in
the input, such as `fib` or `<=`; a *pattern* is the regular expression that says which lexemes a token
has. A specification lists the patterns as rules, in priority order, and marks some rules as *skip*: white
space and comments are matched like any token and then dropped.

```text
skip  SPACE   [\ \t\r\n]+
token IF      if
token IDENT   [a-z]+
token LE      <=
token LT      <
```

Two questions decide how an input splits into tokens, and the rest of this note is how an automaton
answers them:

1. **How long is the next token?** As long as possible: `iffy` is one `IDENT`, and `<=` is one `LE`, never
   `LT` followed by `=`. This is the rule of the *longest match*, also called *maximal munch*.
2. **Which rule, when several match the longest prefix?** The one written first: `if` matches both `IF` and
   `IDENT`, and `IF` wins because it comes before.

## One automaton for all the rules

The lexer needs a single automaton that, after reading a prefix, knows which rules match it. Each rule
$i$ with expression $r_i$ gets an ε-NFA $N_i$ by Thompson's construction, and every accepting state of
$N_i$ gets a *tag*, the number $i$. The union of the $N_i$, under a new start state with ε-moves to each of
them, accepts $L(r_1) \cup \dots \cup L(r_n)$ and still knows, through its tags, which rule accepted.

### How it works

```text
for each rule i:
    N_i := Thompson(r_i); tag the accepting state of N_i with i
N := a new start state with an ε-move to the start of each N_i
D := subset construction of N
    a DFA state S accepts when some state of S accepts,
    and its tag is min { tag(q) | q ∈ S accepting }      # the rule written first
M := minimisation of D, starting from the partition by (accepting, tag)
```

The minimum in the subset construction is the priority rule: a DFA state stands for every NFA state the
prefix can reach, so if two rules accept the prefix, both their states are in the set, and the smaller
number wins. Minimisation must not undo this: its first partition separates states by tag as well as by
acceptance, so two states that accept for different rules are never merged, even when they accept the same
continuations.

### Worked example

Take two rules over lower-case letters, `IF` = $if$ and `IDENT` = $[a\text{-}z]^+$. After the subset
construction and minimisation the DFA has four states:

```mermaid
flowchart LR
    start(( )) --> q0((q0))
    q0 -- "a-h j-z" --> q1(((q1 IDENT)))
    q0 -- i --> q2(((q2 IDENT)))
    q2 -- f --> q3(((q3 IF)))
    q2 -- "a-e g-z" --> q1
    q3 -- "a-z" --> q1
    q1 -- "a-z" --> q1
```

- After $i$ the set holds the second state of `IF` and the accepting state of `IDENT`: only `IDENT` accepts.
- After $if$ the set holds the accepting states of both rules, tags 0 and 1, so the state takes tag 0: `IF`.
- After $iff$, or any word that is no prefix of $if$, only `IDENT` is left.

$q_1$ and $q_2$ both accept `IDENT`, but $f$ leads $q_2$ to an `IF` state and $q_1$ to an `IDENT` state,
so minimisation keeps them apart. Save the two rules in a file and run `lexgen table` on it to see this
table.

### Cost

Thompson's construction gives at most two states per symbol and operator of each expression, so the
ε-NFA has $O(m)$ states for specifications of total length $m$. The subset construction can in principle
build $2^{O(m)}$ states; specifications of programming languages stay far from that, because most prefixes
belong to one or two rules. For Tatu, the language of the compiler track, the numbers are:

| automaton | states |
|---|---|
| ε-NFA, the union of 35 Thompson automata | 177 |
| DFA by the subset construction | 72 |
| minimal DFA | 67 |

### In the code

`Compile` in [build.go](../lexer-generator/build.go) calls `automata.Thompson(...).SetTag(i)` for each rule,
then `automata.Union`, `automata.Determinize` and `automata.Minimize`; the smallest tag is taken in
`determinize` and the partition by tag in `refine`, both in the automata package.

## The longest match and the scanning loop

The DFA answers "which rule matches this prefix?", but a lexer must also choose the prefix. It runs the DFA
from the current position for as long as there is a move, remembering the last time it was in an
accepting state; when the DFA gets stuck, or the input ends, it goes back to that last accepting position.

### How it works

```text
next token from position p:
    state := q0; last_rule := none; last_end := p
    i := p
    while i < len(input) and δ(state, input[i]) is defined:
        state := δ(state, input[i]); i := i + 1
        if state accepts for rule r: last_rule := r; last_end := i
    if last_rule = none: report a lexical error at p and skip one character
    else: the token is input[p : last_end] of rule last_rule; the next one starts at last_end
```

The characters between `last_end` and `i` were read for nothing: the scanner hoped that a longer token was
on its way, and it was not.

### Worked example

On planet Zorg (`examples/zorg.lex`) `zorp` is a keyword, a `NAME` is $z[a\text{-}z]^+$, and the input is
`zorpy zo`:

```text
$ lexgen tokens --trace examples/zorg.lex --text 'zorpy zo'
  1:1  NAME   zorpy
      q0 ─z→ q5 ─o→ q8 NAME ─r→ q9 NAME ─p→ q10 ZORP ─y→ q7 NAME ─\s→ ✘
  1:6  SPACE  " "
      q0 ─\s→ q1 SPACE ─z→ ✘
  1:7  NAME   zo
      q0 ─z→ q5 ─o→ q8 NAME end of input
```

The DFA passes through `ZORP` after $zorp$ and does not stop there: $y$ still has a move, to a `NAME` state,
and only the blank has none. The last accepting state is the one after $y$, so the token is `zorpy`.

When the DFA goes past the last accepting state, the scanner goes back. In Tatu `/*` opens a comment; on
`/*x` there is no closing `*/`:

```text
$ lexgen tokens --trace examples/tatu.lex --text '/*x'
  1:1  SLASH  /
      q0 ─/→ q11 SLASH ─*→ q31 ─x→ q31 end of input
      went 2 characters past the last accepting state, and back to /
```

### Cost

Each step of the loop is one table look-up, but the characters read past the last accepting state are
read again by the next token. With the rules $a$ and $`a^*b`$ and the input $a^n$, each token reads to the
end of the input hoping for a $b$, and goes back to a single $a$:

$$
\sum_{k=1}^{n} k = \frac{n(n+1)}{2} \in \Theta(n^2)
$$

Specifications of programming languages rarely do this, since their tokens decide early. Reps showed how
to tokenise with the longest match in linear time by remembering, for each position and state, that a
failed run from there need not be tried again.

### In the code

`(*Scanner).Next` in [scanner.go](../lexer-generator/scanner.go), and the same loop in the generated file
[tatu/lexer.go](../lexer-generator/tatu/lexer.go). With `Trace` set, the scanner records each move in
`Steps`, which is what `--trace` prints.

## Character classes

A table with one column per character is mostly repeated columns: in the minimal DFA of Zorg, every state
treats $a$ and $q$ alike. Two characters fall in the same *class* when every state moves on them to the same
state, or has no move on either; the table then needs one column per class.

### How it works

```text
for each character a of the alphabet:
    column(a) := (δ(q0, a), δ(q1, a), …, δ(qk, a))       # with "none" for a missing move
classes := the distinct columns; class(a) := the index of column(a)
table[q][c] := the entry of class c in row q
```

The scanner looks up the class of a character first, in an array for ASCII and a sorted list of ranges for
the rest, and then the table.

### Worked example

Zorg has seven rules and 11 states. Its alphabet has 99 symbols: the printable ASCII characters, tab,
newline, carriage return and *other*, the symbol that stands for every character no rule names. They fall
into 10 classes:

```text
$ lexgen table examples/zorg.lex
  c0     \t \n \r \s
  c1     !-) ,-/ 2-` {-~ other
  c2     *
  c3     +
  c4     0 1
  c5     a-n q s-y
  c6     o
  c7     p
  c8     r
  c9     z
```

$o$, $p$, $r$ and $z$ each have a class of their own because of the keyword `zorp`; the other letters only
ever continue a `NAME`. The table shrinks from $11 \times 99 = 1089$ cells to $11 \times 10 = 110$. For
Tatu, from $67 \times 99 = 6633$ to $67 \times 38 = 2546$.

### In the code

`buildTable` in [build.go](../lexer-generator/build.go) groups the columns, and `(*Table).Class` finds the
class of a character.

## Lexical errors and rules that never win

When the loop ends without passing through an accepting state, no rule matches any prefix of the input
from there. The lexer reports the position, by line and column, and *recovers* by skipping one character
and starting again; one stray `@` then costs one error, not the rest of the file. A smarter recovery is
possible, such as skipping to the next blank, but skipping one character is what the scanners here do.

Two mistakes in a specification can be found before any input is scanned:

- **A rule that matches the empty word**, such as `[0-9]*`. The longest match would accept zero characters
  and the scanner would never move; the generator refuses such a rule.
- **A rule that never wins**: when the rules written before it match every word it matches, no state of
  the DFA carries its tag. `IF` after `IDENT = [a-z]+` is the usual case. To name the rule that hides it,
  the generator checks $L(r_i) \subseteq L(r_j)$ for each earlier rule $j$, by asking whether the DFA of
  $L(r_i) \setminus L(r_j)$, built with the product construction, accepts any word.

```text
$ lexgen check examples/shadowed.lex
examples/shadowed.lex:8: warning: the rule IF never wins: IDENT, on line 7, matches every word it matches; put IF first
```

## From a table to code

The DFA and the loop can be shipped in three ways, and the generator does all three:

| form | what it is | in this repository |
|---|---|---|
| a table read at run time | the program builds or loads the table and an interpreter runs it | `lexgen.Compile` and `(*Lexer).Scanner`; `lexgen json` for other languages |
| generated source code | the table as constants next to a copy of the loop, compiled with the program | `lexgen go`, as in the package `tatu` |
| a lexer written by hand | a switch on the next character, with the longest match done by hand | `internal/handwritten`, for comparison |

A generated table-driven lexer and a careful hand-written one run at about the same speed: both do a few
operations per character. A general regular-expression engine trying each rule at each position is much
slower, because it does again for every rule what the DFA does once. The README of the generator gives
the measurements.

## Common mistakes

- **Rules in the wrong order.** A general rule before a specific one hides it: put keywords before
  `IDENT`. `lexgen check` warns about it.
- **Stopping at the first accepting state.** That splits `<=` into `<` and `=`, and `iffy` into `if` and
  `fy`. The scanner must go on while there is a move and then go back.
- **Merging states of different rules in minimisation.** Starting the refinement from accepting against
  rejecting states alone makes `IF` and `IDENT` states one state; the first partition must split by rule.
- **A rule that matches the empty word.** `[0-9]*` instead of `[0-9]+` makes the scanner loop.
- **A comment pattern that is too greedy.** `/\*.*\*/` takes everything from the first `/*` to the last
  `*/` of the file. The pattern of Tatu, `/\*([^*]|\*+[^*/])*\*+/`, stops at the first `*/`.

## Check yourself

1. Why does the DFA state reached after $if$ accept for `IF` and not for `IDENT`, when both rules match?
   What would change if `IDENT` came first? Check with `lexgen check`.
2. Write a specification with the rules $a$ and $`a^*b`$, and count the characters the scanner reads on
   $aaaa$ with `lexgen tokens --trace`. Compare with the formula of the cost.
3. Add `token ARROW ->` to Tatu. How many character classes does the table gain, and why? Check with
   `lexgen stats`.
4. In the café of `examples/cafe.lex`, why is `espressos` one `WORD` and not a `DRINK` followed by a
   `WORD`?
5. Why does a lexer report one error for `$` but would need a different recovery for an unclosed string
   literal?

## References

- AHO, A. V.; LAM, M. S.; SETHI, R.; ULLMAN, J. D. *Compiladores: princípios, técnicas e ferramentas*. 2.
  ed. Pearson Addison Wesley, 2008. Chapter 3, on lexical analysis: tokens, the longest match, and lexer
  generators built from regular expressions and automata.
- MENEZES, P. B. *Linguagens formais e autômatos*. 5. ed. Bookman, 2008. Finite automata and regular
  expressions, which the generator puts together.
- THOMPSON, K. Programming Techniques: Regular expression search algorithm. *Communications of the ACM*,
  11(6), 1968. DOI 10.1145/363347.363387. The construction from expressions to automata.
- REPS, T. "Maximal-munch" tokenization in linear time. *ACM Transactions on Programming Languages and
  Systems*, 20(2), 1998. DOI 10.1145/276393.276394. The longest match without the quadratic worst case.

The full list is in the [theory of computation references](../../docs/references/theory-of-computation.md).
