"""Follows the rules of the game and compares a player with each opponent, with fractions."""

from fractions import Fraction

POOL = 2_000_000


def solve(text: str) -> str:
    out = ""
    words = iter(text.split())
    while True:
        players, events = int(next(words)), int(next(words))
        if not players:
            return out
        size = players // 2
        where = {team: [int(next(words)) for _ in range(size)] for team in "AB"}
        score = {"A": 0, "B": 0}
        offside = False
        for _ in range(events):
            event = next(words)
            if event == "S":
                offside = False
                continue
            name = next(words)
            team, other = name[0], "AB".replace(name[0], "")
            if event == "G":
                score[other] += not offside
                offside = False
                continue
            player = int(name[1:]) - 1
            if event == "M":
                where[team][player] = int(next(words))
                continue
            goal = POOL if team == "A" else 0
            own = abs(goal - where[team][player])
            closer = sum(abs(goal - position) < own for position in where[other])
            offside = offside or Fraction(closer, size) < Fraction(2, 11)
        out += f"{score['A']} X {score['B']}\n"


def generate(rng) -> str:
    out = ""
    for _ in range(3):
        size, events = rng.randint(1, 14), rng.randint(2, 30)
        span = rng.choice([3, POOL])

        def place(rng=rng, span=span) -> int:
            return rng.choice([rng.randint(0, span), POOL - rng.randint(0, span)])

        out += f"{2 * size} {events}\n"
        for _ in "AB":
            out += " ".join(str(place()) for _ in range(size)) + "\n"
        event = "S"
        for _ in range(events):
            event = "I" if event in "GS" else rng.choice("MMPPPPGGS")
            player = f"{rng.choice('AB')}{rng.randint(1, size)}"
            out += {
                "I": f"I {player}\n",
                "M": f"M {player} {place()}\n",
                "P": f"P {player}\n",
                "G": f"G {player[0]}\n",
                "S": "S\n",
            }[event]
    return out + "0 0\n"


def largest(rng) -> str:
    size, events = 2_551_804 // 2, 9999
    lines = [f"{2 * size} {events}", *("" for _ in "AB")]
    for team in (1, 2):
        lines[team] = " ".join(str(rng.randint(0, POOL)) for _ in range(size))
    lines.append("I A1")
    for _ in range(events - 1):
        player = f"{rng.choice('AB')}{rng.randint(1, size)}"
        lines.append(rng.choice([f"M {player} {rng.randint(0, POOL)}", f"P {player}"]))
    return "\n".join(lines) + "\n0 0\n"


RUNS = 25
