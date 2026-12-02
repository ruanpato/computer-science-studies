**English** · [Português](semantic-analysis.pt-BR.md)

# Semantic analysis: attributes, translation schemes and type checking

A grammar says how a program is written, not whether it makes sense: `rooms = true;` parses whether or
not `rooms` exists and whatever its type. Semantic analysis checks what the grammar cannot, by attaching
values, called attributes, to the symbols of the grammar and rules that compute them to its productions.
The same rules build the annotated tree that code generation reads.

**Before reading:** [Bottom-up parsing](bottom-up-parsing.md), for grammars, productions and parse trees.
**In this repository:** the [semantic analysis](../semantic-analysis/README.md) of Tatu, on the parse
tree of the [front end](../front-end/README.md).

## Attributes

An attribute is a value attached to a grammar symbol, and so to each node of a parse tree labelled by
that symbol: the type of an expression, its value, the scope where its names are looked up. Each
production carries semantic rules that say how to compute the attributes of the symbols in it.

There are two kinds, by the direction their information flows:

- a **synthesized** attribute of a node is computed from the attributes of its children (and its own): it
  goes up the tree. The type of `2 + 3` comes from the types of `2` and `3`.
- an **inherited** attribute of a node is computed by its parent, from the parent's attributes and those
  of its siblings: it goes down the tree. The scope where `rooms` is looked up comes from the statement
  around it.

Terminals have only synthesized attributes, which come from the lexer: `IDENT.lexeme`, `NUMBER.lexval`.

### Worked example

The rules of a sum in Tatu, with `sum₁` for the occurrence of `sum` in the body:

```math
\mathit{sum} \to \mathit{sum}_1 \;\texttt{+}\; \mathit{product}
\qquad
\begin{aligned}
\mathit{sum}_1.\mathit{env} &= \mathit{sum}.\mathit{env} \qquad
\mathit{product}.\mathit{env} = \mathit{sum}.\mathit{env}\cr
\mathit{sum}.\mathit{type} &= \mathtt{int} \quad\text{(after checking that both operands are int)}\cr
\mathit{sum}.\mathit{val} &= \mathit{fold}(+,\ \mathit{sum}_1.\mathit{val},\ \mathit{product}.\mathit{val})
\end{aligned}
```

For `int main() { return 2 + 3 * 4; }`, the part of the parse tree for the expression, after the
evaluation, with each chain of single children written on one line (`sema tree --cst` prints the whole
tree):

```text
sum (40)  ↓ env=function main  ↑ type=int val=14 node=Add
├── sum (42)  ↓ env=function main  ↑ type=int val=2 node=Number 2
│   └── product → unary → primary → NUMBER 2
├── "+"
└── product (43)  ↓ env=function main  ↑ type=int val=12 node=Mul
    ├── product → unary → primary → NUMBER 3       ↑ val=3
    ├── "*"
    └── unary → primary → NUMBER 4                 ↑ val=4
```

`env` went down from the statement to every node of the expression; `type` and `val` came up from the
numbers, and `val` was folded on the way: $3 \times 4 = 12$, then $2 + 12 = 14$. A parse tree with the
attribute values at its nodes is an **annotated parse tree**.

## Syntax-directed definitions and translation schemes

A **syntax-directed definition** (SDD) is a grammar with a set of rules per production, written as
equations, with no order: $X.a = f(\ldots)$. Rules with side effects, such as adding a name to a table
or reporting an error, are allowed as long as their order does not matter, or is fixed by a dependency.

A **syntax-directed translation scheme** (SDT) writes the same rules as actions inside the bodies of the
productions, between braces, at the place where they run. Reading a body from left to right, an action
runs once everything to its left has been evaluated:

```text
stmt → type IDENT "=" { expr.env = stmt.env } expr ";"
       { check type.type = expr.type; declare(stmt.env, IDENT.lexeme, local, type.type);
         stmt.node = Local(expr.node) }
```

The order is the point: the declaration comes after `expr`, so in `int naps = naps + 1;` the `naps` on the
right is the one of an outer scope, and the new one exists only from the end of its declaration.

### How it works: from an SDD to an SDT

1. Put each rule that computes an inherited attribute of a body symbol $X$ right before $X$.
2. Put every other rule, the synthesized attributes of the head and the actions, at the end of the body.
3. Run the scheme by a depth-first traversal of the parse tree, from left to right: at each node, run the
   actions in the order they appear in its production, visiting each child where it stands.

`sema scheme --inline` prints the scheme of Tatu built exactly this way from its equations.

### S-attributed and L-attributed definitions

The step above only works when every action finds its inputs already computed:

- an **S-attributed** definition has only synthesized attributes; a bottom-up parser can evaluate it
  while it reduces, since each reduction has the children's attributes on its stack.
- an **L-attributed** definition also has inherited attributes, but an inherited attribute of $X_i$ in
  $A \to X_1 X_2 \cdots X_n$ may depend only on
  - the inherited attributes of $A$,
  - any attribute of $X_1, \ldots, X_{i-1}$, the symbols to the left of $X_i$,
  - the attributes of $X_i$ itself, as long as they form no cycle.

  One depth-first pass from left to right evaluates it.

Tatu's definition is L-attributed, with one rule that takes the third case:

$$
\mathit{program} \to \mathit{decls}
\qquad
\mathit{decls}.\mathit{env} = \mathit{scope}(\mathit{program},\ \mathtt{print},\ \mathit{decls}.\mathit{sigs})
$$

The program scope holds the signatures of all declarations, so that a function may call one written
below it. `decls.sigs` is synthesized by `decls` itself and does not depend on `decls.env`, so there is no
cycle, but a single pass enters `decls` before it has computed `decls.sigs`. The evaluator visits the
declarations twice: first for their names and types only, then for everything else. This is why C needs
prototypes and Tatu does not.

## Dependency graphs

The rules of a production define a **dependency graph**: one node per attribute instance, and an edge
$b \to a$ when $a$ is computed from $b$. For the sum:

```mermaid
flowchart BT
    senv["sum.env"] --> s1env["sum₁.env"]
    senv --> penv["product.env"]
    s1type["sum₁.type"] --> check["check: both int"]
    ptype["product.type"] --> check
    s1val["sum₁.val"] --> sval["sum.val"]
    pval["product.val"] --> sval
    s1node["sum₁.node"] --> snode["sum.node"]
    pnode["product.node"] --> snode
```

Over a whole parse tree, the graphs of its productions join into one. Any **topological order** of that
graph, an order in which each attribute comes after all it depends on, is an order of evaluation; a
cycle means there is none.

### How it works: a topological order

```text
in[v] = number of edges into v, for every node v
order = []
while some node v has in[v] = 0 and is not in order:
    append v to order
    for each edge v → w: in[w] = in[w] - 1
if order misses a node: the graph has a cycle
```

### Cost

Each node and each edge is handled once: $O(V + E)$ for a graph of $V$ attribute instances and $E$
dependencies. An L-attributed definition skips building the graph altogether: its order is fixed in
advance by the traversal, in time linear in the size of the tree.

### In the code

`sema deps 40` prints the graph above and the order
`sum.env, sum₁.env, product.env, sum₁.type, …`; `sema deps --dot 40` draws it. `LAttributed` in
[sema/scheme.go](../semantic-analysis/sema/scheme.go) checks the three cases above for every production.

## The symbol table

The **symbol table** maps each name to what it means: its kind (function, global, parameter, local), its
type and where it lives. Names are declared in **scopes**, which nest: in Tatu, the program, each
function, and each block inside a function. A scope is a map from names to symbols with a link to the
scope around it.

- **Declare** a name: add it to the current scope, unless the current scope has it already, which is an
  error. A name of an outer scope may be declared again: the new one **hides** the old one.
- **Look up** a name: search the current scope, then the one around it, and so on to the program scope;
  not found anywhere means not declared.
- **Enter** a block: open a scope inside the current one. **Leave** it: go back to the scope around it.

### Worked example

`testdata/valid/scopes.tatu` of the semantic analysis:

```text
int acorns = 1;
int stash(int acorns) {
    int hidden = acorns;          // the parameter
    {
        int acorns = hidden * 10; // a new local, in the inner block
        { hidden = acorns + 1; }  // that local
    }
    return hidden + acorns;       // the parameter again: the block is closed
}
```

```mermaid
flowchart TD
    P["program: print, acorns (global), stash, main"] --> F["function stash: acorns (parameter), hidden (local, slot 0)"]
    F --> B1["block 6:5: acorns (local, slot 1)"]
    B1 --> B2["block 8:9: nothing"]
    P --> M["function main: total (local, slot 0)"]
    M --> B3["block 17:5: total (local, slot 1)"]
```

Looking `acorns` up from the innermost block finds the local of slot 1; from `return`, the scope of the
function, it finds the parameter. The locals of a function are numbered across all its blocks, so the
back end gives each a word of the frame of `stash`, two in all.

### Cost

With a hash map per scope, declaring is $O(1)$ on average and a lookup is $O(d)$ for a name found $d$
scopes out. Nesting is shallow in practice, so lookups are nearly constant.

### In the code

[symtab/symtab.go](../semantic-analysis/symtab/symtab.go): `Declare`, `Lookup`, `Open`. In the scheme the
scope is the inherited attribute `env`; `block.fresh` says whether a block opens a scope of its own, which
the body of a function does not, so that a local cannot repeat a parameter.

## Type checking

A **type system** gives each expression a type by rules over its parts, and type checking applies the
rules, reporting where they fail. The rules are often written as inferences: above the line what must
hold, below the line what follows. With $\Gamma$ the scope:

$$
\frac{\Gamma \vdash e_1 : \mathtt{int} \qquad \Gamma \vdash e_2 : \mathtt{int}}
     {\Gamma \vdash e_1 + e_2 : \mathtt{int}}
\qquad
\frac{\Gamma \vdash e_1 : t \qquad \Gamma \vdash e_2 : t}
     {\Gamma \vdash e_1 == e_2 : \mathtt{bool}}
\qquad
\frac{\Gamma(x) = t}{\Gamma \vdash x : t}
$$

$$
\frac{\Gamma(f) = t_1 \times \cdots \times t_n \to t \qquad \Gamma \vdash e_i : t_i \ (1 \le i \le n)}
     {\Gamma \vdash f(e_1, \ldots, e_n) : t}
$$

In an SDD, the type is a synthesized attribute and each rule is the check of one production. Statements
have no type but are checked too: the condition of `if` and `while` must be `bool`, an assignment needs
the type of its variable, and `return e` the result type of the function, which comes down as the
inherited attribute `fn`.

### Errors that do not cascade

When `ghost` is not declared, `(ghost + 1) * 2` should give one error, not three. The checker gives the
erroneous expression a special **error type** that matches every type: `+` sees an operand of the error
type, reports nothing and passes the error type up, and so does `*`. The analysis goes on, and every
independent mistake of the program is reported at once.

### Paths that return

A function that returns a value must do so on every path. A synthesized attribute $\mathit{returns}$
says whether every path through a statement ends in a return:

$$
\begin{aligned}
\mathit{returns}(\texttt{return}\ e) &= \mathit{true}\\
\mathit{returns}(s_1; \ldots; s_n) &= \mathit{returns}(s_1) \lor \cdots \lor \mathit{returns}(s_n)\\
\mathit{returns}(\texttt{if}\ (c)\ b_1\ \texttt{else}\ b_2) &= \mathit{returns}(b_1) \land \mathit{returns}(b_2)\\
\mathit{returns}(\texttt{while}\ (c)\ b) &= (c \text{ is the constant } \mathtt{true})
\end{aligned}
$$

An `if` without `else` may skip its body, and a `while` may run zero times, unless its condition is the
constant true, when only a return leaves it. The check: a function whose result is not `void` needs
$\mathit{returns}$ true for its body.

### Constant values

A synthesized attribute $\mathit{val}$ holds the value of an expression when it is known before the
program runs, and $\bot$ otherwise. Folding must give what the machine would compute: for ints of 32 bits,

```math
a \oplus b = \big((a \oplus_{\mathbb{Z}} b + 2^{31}) \bmod 2^{32}\big) - 2^{31}
\qquad \oplus \in \{+, -, \times\}
```

so $2147483647 + 1 = -2147483648$, and division truncates toward zero: $-7 / 2 = -3$, $-7 \bmod 2 = -1$.
Tatu uses $\mathit{val}$ to require constant initial values for globals, to reject a division by the
constant 0, and for `while (true)`.

### In the code

The checks are in [sema/rules.go](../semantic-analysis/sema/rules.go), next to the equations they carry
out; `types.Error` is the error type and `annotated.Fold` the arithmetic.

## Common mistakes

- Declaring a name before evaluating its initial value, so that `int x = x;` reads the new, unset `x`
  instead of the outer one or an error.
- Giving a function's body a scope of its own: a local then silently hides a parameter of the same name.
- Reporting a mismatch at every operator above an undeclared name; give the erroneous expression the
  error type instead.
- Writing an inherited attribute that depends on a symbol to its right, and evaluating it in one pass
  anyway: the value read is the one of a node not visited yet.
- Folding constants with the arithmetic of the compiler's own language, in 64 bits, when the target has
  32: the folded value and the computed one then differ.

## Check yourself

1. Which attributes of Tatu are inherited, and why could `type` of an expression not be one?
2. Draw the dependency graph of `relation → sum₁ "<" sum₂` and check with `sema deps 35`.
3. Why does `decls.env` need a pass of its own? What would change in the scheme if every function had to
   be declared before it is called?
4. In `int main() { int a = 1; { int a = a + 1; print(a); } return a; }`, which `a` does each use mean?
   Check with `sema tree --text`.
5. A function can always return and still be reported as missing a return by the $\mathit{returns}$
   attribute. How?

## References

- AHO, A. V.; LAM, M. S.; SETHI, R.; ULLMAN, J. D. *Compiladores: princípios, técnicas e ferramentas*. 2.
  ed. Pearson Addison Wesley, 2008. Chapter 5, on syntax-directed translation: attributes, SDDs and SDTs,
  S- and L-attributed definitions, dependency graphs; and chapter 6, on type checking.
- KNUTH, D. E. Semantics of context-free languages. *Mathematical Systems Theory*, 2(2), 1968. DOI
  10.1007/BF01692511. Where synthesized and inherited attributes come from.

The full list is in the [compilers references](../../docs/references/compilers.md).
