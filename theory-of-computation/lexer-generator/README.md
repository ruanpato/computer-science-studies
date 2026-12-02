**English** · [Português](README.pt-BR.md)

# Lexical analyser generator

A lexer generator in Go, `lexgen`, built on the [finite automata toolkit](../automata/README.md). It reads
a token specification, in which each rule names a token and gives a regular expression for it, builds one
minimal DFA for all the rules, and turns it into a lexical analyser: a table that the package runs, a Go
file with no dependencies, or JSON for a scanner in another language. It is the lexer of Tatu, the small
language that the [compiler](../../compilers/front-end/README.md) of this repository takes down to RISC-V.

| | |
|---|---|
| Area | [Theory of computation](../README.md) |
| Language and tools | Go 1.27, standard library only; `gofmt`, `go vet`, `go test` |
| Runs in | `go` |

The generator is in Go because the automata toolkit it reuses is, and so will be the compiler that takes
its output.

## What it asks

A generator that produces lexical analysers from regular expressions, used for the language of the
compiler.

- a file format for token specifications: names, regular expressions, priorities, and patterns that are
  skipped;
- one ε-NFA for all the expressions, turned into the minimal DFA, with each accepting state knowing its
  token;
- a scanning loop that takes the longest match and, on a tie, the rule of highest priority;
- lexical errors reported with line and column;
- the analyser written out as a table read at run time or as source code;
- the token specification of the small language of the compiler;
- a full run, from the specification to the token stream.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run theory-of-computation/lexer-generator test                                                  # gofmt, go vet and every test
./run theory-of-computation/lexer-generator demo                                                  # the scripted tour, without input
./run theory-of-computation/lexer-generator run help                                              # the commands of lexgen
./run theory-of-computation/lexer-generator run tokens examples/tatu.lex examples/fibonacci.tatu  # a Tatu program, as tokens
./run theory-of-computation/lexer-generator run stats examples/tatu.lex                           # automata and table sizes
./run theory-of-computation/lexer-generator shell                                                 # a shell in the go image
```

After `run`, the first word is the command of `lexgen`; paths are relative to this folder. On Windows
PowerShell, use `.\run.ps1` with the same arguments.

### Natively

With Go 1.27 or newer, from this folder:

| System | Requirements | Build and run |
|---|---|---|
| Linux | Go from [go.dev/dl](https://go.dev/dl/) or the package manager | `go test ./...`, `go run ./cmd/lexgen demo`, `go build -o build/lexgen ./cmd/lexgen` |
| macOS | Go from go.dev/dl or Homebrew (`brew install go`) | the Linux commands |
| Windows | Go from go.dev/dl or `winget install GoLang.Go` | `go test ./...`, `go run ./cmd/lexgen demo`, `go build -o build\lexgen.exe ./cmd/lexgen` |

The module needs the automata toolkit next to it, at `../automata`, as in this repository. The commands
were checked inside the container, and not natively on any system. `dot -Tsvg`, to draw the output of
`lexgen dot`, comes from [Graphviz](https://graphviz.org/), which the container does not have.

### Example

From the specification to the token stream. The armadillo of Tatu counts its burrows:

```text
$ lexgen check examples/tatu.lex
✔ examples/tatu.lex: 35 rules (3 skipped), 2 definitions; minimal DFA of 67 states over 38 character classes

$ lexgen tokens examples/tatu.lex examples/fibonacci.tatu
  at     token    text
  ────────────────────────
  2:1    INT      int
  2:5    IDENT    fib
  2:8    LPAREN   (
  2:9    INT      int
  2:13   IDENT    n
  2:14   RPAREN   )
  2:16   LBRACE   {
  3:5    IF       if
  …
  29:1   RBRACE   }
  30:1   EOF

130 tokens, no errors
```

The longest match and the priority of rules: `iffy` is one `IDENT`, `if` is `IF` because it comes before
`IDENT`, and `<=` is one token while `< =` is two.

```text
$ lexgen tokens examples/tatu.lex --text 'iffy if x<=y x< =y'
  at    token   text
  ──────────────────
  1:1   IDENT   iffy
  1:6   IF      if
  1:9   IDENT   x
  1:10  LE      <=
  1:12  IDENT   y
  1:14  IDENT   x
  1:15  LT      <
  1:17  ASSIGN  =
  1:18  IDENT   y
  1:19  EOF

9 tokens, no errors
```

Lexical errors, each with its line and column; the scanner skips one character and goes on, and the exit
status is 1:

```text
$ lexgen tokens examples/tatu.lex examples/broken.tatu
…
17 tokens, 3 lexical errors
examples/broken.tatu:2:8: error: unexpected 'ç'
    2 │ int preço = 3;
      │        ^
examples/broken.tatu:3:15: error: unexpected '&'
    3 │ int mask = 12 & 10;
      │               ^
examples/broken.tatu:4:15: error: unexpected '$'
    4 │ bool hungry = $true;
      │               ^
Each error skips one character, and the scanner goes on after it.
```

`--trace` shows the moves of the DFA for each token, and how far the scanner went past the last accepting
state before it came back:

```text
$ lexgen tokens --trace examples/tatu.lex --text '/*x'
  at   token  text
  ────────────────
  1:1  SLASH  /
      q0 ─/→ q11 SLASH ─*→ q31 ─x→ q31 end of input
      went 2 characters past the last accepting state, and back to /
  1:2  STAR   *
      q0 ─*→ q7 STAR ─x→ ✘
  1:3  IDENT  x
      q0 ─x→ q17 IDENT end of input
  1:4  EOF

3 tokens, no errors
```

`./run theory-of-computation/lexer-generator demo` plays a tour of fourteen steps that covers every
command; its output is in [internal/cli/testdata/demo.golden](internal/cli/testdata/demo.golden).

## The specification

```text
# The calculator of planet Zorg: numbers are written in bits, and zorp is the word for "equals".
let bit = [01]                  # a definition, used as {bit} by the lines after it

skip  SPACE  [\ \t\r\n]+        # a rule whose matches are dropped
token ZORP   zorp               # a rule whose matches become tokens
token NAME   z[a-z]+
token BITS   {bit}+
token POW    \*\*
token TIMES  \*
```

(Comments in a real specification take a line of their own, as in [examples/zorg.lex](examples/zorg.lex);
they are beside the lines here only to explain them.)

- A line is blank, a comment starting with `#`, a definition or a rule.
- A **definition** is `let name = expression`. Later lines use it as `{name}`, which stands for the
  expression in parentheses.
- A **rule** is `token NAME expression` or `skip NAME expression`. The name starts with a capital letter and
  goes on with letters, digits and `_`; `EOF` is taken. The expression runs to the end of the line.
- **Priority** is the order of the rules: when two rules match the same longest prefix, the one written first
  wins. Put keywords before identifiers.
- The **expressions** have the syntax of the [toolkit](../automata/README.md#the-text-format): `|`,
  concatenation, `*`, `+`, `?`, parentheses, classes such as `[a-z]` and `[^\n]`, `.` for any character, and
  `\n`, `\t` and a backslash before punctuation. The generator adds `{name}` and `\r`. A space is written
  `\ ` or inside a class, and a brace as `\{`.
- `.` and a negated class match any character, accented letters and emoji included: the lexer reads every
  character that no rule names as one symbol, *other*.
- A rule that matches the empty word is an error. A rule that never wins and a definition never used are
  warnings, which `lexgen check` prints with their lines.

[examples/tatu.lex](examples/tatu.lex) is the specification of Tatu: `int`, `bool` and `void`, `if`, `else`,
`while` and `return`, `true` and `false`, identifiers, decimal numbers, the operators
`== != <= >= && || = < > ! + - * / %`, the punctuation `( ) { } , ;`, and comments in `//` and `/* */`.

## Using the lexer from another work

### The generated Go file

`lexgen go` writes one Go file, with no imports beyond the standard library:

```sh
go run ./cmd/lexgen go --package tatu -o tatu/lexer.go examples/tatu.lex   # or: go generate ./tatu
```

| Name | What it is |
|---|---|
| `type Kind int` and one constant per rule, such as `IDENT`, `LE`, `SPACE` | the kind of a token, numbered in the order of the rules; `EOF` is −1 |
| `(Kind).String()`, `(Kind).Skipped()` | the name of the rule, and whether it is a skip rule |
| `type Pos struct{ Offset, Line, Column int }` | a byte offset from 0, a line and a column from 1; a column counts characters |
| `type Token struct{ Kind Kind; Text string; Pos Pos }` | one token |
| `type Error struct{ Pos Pos; Text string }` | a lexical error; `Error()` gives `line 2, column 8: unexpected 'ç'` and `Message()` the part after the position |
| `NewScanner(src string) *Scanner` | a scanner over the input; set `KeepSkipped` to see the tokens of skip rules |
| `(*Scanner).Next() (Token, error)` | the next token, or an `*Error` after which the scanner has skipped one character; at the end, `EOF` every time |
| `Tokenize(src string) ([]Token, []*Error)` | every token, the last one `EOF`, and every error |

The package [tatu](tatu/) is this file for Tatu. Another Go module of the repository imports it through a
`replace` directive with the relative path to this folder; from the [compiler front end](../../compilers/front-end/README.md), for example:

```text
require github.com/ruanpato/computer-science-studies/theory-of-computation/lexer-generator v0.0.0
replace github.com/ruanpato/computer-science-studies/theory-of-computation/lexer-generator => ../../theory-of-computation/lexer-generator
```

```go
s := tatu.NewScanner(src)
for {
	tok, err := s.Next()
	if err != nil {
		report(err) // a *tatu.Error, with its line and column; scanning goes on
		continue
	}
	if tok.Kind == tatu.EOF {
		break
	}
	parse(tok) // tok.Kind, tok.Text, tok.Pos.Line, tok.Pos.Column
}
```

A module that imports the package `lexgen` itself, to build a lexer at run time, also needs the `replace`
directive of the automata toolkit, since `lexgen` imports it.

### The package

`import lexgen "github.com/ruanpato/computer-science-studies/theory-of-computation/lexer-generator"`

| Function or method | What it does |
|---|---|
| `ParseSpec`, `SpecError`, `SpecErrors` | read a specification; every error has a line and a column |
| `Compile`, `MustCompile` | the automata and the table; `Lexer.Warnings` lists the rules that never win |
| `(*Lexer).Scanner`, `(*Scanner).Next`, `(*Lexer).Tokenize` | scan with the table; `Scanner.Trace` records the moves of the DFA |
| `(*Lexer).GoSource`, `(*Lexer).JSON`, `(*Lexer).Dot` | the lexer as Go code, as JSON, and as a Graphviz drawing |
| `(*Lexer).Stats` | the states of each automaton, the symbols and the character classes |
| `Lexer.NFA`, `Lexer.DFA`, `Lexer.Min`, `Lexer.Table` | the automata of the pipeline, for whoever wants to look inside |

### The JSON

`lexgen json` writes the same table for a scanner in any language:

| Field | What it holds |
|---|---|
| `rules` | for each rule, in order: `name`, `skip` and `pattern` |
| `start` | the start state |
| `accept` | for each state, the number of the rule it accepts, or −1 |
| `next` | for each state, the next state for each class, or −1 where the scanner stops |
| `ascii` | the class of each character from 0 to 127 |
| `ranges` | `lo`, `hi` and `class` for the characters from U+0080 up that some rule names |
| `other_class` | the class of every other character |

The scanning loop is the one of the [concept note](../notes/lexical-analysis.md#the-longest-match-and-the-scanning-loop):
run from `start`, remember the last state whose `accept` is not −1, and go back to it when `next` gives −1.
A test reads the JSON alone and scans with it.

## Concepts

- **One DFA for all the rules.** Each rule becomes an ε-NFA by Thompson's construction, with its accepting
  state tagged by the number of the rule; their union is determinised, a DFA state takes the smallest tag
  among its NFA states, and minimisation never merges states of different rules.
- **The longest match.** The scanner runs the DFA as far as it can, remembers the last accepting state, and
  goes back to it. Each step is one look-up, but the characters read past the end of a token are read again;
  in the worst case, rules $a$ and $`a^*b`$ on $a^n$, that is $\Theta(n^2)$.
- **Character classes.** Characters that every state treats alike share a column of the table. For Tatu the
  table falls from $67 \times 99$ cells to $67 \times 38$.
- **Rules that never win.** A rule whose words the rules before it all match has no state of its own in the
  DFA; the generator names the rule that hides it by checking that the difference of their languages is
  empty.

The full explanation, with worked examples, is in [Lexical analysis with finite automata](../notes/lexical-analysis.md).

## Tests

```sh
./run theory-of-computation/lexer-generator test
```

- **Unit tests** ([spec_test.go](spec_test.go), [lexer_test.go](lexer_test.go)): the specification format
  and the line and column of each error; the size of the minimal table of Zorg and its character classes;
  the longest match and the priority of rules; positions across lines, tabs and accented letters; errors
  and the recovery after them; skip rules; the trace; `.` over all of Unicode; the error for a rule that
  matches the empty word; the warnings for rules that never win.
- **Property and comparison tests** ([property_test.go](property_test.go)), on 400 random specifications
  drawn from fixed seeds:
  - the tokens and the positions of the errors are those of a reference tokenizer built on Go's `regexp`
    package, which tries every rule, anchored and leftmost-longest, at every position;
  - a specification fails to compile exactly when `regexp` says one of its rules matches the empty word;
  - the tokens and the skipped characters put together give back the input;
  - the table is minimal, and two characters share a class exactly when every state treats them alike.
- **Generated code** ([gen_test.go](gen_test.go)): [tatu/lexer.go](tatu/lexer.go) is what `lexgen go`
  writes today; the Go output of every sample specification type-checks; the table, the generated package
  and the [handwritten lexer](internal/handwritten/handwritten.go) give the same tokens and errors on the
  samples and on 3000 random inputs; the JSON alone drives a scanner to the same tokens.
- **Golden token streams** ([tatu/tatu_test.go](tatu/tatu_test.go)): each Tatu program of
  [tatu/testdata](tatu/testdata/) and of the examples is scanned by the generated lexer and compared with
  the `.tokens` file next to it, with the edges of tokens in [edges.tatu](tatu/testdata/edges.tatu).
- **End to end** ([internal/cli/cli_test.go](internal/cli/cli_test.go)): each command of this README runs
  on the sample files and its output is compared with a file in [internal/cli/testdata](internal/cli/testdata/);
  a broken specification reports every error at its column; the scripted tour plays to the end; mistakes
  on the command line exit with status 2 and say what to do; `--no-color` and `NO_COLOR` turn colours off.

A failing property test prints the seed, the specification and the input. A failing golden test prints the
output; when a change is meant, `go test ./tatu ./internal/cli -update` writes the files again, and `git diff` shows what
changed.

## Limitations

- The alphabet of a lexer is the printable ASCII characters, tab, newline, carriage return and the
  characters its rules name; every other character is one symbol, *other*. A rule can name an accented
  letter one by one, but a class of all Unicode letters, such as `\p{L}`, does not exist.
- The expressions have no bounded repetition (`a{2,3}`), no anchors, no shorthand classes such as `\d`, no
  case-insensitive matching and no lookahead; Tatu needs none of them.
- The longest match takes $\Theta(n^2)$ time in the worst case. Reps's linear algorithm is not implemented.
- After an error the scanner skips one character. An unclosed comment in Tatu is not an error: it falls
  back to `/` and `*`, as the longest match says.
- There are no start conditions (lexer states such as "inside a string") and no actions attached to rules:
  a token is its kind, its text and its position, and turning `42` into a number is the parser's work.
- The Go output holds at most 32767 states and 255 character classes.
- The benchmark numbers below come from one machine, inside Docker, and varied by up to a factor of two
  between runs.

## Beyond the assignment

- **Three outputs and a comparison:** the table, run by the package; a Go file, as in [tatu](tatu/); and JSON,
  for a scanner in another language. Tests show that the three, and a lexer written by hand, give the same
  tokens.
- **Table sizes before and after minimisation:** `lexgen stats` prints the states of the ε-NFA, of the DFA of
  the subset construction and of the minimal DFA, and the cells of the table with and without character
  classes.

  | specification | rules | ε-NFA | DFA | minimal DFA | classes | cells: DFA → minimal → classes |
  |---|---|---|---|---|---|---|
  | [zorg.lex](examples/zorg.lex) | 7 | 31 | 11 | 11 | 10 | 1089 → 1089 → 110 |
  | [cafe.lex](examples/cafe.lex) | 10 | 141 | 61 | 54 | 27 | 6039 → 5346 → 1458 |
  | [tatu.lex](examples/tatu.lex) | 35 | 177 | 72 | 67 | 38 | 7128 → 6633 → 2546 |

- **A timing comparison with a hand-written lexer:** `go test -run '^$' -bench . -benchmem` scans
  `examples/fibonacci.tatu` two hundred times over, 118 800 bytes, with each lexer calling `Next` until
  `EOF`. Five runs in the container, on an Intel Core i7-13620H under Docker Desktop, gave:

  | lexer | time per scan | throughput |
  |---|---|---|
  | generated Go file (`tatu`) | 1.06 – 1.36 ms | 87 – 112 MB/s |
  | written by hand (`internal/handwritten`) | 1.20 – 1.47 ms | 81 – 99 MB/s |
  | table run by the package | 1.44 – 2.96 ms | 40 – 83 MB/s |
  | reference on Go's `regexp`, every rule at every position | 118 – 136 ms | 0.9 – 1.0 MB/s |

  The generated lexer is as fast as the one written by hand. The package's own table is slower because it
  reads slices of `int` and calls a method per character, where the generated file reads fixed arrays of
  `int16`. Building the Tatu lexer from its specification took between 8 and 12 ms.
- **Steps of the scanner:** `lexgen tokens --trace` prints the states of the DFA for each token and how far it
  went past the last accepting state.
- **Warnings about the specification:** a rule that never wins is named together with the rule that hides
  it, found by language inclusion with the product construction of the toolkit. Try
  `lexgen check examples/shadowed.lex`.
- **A drawing of the minimal DFA:** `lexgen dot examples/zorg.lex | dot -Tsvg > zorg.svg`, with the token of
  each accepting state and the characters of each edge as ranges.
- **All of Unicode:** `.` and negated classes match any character, and positions count characters, so
  `[^\n]*` reads a comment in Portuguese or with emoji.
- **A terminal that helps reading:** aligned tables, the source line with a caret under each error,
  colours that `--no-color` and `NO_COLOR` turn off, and a scripted tour that fails if a step does not show
  what it says.

## References

- AHO, A. V.; LAM, M. S.; SETHI, R.; ULLMAN, J. D. Compiladores: princípios, técnicas e ferramentas. 2. ed.
  Pearson Addison Wesley, 2008.
- MENEZES, P. B. Linguagens formais e autômatos. 5. ed. Bookman, 2008.
- THOMPSON, K. Programming Techniques: Regular expression search algorithm. Communications of the ACM,
  11(6), 1968. DOI 10.1145/363347.363387.
- REPS, T. "Maximal-munch" tokenization in linear time. ACM Transactions on Programming Languages and
  Systems, 20(2), 1998. DOI 10.1145/276393.276394.

See the [theory of computation references](../../docs/references/theory-of-computation.md).
