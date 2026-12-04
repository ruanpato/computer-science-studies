**English** · [Português](context-free-languages.pt-BR.md)

# Context-free languages: solved exercises

Seven exercises on grammars and pushdown automata, from writing a grammar to showing that there is none. The ideas
are explained in [Context-free grammars and pushdown automata](../notes/context-free-grammars.md). The blocks that
begin with `$` show commands of the [context-free grammar toolkit](../context-free-grammars/README.md) and what they
print; the [index](README.md#how-to-run) says how to run them. In the drawings of automata, the small empty circle
points to the start state and a double circle accepts; in those of trees, the circles are the letters of the word.

## C1. The bill of Café Quântico

The bill of a table is one word: first the coffees, $c$, then the biscuits, $b$, then the coins, $m$. A coffee costs
one coin and a biscuit two, and nobody leaves a tip. Write a grammar for the bills that are right, prove that it
generates those and no others, and write an automaton with a stack that checks a bill.

### Solution

The language is $`\{\, c^i b^j m^{i + 2j} \mid i, j \geq 0 \,\}`$.

**The idea.** A context-free grammar makes two ends of a word grow together, so the coins have to grow on the right
for each thing that grows on the left. The first coffee pays with the *last* coin, and what is between them is a bill
again. When the coffees are over, the first biscuit pays with the last two coins.

<!-- file: context-free/bill.grammar -->
```text
bill   -> "c" bill "m"
        | snacks
snacks -> "b" snacks "m" "m"
        | ε
```

For one coffee and one biscuit:

<!-- drawing: tree context-free/bill.grammar cbmmm 1 -->
```mermaid
flowchart TD
    n0["bill"]
    n0 --- n1(("c"))
    n0 --- n2["bill"]
    n2 --- n3["snacks"]
    n3 --- n4(("b"))
    n3 --- n5["snacks"]
    n5 --- n6((ε))
    n3 --- n7(("m"))
    n3 --- n8(("m"))
    n0 --- n9(("m"))
```

**It generates only right bills.** By induction on the number of steps, every word that *snacks* derives is
$b^j m^{2j}$. With one step it is $\varepsilon$, where $j = 0$. With more, the first step gives *b snacks m m*, the
*snacks* inside derives $b^j m^{2j}$ in fewer steps, and the whole is $b^{j+1} m^{2j+2}$. In the same way, a word
that *bill* derives is either one of these, where $i = 0$, or $c$, a right bill $c^i b^j m^{i+2j}$ and $m$, which is
$c^{i+1} b^j m^{(i+1)+2j}$.

**It generates all of them.** For $c^i b^j m^{i+2j}$, use the first rule of *bill* $i$ times, the second once, the
first rule of *snacks* $j$ times, and the empty one at the end.

Each proof is the other one read in the opposite direction, and both are needed. The grammar with the one rule *bill*
$\to \varepsilon$ passes the first, and the grammar of all the words passes the second.

**With a stack.** What the grammar leaves for later, the coins still to be paid, is what the automaton keeps on its
stack. A coffee puts one $M$, a biscuit puts two, and a coin takes one. The states only keep the order. The word is
accepted when the stack is empty at the end.

<!-- drawing: context-free/bill.pda -->
```mermaid
flowchart LR
    start(( )) --> coffees(("coffees"))
    biscuits(("biscuits"))
    coins(("coins"))
    coffees -- "c, Z / M Z<br/>c, M / M M<br/>ε, Z / ε" --> coffees
    coffees -- "b, Z / M M Z<br/>b, M / M M M" --> biscuits
    coffees -- "m, M / ε" --> coins
    biscuits -- "b, M / M M M" --> biscuits
    biscuits -- "m, M / ε" --> coins
    coins -- "m, M / ε<br/>ε, Z / ε" --> coins
```

An arrow `c, Z / M Z` reads $c$ with $Z$ on the top of the stack and puts $M Z$ in its place, with $M$ on the top.

### With the tools

The files are [context-free/bill.grammar](context-free/bill.grammar) and
[context-free/bill.pda](context-free/bill.pda).

```text
$ cfg words --max 8 context-free/bill.grammar
   0  ε
   2  cm
   3  bmm
   4  ccmm
   5  cbmmm
   6  cccmmm  bbmmmm
   7  ccbmmmm
   8  ccccmmmm  cbbmmmmm
10 words of up to 8 terminals

$ cfg run --trace context-free/bill.pda cbmmm cbmm
  cbmmm  ✔ accepted  in 6 moves
      state     still to read  stack    move
      ───────────────────────────────────────────────────────────────
      coffees   cbmmm          Z
      coffees   bmmm           M Z      coffees c Z -> coffees M Z
      biscuits  mmm            M M M Z  coffees b M -> biscuits M M M
      coins     mm             M M Z    biscuits m M -> coins ε
      coins     m              M Z      coins m M -> coins ε
      coins     ε              Z        coins m M -> coins ε
      coins     ε              ε        coins ε Z -> coins ε
  cbmm   ✘ rejected  after 6 configurations; read at most 4 of 4 terminals

$ cfg equiv --max 12 context-free/bill.grammar context-free/bill.pda
✔ the same words of up to 12 terminals; longer ones were not compared
```

The last command compares two lists of words. No program compares two grammars for every length, and that is why
there is a proof above.

## C2. Who stayed on the lawn?

Back at the gate of the capybaras, with $o$ for out and $i$ for in. Nobody comes back who did not go out, and now
some may stay on the lawn. In a record such as $ooi$ somebody stayed. This grammar gives each $i$ to one of the $o$
before it:

<!-- file: context-free/lawn.grammar -->
```text
lawn -> "o" lawn
      | "o" lawn "i" lawn
      | ε
```

Show that it is ambiguous and say what the ambiguity means. Then write a grammar for the same words without it, and
prove that each word has one tree.

### Solution

**Two trees for $ooi$.** In the first, the second capybara came back, and the first is still out. In the second, it
is the other way round.

<!-- drawing: tree context-free/lawn.grammar ooi 1 -->
```mermaid
flowchart TD
    n0["lawn"]
    n0 --- n1(("o"))
    n0 --- n2["lawn"]
    n2 --- n3(("o"))
    n2 --- n4["lawn"]
    n4 --- n5((ε))
    n2 --- n6(("i"))
    n2 --- n7["lawn"]
    n7 --- n8((ε))
```

<!-- drawing: tree context-free/lawn.grammar ooi 2 -->
```mermaid
flowchart TD
    n0["lawn"]
    n0 --- n1(("o"))
    n0 --- n2["lawn"]
    n2 --- n3(("o"))
    n2 --- n4["lawn"]
    n4 --- n5((ε))
    n0 --- n6(("i"))
    n0 --- n7["lawn"]
    n7 --- n8((ε))
```

The word is right in both cases. What is different is the story, and whoever reads the tree to know which capybara to
look for gets two answers. For $o^n i$ there are $n$ trees, one for each capybara that may have come back.
Programming languages have the same problem when an *else* may go with one of two *if*s.

**A decision.** The $i$ belongs to the *last* $o$ that is still open. This is a choice, and the usual one: between an
$o$ and its $i$, everybody who went out came back. So there are two kinds of words. A *trip* is a word where everybody
came back, and a *lawn* may have somebody who stayed.

<!-- file: context-free/lawn-one-tree.grammar -->
```text
lawn -> "o" lawn
      | "o" trip "i" lawn
      | ε
trip -> "o" trip "i" trip
      | ε
```

**The words are the same.** Both grammars generate only words in which no prefix has more $i$ than $o$, since each
$i$ comes with an $o$ before it. For the other direction, take such a word $w$ that is not empty. It begins with $o$.
If the number of capybaras on the lawn comes back to 0 at some point, take the first one. The word is then
$`o\,t\,i\,w'`$, where everybody who goes out during $t$ comes back during $t$, so $t$ is a trip, and $w'$ is a shorter
word of the same kind. If it never comes back to 0, the word is $`o\,w'`$ and $w'$ is, again, a shorter word of the
same kind. By induction, the new grammar derives all of them.

**One tree for each word.** The proof is the same cut, read once more. In a tree that begins with the rule
$`lawn \to o\; trip\; i\; lawn`$, the number of capybaras on the lawn comes back to 0 at that $i$, and for the first
time, because a trip never goes below its beginning. In one that begins with $`lawn \to o\; lawn`$ it never does. So the
word alone says which rule comes first and where it cuts the word. For a trip there is only the first rule, with the
same cut. The parts are shorter, and by induction they have one tree each.

### With the tools

The files are [context-free/lawn.grammar](context-free/lawn.grammar) and
[context-free/lawn-one-tree.grammar](context-free/lawn-one-tree.grammar).

```text
$ cfg ambiguous context-free/lawn.grammar
✘ ambiguous: ooi has 2 parse trees
⋮

$ cfg ambiguous --max 12 context-free/lawn-one-tree.grammar
✔ no ambiguous word among the 1912 words of up to 12 terminals; longer ones were not tried

$ cfg equiv --max 12 context-free/lawn.grammar context-free/lawn-one-tree.grammar
✔ the same words of up to 12 terminals; longer ones were not compared
```

The first answer is a proof, since the two trees are there. The other two are about words of up to 12 letters. A
program can find an ambiguous word, and no program can say for every grammar that there is none.

## C3. The song in normal form

A macaw learned a song from the radio. It has verses of *la* that may end with *li*, and a whistle, *fiu*, between
two verses. A verse may be silent. Bring the grammar to Chomsky normal form, one stage at a time, and say what each
stage would break if it came without the others.

<!-- file: context-free/song.grammar -->
```text
song   -> verse "fiu" song
        | verse
verse  -> "la" verse
        | ending
ending -> "li"
        | ε
jingle -> "la" jingle
        | "compre"
```

### Solution

In the normal form each rule is $A \to BC$ or $A \to a$, and only the start symbol, which is in no right side, may
have $\varepsilon$.

1. **Useless symbols.** Nothing derived from *song* has a *jingle*. Its two rules go, with the word *compre*.
2. **A new start symbol.** *song* is in a right side of its own, so *song0* $\to$ *song* comes first. Without it,
   an $\varepsilon$ kept for the empty song would also be available in the middle of one.
3. **Terminals alone.** In right sides of two symbols or more, *la* becomes [la] and *fiu* becomes [fiu], with one
   rule each. The rule *ending* $\to$ *li* is in the right form already.
4. **Two by two.** The only right side with three symbols is the one of the whistle. It becomes *song* $\to$ *verse
   song.1*, with *song.1* $\to$ [fiu] *song*.
5. **Without the empty word.** *ending* derives $\varepsilon$, so *verse* does, and so *song* and *song0* do: all of
   them are nullable. Each rule with nullable symbols gets copies without them. From *song* $\to$ *verse song.1*
   comes *song* $\to$ *song.1*, for a silent first verse. From *song.1* $\to$ [fiu] *song* comes *song.1* $\to$
   [fiu], for silence after the whistle. From *verse* $\to$ [la] *verse* comes *verse* $\to$ [la]. Then the rule
   *ending* $\to \varepsilon$ goes, and *song0* $\to \varepsilon$ stays for the song without a sound.
6. **Without changes of name.** A rule such as *song* $\to$ *verse* only gives the problem to another symbol. *song*
   takes what *verse* has, *verse* takes *li* from *ending*, and *ending* is gone.

Stage 5 makes rules with one symbol on the right, so stage 6 has to come after it. And stage 5 comes after stage 4
because a right side of $k$ nullable symbols has up to $2^k$ copies, and one of two symbols has four at most.

```text
$ cfg cnf --trace context-free/song.grammar
# USELESS: dropped jingle
#   - jingle → "la" jingle
#   - jingle → "compre"

# START: song is in a right side, so song0 takes its place as the start symbol
#   + song0 → song

# TERM: each terminal of a longer right side gets a non-terminal of its own
#   - song → verse "fiu" song
#   - verse → "la" verse
#   + song → verse [fiu] song
#   + verse → [la] verse
#   + [fiu] → "fiu"
#   + [la] → "la"

# BIN: right sides of three symbols or more become chains of two
#   - song → verse [fiu] song
#   + song → verse song.1
#   + song.1 → [fiu] song

# DEL: nullable: song0, song, verse, ending; the empty word stays as song0 → ε
#   - ending → ε
#   + song0 → ε
#   + song → song.1
#   + song.1 → [fiu]
#   + verse → [la]

# UNIT: each A → B becomes the alternatives of B
#   - song0 → song
#   - song → song.1
#   - song → verse
#   - song.1 → [fiu]
#   - verse → [la]
#   - verse → ending
#   - ending → "li"
#   + song0 → verse song.1
#   + song0 → [fiu] song
#   + song0 → "fiu"
#   + song0 → [la] verse
#   + song0 → "la"
#   + song0 → "li"
#   + song → [fiu] song
#   + song → "fiu"
#   + song → [la] verse
#   + song → "la"
#   + song → "li"
#   + song.1 → "fiu"
#   + verse → "la"
#   + verse → "li"

# the result, 20 productions:
song0  -> verse song.1
        | [fiu] song
        | "fiu"
        | [la] verse
        | "la"
        | "li"
        | ε
song   -> verse song.1
        | [fiu] song
        | "fiu"
        | [la] verse
        | "la"
        | "li"
song.1 -> [fiu] song
        | "fiu"
verse  -> [la] verse
        | "la"
        | "li"
[fiu]  -> "fiu"
[la]   -> "la"
```

Eight rules became twenty, and *song* and *song0* have nearly the same ones: that is the price of a start symbol that
no right side has.

**What the form gives.** A word of $n \geq 1$ terminals takes exactly $2n - 1$ steps: $n - 1$ with rules of two
symbols, each of which adds one, and $n$ with rules of one terminal. The song *la li fiu* takes five.

**By the way,** this language does not need a stack. Write $a$, $i$ and $f$ for *la*, *li* and *fiu*. A verse is
$`V = a^*i?`$, and the two rules of *song* say $X = VfX \mid V$. Arden's rule, from the solution of
[R3](regular-languages.md#r3-coffees-with-and-without-milk), gives $`X = (Vf)^*V`$, which is the regular expression
$`(a^*i?f)^*a^*i?`$. A grammar can describe a regular language; it is only more than what is needed.

### With the tools

The file is [context-free/song.grammar](context-free/song.grammar). In the tests, the normal form has the same songs
of up to 8 words, each derivation has $2n - 1$ steps, and the expression has the same songs.

```text
$ cfg cyk --brief context-free/song.grammar 'la li fiu' '' 'fiu fiu' 'li la'
  la li fiu  ✔ accepted
  ε  ✔ accepted
  fiu fiu  ✔ accepted
  li la  ✘ rejected
```

## C4. A coin is missing

The bill $ccbmmm$ is wrong: two coffees and one biscuit cost four coins, and there are three. Fill the CYK table by
hand. Then read from it, besides the verdict, the longest part of the word that is a right bill.

### Solution

**The normal form** of the grammar of C1 has short names here: $B$ is a bill, $S$ the snacks, and $`\bar c`$, $`\bar b`$
and $`\bar m`$ the symbols that stand for one terminal. $B'$ is a bill and one coin more, $S'$ is snacks and two
coins, and $D$ is two coins.

```math
\begin{aligned}
B &\to \bar c\, B' \mid \bar b\, S' & B' &\to B\, \bar m \mid m \cr
S &\to \bar b\, S' & S' &\to S\, D \mid \bar m\, \bar m \qquad D \to \bar m\, \bar m
\end{aligned}
```

The terminal symbols have $`\bar c \to c`$, $`\bar b \to b`$ and $`\bar m \to m`$. In the output of the tool $B'$ is
*bill.1*, $S'$ is *snacks.1* and $D$ is *snacks.2*. The start symbol there is *bill0*, which has the rules of $B$ and
the empty word, so it is in the same cells as $B$, and the table here does not write it.

**The table.** The cell in column $i$ and row $\ell$ has the symbols that derive the $\ell$ letters from place $i$
on. Row 1 comes from the rules with one terminal. A cell of another row looks at each way to cut its part in two, and
for each rule $X \to YZ$ asks whether $Y$ is in the cell of the beginning and $Z$ in the cell of the rest.

| $\ell$ | 1: $c$ | 2: $c$ | 3: $b$ | 4: $m$ | 5: $m$ | 6: $m$ |
|---|---|---|---|---|---|---|
| 1 | $`\bar c`$ | $`\bar c`$ | $`\bar b`$ | $`B', \bar m`$ | $`B', \bar m`$ | $`B', \bar m`$ |
| 2 | | | | $S', D$ | $S', D$ | |
| 3 | | | $B, S$ | | | |
| 4 | | | $B'$ | | | |
| 5 | | $B$ | | | | |
| 6 | | | | | | |

- Row 2: $mm$ is $`\bar m\, \bar m`$, so it is $S'$ and $D$. The part $cc$ has $`\bar c\,\bar c`$, and no rule has that.
- Row 3: $bmm$ is $`\bar b`$ and the $S'$ of the column beside it. That is a biscuit with its two coins, both $B$ and
  $S$.
- Row 4: $bmmm$ is $B$ and one $`\bar m`$, so it is a $B'$.
- Row 5: $cbmmm$ is $`\bar c`$ and that $B'$: a right bill. The other part of five letters, $ccbmm$, would need a $B'$
  in the place of $cbmm$, and there is none.
- Row 6: the whole word would need a $B'$ in $cbmmm$. There is a $B$ there and no $B'$. The word is rejected.

**What else the table says.** It was filled for the whole word, and answered for each of its 21 parts. The symbol $B$
is in the cells of $bmm$ and of $cbmmm$, and the longest of them leaves one $c$ outside. So the bill is right without
the first coffee, and whoever had it has not paid.

### With the tools

```text
$ cfg cyk context-free/bill.grammar ccbmmm
  ccbmmm  ✘ rejected

  length  c    c           b                  m                  m                  m
  ────────────────────────────────────────────────────────────────────────────────────────────
  1       [c]  [c]         [b]                bill.1 [m]         bill.1 [m]         bill.1 [m]
  2       ·    ·           ·                  snacks.1 snacks.2  snacks.1 snacks.2
  3       ·    ·           bill0 bill snacks  ·
  4       ·    ·           bill.1
  5       ·    bill0 bill
  6       ·

  The cell of the whole word does not have the start symbol, bill0.
```

The tests ask every cell of this table whether it has the start symbol, and compare the answers with the arithmetic
of the bill.

## C5. The draw

The armadillos, $a$, play against the capybaras, $c$, and the word of a match has one letter for each goal, in the
order of the goals. Write an automaton with a stack that accepts the matches that end in a draw, without any choice
between two moves. Then write a grammar for the same words with one tree for each.

### Solution

**What to remember.** Only the advantage, which is a number without a limit, and the side that has it. The stack keeps
both: $A$ as many times as the armadillos are ahead, or $C$ as many times as the capybaras are. The two letters are
never on the stack together. A goal of the side that is ahead puts one more letter, and a goal of the other side takes
one.

<!-- drawing: context-free/draw.pda -->
```mermaid
flowchart LR
    start(( )) --> level((("level")))
    ahead(("ahead"))
    level -- "a, Z / A Z<br/>c, Z / C Z" --> ahead
    ahead -- "a, A / A A<br/>c, A / ε<br/>c, C / C C<br/>a, C / ε" --> ahead
    ahead -- "ε, Z / Z" --> level
```

When the bottom symbol $Z$ comes back to the top, the match is level, and the move without reading goes to *level*,
the state that accepts. In *ahead* with $Z$ on the top that is the only move, and with $A$ or $C$ on the top there is
one move for each letter. So there is never a choice, and the automaton takes one or two steps for each goal.

**A grammar with one tree.** Cut the match where it becomes level for the first time after the first goal. If the
armadillos made that goal, the capybaras made the one that cut the word. In between, the armadillos were always ahead
by one or more: seen from there, a part in which they are never behind, and which ends level.

<!-- file: context-free/draw.grammar -->
```text
match   -> "a" armad "c" match
         | "c" capy "a" match
         | ε
armad   -> "a" armad "c" armad
         | ε
capy    -> "c" capy "a" capy
         | ε
```

The symbol *armad* derives those parts, and *capy* is the same with the sides exchanged. The word alone says where the
first cut is, so, as in C2, there is one tree for each word. For $acca$ the cut is after two goals:

<!-- drawing: tree context-free/draw.grammar acca 1 -->
```mermaid
flowchart TD
    n0["match"]
    n0 --- n1(("a"))
    n0 --- n2["armad"]
    n2 --- n3((ε))
    n0 --- n4(("c"))
    n0 --- n5["match"]
    n5 --- n6(("c"))
    n5 --- n7["capy"]
    n7 --- n8((ε))
    n5 --- n9(("a"))
    n5 --- n10["match"]
    n10 --- n11((ε))
```

The shorter grammar $`M \to aMcM \mid cMaM \mid \varepsilon`$ has the same words and is ambiguous: $acac$ has two
trees, since the first $a$ can go with either $c$.

### With the tools

The files are [context-free/draw.pda](context-free/draw.pda) and
[context-free/draw.grammar](context-free/draw.grammar).

```text
$ cfg info context-free/draw.pda
context-free/draw.pda: a pushdown automaton of 2 states and 7 moves
  states         level ahead
  starts in      level with Z on the stack
  accepts        by final-state: level
  reads          a c
  stack symbols  Z A C
  deterministic  yes

$ cfg run --trace context-free/draw.pda acca aac
  acca  ✔ accepted  in 6 moves
      state  still to read  stack  move
      ───────────────────────────────────────────────────
      level  acca           Z
      ahead  cca            A Z    level a Z -> ahead A Z
      ahead  ca             Z      ahead c A -> ahead ε
      level  ca             Z      ahead ε Z -> level Z
      ahead  a              C Z    level c Z -> ahead C Z
      ahead  ε              Z      ahead a C -> ahead ε
      level  ε              Z      ahead ε Z -> level Z
  aac   ✘ rejected  after 4 configurations; read at most 3 of 3 terminals

$ cfg equiv --max 10 context-free/draw.grammar context-free/draw.pda
✔ the same words of up to 10 terminals; longer ones were not compared

$ cfg ambiguous --max 12 context-free/draw.grammar
✔ no ambiguous word among the 1275 words of up to 12 terminals; longer ones were not tried
```

## C6. The combo

Café Quântico has a new price. A combo of $i$ coffees and $j$ biscuits costs $i \cdot j$ coins, which makes one coffee
with one biscuit a bargain. Show that no grammar generates the combos,

```math
K = \{\, c^i b^j m^{i \cdot j} \mid i, j \geq 0 \,\}
```

### Solution

In C1 the coins were a sum, and each thing on the left could bring its own coins on the right. Here one more coffee
brings $j$ coins, a number that is not in the rule. The proof uses the pumping lemma.

Suppose that $K$ is context-free. Let $p$ be the number of the lemma, and take

```math
z = c^p b^p m^{p^2} \in K
```

The lemma cuts $z = uvwxy$ with $|vwx| \leq p$ and $vx \neq \varepsilon$, and says that $uv^2wx^2y \in K$. There are
$p$ letters $b$ between the last $c$ and the first $m$, so $vwx$ has no $c$ together with an $m$. That leaves these
cases.

1. **Mixed letters.** If $v$ or $x$ has two different letters, then, written twice, it has a letter out of order, as
   in $cbcb$. The new word is not in $K$.
2. **Coins alone.** If $v$ and $x$ have no letter but $m$, the coins grow, and the coffees and biscuits do not: wrong.
3. **No coins.** If $v$ and $x$ have only $c$ and $b$, there are more coffees, or more biscuits, or both. The price
   grows, because $p \geq 1$ of the other is there to multiply it. The coins stay: wrong.
4. **Biscuits and coins.** What is left is $v = b^s$ and $x = m^t$, with $s \geq 1$ and $t \geq 1$. The price is now
   $p(p + s)$ and there are $p^2 + t$ coins. They are the same only if $t = ps$. But then
   $|vx| = s + ps \geq p + 1$, more than the $p$ letters that $vwx$ has.

In all the cases $uv^2wx^2y \notin K$, against the lemma. So $K$ is not context-free.

Case 4 is the heart of it. It is the only one in which both sides of the account grow, and the window of $p$ letters
is too small for the coins of even one more biscuit.

### With the tools

The lemma is about every grammar, and a program cannot try them. The tests take each cut of $z$ for $p$ up to 5, and
find that none of the words $uv^2wx^2y$ is a combo. A machine with a tape has no trouble with a multiplication: it is
the first exercise of [computability](computability.md).

## C7. Three flavours

For a party there is ice cream of acerola, $a$, burnt sugar, $b$, and coconut, $c$, and the guests choose one after
the other. The party is *fair* when the three flavours are chosen the same number of times. Show that the fair
parties are not a context-free language, and that the unfair ones are. What does that say about complements?

### Solution

**The fair parties are not context-free.** Let $E$ be their language. Context-free languages are closed under the
intersection with a *regular* language. The automaton for it runs the automaton with a stack and a DFA side by side.
A state is a pair, a move that reads $a$ moves both, a move that reads nothing moves only the first, and the stack
belongs to the first alone. With two stacks this would not work, but a DFA has none.

Suppose that $E$ is context-free. Then so is

```math
E \cap L(a^*b^*c^*) = \{\, a^n b^n c^n \mid n \geq 0 \,\}
```

and the [pumping lemma shows that it is not](../notes/context-free-grammars.md#where-context-free-languages-end). So
$E$ is not context-free. Here the lemma alone is enough as well, with the same word $a^p b^p c^p$. The closure says it
with nothing to count.

**The unfair parties are context-free.** A party is unfair when two of the numbers differ. If $a$ and $b$ were the
same, and $b$ and $c$ too, all three would be. So two guesses are enough, *a and b differ* or *b and c differ*, and the
automaton makes one of them at the beginning. From there it is the automaton of C5 for two sides. It passes over the
third flavour and accepts with something on the stack at the end, instead of nothing.

<!-- drawing: context-free/unfair.pda -->
```mermaid
flowchart LR
    start(( )) --> guess(("guess"))
    ab(("ab"))
    bc(("bc"))
    s3((("differ-ab")))
    s4((("differ-bc")))
    guess -- "ε, Z / Z" --> ab
    guess -- "ε, Z / Z" --> bc
    ab -- "a, Z / A Z<br/>a, A / A A<br/>a, B / ε<br/>b, Z / B Z<br/>b, B / B B<br/>b, A / ε<br/>c, Z / Z<br/>c, A / A<br/>c, B / B" --> ab
    ab -- "ε, A / A<br/>ε, B / B" --> s3
    bc -- "b, Z / B Z<br/>b, B / B B<br/>b, C / ε<br/>c, Z / C Z<br/>c, C / C C<br/>c, B / ε<br/>a, Z / Z<br/>a, B / B<br/>a, C / C" --> bc
    bc -- "ε, B / B<br/>ε, C / C" --> s4
```

The two halves are the same automaton with other letters. One guess is enough to accept, so nothing has to be
compared twice.

**What it says.** The complement of a context-free language may not be context-free: the unfair parties are, and their
complement is not. Intersections are not safe either. The parties with as many $a$ as $b$ are context-free, by the
automaton of C5 that passes over $c$, and so are those with as many $b$ as $c$. The intersection of the two is $E$.

Regular languages have none of these problems, and [R4](regular-languages.md#r4-the-secret-knock) shows why for the
complement: their automata can be made deterministic, and then the answers can be exchanged. The automata with a
stack that are deterministic can have their answers exchanged too, with some care for the moves that read nothing. So
no deterministic one accepts the unfair parties, or the fair ones would be context-free. The guess at the beginning
has to be a guess.

### With the tools

The file is [context-free/unfair.pda](context-free/unfair.pda). In the run of $aabbc$, the guess that works is that
$b$ and $c$ differ.

```text
$ cfg run --trace context-free/unfair.pda aabbc bacacb
  aabbc   ✔ accepted  in 7 moves
      state      still to read  stack  move
      ──────────────────────────────────────────────────────
      guess      aabbc          Z
      bc         aabbc          Z      guess ε Z -> bc Z
      bc         abbc           Z      bc a Z -> bc Z
      bc         bbc            Z      bc a Z -> bc Z
      bc         bc             B Z    bc b Z -> bc B Z
      bc         c              B B Z  bc b B -> bc B B
      bc         ε              B Z    bc c B -> bc ε
      differ-bc  ε              B Z    bc ε B -> differ-bc B
  bacacb  ✘ rejected  after 21 configurations; read at most 6 of 6 terminals
```

The tests compare the automaton with a count of the letters, on every word of up to 8, and build the product of the
automaton of C5 with the DFA of $`a^*c^*`$.
