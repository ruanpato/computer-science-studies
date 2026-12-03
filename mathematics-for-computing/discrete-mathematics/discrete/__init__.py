"""Discrete mathematics in code: counting, recurrences, induction, number theory and a small RSA.

- counting: permutations, arrangements, combinations and set partitions, as numbers and as lists;
- recurrences: the Stirling numbers of both kinds and six other recurrences, each beside its closed form;
- series: formal power series, and the generating functions of some of those recurrences;
- induction: three identities that the note proves, checked for small n, and a false one that small n do not give away;
- modular: Euclid, extended Euclid, modular powers and inverses, and the Chinese remainder theorem;
- rsa: a key, a message and its way back with those functions, and what is missing for a key in use;
- report, cli and demo: the terminal interface.

The primes come from the Miller-Rabin test of probability-and-statistics/randomised-algorithms, which is put on the path
here. Everything uses the standard library only.
"""

import sys
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parents[3]
RANDOMISED = REPOSITORY / "probability-and-statistics/randomised-algorithms"

if str(RANDOMISED) not in sys.path:
    sys.path.insert(0, str(RANDOMISED))
