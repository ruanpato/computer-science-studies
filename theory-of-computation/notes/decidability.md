**English** · [Português](decidability.pt-BR.md)

# Turing machines, decidability and the halting problem

A Turing machine is a finite automaton that can go back over its tape and write on it. That small change is
the last one: no machine that anyone has built computes more. This note defines the machines, shows one that
runs all the others, and then uses it to prove that some questions about programs have no program that
answers them, starting with "does this one ever stop?".

**Before reading:** [Context-free grammars and pushdown automata](context-free-grammars.md), for the
languages that a stack recognises, and what a proof by contradiction is.
**In this repository:** the [Turing machine simulator](../turing-machines/README.md), whose command `tm`
runs every example below; the file names under `examples/` are those of the simulator.

## Turing machines

A *Turing machine* is $M = (Q, \Sigma, \Gamma, \delta, q_0, q_{\text{accept}}, q_{\text{reject}})$: states
$Q$, an input alphabet $\Sigma$, a tape alphabet $\Gamma \supset \Sigma$ with a blank symbol
$\sqcup \in \Gamma \setminus \Sigma$, a start state and two states that stop the machine, and

```math
\delta : Q \times \Gamma \to Q \times \Gamma \times \{ L, S, R \}
```

The tape has no end. At the start it has the word, with blanks everywhere else, and the head is on the first
symbol. $\delta(q, a) = (p, b, d)$ says: in state $q$ with $a$ under the head, write $b$, move the head to
the left, to the right or not at all, and go to state $p$.

A *configuration* is the state, the tape and the place of the head. Write $`u\,q\,v`$ for the tape $uv$ in
state $q$ with the head on the first symbol of $v$. A step is a relation between configurations:
$`u\,q\,a\,v \vdash u\,b\,p\,v`$ when $\delta(q, a) = (p, b, R)$, and so on. The machine accepts a word when
it gets to $q_{\text{accept}}$, rejects it when it gets to $q_{\text{reject}}$, and there is a third
outcome, which finite automata do not have: **it never stops**.

### Worked example

`examples/anbncn.tm` accepts $`\{ a^n b^n c^n \mid n \geq 0 \}`$, which no context-free grammar generates.
Each round crosses out one letter of each kind:

```text
next:    on a, write X and go to find-b
find-b:  go right over a and Y; on b, write Y and go to find-c
find-c:  go right over b and Z; on c, write Z and go back
back:    go left to the last X, one step right, and next
next:    on Y there is no a left: check that only Y and Z follow, and accept
```

A state and symbol without a rule stop the machine, and it rejects. On `aabbcc`:

```math
\text{next}\,aabbcc \vdash X\,\text{find-b}\,abbcc \vdash Xa\,\text{find-b}\,bbcc \vdash XaY\,\text{find-c}\,bcc \vdash \cdots
\vdash X\,\text{next}\,aYbZc \vdash \cdots \vdash XXYYZZ\,\text{dry}\,\sqcup
```

`tm run --trace examples/anbncn.tm aabbcc` prints the 24 configurations.

### Cost

Each of the $n$ rounds walks over a part of the tape of length $O(n)$: $O(n^2)$ steps. The finite automata
of the first note read each symbol once.

### In the code

[machine.go](../turing-machines/machine.go) has `Machine` and the text format, and `(*Machine).Run`, in
[run.go](../turing-machines/run.go), the loop of steps.

## More tapes, the same power

A machine with $k$ tapes has a head on each, and
$`\delta : Q \times \Gamma^k \to Q \times \Gamma^k \times \{L, S, R\}^k`$. It is easier to program and
sometimes faster, and it recognises nothing new.

**Why.** One tape can hold $k$ of them, one after the other with a mark between them, and with the symbol
under each head marked. To do one step, the machine with one tape goes over everything to collect the $k$
marked symbols, and goes over it again to change them. If the machine with $k$ tapes makes $t$ steps, with
$t$ at least the length of the word, it uses at most $O(t)$ cells, so the other makes $O(t)$ steps for each
of them:

$$
t \text{ steps with } k \text{ tapes} \quad\longrightarrow\quad O(t^2) \text{ steps with one}
$$

### Worked example

Two machines turn $w$ into $`w\#w`$. `examples/copy.tm` has one tape and carries the letters one by one, with
a walk to the end and back for each. `examples/copy-two-tapes.tm` writes the word on the second tape while
it reads it, goes back, and writes it out. `tm steps` counts:

| length of the word | one tape | two tapes |
|---|---|---|
| 2 | 21 | 9 |
| 4 | 55 | 15 |
| 8 | 171 | 27 |
| 16 | 595 | 51 |
| $n$ | $2n^2 + 5n + 3$ | $3n + 3$ |

The same holds for other additions: tapes with an end on one side, tapes in two dimensions, choices as in
nondeterministic automata, or the memory of a computer. Each was shown to recognise the same languages. The
**Church–Turing thesis** says that this is no accident: whatever can be computed by following a finite list
of exact rules can be computed by a Turing machine. It is not a theorem, because "following exact rules" has
no other definition. From here on, an algorithm in words is enough to say that a machine exists.

## A machine is a word

A machine is a finite text, and a text can be written on a tape. `tm encode` numbers the states, the symbols
and the moves, and writes each rule as five numbers:

```math
\delta(q_i, a_j) = (q_k, a_l, d_m) \qquad\leadsto\qquad 0^i\, 1\, 0^j\, 1\, 0^k\, 1\, 0^l\, 1\, 0^m
```

with $11$ between two rules and $111$ at the end. Write $\langle M \rangle$ for the code of $M$, and
$\langle M, w \rangle$ for that code followed by the code of a word.

The **universal machine** $U$ reads $\langle M, w \rangle$ and does what $M$ does on $w$. Turing built one
in the paper that defined the machines. The program and its data are on the same tape, as they are in the
memory of a computer.

### How it works

The one in `examples/universal.tm` has five tapes and 34 states:

| Tape | What it holds |
|---|---|
| 1 | the code, which does not change |
| 2 | the cells to the left of the head of $M$, as a stack with the nearest one on top |
| 3 | the cells to the right of it, the same way |
| 4 | the state of $M$, as $0^i$ |
| 5 | the symbol under the head of $M$, as $0^j$ |

```text
put the word on tape 3, take its first symbol to tape 5, and write state 1 on tape 4
repeat:
    if tape 4 has state 2, accept; if it has state 3, reject
    look in the code for a rule whose first two numbers are those of tapes 4 and 5; without one, reject
    copy its third number to tape 4 and its fourth to tape 5
    move: to the right, put tape 5 on top of tape 2 and take the top of tape 3 to tape 5; to the left, the other way round
```

The two stacks are the tape of $M$ opened at its head. An empty stack gives a blank, since the tape has no
end. That also says why two stacks are worth as much as a tape, and one, the one of a pushdown automaton, is
not.

### Worked example

`tm universal examples/unary-addition.tm 11+1`. The machine adds numbers written in ones; its code and that
of the word take 145 symbols. Directly, it accepts after 10 steps with `111` on the tape. The universal
machine accepts after 2,199, with the same three ones on its tapes, in code.

### Cost

For each step of $M$, $U$ goes over the code once and copies two numbers: a constant factor that depends on
$M$ and not on $w$.

### In the code

`Encode` and `DecodeUniversal`, in [encode.go](../turing-machines/encode.go). The tests run thousands of
random machines directly and by the universal machine, and compare the last state and the last tape.

## Recognisable and decidable

A machine *recognises* the language of the words that it accepts. It *decides* it when, besides, it stops on
every word. A language is

- **recognisable** when some machine recognises it: for a word of the language, the answer yes comes some
  day;
- **decidable** when some machine decides it: for every word, the answer comes some day.

The armadillo of `examples/coffee.tm` walks to the right until it finds a `c`. It recognises the words that
have one and does not decide them: in a corridor without coffee it walks for ever. The language is decidable
all the same, by another machine, which stops at the end of the word. *Decidable* is about a language, and
means that at least one machine does it well.

**Theorem.** A language $L$ is decidable if and only if both $L$ and its complement $\overline{L}$ are
recognisable.

**Proof.** A machine that decides $L$ also decides $\overline{L}$, with the answers exchanged, and deciding
is recognising. For the other direction, let $M$ recognise $L$ and $M'$ recognise $\overline{L}$. On a word
$w$, do one step of $M$, one of $M'$, one of $M$, and so on. The word is in one of the two languages, so one
of the machines accepts some day; answer yes if it is $M$, and no if it is $M'$. $\blacksquare$

Running one to the end and then the other would not do: the first may never stop.

| Language | |
|---|---|
| $`\{ \langle A, w \rangle \mid A \text{ is a DFA that accepts } w \}`$ | decidable: run it |
| $`\{ \langle A, B \rangle \mid A, B \text{ are DFAs with the same words} \}`$ | decidable: minimise both |
| $`\{ \langle G, w \rangle \mid G \text{ is a grammar that generates } w \}`$ | decidable: CYK |
| $`A_{TM} = \{ \langle M, w \rangle \mid M \text{ accepts } w \}`$ | recognisable, not decidable |
| $\overline{A_{TM}}$ | not even recognisable |

$A_{TM}$ is recognised by the universal machine. The next section proves that nothing decides it.

## The diagonal argument

**Theorem.** $A_{TM}$ is not decidable.

**Proof.** Suppose that a machine $H$ decides it. On $\langle M, w \rangle$, $H$ always stops, and it
accepts exactly when $M$ accepts $w$. With $H$ as a part, build a machine $D$:

```text
D, on ⟨M⟩:
    run H on ⟨M, ⟨M⟩⟩         # does M accept its own code?
    if H accepts, reject; if H rejects, accept
```

$D$ stops on every code, because $H$ does. It accepts $\langle M \rangle$ exactly when $M$ does not accept
$\langle M \rangle$. Now give $D$ its own code:

$$
D \text{ accepts } \langle D \rangle \iff D \text{ does not accept } \langle D \rangle
$$

That is impossible, and every step after the first was sound. So $H$ does not exist. $\blacksquare$

### Why it is a diagonal

List the machines, $M_1, M_2, M_3, \dots$, one per line, and their codes, one per column. In each place,
write what the machine of the line says about the code of the column. $D$ reads the diagonal and answers the
opposite:

$$
\begin{array}{c|cccc}
 & \langle M_1 \rangle & \langle M_2 \rangle & \langle M_3 \rangle & \cdots \\
\hline
M_1 & \textbf{yes} & \text{yes} & \text{no} & \\
M_2 & \text{no} & \textbf{no} & \text{yes} & \\
M_3 & \text{yes} & \text{yes} & \textbf{yes} & \\
\vdots & & & & \ddots \\
\hline
D & \text{no} & \text{yes} & \text{no} & \cdots
\end{array}
$$

$D$ differs from $M_1$ in the first column, from $M_2$ in the second, and from $M_i$ in column $i$. It is
different from every machine of a list that has all the machines, and so it is not a machine. Cantor used
the same table to prove that the real numbers cannot be listed.

### Worked example

`tm diagonal` fills the table for five small machines of `examples/diagonal/`, on their real codes:

```text
            ⟨anything⟩  ⟨even⟩  ⟨nothing⟩  ⟨seeker⟩  ⟨thirds⟩
  ───────────────────────────────────────────────────────────
  anything  yes         yes     yes        yes       yes
  even      no          no      yes        no        yes
  nothing   no          no      no         no        no
  seeker    ?           ?       ?          ?         ?
  thirds    yes         no      yes        no        no
  D         no          yes     yes        yes       yes
```

The line of *seeker* is where a program stops being able to fill the table. That machine looks for `1111`,
which no code has, and walks for ever. After a million steps `tm` has no verdict, and writes `?`. For $D$ it
takes the `?` as "never accepts", which is right here, as a person can see. $H$ would be a program that is
right about every `?` of every machine, and the theorem says that there is none.

## The halting problem

```math
HALT = \{ \langle M, w \rangle \mid M \text{ stops on } w \}
```

**Theorem.** $HALT$ is recognisable and not decidable.

**Proof.** It is recognised by the universal machine, changed to accept when $M$ rejects too. Suppose that
$R$ decides it. Then this decides $A_{TM}$:

```text
on ⟨M, w⟩:
    run R on ⟨M, w⟩
    if R says that M does not stop, reject
    run M on w until it stops, and answer what it answers
```

The last line always ends, since $R$ said that it does. But $A_{TM}$ is not decidable, so $R$ does not
exist. $\blacksquare$

This is a **reduction**: a solution for $HALT$ would give one for $A_{TM}$. To prove that a problem is
undecidable, reduce a problem already known to be undecidable *to* it, and not the other way round.

### What a simulator can do

The theorem is about one program for all the machines. Parts of the problem are open to a program, and `tm`
answers in three ways:

- **It stopped.** The verdict is certain.
- **A configuration came back.** The machine is deterministic, so it will do for ever what it did since.
  `examples/pacing.tm` walks one step to the right and one to the left; `tm` says that the configuration of
  step 2 comes back at step 4, and that it never stops.
- **The limit of steps ran out.** Nothing is known. The armadillo without coffee moves to a new place at
  each step, and no configuration ever comes back.

A machine that uses no more than $s$ cells has a finite number of configurations,
$|Q| \cdot s \cdot |\Gamma|^s$ with one tape, and after that many steps one must have come back. So, with a
bound on the memory, halting is decidable, in principle; the number is huge, and that is the sense in which
the theorem also matters to computers with a finite memory.

### How long can a machine take?

Among the machines with $n$ states and two symbols that stop when they start on an empty tape, let $S(n)$ be
the largest number of steps. The numbers grow fast: the machine of `examples/busy-beaver-4.tm` takes 107
steps, and the one of `examples/busy-beaver-5.tm`, with one state more, takes 47,176,870.

**No program computes $S$**, nor any function that is larger than it. With one, halting on an empty tape
would be decidable: run the machine for $S(n)$ steps; if it has not stopped, it never will. And halting on
an empty tape is as hard as $HALT$, since a machine can begin by writing its word, and can do with two
symbols by writing the others as blocks of them. These machines are called *busy beavers*.

## Questions about what programs do

**Rice's theorem.** Let $P$ be a property of recognisable languages that some have and some do not. Then
$`\{ \langle M \rangle \mid L(M) \text{ has } P \}`$ is not decidable.

**Proof.** Suppose that the empty language does not have $P$; otherwise, use the opposite property. Let $T$
be a machine whose language has it. Given $\langle M, w \rangle$, write the code of this machine:

```text
M', on x:
    run M on w
    if M accepts w, run T on x and answer what it answers
```

If $M$ accepts $w$, the language of $M'$ is that of $T$, and has $P$. If not, $M'$ accepts nothing, and has
not. A machine that decided $P$ would decide $A_{TM}$. $\blacksquare$

Note what the proof does not do: it never runs $M'$. It writes its code, which any program can do.

So no program can tell, for every program, whether it accepts anything at all, whether it accepts a given
word, or whether it does the same as another. Properties of the *text* of a machine are another matter:
whether it has more than ten states is easy to tell. So is whether it stops within a thousand steps, which
is about a finite part of its run.

The undecidable questions of the previous note come from here too. The run of a machine, written as a
sequence of configurations, can be spied on by a context-free grammar that generates every text that is
*not* a valid run that accepts. That grammar generates all the words exactly when the machine accepts
nothing, so nothing decides whether a grammar generates every word, or whether two grammars have the same
language.

**Beyond recognisable.** $\overline{A_{TM}}$ is not recognisable: if it were, $A_{TM}$ and its complement
both would be, and by the theorem about them $A_{TM}$ would be decidable. For "this program never accepts
this word" there is no general method that even says yes in the cases where it is true.

```mermaid
flowchart TD
    subgraph all["all languages"]
        subgraph rec["recognisable: A_TM, HALT"]
            subgraph dec["decidable: a^n b^n c^n"]
                subgraph cf["context-free: balanced parentheses"]
                    reg["regular: identifiers, numbers"]
                end
            end
        end
        out["not recognisable: the complement of A_TM"]
    end
```

There are countably many machines, since each is a finite word, and uncountably many languages. Almost every
language is in the outermost box.

## Common mistakes

- "Undecidable" read as "nobody found a way yet". It is a proof that there is no way, for any machine, ever.
- "Undecidable" read as "impossible for each program". Each single question $\langle M, w \rangle$ has an
  answer, and for many machines it is easy to prove. What does not exist is one program for all of them.
- Deciding $HALT$ by running the machine and waiting: that recognises it. There is no moment at which to
  stop waiting and say no.
- Taking a timeout for a verdict. A limit of steps says "not yet".
- A reduction in the wrong direction. Writing $A_{TM}$ in terms of the new problem proves something; writing
  the new problem in terms of $A_{TM}$ does not.
- Using Rice's theorem on a property of the code, or of the number of steps. It is about the language only.

## Check yourself

1. Follow `examples/unary-addition.tm` on `1+1` by hand, then check with `tm run --trace`. Why does it erase
   a 1 at the end?
2. Write a machine that accepts $`\{ ww \mid w \in \{a, b\}^* \}`$, with one tape or two. How do its steps
   grow with the length?
3. Change `examples/coffee.tm` so that it decides its language. What does it need to notice?
4. Run `tm encode --table examples/diagonal/nothing.tm` and read the rules back from the code.
5. Prove that, if $A$ and $B$ are recognisable, $A \cup B$ is too. Why is it not enough to run one machine
   and then the other?
6. Is $`\{ \langle M \rangle \mid M \text{ accepts some word within 100 steps} \}`$ decidable? Does Rice's
   theorem apply?
7. In the proof about $A_{TM}$, where does it matter that $H$ always stops? Repeat the construction with the
   universal machine in the place of $H$, and say what $D$ does on its own code.

Seven more, solved step by step, are in [Computability: solved exercises](../exercises/computability.md).

The next question is how much time a decidable problem takes:
[NP-completeness, SAT and reductions](np-completeness.md).

## References

- SIPSER, M. Introduction to the Theory of Computation. 3. ed. Cengage Learning, 2012. Turing machines,
  decidability, the diagonal argument and reductions.
- DAVIS, M. D.; SIGAL, R.; WEYUKER, E. J. Computability, Complexity, and Languages. 2. ed. Academic Press, 1994.
  The same results from programs instead of machines, with a universal program.
- TURING, A. M. On Computable Numbers, with an Application to the Entscheidungsproblem. *Proceedings of the
  London Mathematical Society*, s2-42(1), 1937. DOI 10.1112/plms/s2-42.1.230. The machines, the universal
  one and the first undecidable problem.
- RICE, H. G. Classes of recursively enumerable sets and their decision problems. *Transactions of the
  American Mathematical Society*, 74(2), 1953. DOI 10.1090/S0002-9947-1953-0053041-6. Rice's theorem.
- RADO, T. On Non-Computable Functions. *Bell System Technical Journal*, 41(3), 1962. DOI
  10.1002/j.1538-7305.1962.tb00480.x. The busy beavers.
