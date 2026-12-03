**English** · [Português](README.pt-BR.md)

# Artificial intelligence

Neural networks built from matrix operations, one step at a time: a neuron, gradient descent, a multilayer
perceptron, backpropagation and gradient checking, each step a command that prints its formulas next to
its numbers. Bayesian networks, with exact answers by enumeration and by variable elimination and approximate ones
by sampling. Search and game playing on the two games of this repository: A* with admissible heuristics on the
board of the minesweeper, and minimax with alpha-beta pruning on dominoes. An expert system shell with rules in
plain text, forward and backward chaining, and explanations of its reasoning. A fuzzy controller with Mamdani
inference, whose every step can be followed and whose last one is also computed exactly. A STRIPS planner that
finds the actions to a goal from a description of what each one does. Each folder below is a work of its own, with
its README and its tests.

| Work | What it shows | Runs in |
|---|---|---|
| [neural-networks](neural-networks/README.md) | the `neuralnet` package in Python and NumPy: a sigmoid neuron and gradient descent, the forward computation of a 4-3-2 network, backpropagation for one sample and for a batch, the check of every gradient by central differences, training on invented data, the decision boundary as training goes, learning-rate and momentum experiments, a weight-for-weight comparison with scikit-learn and a network for the 8x8 digits | `python` |
| [bayesian-networks](bayesian-networks/README.md) | the `bayesnet` package in Python and NumPy: networks read from text files, inference by enumeration and by variable elimination with a choice of order, rejection sampling, likelihood weighting and Gibbs sampling with their errors against the exact ones, d-separation, and a prompt where each observation updates every belief, on a burglar alarm, the office cat, a printer and a lamp | `python` |
| [search-and-games](search-and-games/README.md) | the `searchgames` package in Python: breadth-first search, uniform-cost search and A* with six heuristics for a sapper who disarms the board of the minesweeper, each heuristic compared with the exact cost of every state; minimax, alpha-beta with move ordering and iterative deepening for dominoes; a player that does not see the hidden pieces, the player of the game in C, a tournament and a game to play in the terminal | `python` |
| [expert-system](expert-system/README.md) | the `expert` package in Python: a text format for facts and if-then rules, with every mistake reported by line; forward chaining; backward chaining that asks for unknown facts and survives rules in a circle; answers to how, why and why not; a check for rules that never fire, drawings of the reasoning, and three invented knowledge bases with their cases | `python` |
| [fuzzy-controller](fuzzy-controller/README.md) | the `fuzzy` package in Python and NumPy: controllers in plain text, with triangular and trapezoidal sets and if-then rules; Mamdani inference shown step by step, five methods of defuzzification and an exact centroid to measure the error of sampling; a check for readings without a rule, a measurement of where the output goes against the rules, charts of the sets and of the control surface, and the fan of a brigadeiro stall simulated for an afternoon | `python` |
| [strips-planner](strips-planner/README.md) | the `strips` package in Python: a text format for what can be true and what can be done, with every mistake reported by line; grounding; breadth-first search and A* with four estimates, on the search of search-and-games, with the states that each one expands and the estimates measured against the true distance of every state; a validator of plans written apart; the blocks world drawn and animated, the Sussman anomaly, deliveries by a kombi and a goat, and a tray that counting goals does not see | `python` |

From the root of the repository:

```sh
./run artificial-intelligence/neural-networks test          # ruff, the unit tests and the end-to-end runs
./run artificial-intelligence/neural-networks demo          # every step, without input
./run artificial-intelligence/neural-networks run train     # train the 4-3-2 network and print its loss curve
./run artificial-intelligence/bayesian-networks test        # ruff and the 71 tests
./run artificial-intelligence/bayesian-networks demo        # nine scenes, each one checked
./run artificial-intelligence/bayesian-networks run query   # is there a burglar? five methods answer
./run artificial-intelligence/search-and-games run solve    # disarm a minefield with A*
./run artificial-intelligence/search-and-games run play     # play dominoes against the computer
./run artificial-intelligence/expert-system run consult knowledge/pamonha-car.rules   # find out why a car is silent
./run artificial-intelligence/fuzzy-controller run simulate controllers/brigadeiro-stall.fuzzy   # an afternoon of a fuzzy fan
./run artificial-intelligence/strips-planner run animate worlds/blocks/fridge.problem   # get the cake from under the lunchboxes
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The README of each work gives the native
commands.

## Concepts

| Note | What it explains |
|---|---|
| [Neural networks](notes/neural-networks.md) | the neuron and the sigmoid, the cross-entropy and gradient descent, the multilayer perceptron and its forward computation with matrices, backpropagation for one sample and for a batch, gradient checking by central differences, and momentum, with a worked example of each from the outputs of the work |
| [Bayesian networks](notes/bayesian-networks.md) | the joint distribution in pieces, conditional independence and d-separation, enumeration, variable elimination and its order, rejection sampling, likelihood weighting, Gibbs sampling and where it gets stuck, worked by hand on the burglar alarm |
| [Heuristic search](notes/heuristic-search.md) | state spaces, breadth-first and uniform-cost search, A* and why an admissible heuristic gives a cheapest path, heuristics from relaxed problems with the proof for each one of the minefield, and weighted A* |
| [Game playing](notes/game-playing.md) | minimax, evaluation functions and depth limits, alpha-beta with a tree worked by hand, move ordering and iterative deepening, and what to do with hidden pieces |
| [Rule-based systems](notes/rule-based-systems.md) | knowledge apart from the program, facts, rules, semantic networks and frames, forward and backward chaining with one case followed through both, rules in a circle, how and why, choosing a strategy, and the way from here to Prolog |
| [Fuzzy control](notes/fuzzy-control.md) | sets with degrees and their operations, linguistic variables, Mamdani inference worked by hand, ways to defuzzify, the integral and the error of sampling it, why rules that agree may give an output that does not, and the controller in a loop |
| [Planning](notes/planning.md) | kinds of agents, STRIPS and the frame problem, grounding, how many states the blocks world has and how hard it is, when counting goals gives a shortest plan, estimates from the problem without deletes worked by hand, goals that undo each other, and why to check a plan apart |

The books and papers are in the [artificial intelligence references](../docs/references/artificial-intelligence.md).
