"""What each command prints, as lines of text."""

import math
import statistics
import time
from collections import Counter
from collections.abc import Callable, Iterable, Sequence
from random import Random

from randomised import bloom, miller_rabin, quicksort, reservoir, rsa
from randomised.chance import FAILURE, Check, even_counts, proportion

ROUNDS = (1, 2, 3)


class Style:
    """ANSI colours, or none with --no-color, the NO_COLOR variable or an output that is not a terminal."""

    def __init__(self, enabled: bool) -> None:
        self.enabled = enabled

    def _paint(self, code: str, text: str) -> str:
        return f"\033[{code}m{text}\033[0m" if self.enabled else text

    def bold(self, text: str) -> str:
        return self._paint("1", text)

    def green(self, text: str) -> str:
        return self._paint("32", text)

    def red(self, text: str) -> str:
        return self._paint("31", text)


def number(value: float) -> str:
    """Thousands with commas, and five significant digits below them."""
    if value == int(value) and abs(value) < 1e15:
        return f"{int(value):,}"
    if abs(value) >= 1000:
        return f"{value:,.1f}"
    return f"{value:.5g}" if abs(value) >= 1e-4 else f"{value:.2e}"


def table(
    header: Sequence[str], rows: Sequence[Sequence[str]], style: Style
) -> list[str]:
    """Aligned columns: the first one to the left, the others to the right."""
    widths = [max(len(row[k]) for row in [header, *rows]) for k in range(len(header))]

    def line(cells: Sequence[str]) -> str:
        first = f"{cells[0]:<{widths[0]}}"
        rest = (f"{c:>{w}}" for c, w in zip(cells[1:], widths[1:], strict=True))
        return "  ".join([first, *rest]).rstrip()

    return [style.bold(line(header)), *(line(row) for row in rows)]


def check_table(checks: Sequence[Check], style: Style, what: str = "") -> list[str]:
    """Each measured value with the interval where a right program stays, and how sure that is."""
    rows = [
        (
            one.name,
            number(one.measured),
            number(one.expected),
            f"{number(one.low)} to {number(one.high)}",
            "yes" if one.ok else "NO",
        )
        for one in checks
    ]
    lines = table((what, "measured", "expected", "allowed", "inside"), rows, style)
    wrong = [one.name for one in checks if not one.ok]
    if wrong:
        return [*lines, style.red(f"Outside: {', '.join(wrong)}.")]
    chance = f"{round(len(checks) * FAILURE * 1e6)} in a million"
    return [
        *lines,
        style.green(
            f"All inside. With another seed, a right program fails here {chance} times, at most."
        ),
    ]


# ---------------------------------------------------------------- quicksort


def sort_checks(sizes: Sequence[int], runs: int, seed: int) -> list[Check]:
    """The mean number of comparisons of some sorts of each size."""
    checks = []
    for n in sizes:
        rng = Random(seed)
        pivot = quicksort.random_pivot(rng)
        items = list(range(n))
        total = sum(quicksort.comparisons(items, pivot) for _ in range(runs))
        low, high = quicksort.mean_interval(n, runs)
        expected = float(quicksort.expected_comparisons(n))
        checks.append(Check(f"{n:,}", total / runs, expected, low, high))
    return checks


def arrangements(n: int, rng: Random) -> dict[str, list[int]]:
    shuffled = rng.sample(range(n), n)
    few = [rng.randrange(5) for _ in range(n)]
    return {
        "shuffled": shuffled,
        "sorted": list(range(n)),
        "reversed": list(range(n))[::-1],
        "5 values": few,
    }


def sort_report(sizes: Sequence[int], runs: int, seed: int, style: Style) -> list[str]:
    lines = [f"Comparisons of {runs:,} sorts of n items that were already in order:"]
    lines += check_table(sort_checks(sizes, runs, seed), style, "n")
    n = min(max(sizes), 2000)
    rng = Random(seed)
    rows = []
    for name, items in arrangements(n, rng).items():
        first = quicksort.comparisons(items, quicksort.first_pivot)
        chosen = quicksort.comparisons(items, quicksort.random_pivot(rng))
        rows.append((name, number(first), number(chosen)))
    lines += ["", f"One sort of {n:,} items, by the choice of the pivot:"]
    lines += table(("input", "first item", "random item"), rows, style)
    worst = quicksort.worst_comparisons(n)
    return [*lines, f"The worst case is {n:,} * {n - 1:,} / 2 = {worst:,}."]


def spread_bins(
    n: int, runs: int, seed: int, width: int
) -> list[tuple[int, float, float]]:
    """The first value of each bin of comparisons, the share of the sorts in it, and its exact probability."""
    from randomised.laws import quicksort_law

    rng = Random(seed)
    pivot, items = quicksort.random_pivot(rng), list(range(n))
    counts = Counter(quicksort.comparisons(items, pivot) // width for _ in range(runs))
    law = quicksort_law(n)
    bins = range(0, len(law), width)
    return [
        (start, counts[k] / runs, float(law[start : start + width].sum()))
        for k, start in enumerate(bins)
    ]


def spread_report(n: int, runs: int, seed: int, style: Style) -> list[str]:
    """The whole law of the number of comparisons, and not only its mean."""
    from randomised.laws import quicksort_law

    mean = float(quicksort.expected_comparisons(n))
    deviation = math.sqrt(quicksort.comparison_variance(n))
    law = quicksort_law(n)
    width = max(1, round(deviation / 2))
    bins = [one for one in spread_bins(n, runs, seed, width) if one[2] > 5e-4]
    top = max(max(share, exact) for _, share, exact in bins)
    rows = []
    for start, share, exact in bins:
        bar = list(f"{'#' * round(40 * share / top):<41}")
        bar[round(40 * exact / top)] = "|"
        last = min(start + width, len(law)) - 1
        name = f"{start} to {last}" if last > start else f"{start}"
        cells = (f"{100 * share:.2f}%", f"{100 * exact:.2f}%", "".join(bar))
        rows.append((name, *cells))
    lines = [f"Comparisons of {runs:,} sorts of {n} items. The mark is the exact law:"]
    lines += table(("comparisons", "measured", "exact", ""), rows, style)
    twice = float(law[math.ceil(2 * mean) :].sum())
    worst = quicksort.worst_comparisons(n)
    return [
        *lines,
        f"Mean {mean:.2f}, standard deviation {deviation:.2f}, worst case {worst:,}.",
        f"Twice the mean or more: probability {number(twice)}. The worst case: {number(float(law[-1]))}.",
    ]


# ---------------------------------------------------------------- primes


def explain(n: int, base: int) -> str:
    """The sequence of one base, as a chain of squares."""
    terms = [
        "-1" if term == n - 1 else f"{term:,}"
        for term in miller_rabin.sequence(n, base)
    ]
    return f"{base:,}^{miller_rabin.decompose(n)[1]:,} = " + " -> ".join(terms)


def prime_report(
    numbers: Sequence[int], rounds: int, seed: int, style: Style
) -> list[str]:
    lines = []
    rng = Random(seed)
    for n in numbers:
        verdict = miller_rabin.miller_rabin(n, rounds, rng)
        if verdict.rounds == 0:
            found = "prime" if verdict.prime else "not prime"
            text = f"{n:,} is {found}: no round is needed."
        elif verdict.prime:
            text = f"{n:,} passed {rounds} rounds. A composite does so with probability {verdict.error:.1e} at most."
        else:
            text = f"{n:,} is composite: round {verdict.rounds} found a witness, {verdict.witness:,}."
        lines.append(style.bold(text))
        if n > 4 and n % 2:
            s, d = miller_rabin.decompose(n)
            base = verdict.witness or 2
            lines.append(f"  n - 1 = 2^{s} * {d:,}")
            lines.append(f"  {explain(n, base)}")
            if n < miller_rabin.LIMIT:
                answer = "prime" if miller_rabin.is_prime(n) else "composite"
                lines.append(f"  The fixed bases, which are proven here: {answer}.")
    return lines


def fooled_checks(n: int, runs: int, seed: int) -> list[Check]:
    """How often a composite passes some rounds, beside the share of its liars to that power."""
    rng = Random(seed)
    checks = []
    for rounds in ROUNDS:
        passed = sum(
            miller_rabin.miller_rabin(n, rounds, rng).prime for _ in range(runs)
        )
        exact = miller_rabin.fooled(n) ** rounds
        checks.append(
            proportion(
                f"{n:,}, {rounds} round{'s' * (rounds > 1)}", passed, runs, exact
            )
        )
    return checks


def liars_report(
    numbers: Sequence[int], runs: int, seed: int, style: Style
) -> list[str]:
    for n in numbers:
        if n < 9 or miller_rabin.trial_division(n)[0] or n % 2 == 0:
            raise ValueError(f"liars are for odd composites, and {n:,} is not one")
    rows = []
    for n in numbers:
        primes = " * ".join(
            f"{p:,}" + (f"^{power}" if power > 1 else "")
            for p, power in miller_rabin.factors(n).items()
        )
        rows.append(
            (
                f"{n:,}",
                primes + (" (Carmichael)" if miller_rabin.is_carmichael(n) else ""),
                f"{miller_rabin.fermat_liars(n):,}",
                f"{miller_rabin.strong_liars(n):,}",
                f"{100 * miller_rabin.strong_liars(n) / (n - 1):.2f}%",
            )
        )
    header = ("n", "factors", "Fermat liars", "strong liars", "of the n - 1 bases")
    lines = ["Bases that say that a composite is prime; never more than 25% of them:"]
    lines += table(header, rows, style)
    checks = [check for n in numbers for check in fooled_checks(n, runs, seed)]
    lines += ["", f"How often the test was fooled, in {runs:,} tries:"]
    return lines + check_table(checks, style)


def median_time(task: Callable[[], object], repeats: int = 5) -> float:
    """Seconds, the median of some runs."""
    times = []
    for _ in range(repeats):
        start = time.perf_counter()
        task()
        times.append(time.perf_counter() - start)
    return statistics.median(times)


def race_rows(digits: Sequence[int], seed: int) -> list[tuple[int, int, int]]:
    """A prime of each length, the divisions that prove it, and the multiplications of 20 rounds."""
    rng = Random(seed)
    rows = []
    for length in digits:
        n, _ = miller_rabin.random_prime(10 ** (length - 1), 10**length - 1, rng)
        bases = [rng.randrange(2, n - 1) for _ in range(20)]
        products = sum(miller_rabin.multiplications(n, base) for base in bases)
        rows.append((n, miller_rabin.trial_division(n)[1], products))
    return rows


def race_report(digits: Sequence[int], seed: int, style: Style) -> list[str]:
    rows = []
    for n, divisions, products in race_rows(digits, seed):
        rng = Random(seed)
        slow = median_time(lambda n=n: miller_rabin.trial_division(n), 3)
        fast = median_time(lambda n=n, rng=rng: miller_rabin.miller_rabin(n, 20, rng))
        times = (f"{1000 * slow:.3f} ms", f"{1000 * fast:.3f} ms")
        rows.append((f"{n:,}", f"{divisions:,}", f"{products:,}", *times))
    header = ("prime", "divisions", "products of 20 rounds", "trial", "20 rounds")
    lines = ["Two ways to be sure of a prime. The times are of this machine, now:"]
    return lines + table(header, rows, style)


def rsa_report(count: int, seed: int, style: Style) -> list[str]:
    rows = []
    for key, message in rsa.make_cases(count, Random(seed)):
        c = key.encrypt(message)
        back = "yes" if key.decrypt(c) == message else "NO"
        cells = (key.p, key.q, key.n, message, c)
        rows.append((*(f"{cell:,}" for cell in cells), f"{key.tries}", back))
    header = ("p", "q", "n", "message", "ciphertext", "odd numbers tried", "came back")
    share = 100 * miller_rabin.composite_share(rsa.LOW, rsa.HIGH, 1)
    return [
        f"Keys with e = {rsa.EXPONENT:,}, of the size that security/rsa reads:",
        *table(header, rows, style),
        f"Of the odd numbers from {rsa.LOW:,} to {rsa.HIGH:,} that pass one round, {share:.3f}% are composite.",
        "Each prime above passed 20 rounds.",
        "For the input of security/rsa, run the command with --lines.",
    ]


def rsa_lines(count: int, seed: int) -> list[str]:
    return [rsa.line(*case) for case in rsa.make_cases(count, Random(seed))]


# ---------------------------------------------------------------- Bloom filters


def guests(count: int) -> Iterable[bytes]:
    return (b"capybara-%d" % k for k in range(count))


def strangers(count: int) -> Iterable[bytes]:
    return (b"tapir-%d" % k for k in range(count))


def bloom_checks(
    items: int, sizes: Sequence[int], queries: int, scheme: str
) -> list[tuple[Check, int, float]]:
    """For each number of bits per item, the rate of one filter, its k, and the rate of the usual formula."""
    from randomised.laws import rate_check

    rows = []
    for bits_per_item in sizes:
        hashes = bloom.best_hashes(bits_per_item)
        size = (bits_per_item * items, items, hashes)
        one = bloom.BloomFilter(size[0], hashes, bloom.SCHEMES[scheme])
        one.update(guests(items))
        if not all(key in one for key in guests(items)):
            raise AssertionError("a Bloom filter forgot a key")
        found = sum(key in one for key in strangers(queries))
        check = rate_check(f"{bits_per_item}, k = {hashes}", found, queries, size)
        rows.append((check, hashes, bloom.false_positive_rate(*size)))
    return rows


def bloom_report(
    items: int, sizes: Sequence[int], queries: int, scheme: str, style: Style
) -> list[str]:
    rows = bloom_checks(items, sizes, queries, scheme)
    lines = [
        f"{items:,} capybaras are on the list, and {queries:,} tapirs try to get in. No capybara was sent away.",
        "The share of the tapirs that passed:",
        *check_table([check for check, _, _ in rows], style, "bits per item"),
    ]
    worst = max(abs(formula / check.expected - 1) for check, _, formula in rows)
    return [
        *lines,
        f"The usual formula is within {100 * worst:.2g}% of the expected values.",
    ]


def bits_rows(
    keys: Sequence[str], bits: int, hashes: int
) -> tuple[bloom.BloomFilter, list[tuple[str, int, list[int]]]]:
    """A small filter, and the hash and the positions of each key that was added."""
    one = bloom.BloomFilter(bits, hashes)
    rows = []
    for key in keys:
        data = key.encode()
        one.add(data)
        rows.append((key, bloom.hash64(data), one.positions(data)))
    return one, rows


def bits_report(
    keys: Sequence[str], asked: Sequence[str], bits: int, hashes: int, style: Style
) -> list[str]:
    one, rows = bits_rows(keys, bits, hashes)

    def positions(found: Sequence[int]) -> str:
        return " ".join(map(str, found))

    added = [
        (key, f"{bloom.fnv1a(key.encode()):016x}", f"{h:016x}", positions(found))
        for key, h, found in rows
    ]
    lines = [f"A filter of {bits} bits with {hashes} positions for each key:"]
    lines += table(("added", "FNV-1a", "mixed", "positions"), added, style)
    on = {j for _, _, found in rows for j in found}
    picture = "".join("#" if j in on else "." for j in range(bits))
    lines += ["", f"bits   {picture}  ({one.ones} on, bit 0 first)"]
    lines += [f"bytes  {one.array.hex(' ')}", ""]
    answers = []
    for key in asked:
        data = key.encode()
        if data not in one:
            answer = "no, never added"
        elif key in keys:
            answer = "maybe, and it was added"
        else:
            answer = "maybe, and it was not: a false positive"
        answers.append((key, positions(one.positions(data)), answer))
    return lines + table(("asked", "positions", "in the filter"), answers, style)


def hashing_report(
    sizes: Sequence[tuple[int, int]], filters: int, seed: int, style: Style
) -> list[str]:
    """How far the two hash schemes are from ideal hash functions."""
    import numpy as np

    from randomised.laws import exact_rate, excess

    rows = []
    for items, bits_per_item in sizes:
        size = (items * bits_per_item, items, bloom.best_hashes(bits_per_item))
        found = excess(size, filters, 20_000, np.random.default_rng(seed))
        cells = [f"{100 * (one.ratio - 1):+.1f}%" for one in found.values()]
        errors = max(one.error for one in found.values())
        name = f"{items:,}, {bits_per_item}"
        rows.append((name, number(exact_rate(*size)), *cells, f"{100 * errors:.1f}%"))
    header = ("items, bits per item", "ideal rate", "double", "separate", "std. error")
    return [
        f"False positives of {filters} random filters, against ideal hash functions:",
        *table(header, rows, style),
    ]


# ---------------------------------------------------------------- reservoir sampling


def reservoir_counts(
    name: str, items: int, size: int, runs: int, seed: int
) -> list[int]:
    """How many times each item was in the sample."""
    rng = Random(seed)
    counts = [0] * items
    for _ in range(runs):
        for item in reservoir.ALGORITHMS[name](range(items), size, rng).items:
            counts[item] += 1
    return counts


def group_counts(
    name: str, items: int, size: int, runs: int, seed: int
) -> Counter[tuple[int, ...]]:
    """How many times each group was the sample."""
    rng = Random(seed)
    sample = reservoir.ALGORITHMS[name]
    return Counter(
        tuple(sorted(sample(range(items), size, rng).items)) for _ in range(runs)
    )


def reservoir_checks(items: int, size: int, runs: int, seed: int) -> list[Check]:
    """Each item is in size / items of the samples, and each group of a smaller queue in the same share."""
    checks = []
    for name in reservoir.ALGORITHMS:
        counts = reservoir_counts(name, items, size, runs, seed)
        title = f"{name}: an item of {items}"
        checks.append(even_counts(title, counts, runs, size / items))
        groups = group_counts(name, 6, 3, runs, seed)
        every = list(groups.values()) + [0] * (math.comb(6, 3) - len(groups))
        title = f"{name}: 3 of 6, as a group"
        checks.append(even_counts(title, every, runs, 1 / math.comb(6, 3)))
    return checks


def reservoir_report(
    items: int, size: int, runs: int, seed: int, style: Style
) -> list[str]:
    counts = reservoir_counts("R", items, size, runs, seed)
    top = max(counts)
    expected = runs * size / items
    lines = [
        f"{items} capybaras queue, {size} win a pastel, and the queue is drawn {runs:,} times.",
        f"Each one should win {number(expected)} times, wherever it stands:",
    ]
    for place, count in enumerate(counts, start=1):
        bar = list(f"{'#' * round(50 * count / top):<51}")
        bar[round(50 * expected / top)] = "|"
        lines.append(f"{place:>4} {count:>7,}  {''.join(bar)}".rstrip())
    lines += ["", "The count that is farthest from what is expected:"]
    lines += check_table(reservoir_checks(items, size, runs, seed), style)
    rows = []
    for length in (100, 10_000, 1_000_000):
        if length <= size:
            continue
        cells = [f"{length:,}"]
        for name in reservoir.ALGORITHMS:
            cells.append(
                f"{reservoir.ALGORITHMS[name](range(length), size, Random(seed)).draws:,}"
            )
        rows.append(
            (*cells, number(round(reservoir.expected_changes(length, size), 1)))
        )
    header = ("queue", "random numbers of R", "of L", "expected changes")
    return [
        *lines,
        "",
        f"What one sample of {size} costs:",
        *table(header, rows, style),
    ]
