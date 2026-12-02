"""Minimax and alpha-beta: a tree worked by hand, tic-tac-toe, and hundreds of positions of dominoes."""

import unittest
from dataclasses import dataclass

from searchgames.adversarial import alpha_beta, iterative_deepening, minimax
from searchgames.domino import INDEX, PASS, WIN, Position, deal, hand_of, random_positions
from searchgames.evaluation import EVALUATIONS, fewest_replies


@dataclass(frozen=True)
class Tree:
    """A game written as nested tuples: the leaves are the values for player 0."""

    node: object
    turn: int = 0

    def moves(self):
        return tuple(range(len(self.node)))

    def play(self, move):
        return Tree(self.node[move], 1 - self.turn)

    def is_over(self):
        return not isinstance(self.node, tuple)

    def result(self, player):
        return self.node if player == 0 else -self.node


@dataclass(frozen=True)
class SameTurn(Tree):
    """A tree where player 0 makes every move."""

    def play(self, move):
        return SameTurn(self.node[move], self.turn)


@dataclass(frozen=True)
class TicTacToe:
    board: str = "." * 9
    turn: int = 0

    LINES = ("012", "345", "678", "036", "147", "258", "048", "246")

    def moves(self):
        return tuple(i for i, mark in enumerate(self.board) if mark == ".")

    def play(self, move):
        board = self.board[:move] + "XO"[self.turn] + self.board[move + 1 :]
        return TicTacToe(board, 1 - self.turn)

    def winner(self):
        for line in self.LINES:
            marks = {self.board[int(i)] for i in line}
            if len(marks) == 1 and marks != {"."}:
                return "XO".index(marks.pop())
        return None

    def is_over(self):
        return self.winner() is not None or "." not in self.board

    def result(self, player):
        winner = self.winner()
        return 0 if winner is None else 1 if winner == player else -1


def no_guess(position, player):
    return 0


# The example of the concept note: the first player picks a branch, then the second picks a leaf.
EXAMPLE = Tree(((4, 7, 9), (2, 8, 6), (5, 1, 3)))


class ByHandTest(unittest.TestCase):
    def test_minimax_of_the_example(self):
        choice = minimax(EXAMPLE, None, no_guess)
        # The minimum of each branch is 4, 2 and 1, and the maximum of those is 4.
        self.assertEqual((choice.move, choice.value, choice.line), (0, 4, (0, 0)))
        self.assertEqual((choice.count.expanded, choice.count.finished), (4, 9))

    def test_alpha_beta_skips_the_leaves_that_cannot_matter(self):
        choice = alpha_beta(EXAMPLE, None, no_guess)
        # 4, 7, 9, then 2 (below 4: skip 8 and 6), then 5 and 1 (skip 3).
        self.assertEqual((choice.move, choice.value), (0, 4))
        self.assertEqual((choice.count.expanded, choice.count.finished), (4, 6))

    def test_the_depth_limit_calls_the_evaluation(self):
        guesses = {(4, 7, 9): 0, (2, 8, 6): 5, (5, 1, 3): 2}
        choice = minimax(EXAMPLE, 1, lambda position, player: guesses[position.node])
        self.assertEqual((choice.move, choice.value, choice.solved), (1, 5, False))
        self.assertEqual((choice.count.expanded, choice.count.estimated), (1, 3))

    def test_the_domino_example_of_the_note(self):
        hands = hand_of([(0, 2), (5, 6)]), hand_of([(0, 4), (1, 5)])
        position = Position(hands, 0, 6, ())
        full, pruned = (search(position, None, no_guess) for search in (minimax, alpha_beta))
        self.assertEqual((full.value, full.line), (WIN, (INDEX[0, 2], PASS, INDEX[5, 6])))
        self.assertEqual(pruned.value, WIN)
        self.assertEqual((full.count.expanded, full.count.finished), (7, 3))
        self.assertEqual((pruned.count.expanded, pruned.count.finished), (6, 2))
        # Player 1 answers 5-6 with 0-4 and wins.
        self.assertEqual(minimax(position.play(INDEX[5, 6]), None, no_guess).value, WIN)

    def test_the_second_player_gets_values_from_their_side(self):
        tree = Tree((3, -5, 0), turn=1)
        self.assertEqual(minimax(tree, None, no_guess).value, 5)

    def test_a_player_who_moves_twice_keeps_maximising(self):
        for search in (minimax, alpha_beta):
            self.assertEqual(search(SameTurn(((4, 7), (2, 8))), None, no_guess).value, 8)

    def test_bad_calls_are_refused(self):
        with self.assertRaises(ValueError):
            minimax(EXAMPLE, 0, no_guess)
        with self.assertRaises(ValueError):
            alpha_beta(Tree(3), None, no_guess)
        with self.assertRaises(ValueError):
            iterative_deepening(EXAMPLE, 0, no_guess)


class TicTacToeTest(unittest.TestCase):
    def test_perfect_play_is_a_draw(self):
        self.assertEqual(alpha_beta(TicTacToe(), None, no_guess).value, 0)

    def test_the_whole_tree_has_its_known_size(self):
        # 549,946 positions, the empty board included, of which 255,168 are finished games.
        choice = minimax(TicTacToe(), None, no_guess)
        self.assertEqual(choice.value, 0)
        self.assertEqual(choice.count.finished, 255_168)
        self.assertEqual(choice.count.expanded + choice.count.finished, 549_946)


def worst_first(position, moves):
    return list(reversed(fewest_replies(position, moves)))


class DominoTest(unittest.TestCase):
    """Alpha-beta gives the value of minimax in every position, whatever the order of the moves."""

    # Seed, positions, pieces in a hand, pieces in the pile, depth (None for the whole game).
    CASES = (
        (1, 150, 3, 4, None),
        (2, 100, 4, 4, None),
        (3, 60, 5, 6, 9),
        (4, 40, 7, 14, 4),
        (5, 25, 7, 14, 7),
    )

    def positions(self):
        for seed, count, hand, pile, depth in self.CASES:
            for position in random_positions(seed, count, hand, pile):
                yield position, depth
        for seed in range(6):
            yield deal(seed), 4  # the first move of a whole game, with seven pieces to choose from

    def test_same_value_with_and_without_ordering(self):
        pruned = 0
        for position, depth in self.positions():
            for name, evaluate in EVALUATIONS.items():
                full = minimax(position, depth, evaluate)
                for order in (None, fewest_replies, worst_first):
                    choice = alpha_beta(position, depth, evaluate, order)
                    self.assertEqual(choice.value, full.value, (position, depth, name))
                    self.assertLessEqual(choice.count.expanded, full.count.expanded)
                    pruned += choice.count.expanded < full.count.expanded
        self.assertGreater(pruned, 500)

    def test_the_move_chosen_is_worth_the_value(self):
        evaluate = EVALUATIONS["mobility"]
        for position, depth in self.positions():
            best = minimax(position, depth, evaluate).value
            for order in (None, fewest_replies):
                after = position.play(alpha_beta(position, depth, evaluate, order).move)
                if after.is_over():
                    value = after.result(position.turn)
                else:
                    value = minimax(after, None if depth is None else depth - 1, evaluate).value
                    value = value if after.turn == position.turn else -value
                self.assertEqual(value, best)

    def test_the_line_of_best_play_leads_to_the_value(self):
        evaluate = EVALUATIONS["pips"]
        for position, depth in self.positions():
            for choice in (
                minimax(position, depth, evaluate),
                alpha_beta(position, depth, evaluate, fewest_replies),
            ):
                end = position
                for move in choice.line:
                    end = end.play(move)
                if end.is_over():
                    self.assertEqual(end.result(position.turn), choice.value)
                else:
                    self.assertEqual(evaluate(end, position.turn), choice.value)

    def test_iterative_deepening_gives_the_value_of_its_last_depth(self):
        evaluate = EVALUATIONS["mobility"]
        for position, depth in self.positions():
            choice = iterative_deepening(position, depth or 40, evaluate, fewest_replies)
            self.assertEqual(choice.value, minimax(position, choice.depth, evaluate).value)
            self.assertEqual(choice.count.expanded, sum(row[3] for row in choice.iterations))
            if depth is None:
                self.assertTrue(choice.solved)

    def test_a_solved_game_has_the_same_value_with_any_evaluation(self):
        for position in random_positions(9, 60, 4, 5):
            values = {alpha_beta(position, None, e).value for e in EVALUATIONS.values()}
            self.assertEqual(len(values), 1)
            self.assertIn(values.pop(), (-WIN, 0, WIN))

    def test_evaluations_are_antisymmetric_and_stay_below_a_win(self):
        for position, _ in self.positions():
            for evaluate in EVALUATIONS.values():
                value = evaluate(position, 0)
                self.assertEqual(value, -evaluate(position, 1))
                self.assertLess(abs(value), WIN)


if __name__ == "__main__":
    unittest.main()
