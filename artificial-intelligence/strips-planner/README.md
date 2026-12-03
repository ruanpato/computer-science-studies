**English** · [Português](README.pt-BR.md)

# STRIPS planner

A planner that reads what can be true and what can be done from a text file, and finds the actions that lead from a start to a goal. It moves
blocks on a table, takes a piano and a lunch across a town with a kombi and a goat, and carries snacks to the sofa before a film, without a line
of code about blocks, goats or films. Every plan is checked by a validator that shares nothing with the search.

| | |
|---|---|
| Area | [Artificial intelligence](../README.md) |
| Language and tools | Python 3.12 or newer, standard library only; ruff; unittest |
| Runs in | `python` |

It is written in Python because its whole numbers have any number of bits, which makes a state one number and a step of the search two operations on it.

## What it asks

- a text format for STRIPS domains and problems: predicates, actions with preconditions and lists of what they add and delete, a start and a goal;
- the grounding of the actions, and the successors of a state;
- forward search in the space of states, breadth-first and with A* and an estimate that counts the facts of the goal that are missing;
- the blocks world, with problems of growing size;
- the plan of each problem, and how many states were expanded to find it.

## Contents

| File | What it holds |
|---|---|
| [strips/model.py](strips/model.py) | facts, action schemas, domains and problems |
| [strips/language.py](strips/language.py) | the text formats, and the readers that report every mistake with its line |
| [strips/ground.py](strips/ground.py) | from schemas to actions on objects, and from sets of facts to bits |
| [strips/heuristics.py](strips/heuristics.py) | four estimates of the actions that are left |
| [strips/search.py](strips/search.py) | the space of states, given to the search algorithms of [search-and-games](../search-and-games/README.md) |
| [strips/validate.py](strips/validate.py) | the check of a plan, with the schemas and sets of facts only |
| [strips/measure.py](strips/measure.py) | the true distance of every state of a small problem, and goals taken one at a time |
| [strips/view.py](strips/view.py), [strips/cli.py](strips/cli.py) | the pictures of the towers and the command line |
| [worlds/blocks/](worlds/blocks/), [worlds/delivery/](worlds/delivery/), [worlds/sofa/](worlds/sofa/) | three domains and their problems |
| [tests/](tests/), [demo.sh](demo.sh) | unit tests and end-to-end runs; the scripted session of `./run ... demo` |

Breadth-first search and A* are the functions `breadth_first` and `a_star` of
[searchgames/search.py](../search-and-games/searchgames/search.py), used as they are. They ask a problem for a start, a goal test and the
successors of a state, and `Space` in `strips/search.py` answers with the grounded actions. Both works count expanded states in the same way: a state counts when it is taken from the frontier and its successors are computed.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run artificial-intelligence/strips-planner test                                                # every test
./run artificial-intelligence/strips-planner run plan worlds/blocks/sussman.problem --draw       # a plan, drawn
./run artificial-intelligence/strips-planner run animate worlds/blocks/fridge.problem            # a plan, moving
./run artificial-intelligence/strips-planner demo                                                # eleven scenes, without input
./run artificial-intelligence/strips-planner shell                                               # a shell where python -m strips runs
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. `./run <folder> run` starts `python -m strips` in this folder and appends its
own arguments.

### Natively

In this folder, inside a full copy of the repository, with Python 3.12 or newer. There is nothing to install.

| System | Requirements | Run |
|---|---|---|
| Linux | `python3` | `python3 -m strips plan worlds/blocks/sussman.problem --draw` |
| macOS | Python from python.org or Homebrew | `python3 -m strips plan worlds/blocks/sussman.problem --draw` |
| Windows | Python from python.org | `py -m strips plan worlds/blocks/sussman.problem --draw` |

`python -m unittest discover -s tests` runs the unit tests; `sh tests/run-tests.sh` runs everything and also needs ruff. Everything was run in
the container, with Python 3.14; nothing was run natively.

### Commands

| Command | What it does |
|---|---|
| `show FILE` | describes a domain or a problem |
| `plan FILE...` | finds a plan and checks it; `--draw` draws the towers after each action, and `--bare` prints only the actions |
| `compare FILE...` | the states that each method expands, for several problems |
| `relax FILE` | the same problem when nothing is ever deleted, round by round |
| `in-turn FILE` | takes the facts of the goal one at a time, in every order |
| `measure FILE` | visits every state and compares the estimates with the true distance |
| `validate FILE PLAN` | checks a plan written in a text file, and says where it fails |
| `animate FILE` | plays a plan in the terminal; `--delay` sets the seconds between pictures |

`plan` and `animate` take `--method`: `breadth-first`, which is the default, or one of the estimates of A*: `goal-count`, `goal-share`, `rounds` and `relaxed-plan`.
A search stops at 200,000 states, and `--limit` changes that. `--no-color` and the `NO_COLOR` variable turn colours off. The exit status is 0, 1 when there is no plan or a plan
is refused, or 2 for a mistake in a file or a command.

### Example

```text
$ python -m strips plan worlds/blocks/sussman.problem --draw
sussman: the Sussman anomaly
  breadth-first: 6 actions, 21 states expanded, 42 generated

    1. unstack(c, a)  take c from the top of a
    2. put-down(c)    put c on the table
    3. pick-up(b)     take b from the table
    4. stack(b, c)    put b on c
    5. pick-up(a)     take a from the table
    6. stack(a, b)    put a on b

  start         1. unstack    2. put-down   3. pick-up    4. stack      5. pick-up    6. stack
                <c>                             <b>                     <a>
                                                                                              [a]
  [c]                                                             [b]           [b]           [b]
  [a] [b]       [a] [b]       [a] [b] [c]   [a]     [c]   [a]     [c]           [c]           [c]
  -----------   -----------   -----------   -----------   -----------   -----------   -----------

  Checked without the planner: each action can happen, and the goal is there at the end.
  No plan is shorter: this method never gives a longer one for this problem.
```

`[c]` is a block and `<c>` is a block in the hand. Each block has its own place on the table, and a tower stands on the place of its lowest block.

## The format of the files

A domain, in a `.domain` file, says what can be true and what can be done. This is one action of [worlds/blocks/blocks.domain](worlds/blocks/blocks.domain), with
what it speaks of:

```text
domain blocks: blocks on a table, and a hand that holds one at a time

predicate on(x, y): {x} is on {y}
predicate clear(x): nothing is on {x}
predicate holding(x): the hand holds {x}
predicate hand-empty: the hand is empty

action stack(x, y): put {x} on {y}
  needs holding(x), clear(y)
  adds on(x, y), clear(x), hand-empty
  deletes holding(x), clear(y)
```

A problem, in a `.problem` file beside its domain, names the objects:

```text
problem sussman: the Sussman anomaly
domain blocks
objects a, b, c
start on-table(a), on(c, a), clear(c)
start on-table(b), clear(b), hand-empty
goal on(a, b), on(b, c)
```

| Statement | Meaning |
|---|---|
| `domain NAME: title`, `problem NAME: title` | the name of what the file describes; the title is for people |
| `predicate NAME(x, y): sentence` | something that can be said of objects; the sentence has the parameters in braces, and may be missing |
| `action NAME(x, y): sentence` | something that can be done, with the lines below it |
| `needs`, `adds`, `deletes` | facts about the parameters, separated by commas: what must be true, what becomes true and what stops being true |
| `needs x != y` | the two parameters must be different objects |
| `domain NAME` in a problem | the domain is in `NAME.domain`, in the same folder |
| `objects`, `start`, `goal` | the objects, the facts that are true at the start, and the facts that must be true at the end |

A list can go on in another line with the same first word, `#` starts a comment, and case and indentation do not matter. A fact that is not in `start` is false. Nothing can
be needed to be false: a domain says the opposite with another predicate, as `clear` does for "there is a block on it". A plan has one action per line, such as `stack(b, c)`.
A file with mistakes is refused, and all of them are shown:

```text
$ python -m strips show tests/problems/broken.domain
strips: tests/problems/broken.domain:2: the sentence speaks of {z}, which is not in on(x, y)
strips: tests/problems/broken.domain:5: on(x) has 1 name; write it as on(x, y)
strips: tests/problems/broken.domain:6: there is no predicate 'heavy'; there is: on, clear
strips: tests/problems/broken.domain:8: 'y' in 'clear(y)' is not a parameter of throw(x)
strips: tests/problems/broken.domain:10: a line of a domain cannot start with 'wait'; use domain, predicate, action, needs, adds or deletes
```

## Concepts

An **agent** perceives a world, chooses actions and acts. This one has a **goal**, and chooses by thinking ahead: it knows what its actions do, finds a sequence that ends where it
wants, and then acts without looking again. That is sound only when the world is fully known, actions always do what they say, and nothing else changes the world. These are the
assumptions of STRIPS.

```mermaid
flowchart LR
    W[(world)] -->|percept| S["start<br/>the facts that are true"]
    G([goal]) --> P
    D["domain<br/>what actions need, add and delete"] --> P
    S --> P["planner<br/>search"]
    P -->|plan| V["validator"]
    V -->|actions, one by one| W
```

A **state** is a set of facts. An action $a$ can happen in a state $s$ when $\text{needs}(a) \subseteq s$, and leads to

$$
\text{result}(s, a) = (s \setminus \text{deletes}(a)) \cup \text{adds}(a)
$$

Everything that the action does not mention stays as it was. **Grounding** replaces the parameters by objects: with three blocks, the four schemas of the blocks world become 24 actions.
Facts that no action can change, such as who fits in which vehicle, are checked then and leave the states.

**Forward search** starts from the start and follows the actions. Breadth-first search always gives a shortest plan, and the states it visits grow very fast. **A\*** takes first the state with the
smallest sum of actions done and actions left, the second of them estimated:

| Method | Estimate of the actions left | Is the plan always a shortest one? |
|---|---|---|
| `breadth-first` | none | yes |
| `goal-count` | the facts of the goal that are missing | only when no action can give more than one of them |
| `goal-share` | the same, divided by the most that one action can give, rounded up | yes |
| `rounds` | the rounds until the goal appears when nothing is deleted and everything possible happens at once | yes |
| `relaxed-plan` | the actions of a plan for the problem without deletes | no, although it was in most problems here |

`plan` says which case it is, for the problem at hand. The full explanation is in [Planning](../notes/planning.md), with the proofs and the estimates worked by hand.

### How many states each method expands

```text
$ python -m strips compare worlds/blocks/turn-?.problem worlds/blocks/sussman.problem worlds/blocks/fridge.problem worlds/blocks/knot.problem worlds/delivery/lookout.problem worlds/sofa/film-night.problem
States expanded by each method

  problem     plan  breadth-first  goal-count  goal-share  rounds  relaxed-plan
  turn-3         6             13           6           6       7             6
  turn-4         8             47           9           9      13             8
  turn-5        10            184          15          15      25            10
  turn-6        12            806          27          27      53            12
  turn-7        14          3,854          53          53     131            14
  turn-8        16         20,078         105         105     382            16
  sussman        6             21          13          13      10            10
  fridge        12            115          60          60      43            17
  knot        none             22          22          22      22            22
  lookout       12            281         218         218     154            17
  film-night     2             11      (+1) 3           5       5        (+1) 3

  plan: the number of actions of the shortest plan found
  (+1): the method gave a plan with one action more than that
```

`turn-N` turns a tower of N blocks upside down. Its plans have 2N actions, because every block has to be moved, and each block more multiplies the work of breadth-first
search, by 3.6 from three to four blocks and by 5.2 from seven to eight. `relaxed-plan` expands the states of its plan and no others. In `fridge`, two of the three facts of the goal are true at the start and have to be undone to reach the cake, so
counting goals sends the search the wrong way and it still gains, but less. `knot` asks for two blocks on top of each other: there is no plan, and an estimate does not help to prove it, because
every state has to be visited.

The blocks world itself grows faster than any of these numbers: 22 states with three blocks, 125 with four, 866 with five, 7057 with six, and more than one hundred million with ten. The tests that visit every
state stop at five blocks.

### When counting goals misses a shorter plan

In the blocks world an action makes at most one fact `on(x, y)` true, so with goals made of these facts the count is never above the distance, and A* gives a shortest plan. In
[worlds/sofa/](worlds/sofa/) a trip takes one thing, or three on the tray, and the tray is on a high shelf:

```text
$ python -m strips plan worlds/sofa/film-night.problem --method goal-count
film-night: everything on the sofa before the film begins
  goal-count: 3 actions, 3 states expanded, 10 generated

    1. carry(popcorn)  carry popcorn to the sofa
    2. carry(guarana)  carry guarana to the sofa
    3. carry(blanket)  carry blanket to the sofa

  Checked without the planner: each action can happen, and the goal is there at the end.
  There may be a shorter plan: one action can give 3 facts of the goal, and the estimate counts 3.
$ python -m strips plan worlds/sofa/film-night.problem
film-night: everything on the sofa before the film begins
  breadth-first: 2 actions, 11 states expanded, 35 generated

    1. fetch-tray                             climb on a chair and get the tray
    2. carry-tray(popcorn, guarana, blanket)  carry popcorn, guarana and blanket on the tray

  Checked without the planner: each action can happen, and the goal is there at the end.
  No plan is shorter: this method never gives a longer one for this problem.
```

At the start the count says 3, and two actions are enough. Fetching the tray gives no fact of the goal, so the state after it has 1 action done and 3 to go, a sum of 4. Carrying the things one by one keeps the sum at 3 all the way to the
end, and A* never looks at the tray. `measure` compares the estimates with the true distance of every state:

```text
$ python -m strips measure worlds/sofa/film-night.problem
film-night: everything on the sofa before the film begins
  16 states, 16 of them with a way to the goal
  the farthest is 2 actions from it

  estimate      of the distance  too high  by up to  jumps
  goal-count              114 %         2         2      6
  goal-share               67 %         0         0      0
  rounds                   67 %         0         0      0
  relaxed-plan            114 %         2         2      6

  of the distance: all the estimates added, over all the true distances added
  too high: states whose estimate is above the true distance
  jumps: actions along which the estimate falls by more than one
```

`relaxed-plan` makes the same mistake here, for another reason: it looks for the facts of the goal one by one, and the cheapest way to each of them is a trip.

### The Sussman anomaly

Three blocks, and a goal with two facts. Each of them alone is easy, and whoever solves one and then the other undoes the first:

```text
$ python -m strips in-turn worlds/blocks/sussman.problem
sussman: the Sussman anomaly, one fact of the goal at a time

  on(a, b), then on(b, c)
  for       actions
  on(a, b)        4  unstack(c, a); put-down(c); pick-up(a); stack(a, b)
  on(b, c)        4  unstack(a, b); put-down(a); pick-up(b); stack(b, c)  undoes on(a, b)
  on(a, b)        2  pick-up(a); stack(a, b)
  10 actions

  on(b, c), then on(a, b)
  for       actions
  on(b, c)        2  pick-up(b); stack(b, c)
  on(a, b)        6  unstack(b, c); put-down(b); unstack(c, a); put-down(c); pick-up(a); stack(a, b)  undoes on(b, c)
  on(b, c)        4  unstack(a, b); put-down(a); pick-up(b); stack(b, c)                              undoes on(a, b)
  on(a, b)        2  pick-up(a); stack(a, b)
  14 actions

  With the whole goal in view: 6 actions.
```

The plan of six actions begins with the first goal, leaves it for the second, and comes back. Gerald Sussman described the problem in 1973, as one that his program HACKER could not solve in the fewest actions. A search in the space of states has no trouble with it, because a state either has both facts or it does not.

## Tests

`./run artificial-intelligence/strips-planner test` runs [tests/run-tests.sh](tests/run-tests.sh), which prints one line per check with what it demonstrates:

- `ruff format --check` and `ruff check`;
- [tests/test_planning.py](tests/test_planning.py): in every state of five problems and of 150 random ones, the grounded actions are those that the schemas give when they are tried on every choice of objects; the plans of every method pass the
  validator; breadth-first plans are as short as the first success of a search that tries every sequence of actions, from each of the 22 states of three blocks too; in 400 random problems the methods that promise a shortest plan give one, and
  `goal-count` is seen to miss it where it does not promise it; the estimates against true distances, and by hand for the Sussman anomaly;
- [tests/test_language.py](tests/test_language.py): every statement, and 33 kinds of mistake, each with its line and its advice;
- [tests/test_view.py](tests/test_view.py): every block is in every picture once, and over the right place;
- [tests/test_documents.py](tests/test_documents.py): the sessions and the numbers of states in this README and in the concept note, in both languages, are what the program prints;
- end-to-end runs of every command, compared with [tests/expected/](tests/expected/), and the demo.

A failure prints the difference with the expected file, or the output of the command that failed. `sh tests/run-tests.sh --record` rewrites the expected files.

There is no comparison with another planner, because the image has none. The validator and the search that tries every sequence of actions take its place, and they share with the planner only the reading of the files.

## Limitations

- Pure STRIPS: no types, no negative or conditional preconditions, no numbers, no time and no costs. Every action counts one.
- The files are not PDDL, the language of the planning competitions, although the parts of a domain and of a problem are the same.
- Grounding tries the facts that each action needs against all those that may become true, and keeps every grounded action in a list that the search goes through in each state. It was not written for problems with thousands of objects.
- The search keeps every state it has seen in memory, and stops at 200,000 expanded ones unless `--limit` says otherwise. Then it knows nothing about a plan.
- A dead end, a state from which the goal cannot be reached, is put at the end of the queue when `rounds` or `relaxed-plan` notices it, and is still visited if nothing else is left.
- The pictures and the animation are only for domains with `on(x, y)`, `on-table(x)` and `holding(x)`.
- The plan is executed blindly: nothing checks the world between two actions, and nothing plans again.

## Beyond the assignment

- **Three more estimates**, and the measurement of all of them against the true distance of every state: `compare` and `measure`.
- **A validator of plans** written apart from the planner, which also reads plans written by hand: `validate worlds/blocks/sussman.problem tests/problems/greedy.plan` says which action cannot happen, and why.
- **Goals one at a time**, to see what the Sussman anomaly is about: `in-turn`.
- **Two more domains**: deliveries, where vehicles with different ways have to meet, and the sofa. `plan worlds/delivery/fair.problem --method relaxed-plan` finds 28 actions after 843 states, and
  breadth-first search needs 36,714.
- **Pictures and an animation** of the towers: `plan --draw` and `animate`.

The rules of the [expert system](../expert-system/README.md) also have conditions and conclusions, and fire until nothing new appears. That is the problem without deletes, round by round. What a planner adds is that actions take facts away, so
their order matters, and one has to choose among them.

## References

- FIKES, R. E.; NILSSON, N. J. Strips: a new approach to the application of theorem proving to problem solving. Artificial Intelligence, 2(3-4), 189-208, 1971. DOI 10.1016/0004-3702(71)90010-5.
- SUSSMAN, G. J. A computer model of skill acquisition. American Elsevier, 1975. ISBN 978-0-444-00159-7.
- HOFFMANN, J.; NEBEL, B. The FF planning system: fast plan generation through heuristic search. Journal of Artificial Intelligence Research, 14, 253-302, 2001. DOI 10.1613/jair.855.
- RUSSELL, S.; NORVIG, P. Artificial intelligence: a modern approach. 3. ed. Prentice Hall, 2010. ISBN 978-0-13-604259-4.

See the [references of artificial intelligence](../../docs/references/artificial-intelligence.md).
