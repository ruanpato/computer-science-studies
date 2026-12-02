**English** · [Português](README.pt-BR.md)

# Compiler front end: lexer and SLR parser

The front end of the compiler of this repository: it reads Tatu programs with the lexer that the
[lexical analyser generator](../../theory-of-computation/lexer-generator/README.md) wrote, and parses them
bottom-up with an SLR(1) table into a parse tree and an abstract syntax tree. The table comes from any
grammar file: the command `slr` prints its FIRST and FOLLOW sets, its LR(0) item sets, its table and its
conflicts, so that the textbook constructions can be followed on small grammars and then seen at work on a
real one.

| | |
|---|---|
| Area | [Compilers](../README.md) |
| Language and tools | Go 1.27, standard library only; the Tatu lexer from `theory-of-computation/lexer-generator` |
| Runs in | `go` |

The work is in Go, like the automata toolkit and the lexer generator, so that it imports the generated
lexer of Tatu as a package and the next stages of the compiler import it in turn.

## What it asks

The first stage of a compiler for a small language: the lexer comes from the generator built before, and a
bottom-up parser is built from the grammar of the language with the SLR method.

- Write the grammar of the language in a text file.
- Compute FIRST and FOLLOW.
- Build the canonical collection of LR(0) item sets with closure and goto, and print it.
- Build the SLR action and goto tables, and report each shift/reduce and reduce/reduce conflict with the
  items that cause it.
- Parse with the table, taking tokens from the generated lexer, and build a syntax tree.
- Report syntax errors with the line, the column and the tokens that were expected.
- Show one full run: the grammar, the item sets, the table and the parse of a short program.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run compilers/front-end test     # gofmt, go vet and every test
./run compilers/front-end demo     # a tour of every command, without input
./run compilers/front-end run check examples/tatu.grammar                          # the grammar of Tatu is SLR(1)
./run compilers/front-end run parse examples/tatu.grammar examples/burrows.tatu    # a program, as a tree
./run compilers/front-end shell    # open a shell in the same image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments.

### Natively

The module needs the lexer generator next to it, as in this repository: its `go.mod` points to
`../../theory-of-computation/lexer-generator`.

| System | Requirements | Build and run |
|---|---|---|
| Linux | Go 1.27 or newer | `cd compilers/front-end && go test ./... && go run ./cmd/slr demo` |
| macOS | Go 1.27 or newer (`brew install go`) | `cd compilers/front-end && go test ./... && go run ./cmd/slr demo` |
| Windows | Go 1.27 or newer (`winget install GoLang.Go`) | `cd compilers\front-end; go test ./...; go run ./cmd/slr demo` |

### Commands

```text
check GRAMMAR          build the SLR(1) table and explain its conflicts (exit status 1 if any)
grammar GRAMMAR        the numbered productions, the terminals and the non-terminals
sets GRAMMAR           which non-terminals derive ε, and FIRST and FOLLOW of each
items GRAMMAR          the canonical collection of LR(0) item sets, with goto (--lr1: LR(1) items)
table GRAMMAR          the action and goto table; conflicts in red
compare GRAMMAR        states, conflicts and cells of the LR(0), SLR(1), LALR(1) and LR(1) tables
dot GRAMMAR            the LR(0) automaton for Graphviz
parse GRAMMAR FILE...  the abstract syntax tree (--cst: the parse tree; --positions; --trace)
--method M             for check, table and parse: slr (the default), lalr, lr1 or lr0
```

Errors exit with status 1 (a rejected input, or conflicts in `check`) or 2 (a bad command line or grammar),
and say what to do next. Colours turn off with `--no-color` or the `NO_COLOR` variable.

## The grammar file

```text
# The arithmetic of the armadillo: sums and products of ids, with parentheses.
E -> E "+" T    @Add
   | T
T -> T "*" F    @Mul
   | F
F -> "(" E ")"
   | id
```

- A symbol on the left of a rule is a non-terminal; every other symbol is a terminal. A quoted terminal is
  a literal; a bare one is a token kind of the lexer, such as `IDENT`, or a word, such as `id`.
- `|` separates alternatives, on the same line or at the start of the next; `ε` (or `%empty`) is the empty
  alternative; `#` starts a comment.
- `@Name` names the node that the production builds in the abstract syntax tree.
- `%start name` picks the start symbol (by default, the left side of the first rule); `%list a b` marks
  non-terminals whose nodes are spliced into their parent; `%lexer tatu` reads the input with the Tatu
  lexer. Without `%lexer`, the input is read as the terminals the grammar names, separated by spaces where
  they would run together.

Mistakes are reported with the line and the column, as in `bad.grammar:1:15: error: an empty alternative;
write ε (or %empty) to mean the empty string`. A non-terminal that derives no string of terminals is an
error; one that the start symbol never reaches is a warning.

The [context-free grammar toolkit](../../theory-of-computation/context-free-grammars/README.md) reads the same
files: it removes left recursion, converts to Chomsky normal form and looks for ambiguous words.

## The grammar of Tatu

[examples/tatu.grammar](examples/tatu.grammar) is the grammar of Tatu, the language of the compiler track;
its tokens are those of [tatu.lex](../../theory-of-computation/lexer-generator/examples/tatu.lex). A
program is a list of functions and global variables, each global with its initial value. Statements are
local declarations, with or without a value, assignments, calls, `if` with `else` and `else if`, `while`,
`return` and blocks; the bodies of `if`, `else` and `while` are always blocks, so an `else` never dangles.
Only calls and assignments are statements: `burrows + 1;` is a syntax error. Expressions have seven levels,
from `||`, `&&`, `==` and `!=`, the comparisons, `+` and `-`, `*`, `/` and `%`, to the unary `!` and `-`; the
binary operators group to the left, and the comparisons do not chain. The grammar has 60 productions
(with the augmented one), 33 terminals and 21 non-terminals; its LR(0) automaton has 111 states, and its
SLR(1) table has no conflicts.

```text
// The armadillo's first burrow: two rooms, and three more on each of four levels.
int main() {
    int rooms = 2 + 3 * 4;
    return rooms;
}
```

## Using the parser from another work

The package [tatu](tatu/) parses a program in one call; the [semantic analysis](../semantic-analysis/README.md) builds on
it. Another Go module of the repository imports it with two `replace` lines in its `go.mod`, and
`go mod tidy` adds the rest:

```text
replace github.com/ruanpato/computer-science-studies/compilers/front-end => ../front-end
replace github.com/ruanpato/computer-science-studies/theory-of-computation/lexer-generator => ../../theory-of-computation/lexer-generator
```

```go
r, err := tatu.Parse(src) // a tatu.LexicalErrors or a *parser.SyntaxError, with line and column
if err != nil {
	return err
}
// r.Tree is the parse tree: each inner node has Prod, the index of its production in
// r.Grammar.Productions, and one child per symbol of its right side, which is what a translation
// scheme attaches its semantic rules to.
// r.AST is the abstract tree: Program, Function, Global, Param, Block, Local, Assign, If, While,
// Return, Call and the operators Or ... Neg, with IDENT, NUMBER, TRUE, FALSE, INT, BOOL and VOID
// tokens at the leaves. Each node has the position of its operator, keyword or name.
fmt.Print(parser.DrawAST(r.AST, parser.ASTLabel))
```

`r.Tree` is the parse tree: each inner node has `Prod`, the index of its production, and one child per
symbol of its right side, which is where a translation scheme attaches its semantic rules. `r.AST` is the
abstract tree, with the position of the operator, keyword or name of each node. The packages
[grammar](grammar/), [lr](lr/) and [parser](parser/) work for any grammar.

## A full run

The textbook grammar of sums and products, from the file to the tree.

```text
$ slr grammar examples/expr.grammar
examples/expr.grammar: 7 productions, 6 terminals, 4 non-terminals

    0  E' → E
    1  E → E "+" T    @Add
    2  E → T
    3  T → T "*" F    @Mul
    4  T → F
    5  F → "(" E ")"
    6  F → id

  terminals      "+" "*" "(" ")" id $
  non-terminals  E' E T F

$ slr sets examples/expr.grammar
  non-terminal  nullable  FIRST        FOLLOW
  ─────────────────────────────────────────────────────────
  E             no        { "(", id }  { "+", ")", $ }
  T             no        { "(", id }  { "+", "*", ")", $ }
  F             no        { "(", id }  { "+", "*", ")", $ }

$ slr items examples/expr.grammar
I0
  E' → · E
  E → · E "+" T
  E → · T
  T → · T "*" F
  T → · F
  F → · "(" E ")"
  F → · id
  goto: E → I1, T → I2, F → I3, "(" → I4, id → I5

I1
  E' → E ·
  E → E · "+" T
  goto: "+" → I6

I2
  E → T ·
  T → T · "*" F
  goto: "*" → I7

I3
  T → F ·

I4
  F → "(" · E ")"
  E → · E "+" T
  E → · T
  T → · T "*" F
  T → · F
  F → · "(" E ")"
  F → · id
  goto: E → I8, T → I2, F → I3, "(" → I4, id → I5

I5
  F → id ·

I6
  E → E "+" · T
  T → · T "*" F
  T → · F
  F → · "(" E ")"
  F → · id
  goto: T → I9, F → I3, "(" → I4, id → I5

I7
  T → T "*" · F
  F → · "(" E ")"
  F → · id
  goto: F → I10, "(" → I4, id → I5

I8
  F → "(" E · ")"
  E → E · "+" T
  goto: ")" → I11, "+" → I6

I9
  E → E "+" T ·
  T → T · "*" F
  goto: "*" → I7

I10
  T → T "*" F ·

I11
  F → "(" E ")" ·

12 states, 34 items, 16 of them in kernels

$ slr table examples/expr.grammar
SLR(1) table: action on the left, goto on the right; sN shifts and goes to state N, rN reduces by production N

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

12 states, 36 action cells and 9 goto cells filled, 0 conflicts

$ slr parse --trace examples/expr.grammar --text 'id * ( id + id )'
  step  stack                       input               action
  ────────────────────────────────────────────────────────────────────────────────
  1     0                           id * ( id + id ) $  shift id, go to 5
  2     0 id 5                      * ( id + id ) $     reduce by 6: F → id
  3     0 F 3                       * ( id + id ) $     reduce by 4: T → F
  4     0 T 2                       * ( id + id ) $     shift *, go to 7
  5     0 T 2 * 7                   ( id + id ) $       shift (, go to 4
  6     0 T 2 * 7 ( 4               id + id ) $         shift id, go to 5
  7     0 T 2 * 7 ( 4 id 5          + id ) $            reduce by 6: F → id
  8     0 T 2 * 7 ( 4 F 3           + id ) $            reduce by 4: T → F
  9     0 T 2 * 7 ( 4 T 2           + id ) $            reduce by 2: E → T
  10    0 T 2 * 7 ( 4 E 8           + id ) $            shift +, go to 6
  11    0 T 2 * 7 ( 4 E 8 + 6       id ) $              shift id, go to 5
  12    0 T 2 * 7 ( 4 E 8 + 6 id 5  ) $                 reduce by 6: F → id
  13    0 T 2 * 7 ( 4 E 8 + 6 F 3   ) $                 reduce by 4: T → F
  14    0 T 2 * 7 ( 4 E 8 + 6 T 9   ) $                 reduce by 1: E → E "+" T
  15    0 T 2 * 7 ( 4 E 8           ) $                 shift ), go to 11
  16    0 T 2 * 7 ( 4 E 8 ) 11      $                   reduce by 5: F → "(" E ")"
  17    0 T 2 * 7 F 10              $                   reduce by 3: T → T "*" F
  18    0 T 2                       $                   reduce by 2: E → T
  19    0 E 1                       $                   accept

Mul
├── id
└── Add
    ├── id
    └── id
```

Then Tatu: the grammar, a program and a mistake.

```text
$ slr check examples/tatu.grammar
✔ examples/tatu.grammar: 60 productions, 33 terminals, 21 non-terminals; LR(0) automaton of 111 states; SLR(1) table with no conflicts

$ slr parse --positions examples/tatu.grammar examples/first-burrow.tatu
Program  2:1
└── Function  2:5
    ├── INT int  2:1
    ├── IDENT main  2:5
    └── Block  2:12
        ├── Local  3:9
        │   ├── INT int  3:5
        │   ├── IDENT rooms  3:9
        │   └── Add  3:19
        │       ├── NUMBER 2  3:17
        │       └── Mul  3:23
        │           ├── NUMBER 3  3:21
        │           └── NUMBER 4  3:25
        └── Return  4:5
            └── IDENT rooms  4:12

$ slr parse examples/tatu.grammar --text 'bool cozy = 1 < 2 < 3;'
text:1:19: syntax error: unexpected "<"; expected ";", "||", "&&", "==", "!=", "+", "-", "*", "/" or "%"
  bool cozy = 1 < 2 < 3;
                    ^
```

`slr items examples/tatu.grammar` and `slr table examples/tatu.grammar` print the 111 states and the full
table of Tatu.

## Concepts

- **FIRST and FOLLOW.** The terminals that can begin what a symbol derives, and those that can come after a
  non-terminal; both are fixed points of equations over the productions, computed by iterating until
  nothing changes.
- **LR(0) items and the canonical collection.** An item is a production with a dot; closure adds the
  productions of the non-terminal after a dot, goto moves the dot. The sets of items are the states of a DFA
  that recognises the stacks a correct parse can have.
- **The SLR(1) table.** Shift on the gotos over terminals, reduce by $A \to \alpha$ on the terminals of
  $\mathrm{FOLLOW}(A)$, accept on $`\$`$. Parsing takes time linear in the number of tokens.
- **Conflicts.** Two actions in one cell: a shift/reduce or a reduce/reduce conflict. Some come from
  ambiguity (the dangling else), others from FOLLOW being too coarse, which LALR(1) and canonical LR(1)
  lookaheads fix.

The full explanation is in [Bottom-up parsing: LR(0) items and SLR tables](../notes/bottom-up-parsing.md).

## Tests

- **Sets by hand** ([grammar/grammar_test.go](grammar/grammar_test.go)): FIRST, FOLLOW and nullable of the
  expressions without left recursion; the numbering of symbols and productions; each mistake in a grammar
  file with its line, column and message.
- **Item sets and tables by hand** ([lr/lr_test.go](lr/lr_test.go)): the twelve kernels and two closures
  of the expression grammar, its gotos, its SLR(1) table cell by cell and its two LR(0) conflicts; the
  dangling else; the pointer grammar, SLR(1) against LALR(1); the 10 LR(1) and 7 LALR(1) states of
  $`S \to C\,C`$, $`C \to c\,C \mid d`$; a reduce/reduce conflict; the Graphviz output.
- **Parser** ([parser/parser_test.go](parser/parser_test.go)): the moves on `id * id + id` as the books
  list them, the parse tree and the abstract tree, the expected tokens of syntax errors. Two properties: 300
  random sentences derived from the grammar parse back to the same tokens, and every input with one token
  removed is either accepted or rejected with a position.
- **Tatu** ([tatu/tatu_test.go](tatu/tatu_test.go)): golden abstract trees, with positions, of the valid
  programs in [tatu/testdata/valid](tatu/testdata/valid/) and of the examples; golden messages of eleven
  invalid programs in [tatu/testdata/invalid](tatu/testdata/invalid/); the programs of the lexer generator.
  A comparison test writes 500 random expressions with the fewest parentheses and checks that they parse
  back into the trees they came from, which covers every level of precedence and the grouping.
- **Command** ([internal/cli/cli_test.go](internal/cli/cli_test.go)): colours and `NO_COLOR`, the messages
  and exit status of mistakes, the caret under a grammar error, several files at once, and the other
  methods. `TestDemo` plays the demonstration, which is the end-to-end run: each step fails when its
  output is not what it describes.

```sh
./run compilers/front-end test
```

When a change to the trees or messages is meant, `go test ./tatu -update` writes the expected files
again, and `git diff` shows what changed.

## Limitations

- The parser stops at the first syntax error: there is no recovery, so a program with three mistakes shows
  one. Lexical errors are all reported, and then the parser does not run.
- Conflicts are settled only by the default rules (shift before reduce, the production written first);
  there are no precedence declarations such as `%left`, so an expression grammar gives each level of
  precedence its own non-terminal, as Tatu's does.
- The LALR(1) table is built by merging the canonical LR(1) states, which costs the time and memory of the
  LR(1) collection; the method of DeRemer and Pennello, which avoids it, is not implemented.
- The parse checks only the syntax: `void burrows = true;` and a call to a function that does not exist
  are accepted, and are left to the semantic analysis.
- Tatu has no strings, arrays or `for` loops, and its comparisons do not chain.
- Without `%lexer`, the word lexer takes the longest terminal name at each place, so `idx` is `id` and then
  an error: write the terminals apart.
- A `%list` is spliced into whichever parent builds a node, so a list that reaches a list of the same kind
  through an unlabelled production is flattened into it; label such productions.

## Beyond the assignment

- **LALR(1) and canonical LR(1).** `slr compare` builds the four tables of a grammar and counts states,
  conflicts and cells; `--method lalr|lr1|lr0` checks, prints and parses with any of them, and `items --lr1`
  prints the LR(1) collection with its lookaheads. For Tatu:

  | method | states | shift/reduce | reduce/reduce | action cells |
  |---|---|---|---|---|
  | LR(0) | 111 | 36 | 0 | 2173 |
  | SLR(1) | 111 | 0 | 0 | 786 |
  | LALR(1) | 111 | 0 | 0 | 786 |
  | LR(1) | 306 | 0 | 0 | 2475 |

- **Exact expected tokens.** The expected tokens are worked out by replaying, for each terminal, the
  reductions the table makes from the stack as it was when the token was read, so SLR's early reductions do
  not shrink or pad the list: try `slr parse examples/expr.grammar --text 'id id'`.
- **A trace of the stack.** `parse --trace` shows the states and symbols on the stack, the input left and
  the action of each move.
- **The abstract syntax tree.** Labels and lists in the grammar turn the parse tree into a tree with one
  node per construct, each with the position of its operator, keyword or name.
- **Graphviz.** `slr dot examples/expr.grammar | dot -Tsvg > expr.svg` draws the LR(0) automaton, with the
  kernel of each state above a line and the states that reduce in double boxes.
- **A demonstration.** `./run compilers/front-end demo` plays nineteen steps, from the textbook grammar to
  the conflicts and to Tatu, without input.

## References

- AHO, A. V.; LAM, M. S.; SETHI, R.; ULLMAN, J. D. Compiladores: princípios, técnicas e ferramentas. 2. ed.
  Pearson Addison Wesley, 2008. See [compilers references](../../docs/references/compilers.md).
- KNUTH, D. E. On the translation of languages from left to right. Information and Control, 8(6), 1965.
- DEREMER, F. L. Simple LR(k) grammars. Communications of the ACM, 14(7), 1971.
- DEREMER, F.; PENNELLO, T. Efficient Computation of LALR(1) Look-Ahead Sets. ACM TOPLAS, 4(4), 1982.
