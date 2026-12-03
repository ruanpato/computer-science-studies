"""The identities that the note proves, for small n, and the guess that small n do not give away.

None of this proves an identity. It would catch a formula that was copied wrong, and the last tests show that it can also miss
a false one.
"""

import math
import unittest
from collections.abc import Iterator

from discrete import counting, induction, recurrences


class SmallCases(unittest.TestCase):
    def test_the_true_ones(self) -> None:
        """Both sides of the three identities are equal for every n up to 25."""
        for name, identity in induction.IDENTITIES.items():
            if identity.true:
                found = induction.check(identity, 25)
                self.assertEqual(found[-1].n, 25, name)
                self.assertTrue(all(one.holds for one in found), name)

    def test_the_steps_of_the_proofs(self) -> None:
        """What the induction step of each proof adds to the case before is what the identity grows by."""
        c, f = counting.binomial, recurrences.RECURRENCES["fibonacci"].terms(30)
        first = recurrences.stirling_first(12)
        for n in range(1, 11):
            for k in range(n + 1):
                self.assertEqual(c(n, k + 1) + c(n, k), c(n + 1, k + 1))
            before = f[n - 1] * f[n + 1] - f[n] ** 2
            after = f[n] * f[n + 2] - f[n + 1] ** 2
            self.assertEqual(after, -before)
            for k in range(1, n + 2):
                above = [*first[n], 0]
                self.assertEqual(first[n + 1][k], n * above[k] + above[k - 1])

    def test_a_wrong_identity_is_caught(self) -> None:
        """The hockey stick with k in the place of k + 1 fails at n = 1, and the check stops there."""

        def cases(n: int) -> Iterator[induction.Case]:
            for k in range(n + 1):
                total = sum(counting.binomial(i, k) for i in range(k, n + 1))
                yield f"k = {k}", total, counting.binomial(n + 1, k)

        found = induction.check(induction.Identity("wrong", "", 0, cases), 9)
        self.assertEqual(
            found,
            [
                induction.Checked(0, 1, ("k = 0", 1, 1), True),
                induction.Checked(1, 2, ("k = 0", 2, 1), False),
            ],
        )


class Chords(unittest.TestCase):
    def test_the_guess_fails_at_six(self) -> None:
        """1, 2, 4, 8 and 16 regions, and then 31."""
        found = induction.check(induction.IDENTITIES["chords"], 20)
        self.assertEqual([one.sample[1] for one in found], [1, 2, 4, 8, 16, 31])
        self.assertEqual([one.holds for one in found], [True] * 5 + [False])

    def test_the_formula_for_the_regions(self) -> None:
        """Counting the crossings of the chords one by one gives 1 + C(n, 2) + C(n, 4), for up to 14 points."""
        for n in range(1, 15):
            self.assertEqual(induction.regions(n), induction.regions_closed(n))

    def test_the_regions_by_euler(self) -> None:
        """The same number from points, pieces of line and Euler's formula, with the crossings computed from coordinates.

        The points are not evenly spaced, so no three chords meet. Inside the circle, regions = pieces - points + 1.
        """
        for n in range(1, 10):
            angles = [2 * math.pi * (i + 0.3 * math.sin(7 * i)) / n for i in range(n)]
            points = [(math.cos(a), math.sin(a)) for a in angles]
            lines = list(counting.combinations(range(n), 2))
            crossings = sum(
                self.cross(*(points[i] for i in one + other))
                for one, other in counting.combinations(lines, 2)
                if not set(one) & set(other)
            )
            pieces = n + len(lines) + 2 * crossings
            self.assertEqual(
                pieces - (n + crossings) + 1, induction.regions_closed(n), n
            )

    @staticmethod
    def cross(a: tuple, b: tuple, c: tuple, d: tuple) -> bool:
        """The ends of each segment are on different sides of the other."""

        def side(p: tuple, q: tuple, r: tuple) -> bool:
            return (q[0] - p[0]) * (r[1] - p[1]) > (q[1] - p[1]) * (r[0] - p[0])

        return side(a, b, c) != side(a, b, d) and side(c, d, a) != side(c, d, b)


if __name__ == "__main__":
    unittest.main()
