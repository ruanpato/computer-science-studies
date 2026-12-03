**English** · [Português](README.pt-BR.md)

# Tatu: language reference and sample programs

The definition of Tatu, the small language that the compiler of this repository digs down to RISC-V: its
tokens, its grammar and what its programs mean, with examples that the tests compile and run. Next to it,
sample programs, the command `tatu`, which compiles and runs a file in one step, and a comparison of the code
the compiler writes with the same routines written by hand: instructions, stack and cache hit rates.

| | |
|---|---|
| Area | [Compilers](../README.md) |
| Language and tools | Tatu; Go 1.27, standard library only, for the command and the tests; RISC-V assembly (RV32IM), RARS 1.6 and `rars-trace`; the cache simulator, in Python |
| Runs in | `riscv` |

The command is in Go because it imports the stages of the compiler, which are Go packages:
[front end](../front-end/README.md), [semantic analysis](../semantic-analysis/README.md) and
[back end](../back-end/README.md). This work adds no compiler of its own.

## What it asks

A language with variables, `if`, `while` and functions, described well enough to write programs in it, and a
measure of the code its compiler writes:

- A reference with the lexical rules, the grammar and the semantics, in one README.
- Sample programs: factorial, Fibonacci, greatest common divisor and the triangles of the Stirling numbers.
- Each program compiled by the compiler of this repository and run in a RISC-V simulator.
- For the factorial and the Stirling numbers, the generated assembly next to assembly written by hand: how many
  instructions each has, how many it runs, and how much stack it uses.
- The memory accesses of both replayed in the cache simulator, and their hit rates compared.
- A script that builds and runs every sample and checks what it prints.

## Contents

| File | What it holds |
|---|---|
| [The language](#the-language) | the reference, in this README |
| [samples/](samples/) | the sample programs, and in [samples/expected/](samples/expected/) what each prints |
| [samples.sh](samples.sh) | compiles and runs every sample and checks its output |
| [hand/](hand/) | two files of assembly by hand: a program that prints factorials, and the factorial with `mul` |
| [measure/](measure/) | runs a comparison: addresses of the routines, counts taken from memory traces, the cache simulator |
| [diagnose/](diagnose/) | error messages with the line, a mark under the place and a hint; the source in colours |
| [editor/vscode/](editor/vscode/) | syntax highlighting for editors that read TextMate grammars |
| [reference/](reference/) | the tests that compile, run and check this README |
| [internal/cli/](internal/cli/) | the command `tatu` and its demonstration |

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run compilers/tatu-language test                          # every test, and every sample
./run compilers/tatu-language demo                          # a tour of every command, without input
./run compilers/tatu-language run run samples/gcd.tatu      # compile a program and run it in RARS
./run compilers/tatu-language run samples                   # compile, run and check every sample
./run compilers/tatu-language run compare stirling-second   # compiled and by hand, measured
./run compilers/tatu-language shell                         # open a shell in the same image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. `./run <folder> run` starts `tatu` and appends
its own arguments, hence `run run`. A program of your own goes anywhere under this folder, such as
`build/mine.tatu`, with its path from here.

### Natively

The module needs the rest of the compiler next to it, as in this repository: its `go.mod` points to the other
modules with `replace` lines. Without RARS, `tatu run --interpret`, `tatu show` and `tatu beside` work, and the
tests that run RARS are skipped.

| System | Requirements | Build and run |
|---|---|---|
| Linux | Go 1.27 or newer; for everything but the three commands above, Java, the RARS 1.6 jar, the two scripts below and Python 3.10 or newer | `cd compilers/tatu-language && go test ./... && go run ./cmd/tatu run --interpret samples/gcd.tatu` |
| macOS | the same (`brew install go openjdk python`) | the Linux command |
| Windows | the same (`winget install GoLang.Go`), and a shell that runs the scripts, such as Git Bash | `cd compilers\tatu-language; go test ./...; go run ./cmd/tatu run --interpret samples/gcd.tatu` |

The two scripts are `rars`, which runs `java -jar rars1_6.jar nc` with its arguments, and `rars-trace`; the
[back end](../back-end/README.md#natively) says how to make them. The native commands were not run: the machine
where this work was written has no Go outside the containers.

### Commands

```text
$ tatu help
tatu, the playground of the Tatu language

Usage: tatu <command> [options] [FILE]

  run FILE           compile a program and run it in RARS; its exit status is the one of the command
    --interpret      run it with the interpreter of the semantic analysis, which needs no RARS
    --no-opt         compile without the optimiser
    --stats          then say what the run cost: instructions, loads, stores and stack
  show FILE          print a program in colours
  samples [NAME...]  compile and run the sample programs and check what each prints
  compare [NAME]     a compiled sample next to the same routine written by hand in RISC-V: instructions,
                     stack and hit rates in the cache simulator; NAME is factorial, stirling-first or
                     stirling-second, and all three without it
    --size N         up to N! or N rows, instead of the size in the sample
    --traces DIR     keep the memory traces in DIR
  beside NAME        the two routines of a comparison, side by side
  demo               a scripted tour of every command, without input
  help               this text

FILE is a Tatu program, a sample such as samples/gcd.tatu, or - for standard input; --text TEXT gives the
program on the command line. --no-color turns colours off, and the NO_COLOR variable does the same.

Exit status: 0 when all is well, 1 when a program has errors or a sample prints something else, 2 for a
mistake on the command line; run gives the exit status of the program.
```

### Example

```text
$ tatu run samples/gcd.tatu
48 36 12 12 3
1071 462 21 1122 4
610 377 1 229970 14
1000 1 1 1000 2
252 252 252 1 2
12
```

Each line has the sides of a floor, the side of its largest square tile, the tiles it takes and the calls of the
recursive `gcd`; the last, how many of the numbers from 1 to 36 share no divisor with 36. A program with a mistake
does not run:

```text
$ tatu run --text 'void main() { int snacks = 7; while (snacks) { snacks = snacks - 1; } }'
text:1:38: semantic error: the condition of while must be bool, not int
  1 │ void main() { int snacks = 7; while (snacks) { snacks = snacks - 1; } }
    │                                      ^^^^^^
    = hint: an int is not a condition: compare it, as in x != 0.
✘ text: 1 error; the program did not run
```

## The language

Tatu has integers, booleans, functions, variables, `if` and `while`, and one way to show a result, `print`.
The rest of this section says what is a program and what it does. Each example is a whole program, followed by
what it prints, or by the errors the compiler gives; the tests run all of them.

```tatu
// The armadillo digs two rooms a night until it has enough for the family and the in-laws.
int rooms = 0;

void dig(int nights) {
    while (nights > 0) {
        rooms = rooms + 2;
        nights = nights - 1;
    }
}

int main() {
    int family = 4;
    bool in_laws = true;
    if (in_laws) {
        family = family * 2 + 1;
    }
    dig(5);
    print(rooms, family);
    if (rooms >= family) {
        return 0;
    }
    return 1;
}
```

```text output
10 9
```

### Lexical rules

A program is a text in UTF-8. It is read from left to right as a list of tokens; white space and comments
separate tokens and mean nothing else.

- **White space** is spaces, tabs and ends of line.
- **Comments** are `// …`, up to the end of the line, and `/* … */`, which may span lines. A block comment ends at
  the first `*/`, so block comments do not nest. A `/*` that is never closed is not a comment: it is the operators
  `/` and `*`, and the program does not parse.
- **Keywords** are reserved: `int`, `bool`, `void`, `if`, `else`, `while`, `return`, `true` and `false`. Upper and
  lower case are different, so `If` is a name. `print` is not a keyword; it is a function declared before the
  program starts.
- **Names** start with a letter from A to Z, in either case, or `_`, and go on with letters, digits and `_`. Other
  characters, accented letters among them, go only in comments.
- **Numbers** are decimal digits. Zeros at the left change nothing: `007` is 7. A number has no sign: `-3` is the
  operator `-` and the number 3. The largest is $2^{31} - 1$, the largest `int`; a larger one is an error.
- **Longest match.** At each place the longest token wins: `<=` is one token and `< =` are two; `int1` is a name,
  and `1int` is a number and a keyword. When two rules match the same text, the first wins, which is why `if` is a
  keyword and not a name.

These are the rules the [lexer generator](../../theory-of-computation/lexer-generator/README.md) reads, in their
order. `skip` is a token that is dropped, and `{letter}` is the definition above it.

```text tokens
let digit  = [0-9]
let letter = [A-Za-z_]

skip  SPACE          [\ \t\r\n]+
skip  LINE_COMMENT   //[^\n]*
skip  BLOCK_COMMENT  /\*([^*]|\*+[^*/])*\*+/

token INT      int
token BOOL     bool
token VOID     void
token IF       if
token ELSE     else
token WHILE    while
token RETURN   return
token TRUE     true
token FALSE    false

token IDENT    {letter}({letter}|{digit})*
token NUMBER   {digit}+

token EQ       ==
token NE       !=
token LE       <=
token GE       >=
token AND      &&
token OR       \|\|
token ASSIGN   =
token LT       <
token GT       >
token NOT      !
token PLUS     \+
token MINUS    -
token STAR     \*
token SLASH    /
token PERCENT  %

token LPAREN   \(
token RPAREN   \)
token LBRACE   \{
token RBRACE   }
token COMMA    ,
token SEMI     ;
```

```tatu
/* A block comment ends here: /* */ // and this one with the line, ção included.
void main() {
    int If = 007;
    int int1=If+-3;
    print(If,int1);
}
```

```text output
7 4
```

```tatu
void main() {
    int água = 1;
    print(1 & 2);
}
```

```text errors
program.tatu:2:9: lexical error: unexpected 'á'
  2 │     int água = 1;
    │         ^
    = hint: a name has the letters A to Z and a to z, digits and _; other letters go only in comments.
program.tatu:3:13: lexical error: unexpected '&'
  3 │     print(1 & 2);
    │             ^
    = hint: Tatu has && and || for bools, and no operators on bits.
```

### Grammar

The grammar is written in the notation of the [front end](../front-end/README.md#the-grammar-file): a name is a
rule, text in quotes is written as it is, `|` separates alternatives, `ε` is nothing at all, and the names in
capitals are the tokens above. `program` is where it starts. It has 59 productions, 60 with the one that the
parser adds at the top, and no program has two readings: its SLR(1) table has no conflicts.

```text grammar
program  -> decls

decls    -> decls decl
          | decl

decl     -> type IDENT "(" params ")" block
          | type IDENT "(" ")" block
          | type IDENT "=" expr ";"

type     -> INT | BOOL | VOID

params   -> params "," param
          | param
param    -> type IDENT

block    -> "{" stmts "}"

stmts    -> stmts stmt
          | ε

stmt     -> type IDENT "=" expr ";"
          | type IDENT ";"
          | IDENT "=" expr ";"
          | call ";"
          | if
          | "while" "(" expr ")" block
          | "return" expr ";"
          | "return" ";"
          | block

if       -> "if" "(" expr ")" block
          | "if" "(" expr ")" block "else" block
          | "if" "(" expr ")" block "else" if

expr     -> expr "||" and
          | and
and      -> and "&&" equality
          | equality
equality -> equality "==" relation
          | equality "!=" relation
          | relation
relation -> sum "<" sum
          | sum "<=" sum
          | sum ">" sum
          | sum ">=" sum
          | sum
sum      -> sum "+" product
          | sum "-" product
          | product
product  -> product "*" unary
          | product "/" unary
          | product "%" unary
          | unary
unary    -> "!" unary
          | "-" unary
          | primary
primary  -> NUMBER
          | TRUE
          | FALSE
          | IDENT
          | call
          | "(" expr ")"

call     -> IDENT "(" args ")"
          | IDENT "(" ")"
args     -> args "," expr
          | expr
```

In words:

- A **program** is one or more functions and global variables, in any order.
- A **function** has a result type, a name, parameters and a block. A function without parameters has nothing
  between its parentheses.
- A **global** has a type, a name and always a value. A **local** may go without one, and may be declared
  anywhere in a block.
- The bodies of `if`, `else` and `while` are always blocks, so an `else` belongs to the one `if` before it. `else if`
  chains without more braces.
- The only expression that is a statement is a call. An assignment is a statement and has no value, so
  `a = b = 1;` and `if (a = 1)` are errors.
- There is no `for`, `break`, `++`, `+=`, array, string or number with a fraction.

The operators, from the loosest to the tightest. An operator of a lower row takes its operands first, and
parentheses group otherwise:

| Operators | Operands | Result | In a row |
|---|---|---|---|
| `\|\|` | `bool` | `bool` | from the left |
| `&&` | `bool` | `bool` | from the left |
| `==` `!=` | two of the same type | `bool` | from the left |
| `<` `<=` `>` `>=` | `int` | `bool` | an error |
| `+` `-` | `int` | `int` | from the left |
| `*` `/` `%` | `int` | `int` | from the left |
| `!` `-`, with one operand | `bool` for `!`, `int` for `-` | the same | from the right |

```tatu
void main() {
    print(1 - 2 - 3, 100 / 10 / 5, 2 + 3 * 4 % 5, - -4);
    bool same = 1 < 2 == 3 < 4;
    if (same && !false || 1 / 1 == 7) {
        print(1);
    }
}
```

```text output
-4 2 4 4
1
```

```tatu
void main() {
    if (1 < 2 < 3) {
        print(1);
    }
}
```

```text errors
program.tatu:2:15: syntax error: unexpected "<"; expected ")", "||", "&&", "==", "!=", "+", "-", "*", "/" or "%"
  2 │     if (1 < 2 < 3) {
    │               ^
    = hint: comparisons do not chain: write a < b && b < c.
```

### Types

A value is an `int` or a `bool`, and the type of every variable, parameter and result is written where it is
declared. `void` is only the result of a function that gives nothing back.

- An **int** is a signed whole number of 32 bits, from $-2^{31}$ to $2^{31} - 1$.
- A **bool** is `true` or `false`. Nothing turns an `int` into a `bool` or a `bool` into an `int`: a condition is
  always a comparison or another `bool`, and `print` takes no `bool`.
- `=`, `return` and an argument need a value of the type of the variable, of the result or of the parameter.

The compiler checks every rule of this section and the next before the program runs, and reports every mistake it
finds. An expression with a mistake matches any type, so one mistake gives one error.

```tatu
int nap(int hours) {
    return hours > 8;
}

void main() {
    bool rested = nap(9);
    rested = nap(true, 9) == 1;
    print(1 + rested);
}
```

```text errors
program.tatu:2:5: semantic error: nap returns int, but this value is bool
  2 │     return hours > 8;
    │     ^^^^^^
program.tatu:6:10: semantic error: rested is bool, but its initial value is int
  6 │     bool rested = nap(9);
    │          ^^^^^^
program.tatu:7:14: semantic error: nap takes 1 argument, not 2
  7 │     rested = nap(true, 9) == 1;
    │              ^^^
program.tatu:8:13: semantic error: the operands of + must be int, but the right one is bool
  8 │     print(1 + rested);
    │             ^
```

### Names and scopes

- The **program scope** holds `print`, every function and every global. A function may be called above the
  place where it is declared, so two functions may call each other.
- Each function opens a scope for its parameters and the locals of its body; each block inside opens one more,
  up to its `}`.
- A name means the declaration in the innermost scope that has it. A local may hide a global, a function, `print`
  or a local of a block outside its own. Two declarations of one name in the same scope are an error, and so is a
  local of the body with the name of a parameter.
- A local exists from the end of its declaration, so in `int naps = naps + 1;` the second `naps` is the outer one.
- A global can be used in every function, also in those above it. Its value must be a constant: literals and
  operators, without names or calls.
- `main` must exist, take no parameters and return `int` or `void`.

```tatu
void main() {
    print(naps, even(7));
    int naps = naps + 1;
    while (naps > 10) {
        int naps = 3;
        print(naps);
        return;
    }
}

int naps = 10;

// Each of the two calls the other, and main calls even from above.
int even(int n) {
    if (n == 0) {
        return 1;
    }
    return odd(n - 1);
}

int odd(int n) {
    if (n == 0) {
        return 0;
    }
    return even(n - 1);
}
```

```text output
10 0
3
```

```tatu
int deep = 3;
int deeper = deep + 1;

void nap(int hours) {
    int hours = 2;
    { int crumbs = 4; }
    print(crumbs);
}

void main() {
    int print = 1;
    print(print);
}
```

```text errors
program.tatu:2:5: semantic error: the initial value of the global deeper must be a constant: literals and operators, without names or calls
  2 │ int deeper = deep + 1;
    │     ^^^^^^
    = hint: give the global a constant, and assign the rest at the start of main.
program.tatu:5:9: semantic error: hours is already declared in this scope, as the parameter at 4:14
  5 │     int hours = 2;
    │         ^^^^^
program.tatu:7:11: semantic error: crumbs is not declared
  7 │     print(crumbs);
    │           ^^^^^^
program.tatu:12:5: semantic error: print is a local variable, not a function
  12 │     print(print);
     │     ^^^^^
```

### What a program does

A run gives every global its value and calls `main`. Statements run in the order they are written.

**Expressions.** Operands are computed from the left to the right, and so are the arguments of a call, so a
change that a call makes to a global is seen by what is to the right of the call, and not by what is to its
left.

- `+`, `-`, `*` and the `-` of one operand keep the lowest 32 bits of the result: arithmetic wraps around, and is
  never an error.
- `/` gives the quotient without its fraction, toward zero, and `%` the remainder with the sign of the left
  operand: `a == a / b * b + a % b` for every `b` that is not 0. The least `int` divided by -1 is itself, with
  remainder 0.
- Dividing by 0, with `/` or `%`, stops the program with an error at run time. When the right operand is a
  constant, the compiler already refuses it.
- `&&` and `||` compute their right operand only when the left one does not decide: `false && f()` and
  `true || f()` do not call `f`.

```tatu
int crumbs = 6;

int eat(int n) {
    crumbs = crumbs - n;
    return n;
}

bool bite() {
    print(0 - 1);
    return true;
}

void main() {
    print(crumbs + eat(1) + crumbs);
    print(-7 / 2, -7 % 2, 7 / -2, 7 % -2);
    print(65536 * 65536, 65537 * 65537);
    bool full = false && bite() || true || bite();
    if (full) {
        print(crumbs);
    }
}
```

```text output
12
-3 -1 -3 1
0 131073
5
```

The first line is $6 + 1 + 5$. The third has $2^{32}$, which wraps to 0, and $(2^{16} + 1)^2 = 2^{32} + 2^{17} + 1$,
which wraps to $2^{17} + 1$. `bite` is never called.

**Statements.**

- A local with a value gets it each time its declaration runs. A local without one starts at 0, or `false`, also
  each time: in a loop, it is 0 again on every turn.
- `if` runs its block, or the one of its `else`, by the value of its condition. `while` tests its condition before
  each turn.
- `return` leaves the function at once. A `void` function also returns at the end of its body. A function that
  returns `int` or `bool` must reach a `return` on every path. The compiler looks at the form of the body, which
  needs, somewhere in it, a `return`, a block that returns, an `if` whose blocks all return, with an `else` at the
  end, or a `while` whose condition is a constant that is true.

**Calls.** Parameters are new variables that start with the values of the arguments, so changing one changes
nothing for the caller. A call of a function that returns a value may stand as a statement, and the value is
dropped. Functions may call themselves; each call has its own parameters and locals.

**`print`** takes one or more ints and writes them in decimal on one line, with a space between them.

**The end.** When `main` returns an `int`, its lowest 8 bits are the exit status of the program, which is 0 when
`main` returns nothing. A run-time error ends the program with status 1 and a message on standard error.

```tatu
int grow(int tail) {
    tail = tail * 2;
    return tail;
}

int main() {
    int tail = 4;
    print(grow(tail), tail);
    grow(tail);
    while (tail > 2) {
        int scratches;
        scratches = scratches + tail;
        print(scratches);
        tail = tail - 1;
    }
    return 300 - 1;
}
```

```text output
8 4
4
3
exit status 43
```

```tatu
int share(int snacks, int guests) {
    return snacks / guests;
}

void main() {
    int guests = 2;
    while (true) {
        print(share(12, guests));
        guests = guests - 1;
    }
}
```

```text output
6
12
program.tatu:2:19: runtime error: division by zero
  2 │     return snacks / guests;
    │                   ^
```

### What the compiler and the simulator limit

The language sets no limit on the size of a program; its implementation does.

- **Stack.** RARS gives a program about 4 MiB of stack, which is some 260 thousand nested calls with the smallest
  frame. Past that, the run stops and `tatu` says that the stack ran out. The interpreter of `--interpret` stops at
  10 thousand nested calls.
- **Steps.** A run stops after 20 million instructions in RARS, or 10 million steps of the interpreter.
- **Size of a function.** A frame holds up to 2032 bytes; a function that needs more, with some 500 values alive
  across calls, is refused. A function of more than about a thousand instructions may have a jump that is too far
  for a RISC-V branch, and then RARS does not assemble it.

## The sample programs

| Sample | What it computes | What it uses |
|---|---|---|
| [factorial.tatu](samples/factorial.tatu) | $0!$ to $12!$, the last that fits in an `int`: the orders in which capybaras can queue | recursion, a loop |
| [fibonacci.tatu](samples/fibonacci.tatu) | the Fibonacci numbers, by recursion, with a count of its calls, and by a loop | a global, two recursive calls, the exit status |
| [gcd.tatu](samples/gcd.tatu) | greatest common divisors, by Euclid's algorithm and by subtraction: square tiles for a kitchen floor | `%`, `else`, `bool` functions, `&&` |
| [stirling-first.tatu](samples/stirling-first.tatu) | 8 rows of the Stirling numbers of the first kind: capybaras at round tables | `\|\|`, nested loops, recursion |
| [stirling-second.tatu](samples/stirling-second.tatu) | 8 rows of the second kind: odd socks in equal drawers | the same |

The two triangles print one value per line, row by row, because `print` ends its line; that is also the format of
the program written by hand that they are compared with.

```text
$ tatu samples
✔ factorial        Factorials by recursion: in how many orders can n capybaras queue for one hot tub?
                   13 lines as expected, with and without the optimiser
✔ fibonacci        Fibonacci numbers, by recursion and by a loop: the armadillo that digs slowly and the one in a hurry.
                   17 lines as expected, with and without the optimiser
✔ gcd              The greatest common divisor, two ways: the largest square tile that covers the armadillo's kitchen floor.
                   6 lines as expected, with and without the optimiser
✔ stirling-first   Stirling numbers of the first kind: the ways to seat n capybaras at k round tables, none of them empty.
                   36 lines as expected, with and without the optimiser
✔ stirling-second  Stirling numbers of the second kind: the ways to put n odd socks in k equal drawers, none of them empty.
                   36 lines as expected, with and without the optimiser
✔ 5 samples compiled, ran in RARS and printed what they should
```

`samples.sh` builds the command and runs this, and the exit status is 1 when a sample does not compile, stops with
an error or prints something else. A name checks one sample: `sh samples.sh gcd`.

## Compiled and written by hand

Three samples compute the same as a routine written by hand in RISC-V, with the same recursion:

- the Stirling numbers, against `stirling1_word` and `stirling2_word` of the
  [Stirling triangles](../../computer-organization/stirling-triangles/README.md)
  ([lib/words.s](../../computer-organization/stirling-triangles/lib/words.s));
- the factorial, against `factorial` of the [RISC-V exercises](../../computer-organization/riscv/README.md)
  ([lib/recursion.s](../../computer-organization/riscv/lib/recursion.s)). That routine keeps to the base
  instruction set, which has no multiplication, and calls a `multiply` made of shifts and adds. The compiler writes
  `mul`, of the M extension. So that the comparison is not only about that, there is a third version,
  [hand/factorial_mul.s](hand/factorial_mul.s), by hand and with `mul`.

`tatu compare` runs every version with `rars-trace`, checks that they print the same, and counts from the traces.
"The routine" counts what the routine itself ran, with `multiply` for the version that calls it; "the whole
program" adds the loops, the printing and, in the versions by hand, the reading of the size. Instructions are
machine instructions, a frame is in bytes, and the stack is how far `sp` went below its first value, in whole
pieces of 16 bytes.

### The Stirling numbers of the second kind

```text
$ tatu compare stirling-second
━━ Stirling numbers of the second kind, 8 rows
✔ the 3 versions print the same 36 lines

  the routine             instructions  frame  calls    run  run per call  loads  stores
  ──────────────────────────────────────────────────────────────────────────────────────
  by hand                           27     16    968  12471          12.9   1864    1864
  compiled                          36     32    968  24697          25.5   4840    4840
  compiled, no optimiser            37     32    968  25163          26.0   4840    4840

  the whole program         run  loads  stores  stack
  ───────────────────────────────────────────────────
  by hand                 12939   1864    1864    112
  compiled                25226   4845    4845    288
  compiled, no optimiser  25692   4845    4845    288

  hit rate by cache size                accesses     64 B    128 B    256 B    512 B   1024 B
  ───────────────────────────────────────────────────────────────────────────────────────────
  by hand, all accesses                    16667  62.41 %  82.28 %  99.04 %  99.84 %  99.84 %
  compiled, all accesses                   34916  67.18 %  82.71 %  96.25 %  99.89 %  99.89 %
  compiled, no optimiser, all accesses     35382  64.89 %  80.74 %  94.87 %  99.89 %  99.90 %
  by hand, fetches                         12939  64.29 %  85.91 %  99.10 %  99.86 %  99.86 %
  compiled, fetches                        25226  69.94 %  83.65 %  97.86 %  99.92 %  99.92 %
  compiled, no optimiser, fetches          25692  66.74 %  81.03 %  96.74 %  99.92 %  99.93 %
  by hand, data                             3728  55.87 %  69.66 %  98.82 %  99.79 %  99.79 %
  compiled, data                            9690  60.00 %  80.27 %  92.07 %  99.79 %  99.81 %
  compiled, no optimiser, data              9690  60.00 %  79.98 %  89.91 %  99.79 %  99.81 %

  misses by cache size    accesses   64 B  128 B  256 B  512 B  1024 B
  ────────────────────────────────────────────────────────────────────
  by hand                    16667   6265   2954    160     26      26
  compiled                   34916  11460   6036   1308     40      37
  compiled, no optimiser     35382  12421   6813   1815     40      37
```

- **Instructions.** The compiled routine has 36 instructions against 27, and runs 1.98 times as many. The
  optimiser saves one: the second `n - 1`.
- **Where they go.** There are 968 calls, and 502 of them return at once, because $k = n$ or $k = 0$. By hand,
  such a call tests and returns, in 3 or 4 instructions, with no frame. The compiled routine makes its frame before
  it looks at anything, and takes 19 or 20. A call that goes on takes 23 by hand and 32 compiled. The
  [concept note](../notes/compiled-and-hand-written-code.md) counts each of them, and a test checks that the sums
  give exactly the numbers of the table.
- **Stack.** The compiled routine saves five registers, the frame pointer among them, and the one by hand four.
  Five words do not fit in 16 bytes, so the compiled frame has 32. The calls that return at once have a frame too,
  so the stack goes one frame deeper, and `main` has one as well.
- **Loads and stores.** 5 of each for every call, against 4 for every call that goes on: 2.6 times as many.
- **Cache.** With 512 bytes or more, both programs fit almost whole and more than 99.8 % of the accesses hit.
  The rate of the compiled program is even a little higher, and still it has more misses, because it makes twice
  as many accesses. With 256 bytes the code and the frames by hand still fit, with 160 misses; those of the
  compiled program do not, with 1308. With 64 bytes the compiled program has the higher rate again, and almost
  twice the misses.

`tatu beside stirling-second` prints the two routines side by side. The numbers of the first kind take the same
number of instructions, 12471 by hand and 24697 compiled: `tatu compare stirling-first`.

### The factorial

```text
$ tatu compare factorial
━━ Factorials by recursion, 0! to 12!
✔ the 4 versions print the same 13 lines

  the routine               instructions  frame  calls   run  run per call  loads  stores
  ───────────────────────────────────────────────────────────────────────────────────────
  by hand, shifts and adds            26     16     79  2611          33.1    158     158
  by hand, with mul                   15     16     79   910          11.5    132     132
  compiled                            21     16     79  1449          18.3    237     237
  compiled, no optimiser              21     16     79  1449          18.3    237     237

  the whole program          run  loads  stores  stack
  ────────────────────────────────────────────────────
  by hand, shifts and adds  2748    158     158    192
  by hand, with mul         1047    132     132    176
  compiled                  1624    241     241    208
  compiled, no optimiser    1624    241     241    208

  hit rate by cache size                  accesses     64 B    128 B    256 B    512 B   1024 B
  ─────────────────────────────────────────────────────────────────────────────────────────────
  by hand, shifts and adds, all accesses      3064  79.37 %  91.42 %  96.41 %  99.22 %  99.22 %
  by hand, with mul, all accesses             1311  83.30 %  88.79 %  97.48 %  98.55 %  98.55 %
  compiled, all accesses                      2106  74.07 %  87.80 %  95.25 %  98.77 %  98.77 %
  compiled, no optimiser, all accesses        2106  74.07 %  87.80 %  95.25 %  98.77 %  98.77 %
  by hand, shifts and adds, fetches           2748  82.28 %  95.27 %  97.67 %  99.56 %  99.56 %
  by hand, with mul, fetches                  1047  91.69 %  93.12 %  98.19 %  99.24 %  99.24 %
  compiled, fetches                           1624  75.49 %  91.81 %  96.31 %  99.20 %  99.20 %
  compiled, no optimiser, fetches             1624  75.49 %  91.81 %  96.31 %  99.20 %  99.20 %
  by hand, shifts and adds, data               316  54.11 %  57.91 %  85.44 %  96.20 %  96.20 %
  by hand, with mul, data                      264  50.00 %  71.59 %  94.70 %  95.83 %  95.83 %
  compiled, data                               482  69.29 %  74.27 %  91.70 %  97.30 %  97.30 %
  compiled, no optimiser, data                 482  69.29 %  74.27 %  91.70 %  97.30 %  97.30 %

  misses by cache size      accesses  64 B  128 B  256 B  512 B  1024 B
  ─────────────────────────────────────────────────────────────────────
  by hand, shifts and adds      3064   632    263    110     24      24
  by hand, with mul             1311   219    147     33     19      19
  compiled                      2106   546    257    100     26      26
  compiled, no optimiser        2106   546    257    100     26      26
```

- The compiled factorial runs 0.55 times the instructions of the version with shifts and adds, because one `mul`
  replaces a loop over the bits of $n$. Against the version with `mul`, it runs 1.59 times as many.
- The optimiser changes nothing: the routine has no constant to fold and no expression computed twice.
- The three have frames of 16 bytes. The compiled one uses three words of it, with a frame pointer, and the others
  two. The version with `mul` makes no frame for the last call, which is the 16 bytes of stack between them; the
  other 16 are the frame of the compiled `main`.
- With 64 bytes of cache, the data of the compiled program hit more often than those of the others, and its
  instructions less often. It makes more accesses to the same frames, and they hit once the frame is in the cache.

### More and fewer rows

The gap does not close as the triangle grows, since nearly all the work is in the calls:

| Rows of the second kind | Calls | Run by hand | Run, compiled | Ratio | Stack by hand | Stack, compiled |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | 42 | 457 | 1017 | 2.23 | 48 | 160 |
| 8 | 968 | 12471 | 24697 | 1.98 | 112 | 288 |
| 12 | 16278 | 214917 | 418665 | 1.95 | 176 | 416 |

The columns "run" count the routine alone, and come from `tatu compare --size N stirling-second`; the ratio tends to
$103/53 \approx 1.94$.

## Highlighting in an editor

[editor/vscode/](editor/vscode/) is an extension for Visual Studio Code with a TextMate grammar, the pairs of
brackets and the comments of Tatu. To use it, copy the folder into the extensions of the editor, as
`~/.vscode/extensions/tatu-language`, and start the editor again; `.tatu` files then open with colours. Other
editors that read TextMate grammars take
[syntaxes/tatu.tmLanguage.json](editor/vscode/syntaxes/tatu.tmLanguage.json) alone.

## Concepts

- **The definition of a language.** The lexical rules say which characters make a token; the grammar, which tokens
  make a program; the semantics, which of those programs are valid and what each does. A reference has to decide
  what the grammar does not, such as the order of evaluation and what an overflow gives.
- **Precedence in the grammar.** One rule per level, each written in terms of the next, makes `*` take its operands
  before `+`; recursion on the left makes `1 - 2 - 3` group from the left.
- **Static and dynamic counts.** Instructions written are the size of the code; instructions run are its work, and
  a short piece of code in a recursion counts thousands of times.
- **Frames.** A frame made only where a call needs it costs nothing to the calls that do not; a compiler that
  makes it on entry pays for it in every call.
- **Hit rate and misses.** A hit rate is a fraction of the accesses. Between programs that make different numbers
  of accesses, the one with the higher rate may still have more misses.

The full explanation is in two notes:
[Defining a language: tokens, grammar and meaning](../notes/language-definition.md) and
[Compiled and hand-written code, measured](../notes/compiled-and-hand-written-code.md).

## Tests

- **The reference** ([reference/reference_test.go](reference/reference_test.go)) reads this README and its
  Portuguese version. Each program in them is compiled and run in RARS, with and without the optimiser, and by the
  interpreter, and must print what follows it, or give those errors. The tokens must be the rules of
  [tatu.lex](../../theory-of-computation/lexer-generator/examples/tatu.lex), in their order; the grammar must have
  the productions of [tatu.grammar](../front-end/examples/tatu.grammar); the table of operators is checked against
  the trees of the parser and the types of the semantic analysis, for every pair of operators. Each `$ tatu`
  command is run and must print the text under it, so the measured numbers are those of this compiler.
- **The samples** ([samples/samples_test.go](samples/samples_test.go)): the expected texts are computed another way,
  with the integers of `math/big`, and those of the triangles are the ones recorded for the programs written by hand.
- **The measures** ([measure/measure_test.go](measure/measure_test.go)): addresses, frames and counts on a program
  worked out by hand; every version of each comparison prints the same at sizes 1, 4 and 8; the calls are those that
  arithmetic gives; the instructions run are those of the count by hand of the concept note; the program by hand
  costs what the Stirling triangles recorded.
- **Errors and colours** ([diagnose/diagnose_test.go](diagnose/diagnose_test.go)): the mark under tabs, accents and
  the end of the program; one program for each hint; the colours change nothing but colours.
- **Highlighting** ([editor/editor_test.go](editor/editor_test.go)): the TextMate grammar is applied as an editor
  applies it and compared with the lexer, on every program of the compiler and on thousands of random lists of
  tokens.
- **The command** ([internal/cli/cli_test.go](internal/cli/cli_test.go)): where a program comes from, exit statuses,
  mistakes, colours and `NO_COLOR`. `TestDemo` plays the demonstration, the end-to-end run, whose nine steps fail
  when their output is not what they describe.

```sh
./run compilers/tatu-language test
```

When a change to an output is meant, `go test ./reference -update` writes the outputs in both READMEs again, and
`git diff` shows what changed. `test.sh` sets `TATU_REQUIRE_RARS`, so that in the image a missing RARS fails the
tests instead of skipping them.

## Limitations

- A Tatu program reads no input, and `print` writes whole lines of ints: a triangle with one row per line cannot be
  printed without a `print` for each length.
- The comparison is between one compiler and one way of writing each routine by hand, on the samples of this work.
  It counts instructions and cache misses, and not cycles: there is no pipeline, and every instruction counts the
  same, `mul` too. The [pipeline simulator](../../computer-organization/pipeline-simulator/README.md) counts the cycles
  of `factorial`, `gcd` and `stirling-second`.
- The versions written by hand read their size from standard input and the samples have it in the source, so the
  whole programs differ by a few instructions besides the routine; the table of the routine does not have that
  difference.
- `tatu compare` knows three samples. `gcd` has no version by hand in this repository, and the `fibonacci` of the
  RISC-V exercises counts its calls inside the routine, so it is not compared.
- When the stack runs out or the steps end, `tatu run` says so and does not show what the program had printed.
- The highlighting paints a `/*` that is never closed as a comment, where the lexer reads two operators. The
  extension was not opened in an editor: the tests apply its expressions line by line, with the rules of TextMate
  grammars that it uses.
- The assembly was run in RARS only, not in Ripes.

## Beyond the assignment

- **A playground.** `tatu run` compiles and runs a file, a sample, standard input or `--text` in one step, with
  coloured errors, a mark under the place and hints for fourteen common mistakes. `--stats` adds what the run cost,
  and `--interpret` runs without RARS. `tatu show` prints a program in colours.
- **Syntax highlighting** for Visual Studio Code and other editors, checked against the lexer.
- **A reference that is tested.** The examples, the grammar, the tokens, the operators and the measured tables are
  checked each time the tests run.
- **A second factorial by hand**, with `mul`, so that the instruction set and the compiler are not mixed up in
  one number.
- **Five sizes of cache, and misses next to hit rates**, `--size N` for other sizes and `--traces DIR` to keep the
  traces for the [cache simulator](../../computer-organization/cache-simulator/README.md):

  ```sh
  ./run compilers/tatu-language run compare --traces build/traces stirling-second
  ./run computer-organization/cache-simulator run compare ../../compilers/tatu-language/build/traces/stirling-second-8-compiled.trace --cache-size 256
  ```

- **The two routines side by side**, with `tatu beside factorial`.
- **A demonstration.** `./run compilers/tatu-language demo` plays nine steps, from a program in colours to the
  comparison. It stops if a step prints something else than it describes; `--no-color` or `NO_COLOR` turns off its
  colours.

## References

- AHO, A. V.; LAM, M. S.; SETHI, R.; ULLMAN, J. D. *Compiladores: princípios, técnicas e ferramentas*. 2. ed.
  Pearson Addison Wesley, 2008. Tokens and regular definitions, grammars and precedence, scopes, frames and
  calling sequences.
- PATTERSON, D. A.; HENNESSY, J. L. *Computer organization and design RISC-V edition: the hardware software
  interface*. 2nd ed. Morgan Kaufmann/Elsevier, 2021. Procedures, registers and the stack of RISC-V, and caches.

See the [compilers references](../../docs/references/compilers.md).
