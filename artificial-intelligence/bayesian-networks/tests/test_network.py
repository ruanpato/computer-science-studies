"""The network and its text format: what is accepted, what is refused, and with which words."""

import tempfile
import unittest
from pathlib import Path

import numpy as np
from helpers import random_network

from bayesnet import library
from bayesnet.network import Network, NetworkError, Variable
from bayesnet.text import dump, parse, read_file

UMBRELLA = """
# A comment, and a line of nothing.

network umbrella
about Nobody takes the umbrella
about on the right day.
variable Rain: yes no   # two states
variable Umbrella: taken forgotten lent
table Umbrella | Rain
    no: 0.1 0.8 0.1
    yes: 1/3 1/3 1/3
table Rain
    0.3 0.7
"""


class Format(unittest.TestCase):
    def test_reads_a_network(self) -> None:
        """Comments, fractions, rows in any order and a table before the one of its parent."""
        network = parse(UMBRELLA)
        self.assertEqual(network.names, ("Rain", "Umbrella"))
        self.assertEqual(network.about, "Nobody takes the umbrella on the right day.")
        np.testing.assert_array_equal(network["Rain"].table, [0.3, 0.7])
        np.testing.assert_array_equal(
            network["Umbrella"].table, [[1 / 3] * 3, [0.1, 0.8, 0.1]]
        )

    def test_writes_what_it_reads(self) -> None:
        """Every network of the library, and twenty random ones, survive a round trip to the last bit."""
        rng = np.random.default_rng(1)
        networks = [library.load(name) for name in library.QUESTIONS]
        networks += [random_network(rng, 7, zeros=0.2) for _ in range(20)]
        for network in networks:
            again = parse(dump(network))
            self.assertEqual(again.names, network.names)
            self.assertEqual(again.about, network.about)
            for name in network.names:
                one, other = network[name], again[name]
                self.assertEqual(
                    (one.states, one.parents), (other.states, other.parents)
                )
                np.testing.assert_array_equal(one.table, other.table)

    def test_mistakes_are_reported_with_their_line(self) -> None:
        """Each wrong line, the number of the line and what to do about it."""
        cases = [
            ("    yes: 1/3 1/3 1/3", "    yes: 1/3 1/3 1/4", "line 11: the table of Umbrella, row 'yes': the probabilities add up to 0.9166666667, not 1"),
            ("    0.3 0.7", "    0.3 1.7", "every number must be between 0 and 1, not 0.3 1.7"),
            ("    0.3 0.7", "    -0.3 1.3", "every number must be between 0 and 1, not -0.3 1.3"),
            ("    0.3 0.7", "    nan 0.7", "every number must be between 0 and 1, not nan 0.7"),
            ("    0.3 0.7", "    0.3", "line 13: a row of Rain needs 2 probabilities, one for each of yes, no, not 1"),
            ("    0.3 0.7", "    0.3 often", "'often' is not a probability"),
            ("    0.3 0.7", "    1/0 0.7", "'1/0' is not a probability"),
            ("    0.3 0.7", "", "line 12: the table of Rain is empty"),
            ("    no: 0.1", "    maybe: 0.1", "line 10: Rain has no state 'maybe'; it has yes, no"),
            ("    no: 0.1", "    yes: 0.1", "line 11: the table of Umbrella already has the row 'yes'"),
            ("    no: 0.1 0.8 0.1", "", "line 9: the table of Umbrella has no row 'no'"),
            ("    no: 0.1", "    0.1", "a row of Umbrella starts with a state of Rain and a colon"),
            ("    no: 0.1", "    no no: 0.1", "a row of Umbrella needs 1 states before the colon, not 2"),
            ("table Rain\n", "table Snow\n", "Snow is not declared above; the variables so far are Rain, Umbrella"),
            ("table Rain\n", "table Umbrella\n", "Umbrella already has a table, in line 9"),
            ("| Rain", "| Rain Rain", "Umbrella has the same parent twice"),
            ("Rain: yes no ", "Rain: yes ", "Rain needs two or more different states"),
            ("Rain: yes no ", "Rain yes no ", "write 'variable Name: state state ...'"),
            ("Rain: yes no ", "Rain: yes n/o ", "'n/o' is not a good name for a state"),
            ("Rain: yes no ", "Rain: yes table ", "'table' starts a line of the format"),
            ("network umbrella", "netwrok umbrella", "line 4: expected a line that starts with network, about, variable or table"),
            ("table Rain\n    0.3 0.7\n", "", "line 7: Rain has no table"),
        ]  # fmt: skip
        for old, new, message in cases:
            self.assertIn(old, UMBRELLA)
            with self.assertRaises(NetworkError) as caught:
                parse(UMBRELLA.replace(old, new))
            self.assertIn(message, str(caught.exception))

    def test_a_cycle_is_shown(self) -> None:
        """The hen, the egg and the omelette wait for each other, and the message draws the circle."""
        text = "variable Salt: yes no\ntable Salt\n 0.5 0.5\n"
        for name, parent in (("Egg", "Hen"), ("Hen", "Chick"), ("Chick", "Egg")):
            text = f"variable {name}: yes no\n{text}"
            text += f"table {name} | {parent}\n yes: 0.5 0.5\n no: 0.5 0.5\n"
        text += "variable Omelette: yes no\ntable Omelette | Egg\n yes: 1 0\n no: 0 1\n"
        with self.assertRaises(NetworkError) as caught:
            parse(text)
        message = str(caught.exception)
        circle = message.partition("in a cycle: ")[2].split(" -> ")
        self.assertEqual(circle[0], circle[-1])
        self.assertEqual(sorted(circle[1:]), ["Chick", "Egg", "Hen"])
        self.assertIn("Hen -> Egg", " -> ".join(circle + circle[1:]))

    def test_a_variable_cannot_be_its_own_parent(self) -> None:
        with self.assertRaisesRegex(NetworkError, "in a cycle: Egg -> Egg"):
            parse("variable Egg: a b\ntable Egg | Egg\n a: 1 0\n b: 0 1\n")

    def test_files(self) -> None:
        """A file is read by its path, a name that is not there says what is, and a picture is not a network."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "mine.net"
            path.write_text(UMBRELLA.replace("network umbrella\n", ""), "utf-8")
            self.assertEqual(library.load(str(path)).name, "mine")
            path.write_bytes(b"\xff\xfe\x00")
            with self.assertRaisesRegex(NetworkError, "mine.net is not a UTF-8"):
                read_file(path)
        with self.assertRaisesRegex(NetworkError, "use alarm, cat, printer, lamp"):
            library.load("toaster")


class Structure(unittest.TestCase):
    def test_parents_come_first(self) -> None:
        """Whatever the order in which the variables are given."""
        rng = np.random.default_rng(2)
        for _ in range(50):
            network = random_network(rng, 8)
            mixed = Network("mixed", [network.variables[k] for k in rng.permutation(8)])
            for place, one in enumerate(mixed.variables):
                self.assertLessEqual(set(one.parents), set(mixed.names[:place]))

    def test_the_numbers_of_the_alarm(self) -> None:
        """Ten numbers instead of 31, and the product of the book for one world: P(j, m, a, not b, not e)."""
        alarm = library.load("alarm")
        self.assertEqual((alarm.numbers(), alarm.worlds()), (10, 32))
        world = {"Burglary": 1, "Earthquake": 1, "Alarm": 0, "JohnCalls": 0}
        world["MaryCalls"] = 0
        self.assertAlmostEqual(
            alarm.probability(world), 0.9 * 0.7 * 0.001 * 0.999 * 0.998, places=15
        )

    def test_the_blanket_is_enough(self) -> None:
        """Given its blanket, a variable does not change when anything else becomes known: 30 random networks."""
        from bayesnet.exact import elimination

        rng = np.random.default_rng(3)
        for _ in range(30):
            network = random_network(rng, 7)
            name = str(rng.choice(network.names))
            near = {one: 0 for one in network.blanket(name)}
            far = {one: 1 for one in network.names if one not in near and one != name}
            np.testing.assert_allclose(
                elimination(network, name, near).probabilities,
                elimination(network, name, near | far).probabilities,
                rtol=1e-10,
            )

    def test_tables_that_do_not_fit_are_refused(self) -> None:
        """Networks built in code get the same checks as the ones in files."""
        coin = Variable("Coin", ("heads", "tails"), (), np.array([0.5, 0.5]))
        cases = [
            ([], "at least one variable"),
            ([coin, coin], "the same name"),
            ([Variable("Coin", ("heads",), (), np.array([1.0]))], "two states"),
            ([Variable("A", ("x", "x"), (), np.array([0.5, 0.5]))], "state twice"),
            ([Variable("A", ("x", "y"), ("B",), np.eye(2))], "unknown parent, 'B'"),
            ([coin, Variable("A", ("x", "y"), ("Coin",), np.ones(2) / 2)], "shape"),
            ([Variable("A", ("x", "y"), (), np.array([0.5, 0.4]))], "add up to 0.9"),
        ]
        for variables, message in cases:
            with self.assertRaisesRegex(NetworkError, message):
                Network("wrong", variables)


if __name__ == "__main__":
    unittest.main()
