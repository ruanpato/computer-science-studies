**English** · [Português](rule-based-systems.pt-BR.md)

# Rule-based systems

An expert system keeps what a person knows about a subject as rules, "if this and that, then this other thing",
apart from the program that reasons with them. The same program works with any set of rules, and it can show the
rules behind each conclusion. Reasoning is chaining rules: forwards, from what is known to everything that
follows, or backwards, from a question to what would settle it.

**Before reading:** logical implication, graphs, and recursion.
**In this repository:** [expert-system](../expert-system/README.md), a small shell with three sets of rules. The
[mini-Prolog](../../programming-languages/mini-prolog/README.md) takes backward chaining further, with variables.

## Knowledge apart from the program

An expert system has three parts:

- the **knowledge base**: facts and rules about the subject, written by people;
- the **working memory**: what is known about the case at hand;
- the **inference engine**: the program that applies the rules, which knows nothing about the subject.

The engine with its interface and without the rules is called a **shell**.

```mermaid
flowchart LR
    P[person] <-->|questions, answers,<br/>how, why| E[inference engine]
    E <--> M[working memory]
    K[knowledge base] --> E
    X[someone who knows<br/>the subject] --> K
```

| | Ordinary program | Expert system |
|---|---|---|
| Where the knowledge is | spread over the code | in rules, in a file of its own |
| Order of the steps | written by the programmer | chosen by the engine, from the rules and the case |
| A change in the subject | change the code and test it again | add or change a rule, and look for conflicts with the others |
| Missing data | usually an error | the rules that need it do not apply, and the others still do |
| The answer | a result | a result and the rules behind it |
| A good fit for | a known procedure: payroll, sorting | many loose rules of thumb: faults, classification, configuration |

Rules are always available, give the same answer to the same case, and can be copied and read by others. They do not
learn from what happens, do not notice a case that nobody thought of, and stop suddenly at the edge of their
subject, where a person would still have common sense. So a system like this supports someone who decides. It does
not replace who writes the rules, keeps them up to date and answers for the decision.

## Facts, rules and other ways to write knowledge

In the work a **fact** is a pair of an attribute and a value, such as `battery is flat`, and a **rule** has
conditions joined by "and", and conclusions:

```text
rule amplifier-off
  if battery is charged
  and amplifier light is off
  then amplifier is without power
```

Read as logic, with $p$, $q$ and $r$ for the three facts, it is $p \land q \rightarrow r$. A formula like this, with a
conjunction of facts on one side and one fact on the other, is a **definite clause**. A rule with two conclusions is
two definite clauses, and an "or" between conditions is written as two rules.

Two other classic ways to write knowledge:

- A **semantic network** is a graph: the nodes are things and kinds of things, and the arrows are relations such as "is a" or
  "has". What is said of a kind is inherited by everything that is of that kind.
- A **frame** groups what is known about one thing in slots with values, defaults and procedures, much like an object with
  its attributes.

```mermaid
flowchart LR
    Farofa -->|is a| dog
    dog -->|is an| animal
    Farofa -->|sleeps on| cables
    cables -->|feed| amplifier
    amplifier -->|is in| car[pamonha car]
    animal -->|likes| warmth
```

Rules say what follows from what, and networks and frames say how things are related. Systems often combine them.

## Forward chaining

Forward chaining starts from the data: it applies every rule whose conditions are known, which makes more facts known, and goes
on until nothing new comes out.

### How it works

```text
forward(rules, known):
    repeat:
        for each rule that has not fired:
            if all its conditions are in known:
                add its conclusions to known, and remember the rule as their reason
    until a pass over the rules fires none
```

It ends because each rule fires at most once. The result does not depend on the order of the rules: a fact is never
removed, so a rule that can fire at some point can still fire later. What is known at the end is the smallest set that
contains the initial facts and satisfies all the rules.

### Worked example

The case `farofa` of the pamonha car: ten facts are known, among them `dashboard is bright`, `amplifier light is off` and
`dog is on the cables`. The rules are tried in the order of the file.

| Rule that fires | New fact |
|---|---|
| `battery-charged`: dashboard is bright | battery is charged |
| `battery-charged-by-engine`: engine is starts | nothing new |
| `amplifier-off`: battery is charged, amplifier light is off | amplifier is without power |
| `dog-on-the-cables`: amplifier is without power, dog is on the cables | fault is an unplugged cable |
| `move-the-dog`: fault is an unplugged cable | remedy is a biscuit at the other end of the car |
| `town-eats-bread`: loudspeaker is silence | town is eating bread |

The second pass fires nothing. Six of the 25 rules fired, and the last one has nothing to do with the fault: forward chaining
finds all that follows, wanted or not.

### Cost

With $r$ rules of at most $c$ conditions there are at most $r + 1$ passes, so $O(r^2 c)$ checks in the worst case, when the rules are in
the opposite order of the chain. Counting the missing conditions of each rule, and updating the counters when a fact becomes known,
makes it linear in the size of the base. For rules with variables, the Rete algorithm of Forgy keeps the partial matches
of the conditions between one step and the next.

### In the code

`forward` in `expert/inference.py`. It returns the memory, a dictionary from each known fact to its reason, and the rules that fired in
each pass.

## Backward chaining

Backward chaining starts from a goal, such as `fault is an unplugged cable`, and asks what would establish it. Each rule that
concludes the goal turns it into the goals of its conditions. A fact that no rule concludes is asked to the person.

### How it works

```text
prove(goal):
    if goal is known: yes
    if goal is already being proved: no, this way is a circle
    for each rule that concludes goal, in order:
        if prove(c) for every condition c of the rule, in order:
            goal is known, because of the rule
            yes
    if there is a question about the attribute of goal, not asked yet:
        ask it and remember the answer
        yes if the answer is the value of the goal
    no
```

This is a depth-first search of a graph with two kinds of nodes: a goal is reached by **any** of its rules, and a rule needs
**all** of its conditions. The answer "unknown" makes nothing known. The rules that need it fail, and others may still work.

### Worked example

The goal is `fault is an unplugged cable`, with the answers of the same case:

```mermaid
flowchart TD
    G["fault is an unplugged cable?"] --> R1{{"dog-on-the-cables"}}
    R1 --> A["amplifier is without power?"]
    R1 --> D(["dog is on the cables?<br/>3rd question: yes"])
    A --> R2{{"amplifier-off"}}
    R2 --> B["battery is charged?"]
    R2 --> L(["amplifier light is off?<br/>2nd question: yes"])
    B --> R3{{"battery-charged"}}
    R3 --> K(["dashboard is bright?<br/>1st question: yes"])
```

Three questions and three rules are enough, where forward chaining started from nine answers. When the goal is open, "what
is the fault?", the engine tries each possible fault in turn, and asks five of the eleven questions.

### Rules in a circle

In a small town Neide knows a secret if Clodoaldo does, and Clodoaldo knows it if Neide does:

```text
clodoaldo-from-neide:       if Neide is informed then Clodoaldo is informed
neide-from-clodoaldo:       if Clodoaldo is informed then Neide is informed
clodoaldo-from-the-bakery:  if cake is a cake with her name then Clodoaldo is informed
zuleide-from-both:          if Clodoaldo is informed and Neide is informed then Zuleide is informed
```

Forward chaining has no trouble: a rule fires when its conditions are known, and a circle without an outside source never
starts. Backward chaining without care never ends, because each goal leads to the other. Cutting the search when a goal is already
being proved is right, since a proof that uses its own conclusion proves nothing. But the cut has a side effect, which
shows in the goal `Zuleide is informed`:

1. `Clodoaldo is informed?` tries `clodoaldo-from-neide`, which needs `Neide is informed`, which needs `Clodoaldo is informed`: a
   circle, so Neide fails.
2. `clodoaldo-from-the-bakery` works: Clodoaldo is informed.
3. `Neide is informed?` was already tried without success. If that failure were final, Zuleide would not be informed, and that
   is wrong: Neide only failed because Clodoaldo was not settled yet.

So failures are kept only for the current pass over the goal. When a pass cut a circle, failed, and made some fact known, the goal is
tried again from the start. When a pass makes nothing new known, each goal that failed has only rules that need other
failed goals, so none of them can ever be established and the failure is final. Each repeated pass makes at least one
more fact known, so there are at most as many of them as facts in the base.

### Cost

Within a pass each goal is expanded once, so a pass is linear in the size of the rules that the goal depends on. The
repetitions multiply that by the number of facts in the worst case. Without remembering failures at all, $n$ goals that all
depend on each other would be searched along about $n!$ paths.

### In the code

`Backward` in `expert/inference.py`: `prove` repeats the passes and `_search` is the pseudocode. A test compares both strategies with
the plainest possible computation on 1500 random sets of rules with circles.

## How and why

Because the reasoning is made of rules that people wrote, the engine can show it.

- **How** was this reached? Each known fact keeps the rule that established it. Follow the conditions of the rule, and the conditions of
  theirs, down to the answers: the reasons of a conclusion form a tree. They never form a circle, since a rule fires only when its
  conditions are already known.
- **Why** are you asking this? At the moment of a question, backward chaining has a stack of goals and rules waiting for the
  answer. The top of the stack is the rule that needs it, and asking "why" again goes up one level, to the goal of the
  consultation.
- **Why not** that other conclusion? Look at the rules that conclude it and at which of their conditions are not known.

```text
answer> why
  To find out whether battery is charged, I am trying rule battery-charged:
    if dashboard is bright (what I am asking about)
    then battery is charged
answer> why
  To find out whether fault is an empty tank, I am trying rule no-fuel:
    if battery is charged (what I am trying to establish)
    and engine is coughs (to be checked later)
    and fuel gauge is empty (to be checked later)
    then fault is an empty tank
```

## Choosing a strategy

| | Forward | Backward |
|---|---|---|
| Starts from | the data | a goal |
| Does | everything that follows | only what matters to the goal |
| Questions | all the data come first | asked when needed, so there are fewer |
| Fits | monitoring, configuration, data that arrive by themselves | diagnosis, where each answer costs a test or a question |
| Weak when | few conclusions matter among many | there are many possible goals and few data |
| Why it asks | it does not ask | the stack of goals answers |

Both give the same answer to the same goal. With only definite clauses, both are sound and complete: they establish a fact if and only if it
follows from the rules and the data. The shell combines them: it goes backwards until it finds the fault, and then forwards from what
it knows to tell the remedy.

## From here to Prolog

The facts of this note have no variables, so "if Farofa is a dog, Farofa is an animal" has to be written for each dog. With
variables a rule is written once, as in `animal(X) :- dog(X).`, and a goal no longer has to be equal to a conclusion: it has to **unify** with
it. The search is the same, the rules in order and the conditions in order, and it is called SLD resolution. Two differences matter:

- Prolog looks for all the ways to prove a goal, by going back to the last choice, and this shell stops at the first.
- Standard Prolog does not look for circles. A rule that leads back to its own goal goes on forever.

The [mini-Prolog](../../programming-languages/mini-prolog/README.md) runs the two sets of rules of this note with the case as an argument, so one query can also ask in which cases a fault happens. The gossip, in
the order shown above, never gets to its answer there, and the README shows why. [Unification and resolution](../../programming-languages/notes/unification-and-resolution.md) explains both ideas.

## Common mistakes

- **Taking "not established" for "false".** The answer may be unknown, or the rule missing. A rule that needs the opposite of something
  has to ask for it, as in `engine is nothing`.
- **Making failures final inside a circle**, as shown above. It only goes wrong for some orders of the rules, so a few examples do not find it.
- **Changing a value in only one place.** If a question takes `clicks` and a rule tests `click`, the rule never fires. The reader of the work
  refuses such a base.
- **A long rule where a short one already concludes the same.** It looks like more care and changes nothing.
- **Asking first and thinking later** in a diagnosis: the order of the conditions decides the order of the questions, so the cheap ones go first.

## Check yourself

1. Write the rule "if the light is red or the smell is of burnt plastic, the amplifier is hot" in the format of the work. How many rules does it take?
2. In the gossip, swap the first and the third rules. How many passes does backward chaining take now, and why?
3. Why can a rule that fires never stop being applicable? What would change if a rule could remove a fact?
4. Run `python -m expert prove knowledge/pamonha-car.rules "fault is wet spark plugs" cases/pamonha-car/two-faults.case --trace` and draw the goals as in the diagram
   above.

## References

- RUSSELL, S.; NORVIG, P. Artificial intelligence: a modern approach. 3. ed. Prentice Hall, 2010. Definite clauses, forward and backward chaining, and knowledge
  representation.
- LUGER, G. F. Artificial intelligence: structures and strategies for complex problem solving. 6. ed. Addison-Wesley, 2008. Production systems, rule-based expert systems and
  their explanations, semantic networks and frames.
- COPPIN, B. Inteligência artificial. LTC, 2010. Production rules and expert systems, in Portuguese.
- FORGY, C. L. Rete: a fast algorithm for the many pattern/many object pattern match problem. Artificial Intelligence, 19(1), 17-37, 1982. DOI 10.1016/0004-3702(82)90020-0. How to
  avoid checking every rule again after each change.

See the [artificial intelligence references](../../docs/references/artificial-intelligence.md).
