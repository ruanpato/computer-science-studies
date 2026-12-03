**English** · [Português](README.pt-BR.md)

# Expert system shell

A small expert system shell: rules in a plain text file, forward chaining, backward chaining that asks for what is
missing, and explanations of how a conclusion was reached and why a question is asked. It comes with three knowledge bases:
a car that sells pamonhas and whose loudspeaker went silent, creatures of Brazilian folklore in somebody's yard, and
the gossip about a surprise party.

| | |
|---|---|
| Area | [Artificial intelligence](../README.md) |
| Language and tools | Python 3.10 or newer, standard library only; ruff |
| Runs in | `python` |

Python was chosen because the engine is a few dictionaries and one recursive search, which it states in little code.

## What it asks

Build a program that reasons with the knowledge of someone else:

- a text format for facts and if-then rules, loaded into a rule base;
- forward chaining, which fires rules until no new fact is derived;
- backward chaining, which proves a goal and asks the person for unknown facts;
- a record of the rules and facts behind each conclusion, to answer "how" and "why";
- a sample knowledge base about a neutral subject, with cases that check it.

## Contents

| File | What it holds |
|---|---|
| [expert/language.py](expert/language.py) | facts, rules, questions and cases, and the reader that reports every mistake with its line |
| [expert/inference.py](expert/inference.py) | `forward`, `Backward` and the memory that keeps the reason of each fact |
| [expert/explain.py](expert/explain.py) | the answers to how, why and why not |
| [expert/check.py](expert/check.py), [expert/draw.py](expert/draw.py) | rules that never fire, circles and repetition; drawings in Mermaid and Graphviz |
| [expert/cli.py](expert/cli.py) | the command line and the conversation |
| [knowledge/](knowledge/), [cases/](cases/) | the three bases, and twelve cases with what is expected of each |
| [tests/](tests/), [demo.sh](demo.sh) | unit tests and end-to-end runs; the scripted session of `./run ... demo` |

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run artificial-intelligence/expert-system test                                          # format, lint, unit and end-to-end tests
./run artificial-intelligence/expert-system run consult knowledge/pamonha-car.rules       # be asked about the car
./run artificial-intelligence/expert-system demo                                          # every command, without input
./run artificial-intelligence/expert-system shell                                         # a shell where python -m expert runs
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. `./run <folder> run` starts `python -m expert` in this
folder and appends its own arguments.

### Natively

In this folder, with Python 3.10 or newer and nothing else.

| System | Requirements | Run |
|---|---|---|
| Linux | `python3` | `python3 -m expert consult knowledge/pamonha-car.rules` |
| macOS | `python3` | `python3 -m expert consult knowledge/pamonha-car.rules` |
| Windows | Python from python.org or `uv` | `py -m expert consult knowledge/pamonha-car.rules` |

`python3 -m unittest discover -s tests` runs the unit tests; `sh tests/run-tests.sh` runs everything and also needs ruff.
Everything was checked in the container with Python 3.14. The unit tests and one consultation were also run natively on
Windows with Python 3.12; nothing was run natively on Linux or macOS.

### Commands

| Command | What it does |
|---|---|
| `consult BASE` | asks questions until it finds the goal of the base; then answers `how FACT`, `why not FACT` and `known`. `--case` takes the answers from a file, `--all` goes on after the first value, `--goal` looks for another attribute |
| `forward BASE CASE` | chains forwards from a case and shows every rule that fires; `--how FACT` explains one conclusion |
| `prove BASE FACT [CASE]` | chains backwards from one fact; `--trace` shows each step |
| `compare BASE CASE...` | runs both strategies on every fact of the base, for each case, and checks that they agree and that the cases give what they expect |
| `check BASE` | looks for rules that never fire, circles, repetition and questions that nobody uses |
| `draw BASE [CASE FACT]` | a drawing of the rules, or of the reasoning behind one conclusion; `--format mermaid` or `dot` |

During a consultation an answer is its number, its text or its first letters. `unknown` means that you do not know, `why` shows what the
answer is for (and again, one level up), and `quit` leaves. `--no-color` and the `NO_COLOR` variable turn colours off. The exit status is
0, 1 when `check` finds a rule that cannot work, or 2 for a mistake in a file or a command.

### Example

```text
$ python -m expert consult knowledge/pamonha-car.rules
The silent pamonha car
  I will try to find out: fault.
  Answer with a number, or with 'unknown', 'why' or 'quit'.

What do the dashboard lights do when the key turns?
  1. bright
  2. dim
  3. dark
answer> why
  To find out whether battery is charged, I am trying rule battery-charged:
    if dashboard is bright (what I am asking about)
    then battery is charged
answer> 1
...
Conclusion: fault is the volume knob
  fault is the volume knob: by rule volume-down, because
    amplifier is working: by rule amplifier-on, because
      battery is charged: by rule battery-charged, because
        dashboard is bright: answered
      amplifier light is green: answered
    loudspeaker is silence: answered
    volume knob is to the floor: answered

It also follows
  town is eating bread: by rule town-eats-bread

  5 questions asked, 15 rules tried; the base has 11 questions and 25 rules
```

## The format of the rules

A base is a text file with one statement per line. `#` starts a comment, and upper case, extra spaces and indentation do not
matter.

```text
title The silent pamonha car
goal fault
question dashboard: What do the dashboard lights do when the key turns? [bright, dim, dark]
fact car is a Kombi

rule battery-flat
  if dashboard is dark
  then battery is flat
  because A flat battery lights nothing.
```

| Statement | Meaning |
|---|---|
| `title TEXT` | the name that the commands show |
| `goal ATTRIBUTE` | what `consult` and `compare` look for |
| `question ATTRIBUTE: TEXT [VALUE, VALUE]` | how to ask for an attribute, and its answers; `unknown` is always one more |
| `fact ATTRIBUTE is VALUE` | something always known |
| `rule NAME` | starts a rule; the name has lower-case letters, digits and hyphens |
| `if FACT`, `and FACT` | the conditions: all of them have to be known |
| `then FACT`, `and FACT` | the conclusions: one or more |
| `because TEXT` | optional: a reason in words, shown in the explanations; a second `because` continues the text |

A fact is always `attribute is value`, and both may have several words. An attribute may have more than one value at the same time: a car can have two
faults. "Or" is written as two rules. The order of the rules, and of the conditions in a rule, is the order in which backward chaining tries them, and
so the order of the questions.

A case has one fact per line. Lines that start with `expect` say what should follow, and `expect fault is unknown` that no fault should:

```text
# Farofa looks very comfortable.
dashboard is bright
amplifier light is off
dog is on the cables
expect fault is an unplugged cable
```

A file with mistakes is refused, and all of them are shown with their lines:

```text
$ python -m expert check tests/bases/broken.rules
expert: tests/bases/broken.rules:2: nothing in the base says anything about the goal 'happiness'
expert: tests/bases/broken.rules:6: 'sunny' is not an answer to the question about 'weather', which takes: sun, rain
expert: tests/bases/broken.rules:9: there is already a rule 'picnic' on line 5
expert: tests/bases/broken.rules:10: 'weather = rain' is not a fact; write it as 'attribute is value'
expert: tests/bases/broken.rules:13: the rule 'nap' has no 'then'
expert: tests/bases/broken.rules:15: 'but' does not start a statement; use title, goal, question, fact, rule, if, and, then or because
```

## Concepts

**Forward chaining** starts from the facts of the case. It goes over the rules and fires each one whose conditions are all known, until a pass fires
none. Each rule fires once. It finds everything that follows, also what nobody asked for.

**Backward chaining** starts from a goal. It tries each rule that concludes the goal, and its conditions become goals in turn. When no rule
establishes a fact and there is a question about it, it asks, once. It looks only at what matters to the goal.

```mermaid
flowchart LR
    subgraph ahead["forward"]
        direction LR
        F1([answers]) --> F2{{rules}} --> F3[everything that follows]
    end
    subgraph back["backward"]
        direction RL
        B1[goal] --> B2{{rules that conclude it}} --> B3([questions that they need])
    end
```

| | Forward | Backward |
|---|---|---|
| Good when | the data arrive first, or many conclusions are wanted | one conclusion is wanted, and each answer costs something |
| Costs | it derives facts that nobody asked for, and needs all the answers before starting | it may try many goals before the right one |
| Can explain | how | how, and why a question is asked |

On the case `farofa`, forward chaining starts from nine answers and fires 6 rules. Backward chaining asks 5 questions and tries 10 rules to find
the fault, and asks 3 and tries 3 when it is given the goal `fault is an unplugged cable`. `compare` prints this for every case.

**They agree.** There is no negation, and a known fact never stops being known, so what follows does not depend on the order of the rules. A fact is either known or
not known, and not known does not mean false.

**Circles.** Rules may depend on each other, as in [knowledge/gossip.rules](knowledge/gossip.rules). A goal that comes up while it is being proved fails at that point. Failures
found after such a cut count only for the current pass, and the goal is tried again while passes cut circles and make new facts known. That is
what keeps both strategies in agreement on any set of rules.

**Rules that never fire.** `check` computes what could be known if every question had all its answers at once. A rule that needs something outside that can never fire, and neither can one that
needs two answers to the same question.

**Unknown facts.** The answer `unknown` makes nothing known. The rules that need it do not apply, and the conclusion may be "I cannot tell"; `why not` then says which answers
were missing.

**How and why.** Each known fact keeps the rule that established it, and following the conditions of the rules gives the tree of the reasoning. At a question, the goals and rules that
wait for the answer are a stack: `why` shows its top, and asking again goes up.

The full explanation is in [Rule-based systems](../notes/rule-based-systems.md), with the same case followed through both strategies.

### The mini-Prolog

The backward chaining here is the one that a Prolog interpreter generalises, and the [mini-Prolog](../../programming-languages/mini-prolog/README.md) of this repository has the
rules of `pamonha-car` and of `gossip` among its samples. Its tests read the bases and the cases of this folder and check that both programs conclude the same. Each piece has its counterpart:

| Here | In Prolog |
|---|---|
| a fact, `battery is flat` | an atomic goal, `battery(flat)` |
| a rule with conditions and one conclusion | a clause, `battery(flat) :- dashboard(dark).` |
| a goal is equal to the conclusion of a rule | a goal unifies with the head of a clause |
| rules and conditions in the order of the file | clauses and body goals in order: SLD resolution, depth first |
| stops at the first rule that works | goes back to the last choice for more solutions |
| a goal under proof is cut, and passes are repeated | nothing: such a rule does not end, and the mini-Prolog stops it at a limit of steps |
| `Frame`, the reasoning behind a question | the stack of ancestor goals of a trace |
| `how`, the tree of a conclusion | a predicate that reads the clauses of the program, as `how/1` in [silent-car.pl](../../programming-languages/mini-prolog/examples/silent-car.pl) |

As facts have no variables, two goals are the same when they are equal, which is what makes it simple to cut circles and to remember failures. With variables, that needs
tabling.

As a package:

```python
from pathlib import Path

from expert.explain import how
from expert.inference import Backward
from expert.language import Fact, parse_base

base = parse_base(Path("knowledge/gossip.rules").read_text(encoding="utf-8"))
session = Backward(base, ask=lambda question, reasoning: question.values[0])
if session.prove(Fact("party", "no surprise")):
    print("\n".join(how(Fact("party", "no surprise"), session.memory)))
```

## Tests

`./run artificial-intelligence/expert-system test` runs [tests/run-tests.sh](tests/run-tests.sh), which prints one line per check with what it
demonstrates:

- `ruff format --check` and `ruff check`;
- [tests/test_language.py](tests/test_language.py): every statement, and 23 kinds of mistake, each with its line and its advice;
- [tests/test_inference.py](tests/test_inference.py): both strategies worked by hand; the facts and the proof expected in the sample cases; both strategies on every fact of the three bases in the
  twelve cases; circles, unknown answers, and questions asked once; and 1500 random bases with circles, where both strategies have to
  give exactly the facts of the plainest possible computation;
- [tests/test_explain.py](tests/test_explain.py): the lines of how, why and why not, word for word, and the same explanation from both strategies; the findings of `check`; the
  drawings;
- end-to-end runs of every command, among them consultations with scripted answers, compared with [tests/expected/](tests/expected/), and the demo.

A failure prints the difference with the expected file, or the output of the command that failed. `sh tests/run-tests.sh --record` rewrites the expected files.

## Limitations

- Facts have no variables, numbers or comparisons: "the battery has less than 11 volts" has to be a question with the answers as words.
- There is no negation. A rule that needs the opposite of something has to ask for it.
- There are no degrees of certainty. A fact is known or not.
- A question takes one answer, and an answer cannot be taken back during a consultation.
- `how` shows one line of reasoning, the first one found, even when several rules conclude the same.
- `check` does not find every rule that cannot fire: two conditions may need different answers to one question several rules further down.
- Everything is turned into lower case, names of people included.
- Backward chaining is a recursive function: a chain of 200 rules works, and one of 300 goes over the recursion limit of Python. `forward` has no such limit.
- The knowledge is invented. It will not repair a real car.

## Beyond the assignment

- **An interactive consultation**: `consult` takes answers by number, by text or by their first letters, explains why it asks, level by level, and answers questions about its
  reasoning at the end.
- **Why not**: what keeps a conclusion from being reached, down to the answers that were different or missing.
- **Both directions in one consultation**: after finding the fault backwards, it chains forwards from what it knows and tells the remedy.
- **Circles of rules**: cut without losing conclusions, and tested against a plain computation on random bases.
- **A check of the rules**: `python -m expert check tests/bases/suspicious.rules` finds rules that never fire, rules that add nothing, circles and unused questions.
- **Drawings**: `python -m expert draw` prints the rules, or one line of reasoning, for Mermaid or Graphviz. This is the reasoning of `fault is an unplugged cable` in the case `farofa`:

```mermaid
flowchart LR
    f1["fault is an unplugged cable"]
    r1{{"dog-on-the-cables"}}
    f2["amplifier is without power"]
    f3(["dog is on the cables"])
    r2{{"amplifier-off"}}
    f4["battery is charged"]
    f5(["amplifier light is off"])
    r3{{"battery-charged"}}
    f6(["dashboard is bright"])
    f2 --> r1
    f3 --> r1
    r1 --> f1
    f4 --> r2
    f5 --> r2
    r2 --> f2
    f6 --> r3
    r3 --> f4
```

## References

- RUSSELL, S.; NORVIG, P. Artificial intelligence: a modern approach. 3. ed. Prentice Hall, 2010.
- LUGER, G. F. Artificial intelligence: structures and strategies for complex problem solving. 6. ed. Addison-Wesley, 2008.
- COPPIN, B. Inteligência artificial. LTC, 2010.
- FORGY, C. L. Rete: a fast algorithm for the many pattern/many object pattern match problem. Artificial Intelligence, 19(1), 17-37, 1982. DOI 10.1016/0004-3702(82)90020-0.

See [artificial intelligence references](../../docs/references/artificial-intelligence.md).
