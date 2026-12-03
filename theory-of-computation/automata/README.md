**English** · [Português](README.pt-BR.md)

# Finite automata toolkit

A Go package and a command-line tool, `fa`, for finite automata: deterministic (DFA), nondeterministic
(NFA) and with ε-moves (ε-NFA). It reads an automaton from a text file and runs words through it, turns an
ε-NFA into a DFA by the subset construction, minimises a DFA, combines automata by union, concatenation,
star, complement and intersection, and builds an ε-NFA from a regular expression by Thompson's
construction. Each algorithm can print its steps, so the tool doubles as a way to follow the theory on
small examples. The [visualiser](../automata-visualiser/README.md) is a page that reads the same text format, draws the
automaton and shows a run one symbol at a time.

| | |
|---|---|
| Area | [Theory of computation](../README.md) |
| Language and tools | Go 1.27, standard library only; `gofmt`, `go vet`, `go test` |
| Runs in | `go` |

The toolkit is written in Go, the language of the whole track that starts here and goes through a lexical
analyser generator and a compiler down to RISC-V: Go has static types, a regular-expression engine in its
standard library to test against, a single binary to ship, and compiles to WebAssembly for a page in the
browser.

## What it asks

Build a library and a command-line tool for the three models of finite automata, so that a reader can
write an automaton in a text file and try words on it.

- types for DFAs, NFAs and ε-NFAs, and a text format to load and save them;
- word acceptance for each of the three models;
- the ε-closure, and the subset construction from an ε-NFA to a DFA;
- minimisation of a DFA;
- union, concatenation, Kleene star, complement and intersection;
- a parser of regular expressions and Thompson's construction;
- a command for each operation, and a Graphviz drawing of any automaton.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run theory-of-computation/automata test                                             # gofmt, go vet and every test
./run theory-of-computation/automata demo                                             # the scripted tour, without input
./run theory-of-computation/automata run help                                         # the commands of fa
./run theory-of-computation/automata run run examples/coffee-machine.fa qhq qhh       # run two words
./run theory-of-computation/automata run regex --to min --table --rename '(a|b)*abb'  # expression to minimal DFA
./run theory-of-computation/automata shell                                            # a shell in the go image
```

After `run`, the first word is the command of `fa`; paths are relative to this folder. On Windows
PowerShell, use `.\run.ps1` with the same arguments.

### Natively

With Go 1.27 or newer, from this folder:

| System | Requirements | Build and run |
|---|---|---|
| Linux | Go from [go.dev/dl](https://go.dev/dl/) or the package manager | `go test ./...`, `go run ./cmd/fa demo`, `go build -o build/fa ./cmd/fa` |
| macOS | Go from go.dev/dl or Homebrew (`brew install go`) | the Linux commands |
| Windows | Go from go.dev/dl or `winget install GoLang.Go` | `go test ./...`, `go run ./cmd/fa demo`, `go build -o build\fa.exe ./cmd/fa` |

The commands were checked inside the container, and not natively on any system. `dot -Tsvg`, to draw the
output of `fa dot`, comes from [Graphviz](https://graphviz.org/), which the container does not have.

### Example

The espresso machine of Café Quântico takes quarters (`q`) and half coins (`h`) and pours at exactly one
real:

```text
$ fa info examples/coffee-machine.fa
dfa · 5 states, 1 accepting · alphabet {h, q}

  state       │ h          q
  ────────────┼────────────────────
  →  broke    │ c50        c25
   * espresso │ ·          ·
     c25      │ c75        c50
     c50      │ espresso   c75
     c75      │ ·          espresso

$ fa run examples/coffee-machine.fa qqqq hh qhh ''
  qqqq  ✔ accepted
  hh    ✔ accepted
  qhh   ✘ rejected
  ε     ✘ rejected
```

`→` marks the start state, `*` the accepting ones and `·` a missing move. An ε-NFA, step by step: numbers
on planet Zorg have an optional sign, bits, and an optional fraction.

```text
$ fa run --trace examples/zorg-numbers.fa -10.1 1.
  -10.1  ✔ accepted
      start    {begin,sign}
      read -   {sign}
      read 1   {int}
      read 0   {int}
      read .   {point}
      read 1   {frac}
  1.     ✘ rejected
      start    {begin,sign}
      read 1   {int}
      read .   {point}
```

From a regular expression to the minimal DFA, and back:

```text
$ fa regex --to min --rename '(a|b)*abb'
kind     dfa
alphabet a b
states   q0 q1 q2 q3
start    q0
accept   q3
q0 a -> q1
q0 b -> q0
q1 a -> q1
q1 b -> q2
q2 a -> q1
q2 b -> q3
q3 a -> q1
q3 b -> q0

$ fa toregex examples/zorg-numbers.fa
([01]|[+\-][01])[01]*(\.[01]+)?

$ fa equiv 're:a*b*' 're:(ab)*'
✘ different: a is accepted by re:a*b* only
```

`./run theory-of-computation/automata demo` plays a tour of fifteen steps that covers every command; its
output is in [internal/cli/testdata/demo.golden](internal/cli/testdata/demo.golden).

## The text format

```text
# The turnstile of the Parque das Capivaras: c is a coin, p a push.
kind      dfa          # optional: dfa, nfa or enfa; the automaton must fit it
alphabet  c p          # optional: the symbols, also those no move uses
states    locked open  # optional: the order of the states
start     locked
accept    open
tag       open 0       # optional: a number on an accepting state (see "Tags")
locked c -> open
open   p -> locked
```

A move is a state, one symbol, `->` and one or more target states; several targets make it
nondeterministic. The symbol `ε` (or `eps`) is an ε-move. A symbol is one character, and `\s`, `\t`,
`\n`, `\#`, `\\` and `\ε` stand for a space, a tab, a newline, `#`, `\` and the letter ε. A `#` that starts
a field begins a comment. Every command that prints an automaton prints it in this format, unless
`--table` or `--dot` asks for a table or a Graphviz drawing; the [examples](examples/) folder has six
automata.

The regular expressions have union `|`, concatenation, `*`, `+`, `?`, parentheses, classes such as `[a-z]`
and `[^ab]`, `.` for any symbol, `ε`, `∅`, and `\n`, `\t` and a backslash before punctuation. `.` and
`[^…]` mean the symbols of the alphabet given with `--alphabet`, or the printable ASCII characters, tab and
newline when none is given. Wherever a command takes an automaton, `re:EXPR` builds one from an expression.

## The package

`import "github.com/ruanpato/computer-science-studies/theory-of-computation/automata"`

| Function or method | What it does |
|---|---|
| `NewNFA`, `AddState`, `AddTransition`, `NewDFA`, `SetTransition` | build an automaton in code |
| `Parse`, `(*NFA).Format`, `(*DFA).Format` | read and write the text format |
| `(*NFA).Accepts`, `(*DFA).Accepts`, `Trace`, `(*DFA).Run` | run a word, with its steps, or to the state it reaches |
| `(*NFA).EpsilonClosure`, `Move` | the two halves of a step of an ε-NFA |
| `Determinize`, `DeterminizeTrace` | the subset construction |
| `Minimize`, `MinimizeComplete`, `MinimizeTrace` | partition refinement; the result is numbered in a canonical order |
| `Union`, `Concat`, `Star` | closure operations on NFAs, with ε-moves |
| `Complement`, `Intersect`, `Difference`, `Product` | closure operations on DFAs, by the product construction |
| `ParseRegex`, `Thompson`, `ToRegex` | regular expressions to ε-NFAs, and DFAs back to expressions |
| `Equivalent` | whether two DFAs accept the same words, and a shortest word if not |
| `(*NFA).Dot`, `(*DFA).Dot` | Graphviz drawings |

`go doc` shows the documentation of each one, and [example_test.go](example_test.go) has examples that
run as tests.

### Tags

An accepting state may carry a tag, a number from 0 up. `Union` keeps the tags of its operands,
`Determinize` gives a DFA state the smallest tag among its NFA states, and `Minimize` never merges two
states with different tags. This is what the [lexical analyser generator](../lexer-generator/README.md) does: it tags each token rule with its
priority, unites the rules, determinises and minimises, and the state a word ends in names the rule that
matched it.

```go
keyword := automata.Thompson(automata.MustParseRegex("if"), nil).SetTag(0)
ident := automata.Thompson(automata.MustParseRegex("[a-z]+"), nil).SetTag(1)
lexer := automata.Minimize(automata.Determinize(automata.Union(keyword, ident)))
q, _ := lexer.Run("if") // lexer.Tags[q] == 0, the keyword wins
```

### From another work

Another Go module of this repository uses the package through a `replace` directive in its `go.mod`, with
the relative path to this folder:

```text
require github.com/ruanpato/computer-science-studies/theory-of-computation/automata v0.0.0
replace github.com/ruanpato/computer-science-studies/theory-of-computation/automata => ../automata
```

## Concepts

- **DFA, NFA and ε-NFA.** A DFA has one move per state and symbol; an NFA may have several or none, and
  accepts when some choice of moves ends in an accepting state; an ε-NFA may also move without reading.
  An NFA runs by keeping the set of states it could be in, at a cost of $O(|w| \cdot |Q|^2)$ for a word
  $w$.
- **Subset construction.** Each DFA state stands for a set of NFA states: the ε-closure of the moves on a
  symbol. Only the sets reachable from the start are built, which is usually few, though it can be $2^n$.
- **Minimisation.** Moore's partition refinement splits the states first by accepting or not, then
  whenever two states of a block move to different blocks. The blocks that are left are the states of the
  smallest DFA, which is unique up to the names of the states.
- **Thompson's construction.** Every symbol and operator of an expression becomes a fragment with one
  entry and one exit, joined by ε-moves; the ε-NFA has at most two states per symbol and operator.
- **Closure properties.** Union, concatenation and star join automata with ε-moves; intersection and
  complement run DFAs in step, on pairs of states.

The full explanation, with worked examples, is in [Finite automata](../notes/finite-automata.md).

## Tests

```sh
./run theory-of-computation/automata test
```

- **Unit tests** ([automata_test.go](automata_test.go)): the text format and its errors, acceptance in
  the three models, the ε-closure, the subset construction of $`(a|b)^*abb`$ (five DFA states),
  minimisation with and without the dead state, the closure operations, the parser of
  expressions and its errors, the size of Thompson's automata, state elimination and the Graphviz output.
- **Property tests** ([property_test.go](property_test.go)), on hundreds of random automata and
  expressions drawn from fixed seeds:
  - an ε-NFA, its DFA and its minimal DFA accept the same words, up to length 7;
  - automata built from random expressions agree with Go's `regexp` package on every word up to length 5
    and on longer random words;
  - two different automata for one language minimise to the same transition table, and the minimal DFA
    has no two equivalent states;
  - union, concatenation, star, complement, intersection and difference accept what their definitions
    say;
  - state elimination gives back an expression for the same minimal DFA, and a printed expression parses
    back to the same language;
  - the word `Equivalent` returns tells the automata apart, and no shorter word does;
  - the smallest tag among the expressions that match a word is the tag of the state the word ends in.
- **End to end** ([internal/cli/cli_test.go](internal/cli/cli_test.go)): each command of this README runs
  on a sample file and its output is compared with a file in
  [internal/cli/testdata](internal/cli/testdata/); the scripted tour plays to the end; errors exit with
  status 2 and say what to do; `--no-color` and `NO_COLOR` turn colours off.
- **Answers for other languages** ([answers_test.go](answers_test.go)): what the package answers for the
  sample automata, for files and expressions with mistakes, and for automata, words and expressions drawn
  from fixed seeds is kept in [testdata/answers.json](testdata/answers.json), so that an implementation in
  another language can be compared with the package without Go. The test fails when the file is not what
  the package answers.

A failing property test prints the seed and the input that broke it. A failing golden test prints the
output; when a change is meant, `go test ./internal/cli -update` writes the golden files again,
`go test . -update` writes `testdata/answers.json`, and `git diff` shows what changed.

## Limitations

- The alphabet is a set of Unicode characters. A symbol is one character, so a multi-character symbol
  such as a keyword has to be spelled out letter by letter.
- The expressions have no bounded repetition (`a{2,3}`), no anchors and no shorthand classes such as
  `\d`.
- Minimisation is Moore's refinement, which takes $O(k \cdot n^2)$ time for $n$ states and $k$ symbols in
  the worst case; Hopcroft's algorithm, in $O(k \cdot n \log n)$, is not implemented.
- `toregex` returns a correct expression, but not a short one: for the third-bit-from-the-end automaton it
  prints hundreds of characters where $`(0|1)^*1(0|1)(0|1)`$ would do.
- The subset construction can take time and memory exponential in the number of NFA states; nothing stops
  it on a large automaton.
- `fa` reads files only; it has no interactive mode.

## Beyond the assignment

- **Equivalence with a witness:** `fa equiv A B` says whether two automata accept the same words and,
  when they do not, prints a shortest word that tells them apart; the exit status is 1 then, for scripts.
  Try `fa equiv 're:a*b*' 're:(ab)*'`.
- **Back to an expression by state elimination:** `fa toregex examples/zorg-numbers.fa`.
- **Steps of the algorithms:** `fa determinize --trace` prints each step of the subset construction,
  `fa minimize --trace` each round of the refinement, and `fa run --trace` the states after each symbol.
- **Difference and the product construction in general:** `fa difference A B`, and `Product` in the
  package with any rule for accepting pairs.
- **Tags for lexical analysis:** see [Tags](#tags).
- **Canonical minimal DFAs:** the states of a minimal DFA are numbered in breadth-first order, so two
  automata for the same language minimise to the same table.
- **A terminal that helps reading:** aligned transition tables, colours that `--no-color` and `NO_COLOR`
  turn off, and error messages that say what to do next.
- **A scripted tour:** `./run theory-of-computation/automata demo` shows every command on the sample
  automata and stops with an error if a step does not show what it says.

## References

- HOPCROFT, J. E. An n log n algorithm for minimizing states in a finite automaton. 1971. DOI
  10.1016/B978-0-12-417750-5.50022-1.
- THOMPSON, K. Programming Techniques: Regular expression search algorithm. Communications of the ACM,
  11(6), 1968. DOI 10.1145/363347.363387.
- MENEZES, P. B. Linguagens formais e autômatos. 5. ed. Bookman, 2008.
- DAVIS, M. D.; SIGAL, R.; WEYUKER, E. J. Computability, Complexity, and Languages. 2. ed. Academic
  Press, 1994.

See the [theory of computation references](../../docs/references/theory-of-computation.md).
