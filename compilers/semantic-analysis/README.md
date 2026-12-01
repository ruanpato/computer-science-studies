**English** · [Português](README.pt-BR.md)

# Semantic analysis: annotated syntax tree and translation scheme

The second stage of the compiler of this repository: it takes the parse tree that the
[front end](../front-end/README.md) builds for a Tatu program and evaluates a syntax-directed translation
scheme over it. Each production of the grammar has its semantic rules; inherited attributes carry the
scope and the enclosing function down the tree, synthesized attributes carry types, constant values and
nodes up. On the way the rules fill a symbol table with nested scopes, check the types, report each
semantic error with its line and column, and build the annotated syntax tree that the back end generates
code from. The command `sema` shows every piece: the attributes, the rules, their dependency graphs, the
evaluation step by step, the symbol table and the annotated tree.

| | |
|---|---|
| Area | [Compilers](../README.md) |
| Language and tools | Go 1.27, standard library only; the parser of `compilers/front-end` |
| Runs in | `go` |

The work is in Go, like the front end and the lexer generator before it, so that it imports the parser
as a package and the back end imports this analysis in turn.

## What it asks

The semantic analysis of the compiler: what the grammar cannot say about a program is checked by rules
attached to its productions.

- Define the attributes of each grammar symbol and the semantic rules of each production.
- Keep a symbol table with nested scopes for variables and functions.
- Evaluate synthesized and inherited attributes over the syntax tree.
- Check the types of expressions, assignments, conditions and calls.
- Report undeclared names, names declared twice and type mismatches, with the line and the column.
- Print the annotated tree with the attribute values of each node.
- Explain the translation scheme, following one program from the tree to its annotations.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run compilers/semantic-analysis test     # gofmt, go vet and every test
./run compilers/semantic-analysis demo     # a tour of every command, without input
./run compilers/semantic-analysis run tree examples/winter.tatu        # the annotated syntax tree
./run compilers/semantic-analysis run check examples/mistakes.tatu     # every semantic error, with its place
./run compilers/semantic-analysis shell    # open a shell in the same image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments.

### Natively

The module needs the front end, the lexer generator and the automata toolkit next to it, as in this
repository: its `go.mod` points to them with `replace` lines.

| System | Requirements | Build and run |
|---|---|---|
| Linux | Go 1.27 or newer | `cd compilers/semantic-analysis && go test ./... && go run ./cmd/sema demo` |
| macOS | Go 1.27 or newer (`brew install go`) | `cd compilers/semantic-analysis && go test ./... && go run ./cmd/sema demo` |
| Windows | Go 1.27 or newer (`winget install GoLang.Go`) | `cd compilers\semantic-analysis; go test ./...; go run ./cmd/sema demo` |

### Commands

```text
check FILE...      the semantic errors of each program, or a summary (exit status 1 on errors)
tree FILE          the annotated syntax tree (--positions; --cst: the annotated parse tree)
symbols FILE       the symbol table: each scope, with its symbols, their kinds, types and slots
trace FILE         the evaluation node by node (--copies: the copy rules too)
dot FILE           the annotated syntax tree for Graphviz
run FILE           run main by walking the annotated tree
attributes         the attributes of each grammar symbol, inherited or synthesized
scheme [WHICH]     the semantic rules of a production, a non-terminal or all (--inline: in braces)
deps N             the dependency graph of production N and an order of evaluation (--dot)
```

`--text TEXT` reads a program from the command line instead of a file. Errors exit with status 1 (a
program with errors) or 2 (a bad command line), and say what to do next. Colours turn off with
`--no-color` or the `NO_COLOR` variable. The sample programs are in [examples](examples/) and in the
[examples of the front end](../front-end/examples/); both sets are built into `sema`, so a name such as
`examples/first-burrow.tatu` that is not on disk is read from them.

## The rules of Tatu

The grammar is the one of the [front end](../front-end/README.md#the-grammar-of-tatu). The semantic
analysis adds:

- **Types.** `int` is a signed integer of 32 bits in two's complement, whose operations wrap around;
  division truncates toward zero. `bool` is `true` or `false`. `void` is only the result of a function.
- **Operators.** `+ - * / %` and the unary `-` take ints and give an int; `< <= > >=` take ints and give a
  bool; `== !=` take two values of the same type; `&& || !` take bools. A division or remainder by the
  constant 0 is an error.
- **Scopes.** The program scope holds `print` and every function and global, so a function may call one
  declared below it, and two functions may call each other. Each function has a scope for its parameters
  and its body; each block inside opens one more. An inner declaration hides an outer one of the same
  name; two declarations of one name in the same scope are an error, and so is a local that repeats a
  parameter. A local exists from the end of its declaration: `int naps = naps + 1;` reads an outer
  `naps`.
- **Globals** have an initial value that is a constant: literals and operators, without names or calls.
  The analysis computes it. **Locals** without a value start at 0.
- **Functions.** A call takes as many arguments as the function has parameters, each of the parameter's
  type. A function that returns `int` or `bool` must return a value of that type on every path; a `void`
  function returns without a value and cannot be part of an expression.
- **`print`** is built in: it takes one or more ints and writes them on one line, separated by spaces.
- **`main`** must exist, take no parameters and return `int` or `void`.

## The translation scheme

### Attributes

| Symbol | Inherited | Synthesized |
|---|---|---|
| `program` | | `node` |
| `decls` | `env`: the program scope | `sigs`: the name and type of each declaration; `nodes` |
| `decl` | `env` | `sig`, `node` |
| `type` | | `type` |
| `params`, `param` | `env`: the scope of the function | `types` or `type`; `nodes` or `node` |
| `block` | `env`; `fn`: the function; `fresh`: whether it opens a scope | `returns`: every path returns; `node` |
| `stmts`, `stmt`, `if` | `env`, `fn` | `returns`; `nodes` or `node` |
| `expr` … `primary` (8 levels) | `env` | `type`; `val`: the constant value or ⊥; `node` |
| `call`, `args` | `env` | `type` or `types`; `node` or `nodes` |
| `IDENT`, `NUMBER` | | `lexeme`, `lexval`, from the lexer |

`sema attributes` prints them with their meanings.

### Rules

All 60 productions have their rules in [sema/rules.go](sema/rules.go), written as equations: `X.a = …`
defines an attribute, and the other lines are actions, a check that reports an error or a declaration in
the symbol table. `sema scheme` prints them; `sema scheme --inline` writes them as a translation scheme,
with each action where a left-to-right pass meets it. Three of them:

```text
$ sema scheme 16
 16  stmt → type IDENT "=" expr ";"  @Local
       before expr    expr.env = stmt.env
       at the end     check type.type ≠ void and expr.type = type.type
                      declare(stmt.env, IDENT.lexeme, local, type.type)
                      stmt.returns = false
                      stmt.node = Local(expr.node)

$ sema scheme 40
 40  sum → sum₁ "+" product  @Add
       before sum₁    sum₁.env = sum.env
       before product product.env = sum.env
       at the end     check sum₁.type = int and product.type = int
                      sum.type = int
                      sum.val = fold(+, sum₁.val, product.val)
                      sum.node = Add(sum₁.node, product.node)

$ sema scheme 13
 13  block → "{" stmts "}"  @Block
       before stmts   stmts.env = if block.fresh then scope(block.env) else block.env
                      stmts.fn = block.fn
       at the end     block.returns = stmts.returns
                      block.node = Block(stmts.nodes)
```

The definition is L-attributed: no inherited attribute depends on a symbol to its right, which a test
checks over all 60 productions, so one depth-first pass from left to right computes almost everything.
The exception is `program → decls`: the program scope, `decls.env`, is built from `decls.sigs`, which
`decls` synthesizes. That is what lets a function call another declared below it, and it costs a pass:
the evaluator first visits the declarations for their signatures only, then for everything else.
`sema deps 1` shows it, and `sema deps 40` the dependency graph of a sum.

### One program, from the tree to its annotations

The armadillo's first burrow, from the front end:

```text
// The armadillo's first burrow: two rooms, and three more on each of four levels.
int main() {
    int rooms = 2 + 3 * 4;
    return rooms;
}
```

`sema trace` follows the evaluation. `→` enters a node of the parse tree with the inherited attributes
its parent gave it, `←` leaves it with the synthesized ones; the rules that only copy attributes, such
as `expr → and`, are skipped (`--copies` shows them).

```text
$ sema trace examples/first-burrow.tatu
→ 1 program → decls
  pass 1: decls.sigs, the names and types of the declarations
  function main: int()
  pass 2: every other attribute, depth first, from left to right
  → 3 decls → decl  ↓ env=program
    → 5 decl → type IDENT "(" ")" block  ↓ env=program
      → 7 type → INT
      ← 7 type → INT  ↑ type=int
      → 13 block → "{" stmts "}"  ↓ env=function main fn=main fresh=false
        → 14 stmts → stmts stmt  ↓ env=function main fn=main
          → 14 stmts → stmts stmt  ↓ env=function main fn=main
            → 15 stmts → ε  ↓ env=function main fn=main
            ← 15 stmts → ε  ↑ returns=false nodes=[]
            → 16 stmt → type IDENT "=" expr ";"  ↓ env=function main fn=main
              → 7 type → INT
              ← 7 type → INT  ↑ type=int
              → 40 sum → sum "+" product  ↓ env=function main
                → 50 primary → NUMBER  ↓ env=function main
                ← 50 primary → NUMBER  ↑ type=int val=2 node=Number 2
                → 43 product → product "*" unary  ↓ env=function main
                  → 50 primary → NUMBER  ↓ env=function main
                  ← 50 primary → NUMBER  ↑ type=int val=3 node=Number 3
                  → 50 primary → NUMBER  ↓ env=function main
                  ← 50 primary → NUMBER  ↑ type=int val=4 node=Number 4
                ← 43 product → product "*" unary  ↑ type=int val=12 node=Mul
              ← 40 sum → sum "+" product  ↑ type=int val=14 node=Add
              declare(function main, rooms, local, int): slot 0
            ← 16 stmt → type IDENT "=" expr ";"  ↑ returns=false node=Local rooms
          ← 14 stmts → stmts stmt  ↑ returns=false nodes=[Local rooms]
          → 22 stmt → "return" expr ";"  ↓ env=function main fn=main
            → 53 primary → IDENT  ↓ env=function main
            ← 53 primary → IDENT  ↑ type=int val=⊥ node=Name rooms
          ← 22 stmt → "return" expr ";"  ↑ returns=true node=Return
        ← 14 stmts → stmts stmt  ↑ returns=true nodes=[Local rooms, Return]
      ← 13 block → "{" stmts "}"  ↑ returns=true node=Block
    ← 5 decl → type IDENT "(" ")" block  ↑ sig=main: int() node=Function main
  ← 3 decls → decl  ↑ sigs=[main] nodes=[Function main]
← 1 program → decls  ↑ node=Program
```

Step by step:

1. Pass 1 reads the one declaration and puts `main: int()` in the program scope.
2. `decl → type IDENT "(" ")" block` opens the scope of `main` and hands it to the body with `fn=main`
   and `fresh=false`, so the body shares the scope of the (absent) parameters.
3. In `int rooms = 2 + 3 * 4;` the expression gets `env` first. The leaves synthesize `type=int` and their
   values; `product` folds `3 * 4` to 12 and `sum` folds `2 + 12` to 14. Only then is `rooms` declared,
   in slot 0 of `main`, and the check `int = int` passes.
4. `return rooms;` looks `rooms` up in `env` and finds the local; its value is not known before the
   program runs (`val=⊥`). The check compares its type with `fn`, which returns int, and the statement
   synthesizes `returns=true`.
5. `stmts` combines `returns=false` and `returns=true` into true, so the body of `main` always returns,
   and the check of the function passes.

The result is the annotated syntax tree:

```text
$ sema tree --positions examples/first-burrow.tatu
Program  @2:1
└── Function main  type=int()  locals=1  returns=true  @2:5
    └── Block  scope=function main  returns=true  @2:12
        ├── Local rooms  type=int  slot=0  @3:9
        │   └── Add  type=int  value=14  @3:19
        │       ├── Number 2  type=int  value=2  @3:17
        │       └── Mul  type=int  value=12  @3:23
        │           ├── Number 3  type=int  value=3  @3:21
        │           └── Number 4  type=int  value=4  @3:25
        └── Return  returns=true  @4:5
            └── Name rooms  type=int  of=local rooms (slot 0)  @4:12

$ sema symbols examples/first-burrow.tatu
  scope            name   kind      type            slot  declared
  ────────────────────────────────────────────────────────────────
  program          print  built-in  void(int, ...)  —     —
                   main   function  int()           0     2:5
    function main  rooms  local     int             0     3:9

parameters+locals of each function: main 0+1
```

`sema tree --cst` prints the annotated parse tree instead: every node of the parse tree with `↓` its
inherited and `↑` its synthesized attributes.

### Errors

```text
$ sema check examples/mistakes.tatu
examples/mistakes.tatu:3:6: semantic error: the initial value of the global deep must be a constant: literals and operators, without names or calls
  bool deep = burrows > 2;
       ^
examples/mistakes.tatu:6:9: semantic error: the condition of if must be bool, not int
      if (depth) { return 1; }
          ^
examples/mistakes.tatu:7:5: semantic error: depth is int, but the value assigned to it is bool
      depth = true;
      ^
examples/mistakes.tatu:8:12: semantic error: the function snore is not declared
      return snore(depth);
             ^
examples/mistakes.tatu:12:19: semantic error: dig takes 1 argument, not 2
      int burrows = dig(1, 2);
                    ^
examples/mistakes.tatu:13:9: semantic error: burrows is already declared in this scope, as the local at 12:9
      int burrows = 0;
          ^
examples/mistakes.tatu:14:19: semantic error: the operands of + must be int, but the right one is bool
      print(burrows + deep);
                    ^
✘ examples/mistakes.tatu: 7 semantic errors
```

The analysis goes on after an error and reports all of them. An expression whose mistake was reported
gets the error type, written `?`, which matches every type, so one undeclared name gives one error and
not one more for each operator above it. A program that does not parse gets the error of the front end.

## Using the annotated tree from the back end

The package [sema](sema/) analyses a program in one call. Another Go module of the repository imports it
with `replace` lines for this module, the front end, the lexer generator and the automata toolkit, as
this module's [go.mod](go.mod) does for the last three.

```go
res, err := sema.Analyse(src, sema.Options{})
// err is a tatu.LexicalErrors or a *parser.SyntaxError from the front end (res is nil), or
// sema.Errors, each with Pos and Message (res holds the tree, with types.Error where mistakes are).
if err != nil {
	return err
}
tree := res.Tree    // *annotated.Node, kind annotated.Program
table := res.Table  // *symtab.Table
```

[annotated.Node](annotated/annotated.go) has a `Kind`, a `Pos`, `Children`, and the annotations:

| Kind | Children | Annotations |
|---|---|---|
| `Program` | the `Global` and `Function` nodes, in the order of the source | `Scope`: the program scope |
| `Global` | its initial value | `Sym`: the global, with `Slot` and `Value`; `Type`; `Const`, `Value` |
| `Function` | one `Param` per parameter, then the `Block` of the body | `Sym`: the function, with `Sig`, `Params` and `Locals`; `Type`: the result; `Scope`; `Returns` |
| `Param` | none | `Sym`, `Type` |
| `Block` | its statements | `Scope`: the scope it opens (the body of a function has the scope of the function); `Returns` |
| `Local` | its initial value, or none, and then it starts at 0 | `Sym`: the local, with `Slot`; `Type` |
| `Assign` | the value | `Sym`: the variable; `Type` |
| `If` | the condition, the `Block`, and the else: a `Block`, an `If` or none | `Returns` |
| `While` | the condition and the `Block` | `Returns` |
| `Return` | the value, or none | `Sym`: the function it returns from; `Returns` |
| `Call` | the arguments | `Sym`: the function, or the built-in `print`; `Type`: the result |
| `Or` … `Ge` | the two operands | `Type`: bool; `Const`, `Value` when the value is known |
| `Add` … `Mod` | the two operands | `Type`: int; `Const`, `Value` |
| `Not`, `Neg` | the operand | `Type`; `Const`, `Value` |
| `Name` | none | `Sym`: the variable; `Type` |
| `Number`, `True`, `False` | none | `Type`; `Const`; `Value` (a bool is 1 or 0) |

Every node has the position of its operator, keyword or name, the same as the abstract tree of the front
end. A [symtab.Symbol](symtab/symtab.go) says where a variable lives: a global by its `Slot` among the
globals, with its initial `Value`; a parameter by its `Slot` among the parameters of its function; a
local by its `Slot` among all the locals of its function, whatever block declares it, so
`len(f.Locals)` is the number of words its frame needs for locals. Two variables of the same name are
different symbols, so the back end can tell them apart by the pointer or by `ID`.

[annotated.Fold](annotated/annotated.go) computes an operator on two ints as RV32 does, and the
[interpreter](interp/interp.go) runs a program by walking the tree: `sema run` uses it, and the
[back end](../back-end/README.md) compares the output of its RISC-V code with it.

## Concepts

- **Synthesized and inherited attributes.** A synthesized attribute of a node is computed from its
  children, as the type of a sum from the types of its operands; an inherited one from its parent and
  siblings, as the scope of a statement.
- **SDD and SDT.** A syntax-directed definition attaches equations to productions; a translation scheme
  places them as actions inside the bodies. An L-attributed definition becomes a translation scheme that
  one depth-first pass from left to right can run.
- **Dependency graphs.** The equations of a production say which attribute is computed from which; a
  topological order of the graph is an order of evaluation, and a cycle means there is none.
- **Symbol table.** A tree of scopes, each a map from names to symbols; a name is looked up from the
  innermost scope outward. Entering a block opens a scope; leaving it closes it.
- **Type checking.** Each operator, assignment, condition, call and return checks the types the rules
  synthesized; the error type stops one mistake from causing others.

The full explanation is in [Semantic analysis: attributes, translation schemes and type checking](../notes/semantic-analysis.md).

## Tests

- **The scheme** ([sema/scheme_test.go](sema/scheme_test.go)): each of the 60 productions has one rule;
  each rule defines every synthesized attribute of its head and every inherited attribute of its body
  exactly once and reads only attributes its symbols have; the definition is L-attributed, with the one
  equation that needs a pass before; the subscripts of repeated symbols; the dependency graph of a sum and
  the placement of the actions of a local, drawn by hand.
- **Valid programs** ([sema/sema_test.go](sema/sema_test.go)): the golden annotated trees, with every
  attribute and position, of the programs in [sema/testdata/valid](sema/testdata/valid/), of the samples of
  this work and of the front end, and of the program of the lexer generator.
- **Semantic errors**: the 43 programs of [sema/testdata/errors.txt](sema/testdata/errors.txt), each with
  the errors written by hand: undeclared names, names declared twice, every kind of type mismatch, calls,
  returns, missing returns, `main`, globals that are not constants, division by zero and numbers too large.
- **Attributes by hand**: constant values folded in 32 bits, which declaration each use of a name means in
  four nested scopes, the slots, and the `returns` attribute of each kind of statement.
- **Comparison with the front end**: the annotated tree of every valid program has the shape and the
  positions of the abstract tree the front end derives from the same parse tree.
- **Comparison with a reference**: 600 random constant expressions of both types fold to the value
  computed apart from the analysis, in 64 bits cut to 32; 300 random operations print, when run, the value
  that the analysis folds for the same operation on constants.
- **A property**: renaming any one use of a name in any valid program gives exactly one error, at that
  use: every use resolves through the symbol table, and errors do not cascade.
- **Interpreter** ([interp/interp_test.go](interp/interp_test.go)): what each sample program prints, worked
  out by hand; recursion, `&&` and `||` that skip their right operand, locals that start at 0; runtime
  errors.
- **Command** ([internal/cli/cli_test.go](internal/cli/cli_test.go)): each command, colours and
  `NO_COLOR`, the messages and exit status of mistakes. `TestDemo` plays the demonstration, which is the
  end-to-end run: each step fails when its output is not what it describes.
- **Units**: types and signatures, scopes and slots, the arithmetic of `Fold`, the drawings.

```sh
./run compilers/semantic-analysis test
```

When a change to the trees is meant, `go test ./sema -update` writes the expected trees again, and
`git diff` shows what changed.

## Limitations

- The analysis needs a program that parses: a syntax error stops the front end, and then no semantic
  rule runs.
- Tatu has two types and no conversions, arrays, strings or pointers, so type checking is equality of
  types; there is no overloading, no inference and no coercion.
- The `returns` attribute does not look at the values of conditions, except `while (true)`: a function
  whose body ends in `if (true) { return 1; }` is reported as missing a return.
- `int` literals go up to 2147483647; the smallest int is written `-2147483647 - 1`.
- Constant expressions are folded only when both operands are constants: `x * 0` is not 0 for the
  analysis. Optimisations belong to the back end.
- No warnings: an unused variable, a value never read or code after a return pass in silence.
- The interpreter stops after ten million steps or ten thousand nested calls; it is a reference for small
  programs, not a fast way to run them.

## Beyond the assignment

- **The dependency graph of any production.** `sema deps 40` lists what each attribute is computed from
  and an order of evaluation, and says whether the production is L-attributed;
  `sema deps --dot 40 | dot -Tsvg` draws it, with the attributes of each symbol in a box and the inherited
  ones dashed.
- **The translation scheme, printed from the rules.** `sema scheme --inline stmt` writes the actions in
  braces where a left-to-right pass meets them, placed by the program from the equations.
- **A check of the scheme itself.** The tests read the equations and check that the definition is complete
  and L-attributed, so a rule added to the grammar without its equations fails.
- **The annotated parse tree and a trace.** `sema tree --cst` and `sema trace` show the attributes on the
  parse tree, as the textbooks draw them.
- **Graphviz.** `sema dot examples/winter.tatu | dot -Tsvg > winter.svg` draws the annotated tree.
- **An interpreter.** `sema run` runs a program on its annotated tree, as a reference for the back end.
- **Error recovery.** The error type keeps one mistake to one message, and every error of a program is
  reported at once.
- **A demonstration.** `./run compilers/semantic-analysis demo` plays sixteen steps, from the attributes to
  running a program, without input.

## References

- AHO, A. V.; LAM, M. S.; SETHI, R.; ULLMAN, J. D. Compiladores: princípios, técnicas e ferramentas. 2. ed.
  Pearson Addison Wesley, 2008. See [compilers references](../../docs/references/compilers.md).
- KNUTH, D. E. Semantics of context-free languages. Mathematical Systems Theory, 2(2), 1968.
