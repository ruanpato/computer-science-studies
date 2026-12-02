"""The players: what each is allowed to see, the one in C, and who beats whom."""

import random
import unittest

from recorded import recorded_moves

from searchgames.domino import INDEX, PASS, PIECES, SHOWING, WIN, Position, deal, hand_of, pieces_of
from searchgames.players import (
    CoursePlayer,
    FairPlayer,
    Match,
    OpenPlayer,
    PlayerError,
    RandomPlayer,
    course_move,
    make_player,
    play_out,
)
from searchgames.tournament import Score, meet, round_robin


def mask(pieces):
    return sum(1 << i for i in pieces)


class CoursePlayerTest(unittest.TestCase):
    def test_it_chooses_as_the_program_in_c(self):
        count = 0
        for hand, left, right, unseen, played, _ in recorded_moves():
            self.assertEqual(course_move(hand, left, right, unseen), played)
            count += 1
        self.assertEqual(count, 600)

    def test_no_piece_fits(self):
        self.assertIsNone(course_move([INDEX[0, 0]], 3, 4, 0))


class ViewTest(unittest.TestCase):
    def test_what_a_player_knows_is_true_in_every_random_game(self):
        with_missing = 0
        for seed in range(150):
            rng = random.Random(seed)
            match = Match(deal(seed))
            while not match.position.is_over():
                position = match.position
                view = match.view(position.turn)
                other = position.hands[1 - position.turn]
                self.assertEqual(view.hand, position.hands[position.turn])
                self.assertEqual(view.unseen, other | mask(position.pile))
                self.assertEqual(other & ~view.possible_pieces(), 0)
                with_missing += bool(view.missing)
                match.play(rng.choice(position.moves()))
        self.assertGreater(with_missing, 200)

    def test_a_guess_agrees_with_the_view(self):
        for seed in range(40):
            rng = random.Random(seed)
            match = Match(deal(seed))
            while not match.position.is_over():
                view = match.view(match.position.turn)
                world = view.guess(rng)
                self.assertEqual(world.hands[0], view.hand)
                self.assertEqual(world.hands[1].bit_count(), view.other_size)
                self.assertEqual(len(world.pile), view.pile_size)
                self.assertEqual(world.hands[1] | mask(world.pile), view.unseen)
                for number in view.missing:
                    self.assertEqual(world.hands[1] & SHOWING[number], 0)
                match.play(rng.choice(match.position.moves()))

    def test_a_pass_tells_the_numbers_the_other_player_lacks(self):
        hands = hand_of([(0, 0), (1, 1)]), hand_of([(3, 5), (6, 6)])
        match = Match(Position(hands, 3, 4, ()))
        match.play(PASS)
        self.assertEqual(match.view(1).missing, {3, 4})

    def test_only_open_looks_at_the_position(self):
        view = Match(deal(4)).view(0)
        for player in (RandomPlayer(1), CoursePlayer(), FairPlayer(worlds=3, depth=3)):
            self.assertIn(player(view, None), view.moves())

    def test_the_line_on_the_table_matches_from_end_to_end(self):
        for seed in range(30):
            match = Match(deal(seed))
            end = play_out(match, [RandomPlayer(seed), CoursePlayer()])
            for (_, b), (c, _) in zip(match.line, match.line[1:], strict=False):
                self.assertEqual(b, c)
            self.assertEqual((match.line[0][0], match.line[-1][1]), (end.left, end.right))

    def test_a_piece_that_does_not_fit_is_refused(self):
        match = Match(Position((hand_of([(0, 0), (3, 3)]), hand_of([(5, 5)])), 3, 4, ()))
        with self.assertRaises(ValueError):
            match.play(INDEX[0, 0])


class StrengthTest(unittest.TestCase):
    def test_open_wins_a_game_that_it_can_win(self):
        # 2-2 leaves the other player, who has no 2, without a reply; 2-4 gives them 4-4 and the game.
        hands = hand_of([(2, 2), (2, 4)]), hand_of([(4, 4)])
        position = Position(hands, 2, 2, ())
        player = OpenPlayer(depth=6)
        self.assertEqual(PIECES[player(None, position)], (2, 2))
        end = play_out(Match(position), [player, RandomPlayer()])
        self.assertEqual(end.result(0), WIN)
        self.assertEqual(pieces_of(end.hands[1]), [(4, 4)])

    def test_searching_beats_playing_at_random(self):
        self.assertGreater(meet("open", "random", deals=20).points, 26)
        self.assertGreater(meet("fair:mobility:4", "random", deals=20).points, 22)

    def test_a_match_is_repeatable(self):
        self.assertEqual(meet("fair:pips:4", "course", 4), meet("fair:pips:4", "course", 4))


class TournamentTest(unittest.TestCase):
    def test_every_pair_plays_every_deal_twice(self):
        scores = round_robin(["random", "course", "open:pieces:2"], deals=3)
        self.assertEqual(len(scores), 3)
        for score in scores.values():
            self.assertEqual(score.won + score.drawn + score.lost, 6)

    def test_points(self):
        self.assertEqual(Score(won=3, drawn=1, lost=2).points, 3.5)


class NamesTest(unittest.TestCase):
    def test_settings(self):
        self.assertEqual(make_player("open:pips:6").depth, 6)
        self.assertEqual(make_player("fair").depth, 6)

    def test_errors_say_what_exists(self):
        cases = {
            "wizard": "unknown player 'wizard'; use one of: random, course, fair, open",
            "open:luck": "unknown evaluation 'luck'",
            "open:pips:99": "from 2 to 30",
            "open:pips:deep": "from 2 to 30",
            "random:pips": "has no settings",
            "open:pips:6:7": "too many parts",
        }
        for text, message in cases.items():
            with self.subTest(text=text), self.assertRaisesRegex(PlayerError, message):
                make_player(text)


if __name__ == "__main__":
    unittest.main()
