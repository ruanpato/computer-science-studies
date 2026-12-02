**English** · [Português](evaluation-scope-and-closures.pt-BR.md)

# Evaluation, scope and closures

What does a program mean? One way to answer is to write an evaluator: a function that takes an expression and gives
its value. For a small Scheme that function fits in a page, and writing it forces an answer to every question about
names: where one is looked up, how long it lives, and what a procedure remembers. This note builds that evaluator as
rules, follows programs through it, and shows what comes out of one decision, the environment in which the body of a
procedure runs.

**Before reading:** recursion and trees, from
[algebraic data types, pattern matching and recursion](algebraic-data-types-and-recursion.md).
**In this repository:** the [Scheme interpreter](../scheme-interpreter/README.md), whose sessions are the examples
here.

## Programs as data

In Scheme a call is a list with the procedure first: `(+ 1 2)` is 3, and `(* 2 (+ 1 2))` is 6. There is no precedence to
remember, because the parentheses say everything. A list of data is written in the same way, and `quote`, or its short
form `'`, tells the evaluator to leave it alone:

```text
> (+ 1 (* 2 3))
7
> '(+ 1 (* 2 3))
(+ 1 (* 2 3))
> (cdr '(+ 1 (* 2 3)))
(1 (* 2 3))
```

So reading and evaluating are two steps. The **reader** turns text into data: numbers, symbols, strings and lists made
of pairs. The **evaluator** gives that data a meaning. The reader does not know that `if` is special.

A **pair** holds two things, and a list is a chain of pairs that ends in the empty list. `(a b . c)` is a chain that ends
in `c`:

```mermaid
flowchart LR
    subgraph proper["(a b)"]
        p1["pair: a"] --> p2["pair: b"] --> e["()"]
    end
    subgraph dotted["(a b . c)"]
        q1["pair: a"] --> q2["pair: b"] --> c["c"]
    end
```

### Worked example

`'(a . (b . ()))` has the dots written out. The pair of `b` and the empty list is `(b)`, and the pair of `a` and that list
is `(a b)`:

```text
> '(a . (b . ()))
(a b)
> '(a . (b . c))
(a b . c)
```

## Environments

The value of `(* n 2)` depends on what `n` is. An **environment** answers that: it maps names to values. It is a chain of
**frames**, one for each procedure whose body is around the expression, with the global frame at the end. To look a name
up, go from the innermost frame out and take the first one that has it.

$E[x \mapsto v]$ is the environment $E$ with a new frame in front, where $x$ is $v$. $E \vdash e \Downarrow v$ reads "in the
environment $E$, the expression $e$ has the value $v$".

### How it works

Each kind of expression has a rule. Above the line is what has to be found out first:

$$
\frac{}{E \vdash c \Downarrow c}
\qquad
\frac{E(x) = v}{E \vdash x \Downarrow v}
\qquad
\frac{}{E \vdash (\mathtt{quote}\ d) \Downarrow d}
$$

```math
\frac{E \vdash a \Downarrow v \quad v \neq \mathtt{\#f} \quad E \vdash b \Downarrow w}{E \vdash (\mathtt{if}\ a\ b\ c) \Downarrow w}
\qquad
\frac{E \vdash a \Downarrow \mathtt{\#f} \quad E \vdash c \Downarrow w}{E \vdash (\mathtt{if}\ a\ b\ c) \Downarrow w}
```

`if` needs a rule of its own because it must not evaluate both arms. If it were a procedure, `(if (= n 0) 1 (f (- n 1)))`
would call `f` for every `n`, and never end.

A `lambda` gives a **closure**, written $\langle x, b, E \rangle$: the parameter, the body and the environment where the
`lambda` was evaluated. Calling it evaluates the body in that environment with one more frame:

$$
\frac{}{E \vdash (\mathtt{lambda}\ (x)\ b) \Downarrow \langle x, b, E \rangle}
\qquad
\frac{E \vdash f \Downarrow \langle x, b, E' \rangle \quad E \vdash a \Downarrow v \quad E'[x \mapsto v] \vdash b \Downarrow w}{E \vdash (f\ a) \Downarrow w}
$$

The operand `a` is evaluated in $E$, where the call is written, and the body in $E'[x \mapsto v]$, which comes from
where the procedure is written. The whole next section is about that prime.

### Worked example

```text
> (define (scale k) (lambda (n) (* k n)))
> ((scale 3) 14)
42
```

Let $G$ be the global environment, where `scale` is $`\langle \mathtt{k},\ \mathtt{(lambda\ (n)\ (*\ k\ n))},\ G \rangle`$.

1. The operator of `((scale 3) 14)` is a call itself, so it goes first. `scale` is looked up in $G$, and 3 is 3.
2. The body of `scale` is evaluated in $G[\mathtt{k} \mapsto 3]$. It is a `lambda`, so its value is the closure
   $`\langle \mathtt{n},\ \mathtt{(*\ k\ n)},\ G[\mathtt{k} \mapsto 3] \rangle`$.
3. The operand 14 is 14.
4. `(* k n)` is evaluated in $G[\mathtt{k} \mapsto 3][\mathtt{n} \mapsto 14]$: `n` is in the first frame, `k` in the second
   and `*` in $G$. The value is 42.

### In the code

In [Types.hs](../scheme-interpreter/src/Scheme/Types.hs), `Environment` is `Local frame outer` or `Global`, and a
`Closure` holds its `Lambda` and its `Environment`. `evaluate`, in
[Evaluator.hs](../scheme-interpreter/src/Scheme/Evaluator.hs), has one case for each rule, and `apply` has the rule of the
call: it makes the new frame in front of the environment of the closure.

### Cost

With $d$ frames of at most $n$ names each, a lookup takes $O(d \log n)$ here, because a frame is a balanced tree. The
position of a name in the chain is the same each time, since it depends only on where the name is written. A compiler
counts the frames once, before the program runs, and the lookup disappears.

## Lexical and dynamic scope

A name that a procedure uses and does not bind is **free** in it. `k` is free in `(lambda (n) (* k n))`. Who decides what
it means?

- With **lexical scope**, the place where the procedure is written. The body runs in $E'[x \mapsto v]$.
- With **dynamic scope**, the place where it is called. The body runs in $E[x \mapsto v]$.

One symbol in one rule changes, and every program with a free name may change its meaning.

### Worked example

```text
> (define size 10)
> (define (grow n) (+ n size))
> (define (party size) (grow 1))
> (party 500)
11
```

`grow` is called from the body of `party`, where `size` is 500:

| | Environment of the body of `grow` | `size` | Value |
|---|---|---|---|
| lexical | $G[\mathtt{n} \mapsto 1]$ | 10 | 11 |
| dynamic | $G[\mathtt{size} \mapsto 500][\mathtt{n} \mapsto 1]$ | 500 | 501 |

With dynamic scope, whoever writes `party` has to know every free name of every procedure that it calls, at any depth. With
lexical scope, renaming a parameter changes nothing outside its procedure. That is why most languages chose it, and
it is also what lets a compiler know where each variable is.

## Closures and state

`set!` gives a name another value, so a name cannot stand for a value alone: it stands for a **cell**, and the cell holds
the value. Two environments that share a frame share its cells.

### Worked example

```text
> (define (make-counter count)
.   (lambda (step)
.     (set! count (+ count step))
.     count))
> (define sheep (make-counter 0))
> (define goats (make-counter 100))
> (sheep 1)
1
> (sheep 1)
2
> (goats 5)
105
```

Each call of `make-counter` makes a frame with a cell for `count`. The call ends, but the closure that it gave still points to
the frame, so the frame stays. There are two calls, hence two cells:

```mermaid
flowchart RL
    G["global frame: make-counter, sheep, goats"]
    F1["frame: count = 2"] --> G
    F2["frame: count = 105"] --> G
    sheep["sheep: (step) → set! count …"] --> F1
    goats["goats: (step) → set! count …"] --> F2
```

`,env` shows the same thing in the session:

```text
> ,env sheep
#<procedure>
  code: (lambda (step) (set! count (+ count step)) count)
  frame 1: count = 2
  frame 2: the global names
```

Two closures made by the **same** call point to the same frame, so what one sets the other sees. That is all an object
needs: private data in a frame, and the procedures that can reach it. The accounts of
[ant-bank.scm](../scheme-interpreter/examples/ant-bank.scm) are made like this.

A frame that outlives its call cannot be in a stack, where the end of the call frees it. It lives in the heap, and a garbage
collector frees it when nothing reaches it any more. Here that is the collector of Haskell.

## Definitions in a body

Two procedures that call each other need both names at once, whichever is written first. At the top level that is easy:
the names are looked up when the bodies run, and by then both are defined. In a body, the definitions make one frame with a
cell for each name, empty at first, and then run in order:

```text
> (define (pair-up? n)
.   (define (even-left? n) (if (= n 0) #t (odd-left? (- n 1))))
.   (define (odd-left? n) (if (= n 0) #f (even-left? (- n 1))))
.   (even-left? n))
> (pair-up? 10)
#t
> (define (impatient)
.   (define dessert (list 'more dinner))
.   (define dinner 'soup)
.   dessert)
> (impatient)
error: dinner is used before its definition runs
  at input 20, line 2, column 31
      (define dessert (list 'more dinner))
                                  ^
```

The bodies of `even-left?` and `odd-left?` run after both cells have a value. `dessert` needs the value of `dinner` while
its cell is still empty.

## Derived forms

`let` needs no rule. A variable with a value is the parameter of a procedure that is called at once:

```text
> ,expand (let ((a 1) (b 2)) (+ a b))
((lambda (a b) (+ a b)) 1 2)
```

This also says what the values of a `let` can see: they are operands, so they are evaluated outside, where `a` and `b` are
not bound yet. `let*` is one `let` inside the other, and `cond` is a chain of `if`.

`or` is harder. `(or a b)` is `a` when it is not false, and `(if a a b)` would evaluate `a` twice. It needs a variable for the
value, and that variable must not catch a name of the program:

```text
> ,expand (or (careful) value)
((lambda (value2) (if value2 value2 value)) (careful))
```

With `value` as the name, the `value` of the program would mean the new variable, and give `#f`. An expansion that never
confuses the names of the program with its own is **hygienic**. Here the expander takes a name that the form does not use.

## Tail calls

A call is in **tail position** when its value is the value of the body where it is: nothing is left to do after it. The arms
of an `if` in tail position are in tail position, and the test is not.

### Worked example

Two ways to count, and what waits while they run:

```text
(define (pile n) (if (= n 0) 0 (+ 1 (pile (- n 1)))))      (define (walk n so-far)
                                                             (if (= n 0) so-far (walk (- n 1) (+ so-far 1))))
(pile 3)                                                   (walk 3 0)
= (+ 1 (pile 2))                                           = (walk 2 1)
= (+ 1 (+ 1 (pile 1)))                                     = (walk 1 2)
= (+ 1 (+ 1 (+ 1 (pile 0))))                               = (walk 0 3)
= (+ 1 (+ 1 (+ 1 0)))                                      = 3
= 3
```

The call of `pile` is an operand of `+`, so each call waits for the next, and $n$ additions wait at the deepest point. The
call of `walk` is in tail position: when it starts, the caller has nothing left to do, and its place can be given to the
call. The number of steps is the same and the space is not:

| | Steps | Stack |
|---|---|---|
| `pile` | $\Theta(n)$ | $\Theta(n)$ |
| `walk`, with proper tail calls | $\Theta(n)$ | $\Theta(1)$ |
| `walk`, without them | $\Theta(n)$ | $\Theta(n)$ |

```text
> (define (pile n) (if (= n 0) 0 (+ 1 (pile (- n 1)))))
> (define (walk n so-far) (if (= n 0) so-far (walk (- n 1) (+ so-far 1))))
> (walk 1000000 0)
1000000
> (pile 5000000)
error: the recursion is too deep: too many calls wait for another to end
  at input 25, line 1, column 1
    (pile 5000000)
    ^
```

The standard of Scheme requires the $\Theta(1)$, and so a language without `while` can have loops: a loop is a procedure
that calls itself in tail position.

### In the code

`evaluate` calls `apply`, and `apply` ends with a call of `evaluate` for the body. Both are the last thing that their
functions do, and GHC turns such calls into jumps, so the interpreter takes its tail calls from Haskell. An interpreter written in a
language without them needs a loop of its own around the cases.

## Evaluating and compiling

An evaluator and a compiler give a program the same meaning at different moments. The evaluator finds the rule for a node each
time it gets there. The compiler finds it once and writes instructions with the same effect, as the
[back end](../../compilers/back-end/README.md) of the compiler of this repository does for
[Tatu](../../compilers/tatu-language/README.md):

| Question | An evaluator of trees | A compiler |
|---|---|---|
| What does this node do? | asked each time the node runs | asked once |
| Where is this variable? | searched in the frames | a register or an offset, found before |
| Are the types right? | seen when the operation runs | for Tatu, checked before |
| What is left at run time? | the tree, the rules and the environments | instructions and a stack |

The search of a name and the choice of a rule happen again at each turn of a loop, which is why evaluating costs more time. The
evaluator is shorter, starts at once, and its environments are there to be looked at.

## Common mistakes

- **Forgetting the quote.** `(1 2 3)` calls 1 with two arguments. The list is `'(1 2 3)` or `(list 1 2 3)`.
- **Extra parentheses.** `((f))` calls `f` and then calls what it gave. Parentheses are calls and never grouping.
- **Taking `set!` for `define`.** `set!` changes a name that exists, in the frame where it is found; `define` makes one, in
  the frame where it is written.
- **Using a name of a `let` in another value of the same `let`.** They are evaluated outside. `let*` is for that.
- **Thinking that a closure copies values.** It keeps the frame, so it sees every later change.
- **Thinking that a recursion is a loop because it looks short.** `(+ 1 (f …))` is not in tail position. Ask what is
  left to do after the call.

## Check yourself

1. In which environment is the operand of a call evaluated, and in which one the body?
2. What would `(party 500)` give if `party` were `(define (party n) (grow n))`, with each of the two scopes?
3. Draw the frames after `(define a (make-counter 0))`, `(define b a)`, `(a 1)` and `(b 1)`. What does `(a 1)` give next?
   Check it with `,env a`.
4. Expand `(let* ((x 1) (y (+ x 1))) (* x y))` by hand, and compare with `,expand`.
5. Write `(define (sum items) …)` with the call in tail position. Which of `pile` and `walk` is it like?
6. Pass the environment of the caller to `apply`, in [Evaluator.hs](../scheme-interpreter/src/Scheme/Evaluator.hs), and run the body in it. Which
   sessions of [tests/sessions/](../scheme-interpreter/tests/sessions/) fail, and why does the `fold-right` of the library never end?

## References

- SHINN, A.; COWAN, J.; GLECKLER, A. A. (ed.). Revised⁷ Report on the Algorithmic Language Scheme. Section 3.5 for the
  tail positions, chapter 4 for the forms and section 5.3 for the definitions in a body.
- McCARTHY, J. Recursive functions of symbolic expressions and their computation by machine, Part I. Communications of the
  ACM, 3(4), p. 184-195, 1960. Programs as lists, and an evaluator written in its own language.
- CLINGER, W. D. Proper tail recursion and space efficiency. In: ACM SIGPLAN Conference on Programming Language Design and
  Implementation, 1998. p. 174-185. What proper tail calls promise, as a bound on the space.
- SEBESTA, R. W. Concepts of Programming Languages. 10. ed. Pearson, 2012. Lexical and dynamic scope, and the lifetime
  of variables.
- LOUDEN, K. C.; LAMBERT, K. A. Programming Languages: Principles and Practices. 3. ed. Cengage Learning, 2011. Functional
  programming, scope and semantics.

Where and when each entry was checked is in the
[programming languages references](../../docs/references/programming-languages.md).
