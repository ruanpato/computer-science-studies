**English** · [Português](README.pt-BR.md)

# Search and game playing

Breadth-first search, uniform-cost search and A* on the board of the minesweeper, and minimax with alpha-beta
pruning on dominoes: the two games that this repository already had. A reader can watch Jurema, a capybara with a
pair of pliers, disarm a field by the cheapest path, watch two players at the domino table, or sit down and play.

| | |
|---|---|
| Area | [Artificial intelligence](../README.md) |
| Language and tools | Python 3.10 or newer, standard library only; SciPy for one comparison in the tests; ruff |
| Runs in | `python` |

Python was chosen because the algorithms read almost like their pseudocode, and because the states of both games
are small integers and tuples that it can hash.

## What it asks

- Write a game as a search problem: states, actions, goal test and step costs.
- Implement breadth-first search and A* with at least two heuristics, and count the states they expand.
- Show whether each heuristic is admissible.
- Implement minimax and alpha-beta for a game of two players, with a depth limit and an evaluation function.
- Compare the work of breadth-first search with that of A*, and of minimax with and without pruning.
- Play or solve a game in the terminal.

## Contents

| File | What it holds |
|---|---|
| [searchgames/search.py](searchgames/search.py) | `breadth_first`, `a_star` and `uniform_cost` over any problem, and `exact_costs` for small ones |
| [searchgames/minefield.py](searchgames/minefield.py) | the fields, the problem of the sapper with two cost models, and six heuristics |
| [searchgames/adversarial.py](searchgames/adversarial.py) | `minimax`, `alpha_beta` and `iterative_deepening` over any game of two players |
| [searchgames/domino.py](searchgames/domino.py), [searchgames/evaluation.py](searchgames/evaluation.py) | the rules of dominoes, four evaluation functions and a move ordering |
| [searchgames/players.py](searchgames/players.py), [searchgames/tournament.py](searchgames/tournament.py) | what a player may see, four players, and the tournament |
| [searchgames/view.py](searchgames/view.py), [searchgames/cli.py](searchgames/cli.py) | boards, tables, the animation and the command line |
| [fields/](fields/) | two fields as text files |
| [tests/](tests/) | unit tests, the moves recorded from the program in C, and the end-to-end runs |
| [demo.sh](demo.sh) | the scripted session of `./run ... demo` |

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run artificial-intelligence/search-and-games test                  # format, lint, unit and end-to-end tests
./run artificial-intelligence/search-and-games run solve --animate   # watch A* disarm a field
./run artificial-intelligence/search-and-games run play              # play dominoes
./run artificial-intelligence/search-and-games demo                  # every command, without input
./run artificial-intelligence/search-and-games shell                 # a shell where python -m searchgames runs
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. `./run <folder> run` starts
`python -m searchgames` and appends its own arguments.

### Natively

In this folder, with Python 3.10 or newer and nothing else. The comparison with SciPy is skipped without it.

| System | Requirements | Run |
|---|---|---|
| Linux | `python3` | `python3 -m searchgames solve` |
| macOS | `python3` | `python3 -m searchgames solve` |
| Windows | Python from python.org or `uv` | `py -m searchgames solve` |

`python3 -m unittest discover -s tests` runs the unit tests; `sh tests/run-tests.sh` runs everything and also needs
ruff. Everything was checked in the container with Python 3.14. The unit tests and `match` were also run natively on
Windows with Python 3.12; nothing was run natively on Linux or macOS.

### Commands

| Command | What it does |
|---|---|
| `solve` | disarms a field and prints the path, bomb by bomb, and the work it took; `--frames` prints the board after each action and `--animate` redraws it |
| `compare` | runs every search on the same fields: mean of expanded states, mean cost, and on how many fields the path was a cheapest one |
| `admissible` | compares each heuristic with the exact cost of every state of small fields |
| `play` | a game of dominoes against the computer; `hint` asks for advice |
| `match` | two players play a whole game, one row per turn, or with `--frames` or `--animate` |
| `think` | positions expanded by minimax, alpha-beta, alpha-beta with ordering and iterative deepening |
| `tournament` | every pair of players on the same deals, each deal from both sides |

| Option | Meaning | Default |
|---|---|---|
| `--seed N` | seed of the field or of the deal | 1 |
| `--size N` | rows of the field; the game has 5, 7 and 9 | 7 (5 in `admissible`) |
| `--costs steps\|nerves` | every action costs 1, or a move costs 1 plus the live bombs around the cell entered | steps |
| `--algorithm bfs\|uniform\|astar`, `--heuristic`, `--weight` | `solve`: the search, its heuristic, and $w$ in $f = g + w h$ | astar, both, 1 |
| `--field FILE` | `solve`: read a field, with `S` the start, `*` a bomb, `.` a safe cell and `#` a comment | draw one |
| `--boards N`, `--deals N` | how many fields, or how many deals | depends on the command |
| `--against PLAYER`, `--second` | `play`: the other player, and letting it start | fair |
| `--depth N`, `--evaluation` | `think`: the largest depth and the evaluation function | 8, mobility |
| `--no-color` | no colours; the `NO_COLOR` variable does the same | colours on a terminal |

| Player | What it does |
|---|---|
| `random` (Dazed Damião) | plays any piece that fits |
| `course` (Seu Clodoaldo) | chooses as the computer player of [domino-game](../../algorithms-and-data-structures/data-structures/domino-game/README.md) |
| `fair` (Dona Zuleide) | alpha-beta over 20 imagined positions that agree with what it has seen |
| `open` (Nosy Neide) | alpha-beta on the real position: it sees both hands and the pile |

`fair` and `open` take an evaluation and a depth: `open:pips:6`, `fair:mobility:4`.

### Example

```text
$ python -m searchgames solve --seed 4 --size 5
A 5x5 field with 5 bombs
    1 2 3 4 5
  1 @ . 1 2 *
  2 1 1 2 * 3
  3 * 1 2 * 2
  4 1 1 1 2 2
  5 . . . 1 *
  @ Jurema, * a live bomb, a number: the live bombs around the cell

The path found by A* with the heuristic 'both', cost model 'steps'
  bomb  actions                 cost  total  left
     1  down, disarm down          2      2     4
     2  right x2, disarm right     3      5     3
     3  right, disarm down         2      7     2
     4  right, disarm up           2      9     1
     5  down x2, disarm down       3     12     0

  12 actions, cost 12
  18 states expanded, 64 generated, at most 30 in the frontier
```

```text
$ python -m searchgames play --seed 2
...
  [0|0][0|6]
  the other hand: 11, the pile: 9
  your hand: [0|3] [0|4] [2|4] [2|6] [3|5] [4|6]
your piece> 4 6
  Dona Zuleide (fair) plays [4|4].
```

As a package, with any other problem or game:

```python
from searchgames.adversarial import alpha_beta
from searchgames.search import a_star

# A problem has start, is_goal(state) and successors(state).
result = a_star(problem, heuristic)

# A position has turn, moves(), play(move), is_over() and result(player).
choice = alpha_beta(position, depth, evaluate)
```

## Which game became which problem

**The search uses the minesweeper.** Playing minesweeper is a problem of incomplete information: the question is where
a bomb may be, every click costs the same, and there is no path. So the work keeps the board of the
[game in this repository](../../computer-organization/mips/README.md), with its sizes, its way of placing the bombs and
its numbers, and asks another question about it, in which costs and heuristics mean something: **the bombs are known; what is the cheapest
way to disarm them all?**

| Part | Definition |
|---|---|
| State | the cell of the sapper and the set of live bombs: at most $n^2 \cdot 2^b$ states |
| Actions | move up, down, left or right to a cell without a live bomb; disarm a live bomb on one of those sides |
| Goal | no live bomb |
| Cost | 1 per action (`steps`), or for a move 1 plus the live bombs around the cell entered (`nerves`) |

As in the game, a field with $n$ rows gets $n$ draws of a cell, and a cell drawn twice holds one bomb. The top left
cell, where the sapper starts, is kept free, which the game does not do.

**The game of two players is dominoes**, with the rules of
[domino-game](../../algorithms-and-data-structures/data-structures/domino-game/README.md): 28 pieces, seven for each
player, a piece goes at an end that it matches, a player without a piece that fits draws until one does and passes when the
pile is empty, and the smaller hand wins, by number of pieces. Two details come from its code: a piece that fits both ends
goes on the right, and equal hands are a draw. Three differ from it:

- a player who can play must play (the program also lets the person draw or pass);
- the game ends at once when the last piece of a hand is played, and not when the pile runs out: the README of that
  work lists both as limitations of the program;
- the order of the pile is fixed by the deal.

**Minimax sees hidden pieces.** It needs a whole position, so `open` searches with both hands and the pile face up, which no
player at a table could do. It is the subject of `think` and the strongest player, and it is not a fair opponent. The player
that plays by the rules of the table is `fair`, described below.

## Concepts

**What is counted.** A state is *expanded* when it is taken from the frontier, is not a goal, and its successors are
computed. Every search tests for the goal when the state leaves the frontier. In minimax and alpha-beta a position is
expanded when its successors are computed; finished games and positions at the depth limit are not. So the numbers of
all the algorithms mean the same thing.

**A\*** takes the state with the smallest $f = g + h$: the cost so far plus an estimate of the rest. With $h = 0$ it is
uniform-cost search. If $h$ never overestimates (it is admissible) the path is a cheapest one.

**The heuristics.** Let $L$ be the live bombs, $p$ the cell of the sapper and $d$ the Manhattan distance. Each bomb takes
an action of cost 1 of its own. A move changes a distance by at most 1 and costs at least 1, and bombs are disarmed from
distance 1.

| Name | $h(p, L)$, and 0 without live bombs | Admissible? |
|---|---|---|
| `zero` | 0 | yes: costs are not negative |
| `count` | $\lvert L\rvert$ | yes: one action for each bomb |
| `farthest` | $\lvert L\rvert + \max_{x \in L} (d(p, x) - 1)$ | yes: the sapper has to get next to the farthest bomb, besides disarming them all |
| `tree` | $\lvert L\rvert + \min_{x \in L} (d(p, x) - 1) + \mathrm{MST}(L)$, with $\max(0, d(x, y) - 2)$ between bombs | yes: a walk from bomb to bomb is a spanning tree of the bombs, and weighs at least as much as the minimum one |
| `both` | $\max(\text{farthest}, \text{tree})$ | yes: the larger of two numbers that never exceed the exact cost |
| `sum` | $\lvert L\rvert + \sum_{x \in L} (d(p, x) - 1)$ | **no**: it counts the walk to each bomb from the same cell |

On `fields/lettuce-patch.txt`, `sum` is 5 at the start and the exact cost is 4; A* with it returns a path of cost 5. The
first five are also consistent, so A* never expands a state twice with them. The whole argument is in the
[note on heuristic search](../notes/heuristic-search.md), and the tests check both properties on every state of 36 small
fields.

**Minimax** gives a position the value that it has when both players play as well as possible. **Alpha-beta** finds the
same value and skips the moves that cannot change it. The depth limit stops the search early, and an **evaluation
function** guesses the value there: `pieces`, `pips`, `mobility` or `zero`.

The full explanation is in [Heuristic search](../notes/heuristic-search.md) and in
[Game playing](../notes/game-playing.md).

## Results

Mean of expanded states on 100 fields of each size, seeds 1 to 100
(`python -m searchgames compare --size N --boards 100`):

| Search | 5x5 | 7x7 | 9x9 | Cheapest path on 7x7 |
|---|---|---|---|---|
| breadth-first, and uniform cost | 346.9 | 3274.0 | 24387.9 | 100 of 100 |
| A*, `count` | 144.6 | 1439.1 | 11636.8 | 100 of 100 |
| A*, `farthest` | 24.6 | 161.2 | 1000.6 | 100 of 100 |
| A*, `tree` | 36.1 | 189.4 | 699.1 | 100 of 100 |
| A*, `both` | 18.5 | 96.1 | 425.0 | 100 of 100 |
| A*, `sum` (not admissible) | 14.9 | 45.2 | 120.8 | 4 of 100 |

With `--costs nerves` on 7x7, breadth-first search finds a cheapest path on 15 of the 100 fields, because the path
with the fewest actions is not always the cheapest. Uniform cost expands 2834.4 states and A* with `both` 364.4.

Mean of expanded positions on 100 positions of dominoes, 50 of them the first move of a deal
(`python -m searchgames think --depth 10 --deals 50`). The four values were equal in every position:

| Depth | Minimax | Alpha-beta | With ordering | Iterative deepening |
|---|---|---|---|---|
| 4 | 50.1 | 31.1 | 22.5 | 40.5 |
| 6 | 284.6 | 106.6 | 55.6 | 129.6 |
| 8 | 1180.6 | 287.1 | 118.9 | 315.8 |
| 10 | 3508.8 | 605.5 | 197.8 | 638.0 |

Iterative deepening adds up its passes, and in dominoes, where most positions have one or two moves, they cost more than
the better order saves.

## Tests

`./run artificial-intelligence/search-and-games test` runs [tests/run-tests.sh](tests/run-tests.sh), which prints one line
per check with what it demonstrates:

- `ruff format --check` and `ruff check`;
- [tests/test_search.py](tests/test_search.py): graphs worked by hand; the exact cost of every state of 36 small fields, with
  both cost models, against every heuristic, and consistency on every action; A* with the cost of breadth-first search when
  every action costs 1, and with the cost of uniform cost otherwise; SciPy's Dijkstra on the same graphs;
- [tests/test_adversarial.py](tests/test_adversarial.py): trees worked by hand; the 549,946 positions of tic-tac-toe; 381
  positions of dominoes where alpha-beta, without an order, with a good one and with a bad one, gives the value of minimax
  for each of the four evaluations, and where the move it chooses is worth that value;
- [tests/test_domino.py](tests/test_domino.py) and [tests/test_players.py](tests/test_players.py): the rules, one at a time;
  what each player may know, which has to be true in every random game; and 600 positions recorded from the program in
  C, where the rules change the ends in the same way and `course` picks the same piece;
- end-to-end runs of every command, compared with [tests/expected/](tests/expected/), and the demo.

A failure prints the difference with the expected file, or the output of the command that failed.
`sh tests/run-tests.sh --record` rewrites the expected files.

The positions in [tests/reference/course_moves.txt](tests/reference/course_moves.txt) come from
[course_moves.c](tests/reference/course_moves.c), which calls the unchanged functions of the domino game. To record them
again, in `./run algorithms-and-data-structures/data-structures shell`:

```sh
reference=/work/artificial-intelligence/search-and-games/tests/reference
mkdir -p build
gcc -std=c11 -Idomino-game $reference/course_moves.c domino-game/domino.c domino-game/piece_list.c -o build/course_moves
build/course_moves > $reference/course_moves.txt
```

## Limitations

- The sapper knows where the bombs are. The work does not play minesweeper and does not reason about hidden cells.
- The number of states doubles with each bomb. `solve` accepts fields of up to 20 rows, but with bombs in a ring, as in
  `fields/piggy-bank.txt`, A* already expands 86,487 states for 15 bombs. Nothing limits the memory of a search.
- The heuristics ignore the extra cost of the `nerves` model, so they are weaker there.
- `open`, and so `think`, sees the hands and the pile. Its values are those of a game with the pieces face up.
- `fair` imagines the hidden pieces uniformly. It does not ask why the other player chose a piece, it plays in each
  imagined position as if everything were visible, and it never hides what it holds.
- A piece that fits both ends always goes on the right, as in the program in C; most rules of dominoes let the player
  choose.
- `course` follows its hand in a fixed order, and the program in C in the order in which the pieces were drawn, so the two
  may choose differently when two pieces are equally good.
- There is no transposition table, so a position reached by two orders of moves is searched twice.
- The results above are for one set of seeds. The shares of the tournament change by a few points with other deals.

## Beyond the assignment

- **A player that does not peek**: `fair` draws 20 positions that agree with the pieces it has seen, the size of the other
  hand and the numbers that the other player lacked when drawing or passing, searches each with alpha-beta, and plays the piece
  with the best total. Try `python -m searchgames play`.
- **The player of the game in C**, as an opponent, checked against the original: `python -m searchgames play --against course`.
- **A tournament** where each deal is played from both sides, which takes the luck of the deal out of the comparison. Over
  200 deals for each pair (`python -m searchgames tournament --deals 200`), `open` takes 76.6 % of its games, with a draw as half
  a win, `fair` 56.4 %, `course` 40.3 % and `random` 26.7 %. `fair` beats `course` 247.5 to 152.5.
- **A tournament between evaluation functions**: `python -m searchgames tournament open:pieces open:pips open:mobility open:zero
  --deals 200` gives 55.2 % to `mobility`, 50.3 % to `pips`, 48.1 % to `pieces` and 46.4 % to `zero`. At depth 8 the
  evaluation matters little when every piece is visible.
- **Iterative deepening with move ordering**, which tries first the line of the last pass and stops when the game is solved.
- **Uniform cost, weighted A\* and a second cost model**: `python -m searchgames solve --costs nerves --weight 3` states
  how far from the cheapest its path may be.
- **The exact cost of every state** of small fields, computed backwards from the goals, to see how close each
  heuristic gets: `python -m searchgames admissible`.
- **An animation** in the terminal: `--animate` in `solve` and `match`, with `--delay` in seconds.

Breadth-first search and A* of this work also find the plans of the [STRIPS planner](../strips-planner/README.md).

## References

- RUSSELL, S.; NORVIG, P. Artificial intelligence: a modern approach. 3. ed. Prentice Hall, 2010.
- LUGER, G. F. Artificial intelligence: structures and strategies for complex problem solving. 6. ed. Addison-Wesley, 2008.
- COPPIN, B. Inteligência artificial. LTC, 2010.
- HART, P. E.; NILSSON, N. J.; RAPHAEL, B. A formal basis for the heuristic determination of minimum cost paths. IEEE Transactions on Systems Science and Cybernetics, 4(2), 100-107, 1968. DOI 10.1109/TSSC.1968.300136.
- KNUTH, D. E.; MOORE, R. W. An analysis of alpha-beta pruning. Artificial Intelligence, 6(4), 293-326, 1975. DOI 10.1016/0004-3702(75)90019-3.
- FRANK, I.; BASIN, D. Search in games with incomplete information: a case study using Bridge card play. Artificial Intelligence, 100(1-2), 87-123, 1998. DOI 10.1016/S0004-3702(97)00082-9.

See [artificial intelligence references](../../docs/references/artificial-intelligence.md).
