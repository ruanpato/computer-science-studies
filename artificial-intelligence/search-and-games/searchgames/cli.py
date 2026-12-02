"""The command line: the sapper on the minefield, and dominoes."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from searchgames import view
from searchgames.adversarial import Choice, alpha_beta, iterative_deepening, minimax
from searchgames.domino import DRAW, INDEX, PIECES, WIN, deal, pieces_of, random_positions
from searchgames.evaluation import EVALUATIONS, fewest_replies
from searchgames.minefield import (
    ADMISSIBLE,
    COSTS,
    HEURISTICS,
    LARGEST_SIZE,
    Deminer,
    Field,
    FieldError,
)
from searchgames.players import (
    PLAYERS,
    Event,
    FairPlayer,
    Match,
    Player,
    PlayerError,
    make_player,
    play_out,
)
from searchgames.search import Result, a_star, breadth_first, exact_costs, uniform_cost
from searchgames.tournament import Score, round_robin
from searchgames.view import Palette, Screen, table, wants_color

DESCRIPTION = """\
Search and game playing on the games of this repository. The board of the minesweeper becomes a search
problem: Jurema, a capybara with a pair of pliers, disarms every bomb by the cheapest path. Dominoes become
a game of two players with minimax and alpha-beta."""

EXAMPLES = """\
search, on the board of the minesweeper:
  python -m searchgames solve                    A* disarms a 7x7 field
  python -m searchgames solve --animate          the same, move by move, on a terminal
  python -m searchgames compare                  states expanded by BFS, uniform cost and A*
  python -m searchgames admissible               each heuristic against the exact cost of every state

games, with dominoes:
  python -m searchgames play                     play against the computer
  python -m searchgames match open course        watch two players; see the players below
  python -m searchgames think                    the positions that minimax and alpha-beta expand
  python -m searchgames tournament               every pair of players, on the same deals

players: random, course, fair, open; fair and open take an evaluation and a depth, as in open:pips:6.
evaluations: pieces, pips, mobility, zero.
--no-color or the NO_COLOR variable turns colours off."""

# The regulars of an invented bar where the dominoes never stop.
NICKNAMES = {
    "random": "Dazed Damião",
    "course": "Seu Clodoaldo",
    "fair": "Dona Zuleide",
    "open": "Nosy Neide",
}


class UsageError(Exception):
    """Something the person at the keyboard can fix; the message says how."""


def _seed_list(args: argparse.Namespace) -> range:
    return range(args.seed, args.seed + args.boards)


# The minefield


def _load_field(args: argparse.Namespace) -> Field:
    if args.field is None:
        return Field.draw(args.size, args.seed)
    try:
        return Field.parse(Path(args.field).read_text(encoding="utf-8"))
    except OSError as error:
        raise UsageError(f"cannot read {args.field}: {error.strerror}") from None
    except UnicodeDecodeError:
        raise UsageError(f"{args.field} is not a text file in UTF-8") from None
    except FieldError as error:
        raise UsageError(f"{args.field}: {error}") from None


def _search(args: argparse.Namespace, problem: Deminer) -> tuple[str, Result]:
    if args.algorithm == "bfs":
        return "breadth-first search", breadth_first(problem)
    if args.algorithm == "uniform":
        return "uniform-cost search", uniform_cost(problem)
    name = f"A* with the heuristic '{args.heuristic}'"
    if args.weight != 1:
        name += f" and weight {args.weight:g}"
    return name, a_star(problem, HEURISTICS[args.heuristic](problem.field), args.weight)


def _frames(problem: Deminer, result: Result, palette: Palette) -> list[list[str]]:
    frames, total = [], 0
    for step, state in enumerate(result.states):
        if step == 0:
            text = "start"
        else:
            edges = {name: cost for name, _, cost in problem.successors(result.states[step - 1])}
            action = result.actions[step - 1]
            total += edges[action]
            text = f"{action} (cost {edges[action]})"
        title = f"Action {step} of {len(result.actions)}: {text}; total {total}"
        frames.append([palette.paint("bold", title), *view.board(problem.field, state, palette)])
    return frames


def _legs(problem: Deminer, result: Result) -> list[tuple]:
    """The path cut at each bomb: the actions up to it, their cost, the total and what is left."""
    rows, walk, leg, total = [], [], 0, 0
    for step, action in enumerate(result.actions):
        costs = {name: cost for name, _, cost in problem.successors(result.states[step])}
        walk.append(action)
        leg += costs[action]
        if action.startswith("disarm"):
            total += leg
            left = result.states[step + 1][1].bit_count()
            rows.append((len(rows) + 1, _shorten(walk), leg, total, left))
            walk, leg = [], 0
    return rows


def _shorten(actions: list[str]) -> str:
    """'right, right, down' as 'right x2, down'."""
    out: list[list] = []
    for action in actions:
        if out and out[-1][0] == action:
            out[-1][1] += 1
        else:
            out.append([action, 1])
    return ", ".join(name if count == 1 else f"{name} x{count}" for name, count in out)


def solve(args: argparse.Namespace, p: Palette) -> None:
    field = _load_field(args)
    problem = Deminer(field, args.costs)
    name, result = _search(args, problem)
    if args.animate or args.frames:
        screen = Screen(args.animate, args.delay)
        for frame in _frames(problem, result, p):
            screen.show(frame)
        print()
    else:
        print(p.paint("bold", f"A {field.size}x{field.size} field with {len(field.bombs)} bombs"))
        print("\n".join(view.board(field, problem.start, p)))
        print("  @ Jurema, * a live bomb, a number: the live bombs around the cell\n")
    print(p.paint("bold", f"The path found by {name}, cost model '{args.costs}'"))
    rows = _legs(problem, result)
    print("\n".join(table(("bomb", "actions", "cost", "total", "left"), rows, "><>>>", p)))
    print()
    print(f"  {len(result.actions)} actions, cost {result.cost}")
    print(f"  {result.expanded} states expanded, {result.generated} generated,", end=" ")
    print(f"at most {result.largest_frontier} in the frontier")
    if args.algorithm == "astar" and args.heuristic not in ADMISSIBLE:
        print(f"  '{args.heuristic}' is not admissible: a cheaper path may exist.")
    elif args.algorithm == "astar" and args.weight > 1:
        print(
            f"  The cheapest path may cost less, but this one costs at most {args.weight:g} times it."
        )
    elif args.algorithm == "bfs" and args.costs == "nerves":
        print("  Breadth-first search finds the fewest actions, not the lowest cost.")


def compare(args: argparse.Namespace, p: Palette) -> None:
    searches = {
        "BFS": breadth_first,
        "uniform cost": uniform_cost,
        **{
            f"A* {name}": lambda problem, name=name: a_star(
                problem, HEURISTICS[name](problem.field)
            )
            for name in HEURISTICS
            if name != "zero"
        },
    }
    problems = [Deminer(Field.draw(args.size, seed), args.costs) for seed in _seed_list(args)]
    results = {name: [run(q) for q in problems] for name, run in searches.items()}
    best = [result.cost for result in results["uniform cost"]]
    expanded = {name: sum(r.expanded for r in found) for name, found in results.items()}
    n = len(problems)
    print(
        p.paint(
            "bold",
            f"{n} fields of {args.size}x{args.size}, seeds {args.seed} to {args.seed + n - 1}, "
            f"cost model '{args.costs}'",
        )
    )
    rows = [
        (
            name,
            f"{expanded[name] / n:.1f}",
            f"{expanded[name] / expanded['BFS']:.1%}",
            f"{sum(r.cost for r in found) / n:.2f}",
            f"{sum(r.cost == cost for r, cost in zip(found, best, strict=True))} of {n}",
        )
        for name, found in results.items()
    ]
    headers = ("search", "expanded (mean)", "of BFS", "cost (mean)", "cheapest path")
    print("\n".join(table(headers, rows, "<>>>>", p)))
    print()
    print(
        "  A state is expanded when it leaves the frontier, is not a goal, and its successors are"
    )
    print("  computed. The count is the same for every search.")


def admissible(args: argparse.Namespace, p: Palette) -> None:
    if args.size > 7:
        raise UsageError("the exact cost of every state is computed for fields of at most 7 rows")
    problems = [Deminer(Field.draw(args.size, seed), args.costs) for seed in _seed_list(args)]
    exact = [exact_costs(problem) for problem in problems]
    states = sum(map(len, exact))
    rows = []
    for name, build in HEURISTICS.items():
        above, share, live = 0, 0.0, 0
        for problem, costs in zip(problems, exact, strict=True):
            heuristic = build(problem.field)
            for state, cost in costs.items():
                value = heuristic(state)
                above += value > cost
                if cost:
                    share += value / cost
                    live += 1
        verdict = "no" if above else "yes"
        rows.append((name, above, verdict, f"{share / live:.1%}"))
    n = len(problems)
    print(
        p.paint(
            "bold",
            f"The {states} states of {n} fields of {args.size}x{args.size}, cost model '{args.costs}'",
        )
    )
    headers = ("heuristic", "states with h > h*", "admissible here", "mean of h / h*")
    print("\n".join(table(headers, rows, "<>>>", p)))
    print()
    print("  h* is the exact cost of finishing from a state, computed backwards from the goals.")
    print("  The README shows why the first five can never be above it, on any field.")
    if any(row[1] for row in rows if row[0] in ADMISSIBLE):
        raise AssertionError("a heuristic listed as admissible is above the exact cost")


# Dominoes


def _nickname(text: str) -> str:
    name = text.split(":")[0]
    return f"{NICKNAMES[name]} ({text})"


def _player(text: str, seed: int) -> Player:
    try:
        return make_player(text, seed)
    except PlayerError as error:
        raise UsageError(str(error)) from None


def match(args: argparse.Namespace, p: Palette) -> None:
    texts = (args.first, args.second)
    players = [_player(text, args.seed + i) for i, text in enumerate(texts)]
    names = [_nickname(text) for text in texts]
    if args.first == args.second:
        names = [f"{name}, player {i}" for i, name in enumerate(names, start=1)]
    game = Match(deal(args.seed))
    width = max(map(len, names))

    def hands() -> list[str]:
        shown = [view.pieces_text(pieces_of(hand)) or "nothing" for hand in game.position.hands]
        return [f"  {n:<{width}}  {p.paint('dim', h)}" for n, h in zip(names, shown, strict=True)]

    title = f"Deal {args.seed}: {names[0]} starts"
    if args.animate or args.frames:
        _match_frames(args, p, game, players, names, hands, title)
    else:
        print(p.paint("bold", title))
        print("\n".join(hands()))
        print()
        print("\n".join(table(*_match_turns(game, players, names), palette=p)))
    print()
    print(p.paint("bold", "The end"))
    print("\n".join([*view.line_text(game.line, "  "), *hands()]))
    print("  " + _verdict(game.position.result(0), names))


def _match_frames(args, p: Palette, game: Match, players, names, hands, title: str) -> None:
    """The table and both hands after every action."""
    screen = Screen(args.animate, args.delay)
    number = 0

    def frame(text: str) -> list[str]:
        pile = f"  {len(game.position.pile)} in the pile"
        return [p.paint("bold", text), *view.line_text(game.line, "  "), *hands(), pile]

    def watch(event: Event) -> None:
        nonlocal number
        number += 1
        screen.show(frame(f"{number}. {names[event.player]} {view.move_text(event.move)}"))

    screen.show(frame(title))
    play_out(game, players, watch)


def _match_turns(game: Match, players, names) -> tuple[tuple, list[tuple], str]:
    """One row per turn: the headers, the rows and the alignment of a table."""
    rows: list[tuple] = []
    drawn = 0

    def watch(event: Event) -> None:
        nonlocal drawn
        if event.move == DRAW:
            drawn += 1
            return
        after = event.position
        text = view.move_text(event.move)
        if drawn:
            text = f"draws {drawn}, {text}"
        sizes = [hand.bit_count() for hand in after.hands]
        ends = f"{after.left} and {after.right}"
        rows.append((len(rows) + 1, names[event.player], text, ends, *sizes, len(after.pile)))
        drawn = 0

    play_out(game, players, watch)
    headers = ("turn", "player", "action", "ends", "first", "second", "pile")
    return headers, rows, "><<<>>>"


def _verdict(result: int, names: list[str]) -> str:
    if result == 0:
        return "A draw: the hands have the same number of pieces."
    return f"{names[0 if result > 0 else 1]} wins."


def play(args: argparse.Namespace, p: Palette) -> None:
    opponent = _player(args.against, args.seed)
    name = _nickname(args.against)
    game = Match(deal(args.seed))
    me = 1 if args.second else 0

    print(p.paint("bold", f"Dominoes against {name}"))
    print("  Type the two numbers of a piece, such as 3 5. 'hint' asks for advice, 'quit' leaves.")
    print("  When nothing fits you draw or pass without being asked.\n")
    while not game.position.is_over():
        position = game.position
        move = position.moves()[0]
        before = position.hands[me]
        if move < 0:
            event = game.play(move)
            if event.player != me:
                print(f"  {name} {view.move_text(move)}.")
            elif game.position.hands[me] == before:
                print("  Nothing fits and the pile is empty: you pass.")
            else:
                drawn = pieces_of(game.position.hands[me] & ~before)
                print(f"  Nothing fits: you draw {view.pieces_text(drawn)}.")
        elif position.turn != me:
            event = game.play(opponent(game.view(1 - me), position))
            print(f"  {name} {view.move_text(event.move)}.")
        else:
            move = _ask(game, me, p, args.seed)
            if move is None:
                print("\nYou leave the table. The pieces stay where they are.")
                return
            game.play(move)
    result = game.position.result(me)
    print()
    print("\n".join(view.line_text(game.line, "  ")))
    print(f"  {name} held {view.pieces_text(pieces_of(game.position.hands[1 - me])) or 'nothing'}")
    endings = {WIN: "You win!", 0: "A draw: the hands have the same size.", -WIN: f"{name} wins."}
    print(p.paint("bold", endings[result]))


def _ask(game: Match, me: int, p: Palette, seed: int) -> int | None:
    """Asks for a piece until one that can be played is given; None means that the player leaves."""
    position = game.position
    print()
    print("\n".join(view.line_text(game.line, "  ")))
    other = position.hands[1 - me].bit_count()
    print(f"  the other hand: {other}, the pile: {len(position.pile)}")
    print(f"  your hand: {p.paint('accent', view.pieces_text(pieces_of(position.hands[me])))}")
    while True:
        try:
            answer = input("your piece> ").strip().lower()
        except EOFError:
            print()
            return None
        if not sys.stdin.isatty():
            print(answer)  # a scripted session shows what it answered
        if answer in ("quit", "q"):
            return None
        if answer in ("hint", "h"):
            move = FairPlayer(seed=seed)(game.view(me), position)
            print(f"  {NICKNAMES['fair']} would play {view.piece_text(PIECES[move])}.")
            continue
        digits = [c for c in answer if c not in " |-,[]"]
        if len(digits) != 2 or not all(c in "0123456" for c in digits):
            print("  Type two numbers from 0 to 6, such as 3 5, or 'hint', or 'quit'.")
            continue
        a, b = sorted(map(int, digits))
        move = INDEX[a, b]
        if move in position.moves():
            return move
        if position.hands[me] >> move & 1:
            print(f"  {view.piece_text((a, b))} does not fit: the ends are", end=" ")
            print(f"{position.left} and {position.right}.")
        else:
            print(f"  {view.piece_text((a, b))} is not in your hand.")


def think(args: argparse.Namespace, p: Palette) -> None:
    evaluate = EVALUATIONS[args.evaluation]
    algorithms = {
        "minimax": lambda q, d: minimax(q, d, evaluate),
        "alpha-beta": lambda q, d: alpha_beta(q, d, evaluate),
        "alpha-beta, ordered": lambda q, d: alpha_beta(q, d, evaluate, fewest_replies),
        "iterative deepening": lambda q, d: iterative_deepening(q, d, evaluate, fewest_replies),
    }
    positions = [deal(args.seed + i) for i in range(args.deals)]
    positions += list(random_positions(args.seed, args.deals, 7, 14))
    print(
        p.paint(
            "bold",
            f"Positions expanded (mean) in {len(positions)} positions of dominoes: the first move "
            f"of {args.deals} deals,",
        )
    )
    print(p.paint("bold", f"and {args.deals} positions a few actions into other games"))
    rows = []
    for depth in range(2, args.depth + 1, 2):
        found: dict[str, list[Choice]] = {
            name: [run(q, depth) for q in positions] for name, run in algorithms.items()
        }
        means = [
            sum(c.count.expanded for c in choices) / len(positions) for choices in found.values()
        ]
        values = list(zip(*([c.value for c in choices] for choices in found.values()), strict=True))
        same = sum(len(set(row)) == 1 for row in values)
        if same != len(positions):
            raise AssertionError("pruning changed the value of a position")
        rows.append((depth, *(f"{mean:.1f}" for mean in means), f"{same} of {len(positions)}"))
    print("\n".join(table(("depth", *algorithms, "same value"), rows, ">>>>>>", p)))
    print()
    print(
        "  A position is expanded when its successors are computed; finished games and positions at"
    )
    print("  the depth limit are not. Iterative deepening adds up the passes of every depth.")


def tournament(args: argparse.Namespace, p: Palette) -> None:
    names = args.players or list(PLAYERS)
    if len(names) < 2 or len(set(names)) != len(names):
        raise UsageError("a tournament needs at least two different players")
    for name in names:
        _player(name, args.seed)
    scores = round_robin(names, args.deals, args.seed)
    totals = {name: Score() for name in names}
    for (a, b), score in scores.items():
        totals[a].won += score.won
        totals[a].drawn += score.drawn
        totals[a].lost += score.lost
        totals[b].won += score.lost
        totals[b].drawn += score.drawn
        totals[b].lost += score.won

    def cell(a: str, b: str) -> str:
        if a == b:
            return "-"
        points = scores[a, b].points if (a, b) in scores else 2 * args.deals - scores[b, a].points
        return f"{points:g}"

    games = 2 * args.deals
    print(
        p.paint(
            "bold",
            f"{args.deals} deals for each pair, each played from both sides: {games} games per pair",
        )
    )
    ranking = sorted(names, key=lambda name: -totals[name].points)
    rows = [
        (
            name,
            *(cell(name, other) for other in ranking),
            totals[name].won,
            totals[name].drawn,
            totals[name].lost,
            f"{totals[name].points:g}",
            f"{totals[name].points / (games * (len(names) - 1)):.1%}",
        )
        for name in ranking
    ]
    headers = ("player", *(f"v. {n}" for n in ranking), "won", "drawn", "lost", "total", "share")
    print("\n".join(table(headers, rows, "<" + ">" * (len(ranking) + 5), p)))
    print()
    print("  Each cell counts the wins of the row against the column, with a draw as half a win.")


# The parser


def _between(low: int, high: int):
    def parse(text: str) -> int:
        try:
            value = int(text)
        except ValueError:
            raise argparse.ArgumentTypeError(f"{text!r} is not a whole number") from None
        if not low <= value <= high:
            raise argparse.ArgumentTypeError(f"{value} is not between {low} and {high}")
        return value

    return parse


def _weight(text: str) -> float:
    try:
        value = float(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{text!r} is not a number") from None
    if not 1 <= value <= 100:
        raise argparse.ArgumentTypeError("the weight goes from 1 to 100")
    return value


def _delay(text: str) -> float:
    try:
        value = float(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{text!r} is not a number") from None
    if not 0 <= value <= 10:
        raise argparse.ArgumentTypeError("the delay goes from 0 to 10 seconds")
    return value


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m searchgames",
        description=DESCRIPTION,
        epilog=EXAMPLES,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--no-color", action="store_true", help="print without colours")
    common.add_argument(
        "--seed", type=_between(0, 10**6), default=1, help="seed of the field or of the deal (1)"
    )
    watching = argparse.ArgumentParser(add_help=False)
    watching.add_argument(
        "--animate", action="store_true", help="redraw the screen at each action, on a terminal"
    )
    watching.add_argument(
        "--delay", type=_delay, default=0.5, help="seconds between two frames of --animate (0.5)"
    )
    costs = argparse.ArgumentParser(add_help=False)
    costs.add_argument(
        "--costs",
        choices=COSTS,
        default="steps",
        help="steps: every action costs 1; nerves: a move costs 1 plus the live bombs around (steps)",
    )
    commands = parser.add_subparsers(dest="command", required=True, metavar="command")

    def add(name: str, run, text: str, *parents: argparse.ArgumentParser):
        command = commands.add_parser(name, help=text, description=text, parents=[common, *parents])
        command.set_defaults(run=run)
        return command

    c = add("solve", solve, "disarm a field and show the path", costs, watching)
    c.add_argument(
        "--size",
        type=_between(2, LARGEST_SIZE),
        default=7,
        help="rows; the game has 5, 7 and 9 (7)",
    )
    c.add_argument(
        "--field", metavar="FILE", help="read the field from a file instead of drawing it"
    )
    c.add_argument("--algorithm", choices=("bfs", "uniform", "astar"), default="astar")
    c.add_argument("--heuristic", choices=tuple(HEURISTICS), default="both", help="for A* (both)")
    c.add_argument("--weight", type=_weight, default=1.0, help="A* with f = g + weight * h (1)")
    c.add_argument("--frames", action="store_true", help="print the board after every action")

    c = add("compare", compare, "states expanded by each search, on the same fields", costs)
    c.add_argument("--size", type=_between(2, 9), default=7, help="rows (7)")
    c.add_argument("--boards", type=_between(1, 1000), default=20, help="how many fields (20)")

    c = add("admissible", admissible, "each heuristic against the exact cost of every state", costs)
    c.add_argument("--size", type=_between(2, LARGEST_SIZE), default=5, help="rows, up to 7 (5)")
    c.add_argument("--boards", type=_between(1, 1000), default=10, help="how many fields (10)")

    c = add("play", play, "play dominoes against the computer")
    c.add_argument("--against", metavar="PLAYER", default="fair", help="the other player (fair)")
    c.add_argument("--second", action="store_true", help="let the other player start")

    c = add("match", match, "watch two players of dominoes", watching)
    c.add_argument("first", nargs="?", default="fair", help="the player who starts (fair)")
    c.add_argument("second", nargs="?", default="course", help="the other player (course)")
    c.add_argument("--frames", action="store_true", help="print the table after every action")

    c = add("think", think, "positions expanded by minimax and by alpha-beta")
    c.add_argument("--depth", type=_between(2, 12), default=8, help="the largest depth (8)")
    c.add_argument("--deals", type=_between(1, 200), default=15, help="half of the positions (15)")
    c.add_argument("--evaluation", choices=tuple(EVALUATIONS), default="mobility")

    c = add("tournament", tournament, "every pair of players, on the same deals")
    c.add_argument("players", nargs="*", metavar="PLAYER", help="two or more (all four)")
    c.add_argument("--deals", type=_between(1, 5000), default=20, help="deals for each pair (20)")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    palette = Palette(wants_color(args.no_color, sys.stdout))
    try:
        args.run(args, palette)
    except UsageError as error:
        print(f"searchgames: {error}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print("\nInterrupted.", file=sys.stderr)
        return 130
    return 0
