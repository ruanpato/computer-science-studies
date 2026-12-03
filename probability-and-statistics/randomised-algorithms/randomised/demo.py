"""A scripted session: eight scenes, each one checked. It stops with exit status 1 at the first check that fails."""

from fractions import Fraction
from random import Random
from typing import TextIO

from randomised import (
    bloom,
    cli,
    exhaustive,
    miller_rabin,
    quicksort,
    report,
    reservoir,
    rsa,
)
from randomised.report import Style

SEED = 2026


def play(out: TextIO, style: Style) -> int:
    scene = 0

    def title(text: str, *more: str) -> None:
        nonlocal scene
        scene += 1
        print(style.bold(f"== Scene {scene}. {text}"), file=out)
        for line in more:
            print(f"   {line}", file=out)
        print(file=out)

    def show(lines: list[str]) -> None:
        for line in lines:
            print(f"   {line}".rstrip(), file=out)
        print(file=out)

    def check(ok: bool, text: str) -> bool:
        paint = style.green if ok else style.red
        print(paint(f"   {'checked' if ok else 'FAILED'}: {text}"), file=out)
        print(file=out)
        return bool(ok)

    title(
        "A sort that no input can annoy",
        "The llama always hands in its papers already sorted, because it knows that the first item is the pivot.",
    )
    show(report.sort_report((10, 100, 1000), 200, SEED, style))
    items = list(range(1000))
    first = quicksort.comparisons(items, quicksort.first_pivot)
    if not check(
        all(one.ok for one in report.sort_checks((10, 100, 1000), 200, SEED))
        and first == quicksort.worst_comparisons(1000),
        "a random pivot makes the expected number of comparisons, and the first item makes the most",
    ):
        return 1

    title(
        "How bad can the luck be?",
        "The mean is not the whole story: here is the exact probability of every number of comparisons.",
    )
    show(report.spread_report(30, 20_000, SEED, style))
    every = exhaustive.law(
        lambda script: quicksort.comparisons(
            [4, 1, 3, 0, 2], quicksort.random_pivot(script)
        )
    )
    mean = sum(count * probability for count, probability in every.items())
    if not check(
        mean == quicksort.expected_comparisons(5) == Fraction(37, 5),
        f"all the ways to choose the pivots of 5 items give a mean of {mean}, as the formula does",
    ):
        return 1

    title(
        "Is this a prime?",
        "561 passes the test of Fermat for every base that has no factor in common with it.",
    )
    show(report.prime_report(cli.NUMBERS, 20, SEED, style))
    limit = 20_000
    wrong = [
        n
        for n in range(limit)
        if miller_rabin.trial_division(n)[0] != miller_rabin.is_prime(n)
    ]
    if not check(
        not wrong, f"the test and trial division agree on every number below {limit:,}"
    ):
        return 1

    title(
        "The liars",
        "A composite has bases that call it a prime. They are counted with a formula, and caught in the act.",
    )
    show(report.liars_report(cli.COMPOSITES, 20_000, SEED, style))
    if not check(
        all(
            one.ok
            for n in cli.COMPOSITES
            for one in report.fooled_checks(n, 20_000, SEED)
        ),
        "each round multiplies the error by the share of the liars, which is below a quarter",
    ):
        return 1

    title(
        "Keys for a small RSA",
        "The program in security/rsa reads numbers below 2^31, so it needs primes of 16 bits.",
    )
    show(report.rsa_report(5, SEED, style))
    cases = rsa.make_cases(200, Random(SEED))
    if not check(
        all(
            key.n < 2**31 and key.decrypt(key.encrypt(message)) == message
            for key, message in cases
        ),
        "200 messages came back; the work in c-checks asks the C program for the same",
    ):
        return 1

    title(
        "The armadillo at the door",
        "It keeps the guest list in a few bits for each name, and never sends a guest away.",
    )
    show(report.bits_report(cli.MENU, cli.ASKED, 32, 3, style))
    show(report.bloom_report(1000, (2, 4, 8, 12), 50_000, "double", style))
    checks = report.bloom_checks(1000, (2, 4, 8, 12), 50_000, "double")
    if not check(
        all(one.ok for one, _, _ in checks),
        "strangers get in as often as the theory says",
    ):
        return 1

    title(
        "What the mixing step is for",
        "The same filter with the plain FNV-1a hash of names that differ in their last digits.",
    )
    show(report.bloom_report(1000, (2, 4, 8, 12), 50_000, "raw", style))
    checks = report.bloom_checks(1000, (2, 4, 8, 12), 50_000, "raw")
    if not check(
        not all(one.ok for one, _, _ in checks),
        "the same check that accepts the mixed hash rejects the plain one",
    ):
        return 1

    title(
        "Five pasteis and a queue without an end",
        "Nobody knows how many capybaras will come, and each one must have the same chance.",
    )
    show(report.reservoir_report(20, 5, 20_000, SEED, style))
    groups = exhaustive.law(
        lambda script: frozenset(reservoir.algorithm_r(range(6), 3, script).items)
    )
    if not check(
        all(one.ok for one in report.reservoir_checks(20, 5, 20_000, SEED))
        and set(groups.values()) == {Fraction(1, 20)},
        "every item and every group of three have the same chance; for 3 of 6, all the cases were counted",
    ):
        return 1

    filled = bloom.BloomFilter.for_items(1000, 0.01)
    print(
        f"   For the road: 1,000 names with 1% of mistakes take {len(filled.array):,} bytes.",
        file=out,
    )
    print(style.bold(f"All {scene} scenes passed."), file=out)
    return 0
