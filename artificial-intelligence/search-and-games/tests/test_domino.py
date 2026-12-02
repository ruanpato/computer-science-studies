"""The rules of dominoes, one at a time, and against the program in C."""

import unittest

from recorded import recorded_moves

from searchgames.domino import (
    DRAW,
    HAND_SIZE,
    INDEX,
    PASS,
    PIECES,
    WIN,
    Position,
    deal,
    hand_of,
    random_positions,
)


def position(mine, theirs, left=-1, right=-1, pile=()):
    return Position((hand_of(mine), hand_of(theirs)), left, right, tuple(INDEX[p] for p in pile))


class DealTest(unittest.TestCase):
    def test_a_deal_has_the_28_pieces_once(self):
        self.assertEqual(len(PIECES), 28)
        for seed in range(20):
            p = deal(seed)
            self.assertEqual([hand.bit_count() for hand in p.hands], [HAND_SIZE, HAND_SIZE])
            self.assertEqual(len(p.pile), 14)
            everything = p.hands[0] | p.hands[1] | sum(1 << i for i in p.pile)
            self.assertEqual(everything, (1 << 28) - 1)

    def test_impossible_deals_are_refused(self):
        for hand, pile in ((0, 0), (15, 0), (7, 15), (3, -1)):
            with self.assertRaises(ValueError):
                deal(0, hand, pile)


class RulesTest(unittest.TestCase):
    def test_any_piece_opens_the_game(self):
        p = position([(0, 1), (3, 3)], [(5, 6)])
        self.assertEqual(p.moves(), (INDEX[0, 1], INDEX[3, 3]))
        after = p.play(INDEX[0, 1])
        self.assertEqual((after.left, after.right, after.turn), (0, 1, 1))

    def test_a_piece_has_to_match_an_end(self):
        p = position([(0, 1), (2, 3), (4, 6)], [(5, 6)], left=2, right=6)
        self.assertEqual(p.moves(), (INDEX[2, 3], INDEX[4, 6]))
        on_the_left, on_the_right = p.play(INDEX[2, 3]), p.play(INDEX[4, 6])
        self.assertEqual((on_the_left.left, on_the_left.right), (3, 6))
        self.assertEqual((on_the_right.left, on_the_right.right), (2, 4))

    def test_a_piece_that_fits_both_ends_goes_on_the_right(self):
        after = position([(2, 6), (0, 0)], [(5, 6)], left=2, right=6).play(INDEX[2, 6])
        self.assertEqual((after.left, after.right), (2, 2))

    def test_drawing_keeps_the_turn_and_takes_the_first_of_the_pile(self):
        p = position([(0, 0)], [(5, 5)], left=3, right=4, pile=[(1, 1), (3, 5)])
        self.assertEqual(p.moves(), (DRAW,))
        once = p.play(DRAW)
        self.assertEqual((once.turn, once.moves()), (0, (DRAW,)))
        twice = once.play(DRAW)
        self.assertEqual((twice.turn, twice.moves()), (0, (INDEX[3, 5],)))

    def test_passing_needs_an_empty_pile(self):
        p = position([(0, 0)], [(3, 5), (6, 6)], left=3, right=4)
        self.assertEqual(p.moves(), (PASS,))
        self.assertFalse(p.is_over())
        self.assertEqual(p.play(PASS).turn, 1)

    def test_an_empty_hand_wins_even_with_pieces_in_the_pile(self):
        p = position([(3, 5)], [(6, 6)], left=3, right=4, pile=[(0, 0)]).play(INDEX[3, 5])
        self.assertTrue(p.is_over())
        self.assertEqual((p.result(0), p.result(1)), (WIN, -WIN))

    def test_a_blocked_game_goes_to_the_smaller_hand(self):
        blocked = position([(0, 0)], [(5, 5), (6, 6)], left=3, right=4)
        self.assertTrue(blocked.is_over())
        self.assertEqual(blocked.result(0), WIN)
        even = position([(0, 0)], [(5, 5)], left=3, right=4)
        self.assertEqual((even.result(0), even.result(1)), (0, 0))

    def test_a_blocked_line_goes_on_while_there_is_a_pile(self):
        p = position([(0, 0)], [(5, 5)], left=3, right=4, pile=[(1, 1)])
        self.assertFalse(p.is_over())

    def test_no_piece_is_in_two_places_in_a_random_game(self):
        for p in random_positions(5, 40, hand_size=7, pile_size=14):
            pile = sum(1 << i for i in p.pile)
            self.assertEqual(p.hands[0] & p.hands[1], 0)
            self.assertEqual((p.hands[0] | p.hands[1]) & pile, 0)
            self.assertFalse(p.is_over())


class ProgramInCTest(unittest.TestCase):
    def test_a_piece_changes_the_ends_as_in_the_program_in_c(self):
        for hand, left, right, _, played, after in recorded_moves():
            p = Position((sum(1 << i for i in hand), 1), left, right, ()).play(played)
            if left >= 0:
                self.assertEqual((p.left, p.right), after)
            else:  # The first piece may lie either way round.
                self.assertEqual({p.left, p.right}, set(after))


if __name__ == "__main__":
    unittest.main()
