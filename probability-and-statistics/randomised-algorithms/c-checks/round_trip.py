"""Compares the Python package with the C programs that run-checks.sh has built.

python3 round_trip.py rsa <program>...     keys made with Miller-Rabin go through security/rsa/rsa.c
python3 round_trip.py bloom <program>      bloom.c reaches the same hashes, positions and bytes
"""

import subprocess
import sys
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from randomised import cli, report, rsa

SEED = 2026
KEYS = 300


def answer(command: list[str], text: str = "") -> str:
    done = subprocess.run(
        command, input=text, capture_output=True, text=True, timeout=60, check=False
    )
    return (
        done.stdout
        if done.returncode == 0
        else f"exit {done.returncode}: {done.stderr}"
    )


def rsa_wrong(program: str) -> list[str]:
    """Encrypts in Python, decrypts in C, and also the other way round: rsa.c with d in the place of e encrypts."""
    rng = Random(SEED)
    cases = rsa.make_cases(KEYS, rng)
    # The smallest and the largest modulus that make_key can give, and the messages at both ends.
    ends = (rsa.Key(32_771, 32_779, 0), rsa.Key(46_337, 46_327, 0))
    cases += [(key, message) for key in ends for message in (0, 1, key.n - 1)]
    wrong = []
    for key, message in cases:
        back = answer([program], rsa.line(key, message))
        if back != f"{message}\n":
            wrong.append(f"{rsa.line(key, message)}: {back!r}, expected {message}")
        there = answer([program], f"{key.n} {key.d} {message}")
        if there != f"{key.encrypt(message)}\n":
            wrong.append(f"encrypting {message} with n = {key.n}: {there!r}")
    print(f"{len(cases)} keys, both ways, {len(wrong)} wrong: {Path(program).name}")
    return wrong


def bloom_wrong(program: str) -> list[str]:
    """The filter of the README, and 200 of random sizes with random keys."""
    rng = Random(SEED)
    letters = "abcdefghijklmnopqrstuvwxyz -áçõ"
    cases = [(32, 3, list(cli.MENU))]
    for _ in range(200):
        words = ["".join(rng.choices(letters, k=rng.randrange(1, 20))) for _ in "12345"]
        cases.append((rng.randrange(1, 2000), rng.randrange(1, 12), words))
    wrong = []
    for bits, hashes, keys in cases:
        one, rows = report.bits_rows(keys, bits, hashes)
        lines = [" ".join([f"{h:016x}", *map(str, found)]) for _, h, found in rows]
        expected = "\n".join([*lines, one.array.hex(" "), ""])
        found = answer([program, str(bits), str(hashes), *keys])
        if found != expected:
            wrong.append(f"{bits} bits, {hashes} hashes, {keys}: {found!r}")
    print(f"{len(cases)} filters, {len(wrong)} wrong. The first one is the README's:")
    print(answer([program, "32", "3", *cli.MENU]), end="")
    return wrong


def main(argv: list[str]) -> int:
    check = {"rsa": rsa_wrong, "bloom": bloom_wrong}[argv[0]]
    wrong = [line for program in argv[1:] for line in check(program)]
    print("\n".join(wrong[:10]), end="\n" if wrong else "")
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
