**English** · [Português](README.pt-BR.md)

# Scheme interpreter

An interpreter for a subset of Scheme, written in Haskell: a reader that turns text into data, an expander that
writes every form with a few core ones, and an evaluator with environments and closures. It runs files and has a
session that edits lines, shows where an error is and lets you look at the frames that a closure holds. Reading it
shows how little a language needs: the evaluator has eight cases.

| | |
|---|---|
| Area | [Programming languages](../README.md) |
| Language and tools | Haskell, GHC 9.14.1 and Cabal, with the packages that come with GHC; ormolu, hlint |
| Runs in | `haskell` |

The work is in Haskell, like the [exercises](../exercises/README.md) of the area, because algebraic data types and
pattern matching fit trees of syntax.

## What it asks

An interpreter that reads, evaluates and prints the programs of a small Scheme:

- A reader for numbers, symbols, strings, lists and quoted data.
- An evaluator with `define`, `lambda`, `if`, `let`, `quote` and `set!`.
- Lexical environments, and closures that keep them.
- Primitive procedures for arithmetic, comparison, lists and predicates.
- A session that prints the value of each expression and survives every error.
- Sample programs that run from files.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run programming-languages/scheme-interpreter test                          # format, hints, and every test
./run programming-languages/scheme-interpreter run                           # start a session
./run programming-languages/scheme-interpreter run examples/factorial.scm    # run a file
./run programming-languages/scheme-interpreter run -e '(map square (iota 5))' # print a value
./run programming-languages/scheme-interpreter demo                          # a tour in twelve steps, without input
./run programming-languages/scheme-interpreter shell                         # open a shell in the same image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. A program of your own goes anywhere under this
folder, such as `build/mine.scm`, with its path from here.

### Natively

| System | Requirements | Build and run |
|---|---|---|
| Linux | GHC 9.10 or newer and Cabal, from [GHCup](https://www.haskell.org/ghcup/) | `cabal run scheme`, `cabal run scheme -- examples/factorial.scm` and `cabal test` |
| macOS | the same | the same commands |
| Windows | the same, installed from PowerShell | the same commands |

The package needs nothing from Hackage, but Cabal looks for its index the first time it runs on a machine: `cabal update`
gets it.
`sh tests/program.sh`, which tests the program from the outside, needs it in `build/scheme`. The commands were
checked on Linux with GHC 9.14.1, inside the container, and not on macOS or Windows.

### Example

```text
$ ./run programming-languages/scheme-interpreter run examples/ant-bank.scm
Antonia brings 10 crumbs: 10
Antonio brings 3: 3
Antonia takes 4: 6
Antonio wants 50: not-enough-crumbs
Antonia has: 6
Antonio has: 3
statement: ("Antonia" (in 10) (out 4))
transfer of 2: 5
transfer of 200: not-enough-crumbs
balances: (4 5)
```

A session shows the value of each expression, and the line of an error with a mark under the place. `> ` is its
prompt, and `. ` asks for the rest of a form:

```text
> (define (area width height)
.   (* width height))
> (area 6 7)
42
> (area 6 "seven")
error: *: expected a number, got "seven"
  at input 1, line 2, column 3
      (* width height))
      ^
> (aera 6 7)
error: aera is not defined; did you mean area?
  at input 4, line 1, column 2
    (aera 6 7)
     ^
```

| Command of the session | What it does |
|---|---|
| `,help` | lists the commands |
| `,env` | lists the names that you defined, with their values |
| `,env NAME` | shows the code of the procedure `NAME` and the frames that it closes over |
| `,expand FORM` | shows the core form that `FORM` becomes, without running it |
| `,load FILE` | runs a file in the session |
| `,quit` | leaves, like Ctrl-D |

At a terminal, the arrows move in the line and in the lines before it, Tab completes a name, and Ctrl-C drops what is
being typed or stops the program that runs. `--history FILE` keeps the lines between sessions. `--no-color` and the
`NO_COLOR` variable turn the colours off.

### Sample programs

| File in [examples/](examples/) | What it shows |
|---|---|
| [factorial.scm](examples/factorial.scm) | potatoes in line for a photo: the factorial as a recursion and as a loop, with 2568 digits for 1000! |
| [pantry.scm](examples/pantry.scm) | the pantry of a family of raccoons: list operations written from `car` and `cdr`, trees and association lists |
| [higher-order.scm](examples/higher-order.scm) | a pizzeria: `map`, `filter`, folds, procedures that make comparisons and discounts, composition |
| [ant-bank.scm](examples/ant-bank.scm) | accounts whose balance only their own procedures can reach: closures that share a frame |
| [sofa-cats.scm](examples/sofa-cats.scm) | eight cats that must not see each other: the queens on a chessboard, with lists of lists |
| [tiny-eval.scm](examples/tiny-eval.scm) | an evaluator of a smaller Scheme, running inside this one |

## The subset

The reference is the [Revised⁷ Report on the Algorithmic Language Scheme](https://standards.scheme.org/corrected-r7rs/r7rs.html)
(R7RS), in its small language. This is the part of it that the interpreter has.

### What can be written

| Datum | Examples |
|---|---|
| Numbers | integers of any size `42`, `-7`; fractions `1/3`; reals `1.5`, `.5`, `2e-3`, `+inf.0`, `-inf.0`, `+nan.0` |
| Booleans | `#t`, `#f`, `#true`, `#false`; everything but `#f` counts as true |
| Symbols | `potato`, `list->string`, `+`; with bars, any characters: `\|two words\|` |
| Strings | `"text"`, with `\n`, `\t`, `\r`, `\a`, `\b`, `\"`, `\\`, `\x3bb;`, and a `\` at the end of a line to go on in the next |
| Characters | `#\a`, `#\space`, `#\newline`, `#\tab`, `#\x3bb` and the other names of the standard |
| Lists and pairs | `(a b c)`, `()`, `(a . b)`, `(a b . c)` |
| Marks | `'x` is `(quote x)`, `` `x `` is `(quasiquote x)`, `,x` is `(unquote x)` and `,@x` is `(unquote-splicing x)` |
| Comments | `;` to the end of the line, `#\| … \|#`, which nests, and `#;`, which hides the next datum |

### Forms

| Form | Meaning |
|---|---|
| `(quote datum)` | the datum, not evaluated |
| `(lambda (a b) body ...)`, `(lambda (a . rest) ...)`, `(lambda all ...)` | a procedure, with a rest parameter in the last two |
| `(if test then else)`, `(if test then)` | one of the two; with no `else` and a false test, nothing to print |
| `(define name value)`, `(define (name a b) body ...)` | a new name, at the top level or in a body |
| `(set! name value)` | another value for a name that exists |
| `(begin expression ...)` | the expressions in order, with the value of the last |
| `(let ((name value) ...) body ...)`, `(let name (...) ...)`, `let*`, `letrec`, `letrec*` | local variables, and loops with the named `let` |
| `cond` with `else` and `=>`, `case` with `else`, `and`, `or`, `when`, `unless` | choices |
| `quasiquote` with `unquote` and `unquote-splicing` | templates, also one inside the other |

A body is definitions and expressions, and ends with an expression. Calls in tail position, as the standard defines
them in section 3.5, take no stack.

### Procedures

| Group | Names |
|---|---|
| Arithmetic | `+` `-` `*` `/` `quotient` `remainder` `modulo` `abs` `max` `min` `gcd` `lcm` `numerator` `denominator` `floor` `ceiling` `truncate` `round` `expt` `sqrt` `square` `exp` `log` `sin` `cos` `tan` `atan` `exact` `inexact` |
| Comparison | `=` `<` `>` `<=` `>=` `eq?` `eqv?` `equal?` `not` |
| Predicates | `number?` `real?` `rational?` `integer?` `exact?` `inexact?` `exact-integer?` `nan?` `zero?` `positive?` `negative?` `even?` `odd?` `boolean?` `symbol?` `string?` `char?` `pair?` `null?` `list?` `procedure?` |
| Lists | `cons` `car` `cdr` `caar` `cadr` `cdar` `cddr` `caddr` `cdddr` `list` `length` `append` `reverse` `list-tail` `list-ref` `memq` `memv` `member` `assq` `assv` `assoc`, and `last` `iota` `list-sort` |
| Procedures on procedures | `apply` `map` `for-each`, and `filter` `fold-left` `fold-right` `reduce` `any` `every` `compose` `identity` |
| Characters and strings | `char->integer` `integer->char` `char-upcase` `char-downcase` `char-alphabetic?` `char-numeric?` `char-whitespace?` `char=?` `char<?` `string` `string-length` `string-ref` `substring` `string-append` `string=?` `string<?` `string-upcase` `string-downcase` `string->symbol` `symbol->string` `string->list` `list->string` `string->number` `number->string`, and `string-join` |
| Output and control | `display` `write` `newline` `error` `exit` |

The names after "and" are not in the standard. `string-join` takes a list of strings and a separator, and `iota`,
`reduce`, `any` and the others do what their examples in
[library.session](tests/sessions/library.session) show.

### Where it differs from the standard

- **Pairs and strings never change.** There is no `set-car!`, `set-cdr!` or `string-set!`, so a list has no cycle,
  and printing it or comparing it with `equal?` always ends. `set!` changes variables only.
- **`eq?` and `eqv?` do the same thing**, and compare strings by their characters. Two strings that cannot change
  cannot be told apart in another way. Pairs are compared by identity, as in the standard.
- **The operands of a call are evaluated from left to right.** The standard leaves the order open.
- **Definitions and expressions can be mixed in a body.** The standard wants the definitions first. A variable that
  is read before its definition runs is an error.
- **An error ends the program or the input.** There is no `guard` and no way to catch one.
- **A keyword cannot be a global name**, although a parameter or a local variable can have the name of one.
- **What is missing**: macros (`define-syntax`), `do`, continuations (`call/cc`), `values`, records, vectors, input,
  ports, promises, parameters, libraries (`import`), complex numbers, `#e` and `#x` before a number, and the rest of
  the procedures. The session says so when a program uses one of the missing keywords.

## How it works

```mermaid
flowchart LR
    Text["text"] -->|Reader| Datum["data, with positions"]
    Datum -->|Expander| Core["core expression"]
    Core -->|Evaluator| Value["value"]
    Value -->|Printer| Text
    Environment[("environments")] <--> Core
```

| Module of [src/Scheme/](src/Scheme/) | What it does |
|---|---|
| [Datum](src/Scheme/Datum.hs), [Reader](src/Scheme/Reader.hs), [Printer](src/Scheme/Printer.hs) | what can be written; characters into tokens and tokens into data; data into text that reads back as the same data |
| [Number](src/Scheme/Number.hs) | exact integers and fractions, and reals |
| [Types](src/Scheme/Types.hs) | expressions, values and environments |
| [Expander](src/Scheme/Expander.hs) | checks the shape of each form and writes the derived forms with the core |
| [Evaluator](src/Scheme/Evaluator.hs) | `evaluate` and `apply` |
| [Primitives](src/Scheme/Primitives.hs), [library/prelude.scm](library/prelude.scm) | the library: one part in Haskell and one in Scheme, which goes inside the program |
| [Interpreter](src/Scheme/Interpreter.hs), [Session](src/Scheme/Session.hs), [Transcript](src/Scheme/Transcript.hs) | runs texts and describes errors; takes lines and commands; plays recorded sessions |

### Evaluation

The value of an expression depends on the expression and on the environment, which says what its names mean. The
evaluator is one function, with a case for each core expression:

| Expression | Its value in the environment $E$ |
|---|---|
| a constant or `(quote d)` | itself, or the datum `d` |
| a name | the value in the innermost frame of $E$ that has the name |
| `(if a b c)` | `a` in $E$; then only `b`, or only `c`, in $E$ |
| `(lambda (p ...) body)` | a closure: the parameters, the body and $E$ |
| `(define x e)` | `e` in $E$, stored under `x` in the innermost frame |
| `(set! x e)` | `e` in $E$, stored in the cell where `x` is found |
| `(begin e ...)` | each in $E$, and the value of the last |
| `(f a ...)` | `f` and each `a` in $E$, and then the call |

To call a closure, the evaluator makes a frame with the arguments under the names of the parameters, puts it in front
of the environment **of the closure**, and evaluates the body there.

The other forms are short for these. `,expand` shows what they become:

```text
> ,expand (let ((crumbs 3)) (* crumbs 2))
((lambda (crumbs) (* crumbs 2)) 3)
> ,expand (cond ((= ants 0) 'picnic) (else 'run))
(if (= ants 0) 'picnic 'run)
```

### Scope

The scope is lexical: a name means what it means where the procedure is written, and not where it is called. `season`
inside `forecast` is the global one, whatever the caller has under the same name:

```text
> (define season "winter")
> (define (forecast) (string-append season " is coming"))
> (define (holiday season) (forecast))
> (holiday "summer")
"winter is coming"
```

That follows from one line of the evaluator: the frame of a call goes in front of the environment of the closure. With
the environment of the caller there, the answer would be `"summer is coming"`, which is dynamic scope.

### Closures

A frame lives as long as something can reach it, and a closure reaches the frames where it was made. So a procedure
can keep a variable that nothing else sees, and two closures from the same call share it:

```text
> (define (make-cookie-jar cookies)
.   (list (lambda () cookies)
.         (lambda (n) (set! cookies (- cookies n)) 'crunch)))
> (define jar (make-cookie-jar 12))
> (define look (car jar))
> (define eat! (cadr jar))
> (eat! 5)
crunch
> (look)
7
> ,env look
#<procedure>
  code: (lambda () cookies)
  frame 1: cookies = 7
  frame 2: the global names
```

A picture of those closures, the step that makes a frame and a small program followed by hand are in
[evaluation, scope and closures](../notes/evaluation-scope-and-closures.md).

### Evaluating and compiling

Two works of this repository run programs in the other way. The compiler of Tatu translates a whole program before any
of it runs: its [back end](../../compilers/back-end/README.md) turns the tree into three-address code and RISC-V
assembly, and the [reference of Tatu](../../compilers/tatu-language/README.md) defines the language. This interpreter
walks the tree, and the meaning of each node is what the evaluator does when it gets there.

| | Here | In the compiler of Tatu |
|---|---|---|
| A program becomes | a tree that the evaluator walks each time | instructions that the processor runs |
| A variable is | a name, looked up in a chain of frames while the program runs | a register or a place in the stack frame, chosen before |
| A call makes | a frame in the heap, which a closure can keep | a frame in the stack, which is gone when the call returns |
| Types are checked | when an operation gets a value | before the program runs |
| A mistake in a line that never runs | is not noticed, unless the form has the wrong shape | is an error of the compilation |
| Trying an expression | type it in the session | compile and run a program |

A language with closures can be compiled too; the variables that a closure needs then have to live outside the stack.

## Concepts

- **Homoiconicity.** A program is made of lists, symbols and constants, the data that programs work on. The reader
  knows nothing about `if` or `lambda`; the expander gives them a meaning, and a quoted program is just a list.
- **Environments and frames.** A chain of tables from names to cells. Looking a name up costs a search in each frame
  from the inside out, $O(d \log n)$ for $d$ frames of at most $n$ names, because a frame is a balanced tree.
- **Closures.** A procedure with the environment where it was made, which gives free variables their meaning and
  keeps state between calls.
- **Derived forms and hygiene.** `let`, `cond`, `or` and the others are written with the core. The variables that the
  expander adds get names that the form does not use, and a local variable called `if` hides the keyword.
- **Proper tail calls.** The evaluator calls itself to evaluate the body of a closure, and that is the last thing it
  does, so Haskell reuses its own stack. A loop of $n$ turns takes $O(1)$ stack, while a recursion with work left after
  each call takes $O(n)$.
- **Exact arithmetic.** Integers of any size and fractions in lowest terms: $\frac{1}{3} + \frac{1}{6} = \frac{1}{2}$,
  with no rounding until a real number takes part.

The full explanation, with a program followed step by step, is in
[evaluation, scope and closures](../notes/evaluation-scope-and-closures.md).

## Tests

`./run … test` builds with `-Wall`, where a warning is an error, checks the format with ormolu and the hints of hlint,
and runs two sets of tests.

`cabal test` runs the ones of [tests/](tests/) that use the modules:

- the reader, with the datum or the error, its line and its column for each text;
- 5,000 random data that are printed and read again, and 2,000 that are quoted, evaluated and printed: the result is the
  same datum. The strings and symbols hold the characters that are easy to get wrong;
- 3,000 random programs with `let`, `let*`, `lambda`, `if`, `cond`, `and`, `or` and `set!`, where few names hide each
  other often, against a small evaluator in Haskell that passes a store along; and 1,000 more whose core form, printed
  by `,expand` and run again, gives the same value;
- lists, integers, fractions and square roots against the functions of Haskell;
- the recorded sessions of [tests/sessions/](tests/sessions/): what was typed and what the session answered, each group
  with a sentence that says what it shows. The demonstration and the sessions in this README and in the concept note
  are played too.

The random values come from a generator with a fixed seed ([tests/Generator.hs](tests/Generator.hs)), so every run
checks the same ones. [tests/program.sh](tests/program.sh) runs the program from the outside: the samples against
[examples/expected/](examples/expected/), files with errors and their exit status, a pipe, the limit of the memory, an
interruption, and a terminal with Tab, the arrows and the colours.

```sh
./run programming-languages/scheme-interpreter test
```

A failed check prints what was expected and what came. `build/scheme --play FILE` shows a session up to the answer
that changed, and `build/scheme --record FILE` writes the answers of now in the file, to compare with `git diff`.

## Limitations

- The subset is small, and [where it differs from the standard](#where-it-differs-from-the-standard) lists what is
  missing. There is no way to write a macro or to catch an error.
- Names are looked up while the program runs, so it is slow next to a compiler: a loop of a million turns took between
  0.3 and 0.7 seconds on the machine where this was written.
- A recursion that is not in tail position is limited by a stack of 64 MiB: 700,000 calls that each add 1 to the
  next were fine, and 1,000,000 were not. The heap is limited to 1 GiB. `+RTS -K256m -M4g -RTS` at the end of the command gives a
  program more.
- An error has the place of the call and not the calls that led to it. An error inside the library shows the place in
  the program where the library was called. A recursion that is too deep and an interruption show only the form that was
  running.
- `list-sort` sorts linked lists with a merge sort that runs in the interpreter: 100,000 numbers took 2.6 seconds.
- The lines of a session are kept between sessions only with `--history`.
- The session at the terminal was tried on Linux, inside the container, and not on macOS or Windows.

## Beyond the assignment

- **Proper tail calls**, also through `cond`, `and`, `or`, `case`, `when`, `apply` and procedures that call each
  other. A loop of 10 million turns kept the same 198 thousand bytes alive as one of 100 thousand, as measured with:

  ```sh
  ./run programming-languages/scheme-interpreter run -e '(define (spin n) (if (= n 0) (quote dizzy) (spin (- n 1)))) (spin 10000000)' +RTS -s
  ```

- **Line editing, history and completion** in the session, with haskeline, which comes with GHC.
- **A library in the subset itself**, [library/prelude.scm](library/prelude.scm): 33 procedures such as `map`, the folds and
  `list-sort`. A program that defines its own `reverse` does not break it, because the library has its own global frame.
- **Frames that can be looked at**, with `,env NAME`, and the core form of any expression, with `,expand`.
- **Errors with the line, a mark and a suggestion** for a name that is nearly right.
- **Exact fractions**, quasiquotes that nest, and more derived forms than the issue asks for.
- **Recorded sessions** that are documentation and tests at once: `build/scheme --play demo/tour.session`.

## References

- SHINN, A.; COWAN, J.; GLECKLER, A. A. (ed.). Revised⁷ Report on the Algorithmic Language Scheme. The syntax, the
  meaning of each form and procedure, and proper tail recursion, in section 3.5.
- McCARTHY, J. Recursive functions of symbolic expressions and their computation by machine, Part I. Communications
  of the ACM, 3(4), p. 184-195, 1960. An evaluator of a language, written in the language itself.
- CLINGER, W. D. Proper tail recursion and space efficiency. In: ACM SIGPLAN Conference on Programming Language
  Design and Implementation, 1998. p. 174-185. What it means for an implementation to have proper tail calls.
- SEBESTA, R. W. Concepts of Programming Languages. 10. ed. Pearson, 2012. Scope, binding and functional languages.
- LOUDEN, K. C.; LAMBERT, K. A. Programming Languages: Principles and Practices. 3. ed. Cengage Learning, 2011.
  Functional programming and semantics.

Where and when each entry was checked is in the
[programming languages references](../../docs/references/programming-languages.md).
