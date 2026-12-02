**English** · [Português](README.pt-BR.md)

# Context-free grammar toolkit

A Go package and a command-line tool, `cfg`, for context-free grammars and pushdown automata. It removes
left recursion, converts a grammar to Chomsky normal form, decides whether a grammar generates a word with
the algorithm of Cocke, Younger and Kasami (CYK) and shows the table and a parse tree, and runs pushdown
automata that accept by final state or by empty stack. Every transformation can print its steps, so that
each one can be followed on a small grammar.

| | |
|---|---|
| Area | [Theory of computation](../README.md) |
| Language and tools | Go 1.27, standard library only; the grammar reader of `compilers/front-end`; `gofmt`, `go vet`, `go test` |
| Runs in | `go` |

The work is in Go, like the [finite automata toolkit](../automata/README.md) before it in the area. That
also lets it import the package that reads grammars in the
[compiler's front end](../../compilers/front-end/README.md), so the two works share one file format.

## What it asks

Build tools that take a context-free grammar from a text file and work on it, and a simulator for the
automata that recognise the same languages.

- a text format for grammars, loaded into a type of the program;
- the removal of left recursion, direct and indirect;
- the conversion to Chomsky normal form, with its stages: ε-productions, unit productions, and right sides
  that are long or mix terminals and non-terminals;
- the CYK membership algorithm, which prints its table and one parse tree of an accepted word;
- a simulator of pushdown automata that accept by final state and by empty stack;
- sample grammars and automata for balanced parentheses, palindromes and arithmetic expressions;
- an explanation of each transformation with a worked case.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run theory-of-computation/context-free-grammars test                                          # gofmt, go vet and every test
./run theory-of-computation/context-free-grammars demo                                          # the scripted tour, without input
./run theory-of-computation/context-free-grammars run help                                      # the commands of cfg
./run theory-of-computation/context-free-grammars run unleft --trace examples/gossip.grammar    # remove left recursion, step by step
./run theory-of-computation/context-free-grammars run cyk examples/arithmetic.grammar 'x+x*x'   # the CYK table and a tree
./run theory-of-computation/context-free-grammars run run --trace examples/palindromes.pda arara
./run theory-of-computation/context-free-grammars shell                                         # a shell in the go image
```

After `run`, the first word is the command of `cfg`; paths are relative to this folder. On Windows
PowerShell, use `.\run.ps1` with the same arguments.

### Natively

The module needs three others of this repository next to it, as they are here: its `go.mod` points to
`../../compilers/front-end`, `../lexer-generator` and `../automata`. With Go 1.27 or newer, from this
folder:

| System | Requirements | Build and run |
|---|---|---|
| Linux | Go from [go.dev/dl](https://go.dev/dl/) or the package manager | `go test ./...`, `go run ./cmd/cfg demo`, `go build -o build/cfg ./cmd/cfg` |
| macOS | Go from go.dev/dl or Homebrew (`brew install go`) | the Linux commands |
| Windows | Go from go.dev/dl or `winget install GoLang.Go` | `go test ./...`, `go run ./cmd/cfg demo`, `go build -o build\cfg.exe ./cmd/cfg` |

The commands were checked inside the container, and not natively on any system. `dot -Tsvg`, to draw the
output of `cfg dot` and `cfg tree --dot`, comes from [Graphviz](https://graphviz.org/), which the container
does not have.

### Commands

```text
info FILE               symbols, ε, left recursion, normal form; or the states and moves of an automaton
words FILE              every word of up to 6 terminals (--max N changes that)
ambiguous GRAMMAR       look for a word with two parse trees, up to 7 terminals (--max N)
equiv FILE FILE         look for a word that only one of them has, up to 7 terminals (--max N)
unleft GRAMMAR          remove left recursion, direct, indirect and hidden (--trace)
cnf GRAMMAR             Chomsky normal form (--trace)
cyk GRAMMAR WORD...     the CYK table and a parse tree in the normal form (--brief: the verdict only)
tree GRAMMAR WORD...    the parse tree in the grammar as written (--derivation, --dot)
run AUTOMATON WORD...   accept or reject (--trace, --by final-state|empty-stack, --limit N)
topda GRAMMAR           an automaton with one state that accepts the language by empty stack
togrammar AUTOMATON     a grammar for the language, by the triple construction
toempty, tofinal, dot   for an automaton: the other way of accepting, and a drawing for Graphviz
```

A file whose name ends in `.pda` is an automaton; any other is a grammar. What `cfg` prints for a grammar or
an automaton is a file that it reads again, with a trace or without. `cyk`, `tree` and `run` exit with
status 1 when they reject a word; a mistake in the command line or in a file exits with status 2 and says
what to write instead. Colours turn off with `--no-color` or the `NO_COLOR` variable.

### Example

`cyk` on a sum and a product. Each cell holds the symbols that derive a part of the word: the column says
where the part begins, and the row how long it is.

```text
$ cfg cyk examples/arithmetic.grammar 'x+x*x'
  x+x*x  ✔ accepted

  length  x         +    x         *    x
  ──────────────────────────────────────────────
  1       E0 E T F  [+]  E0 E T F  [*]  E0 E T F
  2       ·         E.1  ·         T.1
  3       E0 E      ·    E0 E T
  4       ·         E.1
  5       E0 E

  The cell of the whole word has the start symbol, E0.

  E0
  ├── E
  │   └── x
  └── E.1
      ├── [+]
      │   └── "+"
      └── T
          ├── T
          │   └── x
          └── T.1
              ├── [*]
              │   └── "*"
              └── F
                  └── x
```

The macaws of Parque das Capivaras only say palindromes over `a` and `r`. Their automaton keeps the first
half of a word on the stack and guesses where the middle is:

```text
$ cfg run --trace examples/palindromes.pda arara araa
  arara  ✔ accepted  in 6 moves
      state   still to read  stack  move
      ────────────────────────────────────────────────────
      first   arara          Z
      first   rara           A Z    first a Z -> first A Z
      first   ara            R A Z  first r A -> first R A
      second  ra             R A Z  first a R -> second R
      second  a              A Z    second r R -> second ε
      second  ε              Z      second a A -> second ε
      done    ε              Z      second ε Z -> done Z
  araa   ✘ rejected  after 19 configurations; read at most 4 of 4 terminals
```

`./run theory-of-computation/context-free-grammars demo` plays a tour of eighteen steps through every
command.

## The files

### Grammars

The format is that of the [compiler's front end](../../compilers/front-end/README.md#the-grammar-file), read
by the same code:

```text
# The tunnels of the armadillo: ( digs one, ) fills it in, and none stays open. Each word has one tree.
S -> "(" S ")" S
   | ε
```

A symbol with a rule is a non-terminal, and any other is a terminal, in quotes or by name. So `cfg` reads
the grammars of the compiler, that of Tatu included, and `slr` reads what `cfg` writes. Two things of the
format are about the compiler's syntax tree and not about the language: the labels, such as `@Add`, and
`%list`. `cfg` reads them and does not write them back. A grammar with `%lexer tatu` reads its words with
the lexer of Tatu:

```text
$ cfg cyk --brief ../../compilers/front-end/examples/tatu.grammar --file ../../compilers/front-end/examples/burrows.tatu
  INT IDENT = NUMBER ; BOOL IDENT = TRUE ; INT IDENT … (202 terminals)  ✔ accepted
```

A word on the command line is written as its terminals, with or without blanks: `'x+x*x'`,
`'big espresso and foam'`. At each place the longest terminal wins. `''` is the empty word.

### Pushdown automata

The format follows the one of the [finite automata toolkit](../automata/README.md), with a stack:

```text
# The armadillo counts open tunnels on the stack: one O each.
mode    empty-stack      # or final-state, with a line such as: accept done
states  dig              # optional: the order of the states
start   dig
bottom  Z                # what is on the stack at the start
dig ( Z -> dig O Z       # state, input, top of the stack -> state, what replaces the top
dig ( O -> dig O O       # the first symbol after the state ends on the top
dig ) O -> dig ε         # nothing goes back
dig ε Z -> dig ε         # an ε-move reads nothing
```

Each move takes exactly one symbol from the stack.

| File | What it is |
|---|---|
| [arithmetic.grammar](examples/arithmetic.grammar) | sums and products of `x` with precedence; two left-recursive rules |
| [arithmetic-ambiguous.grammar](examples/arithmetic-ambiguous.grammar) | the same words with one rule, and many trees for each |
| [arithmetic.pda](examples/arithmetic.pda) | the same words again, by a deterministic automaton |
| [balanced.grammar](examples/balanced.grammar), [balanced.pda](examples/balanced.pda) | balanced parentheses, the tunnels of an armadillo |
| [balanced-ambiguous.grammar](examples/balanced-ambiguous.grammar) | the same tunnels with infinitely many trees for each word |
| [palindromes.grammar](examples/palindromes.grammar), [palindromes.pda](examples/palindromes.pda) | what the macaws say; the automaton has to guess the middle |
| [gossip.grammar](examples/gossip.grammar) | indirect left recursion, in the coffee queue |
| [orders.grammar](examples/orders.grammar) | an order at Café Quântico, with ε, a unit production and long right sides |

## Concepts

### Left recursion

A non-terminal that derives a string that begins with itself sends a top-down parser into an endless loop.
The direct case turns around:

$$
A \to A\alpha \mid \beta \qquad\leadsto\qquad A \to \beta A' \qquad A' \to \alpha A' \mid \varepsilon
$$

Both say: a $\beta$, and then any number of $\alpha$. On the arithmetic expressions, `cfg unleft` gives

```text
E  -> E "+" T            E  -> T E'
   | T                   E' -> "+" T E' | ε
T  -> T "*" F     ⇝      T  -> F T'
   | F                   T' -> "*" F T' | ε
F  -> "(" E ")" | x      F  -> "(" E ")" | x
```

Indirect recursion goes through other symbols: a rumour begins with a tale, and a tale with a rumour. The
symbols get an order, and each takes the alternatives of the earlier ones in the places where it begins with
them. What remains is direct:

```text
rumour -> tale "allegedly" | "psst"
tale   -> rumour "says" "who" | tale "and" | "apparently"

# tale → rumour … takes the alternatives of rumour
tale   -> tale "allegedly" "says" "who" | "psst" "says" "who" | tale "and" | "apparently"

# and turns around
tale   -> "psst" "says" "who" tale' | "apparently" tale'
tale'  -> "allegedly" "says" "who" tale' | "and" tale' | ε
```

A nullable symbol can hide the recursion: in $A \to B A x$ with $B \to b \mid \varepsilon$, $A$ is leftmost
once $B$ derives $\varepsilon$. So the ε-productions go first when the grammar is left-recursive and has
any, and so do the cycles of unit productions. A grammar without left recursion stays as it is.

### Chomsky normal form

Every production becomes $A \to BC$ or $A \to a$. The stages of `cfg cnf --trace examples/orders.grammar`,
where the size of a coffee is optional:

| Stage | What it does | In the example |
|---|---|---|
| START | a new start symbol, if the old one is in a right side | nothing: `order` is in none |
| TERM | each terminal `a` of a longer right side becomes `[a]` | `extras -> extras "and" extra` becomes `extras -> extras [and] extra`, with `[and] -> "and"` |
| BIN | right sides become chains of two symbols | `order -> size drink extras` becomes `order -> size order.1` and `order.1 -> drink extras` |
| DEL | each production gets copies without its nullable symbols, and ε goes | `size` is nullable: `order -> order.1` is new, and `size -> ε` goes |
| UNIT | each $A \to B$ becomes the alternatives of $B$ | `drink -> tea` becomes `drink -> "mate"` |

Symbols that derive no word or that nothing reaches are dropped at the beginning and whenever a stage leaves
one. BIN comes before DEL because a right side of $k$ nullable symbols has $2^k$ versions without them, and
one of two symbols has four at most.

**The empty word** needs care. When it is in the language, the start symbol keeps $S \to \varepsilon$; that
is why the start symbol must not be in any right side, or $\varepsilon$ would come back in the middle of a
word. `cfg cnf examples/palindromes.grammar` shows it: the new start symbol `P0` has ε, and `P` does not.

### CYK

In the normal form a symbol derives a word of two terminals or more only through some $A \to BC$, so a table
of the parts of the word, from the shortest to the whole, decides membership:

```math
T[i, \ell] = \{ A \mid A \to BC,\; B \in T[i, s],\; C \in T[i+s, \ell-s],\; 1 \leq s < \ell \}
```

It takes $O(n^3 \cdot |G|)$ time for a word of $n$ terminals. Each cell remembers the first production and
split found for each symbol, from which the tree is read. In the example above, `x+x` is an `E` and not a
`T`, so `*x` cannot follow it as a factor: that is the precedence of the grammar at work.

### Pushdown automata

A pushdown automaton is a finite automaton that can also see and replace the top of a stack. It accepts by
*final state* or by *empty stack*, always after the whole word. The simulator visits the configurations
(state, what is left to read, stack) breadth first, each one once, so it finds a shortest accepting
computation when there is one. When there is none, a stack that grows on ε-moves can make the search
endless. It then stops at a limit, and `cfg` turns the automaton into a grammar and lets CYK answer.

```mermaid
flowchart LR
    G[grammar] -- unleft --> L[without left recursion]
    G -- cnf --> C[Chomsky normal form]
    C -- cyk --> T[table and tree]
    G -- topda --> P[pushdown automaton]
    P -- togrammar --> G
    P -- run --> V[verdict and computation]
```

The full explanation, with the reason for each step, the conversions between grammars and automata and the
pumping lemma, is in [Context-free grammars and pushdown automata](../notes/context-free-grammars.md). The
next step after this work is a parser in linear time, in the
[compiler's front end](../../compilers/front-end/README.md).

What no grammar generates, such as as many `a` as `b` as `c`, is a job for a machine with a tape: the
[Turing machine simulator](../turing-machines/README.md) is the next work of the area.

## Using the package

```go
g, err := cfg.Parse("sums", `E -> E "+" x | x`) // the text of a grammar file
ll, steps := cfg.RemoveLeftRecursion(g)         // and the grammar after each step
cnf, steps := cfg.ToCNF(g)
cyk, err := cfg.NewCYK(cnf)
word, err := g.Tokenize("x+x")
table := cyk.Run(word) // table.Accepted(), table.Cell(0, 3), table.Tree()
cfg.NewChart(g, word).Trees() // one tree in the grammar as written, or two when the word is ambiguous

p, err := cfg.ParsePDA(text) // the text of a .pda file
p.Run(word, p.Mode, cfg.DefaultLimit).Verdict // Accepted, Rejected or Undecided
p.ToGrammar()
```

[doc.go](doc.go) has the overview and [example_test.go](example_test.go) has examples that run.

## Tests

```sh
./run theory-of-computation/context-free-grammars test
```

- **Unit tests** ([cfg_test.go](cfg_test.go), [pda_test.go](pda_test.go)): the formats and their errors,
  each transformation on a sample with a known result, the empty word in the normal form, cells of the CYK
  table, the Catalan numbers as counts of trees, the verdicts of the sample automata in both modes, and each
  sample automaton against the grammar of the same name.
- **Property tests** ([property_test.go](property_test.go)), on hundreds of random grammars and automata
  from fixed seeds, with ε, unit cycles, useless symbols and the empty language among them:
  - a grammar, its normal form, its version without left recursion and every stage in between have the same
    words of up to 5 terminals; the words come from a list that uses the productions as written and none of
    the transformations;
  - CYK agrees with brute-force derivation, which rewrites the leftmost non-terminal in every possible way,
    on every word of up to 4 terminals;
  - every tree uses productions of its grammar and reads its word, and the number of trees is the number of
    leftmost derivations;
  - a grammar, its automaton and the grammar that comes back have the same words, and so do an automaton and
    its versions by the other way of accepting.
- **Against the compiler's front end** ([frontend_test.go](frontend_test.go)): `unleft` turns `expr.grammar`
  into `expr-ll.grammar`, the version that the front end keeps by hand; CYK and the SLR(1) parser agree on
  all the strings of up to 5 terminals; and the search for ambiguity finds the dangling `else`.
- **End to end** ([internal/cli/cli_test.go](internal/cli/cli_test.go)): the scripted tour plays to the end,
  the output of each transformation is read back by the next command, Tatu programs are accepted and
  rejected, and mistakes say what to do.

A failing property test prints the seed and the grammar that broke it.

## Limitations

- `equiv` and `ambiguous` try the words up to a length and say so. No algorithm answers either question for
  every grammar.
- `words`, `equiv` and `ambiguous` list words, and their number grows exponentially: the grammar of Tatu has
  726 words of up to 7 terminals and 254,769 of up to 10.
- Removing left recursion can make a grammar grow exponentially. Nothing stops it on a large one, and there
  is no left factoring, so the result is not always LL(1).
- The triple construction writes one production for each choice of states, $|Q|^k$ for a move that puts $k$
  symbols on the stack.
- CYK takes cubic time: a Tatu program of 202 tokens takes a moment, and a large source file would take
  hours.
- A grammar that generates no word is an error in the file format. It can still come out of `togrammar`, as
  a comment.
- `cfg` reads files; it has no interactive mode.

## Beyond the assignment

- **From a grammar to an automaton and back:** `cfg topda examples/balanced.grammar` and
  `cfg togrammar examples/balanced.pda`; `toempty` and `tofinal` turn one way of accepting into the other.
- **An answer for every word:** when the search of an automaton passes its limit, CYK decides on the grammar
  of the automaton. Try `cfg topda examples/arithmetic.grammar > sums.pda` and `cfg run sums.pda 'x+'`.
- **Ambiguity with two trees:** `cfg ambiguous examples/arithmetic-ambiguous.grammar` finds the shortest
  ambiguous word and draws two trees of it; `cfg tree` counts the trees of any word, also when there are
  infinitely many.
- **Trees in the grammar as written:** `cfg tree --derivation` works without the normal form, and prints the
  leftmost derivation.
- **Comparison with a witness:** `cfg equiv A B` takes grammars and automata, and prints a shortest word
  that only one of them has.
- **Hidden left recursion:** `cfg info` names the cycle of each left-recursive symbol and says when a
  nullable symbol hides it.
- **Drawings:** `cfg tree --dot` and `cfg dot` write trees and automata for Graphviz.
- **The compiler's grammars:** `cfg cyk --brief --file` judges Tatu programs by the grammar of Tatu.
- **A scripted tour:** `./run theory-of-computation/context-free-grammars demo`, which stops with an error
  if a step does not show what it says.

## References

- MENEZES, P. B. Linguagens formais e autômatos. 5. ed. Bookman, 2008.
- DAVIS, M. D.; SIGAL, R.; WEYUKER, E. J. Computability, Complexity, and Languages. 2. ed. Academic Press, 1994.
- AHO, A. V.; LAM, M. S.; SETHI, R.; ULLMAN, J. D. Compiladores: princípios, técnicas e ferramentas. 2. ed.
  Pearson Addison Wesley, 2008.
- CHOMSKY, N. On certain formal properties of grammars. Information and Control, 2(2), 1959. DOI
  10.1016/S0019-9958(59)90362-6.
- YOUNGER, D. H. Recognition and parsing of context-free languages in time n³. Information and Control,
  10(2), 1967. DOI 10.1016/S0019-9958(67)80007-X.
- CANTOR, D. G. On the ambiguity problem of Backus systems. Journal of the ACM, 9(4), 1962. DOI
  10.1145/321138.321145.

See the [theory of computation references](../../docs/references/theory-of-computation.md).
