"""The text of every command, as lists of lines."""

from collections.abc import Iterable, Sequence

from discrete import counting, induction, modular, recurrences, rsa, series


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


def table(
    header: Sequence[str], rows: Sequence[Sequence[object]], style: Style
) -> list[str]:
    """Aligned columns: whole numbers and empty cells to the right, with commas, and text to the left."""
    whole = [
        all(isinstance(row[k], int) or row[k] == "" for row in rows)
        for k in range(len(header))
    ]
    cells = [[f"{x:,}" if isinstance(x, int) else str(x) for x in row] for row in rows]
    widths = [max(len(row[k]) for row in [header, *cells]) for k in range(len(header))]

    def line(row: Sequence[str]) -> str:
        sides = (">" if right else "<" for right in whole)
        return "  ".join(
            f"{x:{side}{w}}" for x, side, w in zip(row, sides, widths, strict=True)
        ).rstrip()

    return [style.bold(line(header)), *map(line, cells)]


def verdict(ok: bool, yes: str, no: str, style: Style) -> str:
    return style.green(yes) if ok else style.red(no)


# ---------------------------------------------------------------- counting

# The four ways to take k of n things: their name, the number and the list.
WAYS = {
    "arrangements": (
        "in order, without repetition",
        counting.falling,
        counting.arrangements,
    ),
    "combinations": (
        "in any order, without repetition",
        counting.binomial,
        counting.combinations,
    ),
    "multisets": (
        "in any order, with repetition",
        counting.multichoose,
        counting.multisets,
    ),
}


def count_report(items: Sequence[str], k: int, way: str, style: Style) -> list[str]:
    """Every way to take k of the items, and the formula beside how many there were."""
    text, number, listing = WAYS[way]
    found = [" ".join(one) for one in listing(items, k)]
    expected = number(len(items), k)
    lines = [style.bold(f"Taking {k} of {len(items)} {text}:")]
    lines += columns(found)
    return [
        *lines,
        verdict(
            len(set(found)) == expected == len(found),
            f"{len(found):,} listed, and the formula says {expected:,}.",
            f"{len(found):,} listed, {len(set(found)):,} of them different, and the formula says {expected:,}.",
            style,
        ),
    ]


def columns(words: Sequence[str], width: int = 100) -> list[str]:
    """The words in lines, in columns of one width."""
    if not words:
        return []
    size = max(map(len, words)) + 3
    each = max(1, width // size)
    return [
        "  " + "".join(f"{word:<{size}}" for word in words[i : i + each]).rstrip()
        for i in range(0, len(words), each)
    ]


def pascal_report(rows: int, style: Style) -> list[str]:
    """The triangle from sums, the sum of each row, and the same numbers from the product."""
    triangle = counting.pascal(rows)
    size = len(f"{max(triangle[-1]):,}") + 1
    size += size % 2
    lines = [
        style.bold(
            f"Pascal's triangle, rows 0 to {rows - 1}, with the sum of each row:"
        )
    ]
    for n, row in enumerate(triangle):
        numbers = "".join(f"{value:>{size},}" for value in row)
        lines.append(
            f"{n:>3} {' ' * (size // 2 * (rows - 1 - n))}{numbers}"
            f"{' ' * (size // 2 * (rows - 1 - n))}  = {sum(row):,}"
        )
    ok = all(
        value == counting.binomial(n, k)
        for n, row in enumerate(triangle)
        for k, value in enumerate(row)
    )
    ok = ok and all(sum(row) == 2**n for n, row in enumerate(triangle))
    return [
        *lines,
        verdict(
            ok,
            "Every number is n! / (k! (n - k)!), and the row n adds up to 2^n.",
            "The triangle and the formula do not agree.",
            style,
        ),
    ]


# ---------------------------------------------------------------- recurrences

KINDS = {
    "first": ("first", recurrences.stirling_first),
    "second": ("second", recurrences.stirling_second),
}


def triangle_lines(rows: Sequence[Sequence[int]]) -> list[str]:
    """The layout of computer-organization/stirling-triangles, which the tests compare line by line.

    A column never goes down, so the last row has its widest number.
    """
    widths = [len(f"{column:,}") for column in rows[-1]]
    return [
        f"{n:>2} |" + "".join(f" {x:>{w},}" for x, w in zip(row, widths, strict=False))
        for n, row in enumerate(rows, start=1)
    ]


def stirling_report(kind: str, rows: int, style: Style) -> list[str]:
    """The triangle from the recurrence, and what it was checked against."""
    name, build = KINDS[kind]
    triangle = build(rows + 1)
    lines = [
        style.bold(f"Stirling numbers of the {name} kind: row n holds k = 1 to n"),
        *triangle_lines([row[1:] for row in triangle[1:]]),
    ]
    if kind == "second":
        ok = all(
            value == recurrences.stirling_second_closed(n, k)
            for n, row in enumerate(triangle)
            for k, value in enumerate(row)
        )
        text = "Every number is the one of the closed form."
        bell = ", ".join(f"{sum(row):,}" for row in triangle[1:])
        return [*lines, f"All the splits of n things: {bell}.", agreed(ok, text, style)]
    ok = all(
        triangle[n][k] == recurrences.stirling_first_column(n, k)
        for n in range(1, rows + 1)
        for k in range(1, min(n, 3) + 1)
    )
    ok = ok and all(sum(row) == counting.factorial(n) for n, row in enumerate(triangle))
    ok = ok and all(
        row == series.stirling_first_row(n) for n, row in enumerate(triangle)
    )
    text = "Columns 1 to 3 follow their closed forms, and the row n adds up to n!."
    return [*lines, agreed(ok, text, style)]


def agreed(ok: bool, text: str, style: Style) -> str:
    return verdict(ok, text, "The recurrence and the closed form do not agree.", style)


def recurrence_report(name: str, count: int, style: Style) -> list[str]:
    """The terms by the rule, beside the closed form."""
    one = recurrences.RECURRENCES[name]
    terms = one.terms(count)
    rows = [(n, term, one.closed(n)) for n, term in enumerate(terms)]
    return [
        style.bold(f"{one.name}: {one.counts}"),
        f"rule         {one.rule}",
        f"closed form  {one.formula}",
        "",
        *table(("n", "by the rule", "closed form"), rows, style),
        agreed(
            all(a == b for _, a, b in rows),
            f"The same in all the {count} terms.",
            style,
        ),
    ]


# ---------------------------------------------------------------- induction


def check_report(name: str, last: int, style: Style) -> list[str]:
    """Both sides for small n. The last line says what that is worth."""
    identity = induction.IDENTITIES[name]
    found = induction.check(identity, last)
    rows = [
        (one.n, one.cases, *one.sample, "yes" if one.holds else "NO") for one in found
    ]
    lines = [
        style.bold(f"{identity.name}: {identity.statement}"),
        *table(("n", "cases", "one of them", "left", "right", "equal"), rows, style),
    ]
    cases = sum(one.cases for one in found)
    if not found[-1].holds:
        n = found[-1].n
        return [
            *lines,
            style.red(
                f"It fails at n = {n}, after {n - identity.first} values of n that agree."
            ),
        ]
    proof = (
        "The proof for every n is in the note."
        if identity.true
        else "It is false, and a larger n shows it."
    )
    return [
        *lines,
        f"{cases:,} cases agree, and this proves nothing about the next one. {proof}",
    ]


# ---------------------------------------------------------------- modular arithmetic


def gcd_report(a: int, b: int, style: Style) -> list[str]:
    """Each number of Euclid's algorithm as a combination of a and b."""
    rows = modular.extended_rows(a, b)
    g, x, y = modular.extended_gcd(a, b)
    cells = [
        (row.value, "" if row.quotient is None else row.quotient, row.x, row.y)
        for row in rows
    ]
    return [
        style.bold(
            f"Euclid's algorithm for {a:,} and {b:,}: every value is x * {a:,} + y * {b:,}"
        ),
        *table(("value", "quotient", "x", "y"), cells, style),
        f"gcd({a:,}, {b:,}) = {g:,} = {x:,} * {a:,} + {y:,} * {b:,}".replace(
            "+ -", "- "
        ),
    ]


def power_report(base: int, exponent: int, n: int, style: Style) -> list[str]:
    """Square-and-multiply, one line for each bit of the exponent."""
    steps = modular.power_steps(base, exponent, n)
    rows = [
        (
            step.bit,
            "square, times the base" if step.bit else "square",
            f"{base:,}^{step.exponent:,}",
            step.result,
        )
        for step in steps
    ]
    count = modular.products(exponent)
    plain = max(0, exponent - 1)
    return [
        style.bold(
            f"{base:,}^{exponent:,} modulo {n:,}; the exponent is {exponent:b} in binary"
        ),
        *(table(("bit", "step", "is now", "value"), rows, style) if rows else []),
        (
            f"{base:,}^{exponent:,} = {modular.power(base, exponent, n):,} modulo {n:,}, "
            f"with {count:,} products and not {plain:,}."
        ),
    ]


def inverse_report(a: int, n: int, style: Style) -> list[str]:
    found = modular.inverse(a, n)
    return [
        *gcd_report(a % n, n, style),
        style.green(
            f"The inverse of {a:,} modulo {n:,} is {found:,}: {a:,} * {found:,} = {a * found:,} = "
            f"{a * found // n:,} * {n:,} + {a * found % n:,}."
        ),
    ]


# ---------------------------------------------------------------- RSA


def key_lines(key: rsa.Key) -> list[str]:
    return [
        f"1. Two primes, p = {key.p:,} and q = {key.q:,}.",
        f"2. The modulus, n = p q = {key.n:,}.",
        f"3. Its totient, (p - 1)(q - 1) = {key.totient:,}.",
        (
            f"4. The public exponent, e = {key.e:,}: gcd({key.e:,}, {key.totient:,}) = "
            f"{modular.gcd(key.e, key.totient):,}."
        ),
        (
            f"5. The private exponent, d = {key.d:,}, the inverse of e modulo the totient: e d = {key.e * key.d:,} = "
            f"{key.e * key.d // key.totient:,} * {key.totient:,} + 1."
        ),
        f"Public: n = {key.n:,}, e = {key.e:,}. Private: d = {key.d:,}, and p, q and the totient.",
    ]


def rsa_report(key: rsa.Key, message: int, style: Style) -> list[str]:
    """The key, a message and its way back, the way back in halves, and what the numbers give away."""
    c = rsa.encrypt(message, key.e, key.n)
    back = rsa.decrypt(c, key.d, key.n)
    half = rsa.decrypt_in_halves(c, key)
    dp, dq, inverse = key.halves
    direct, halves = rsa.work(key)
    return [
        style.bold("Making the key"),
        *key_lines(key),
        "",
        style.bold("A message and its way back"),
        f"{message:,}^{key.e:,} = {c:,} modulo {key.n:,}: the ciphertext.",
        f"{c:,}^{key.d:,} = {back:,} modulo {key.n:,}: the message.",
        "",
        style.bold("The same way back in halves"),
        (
            f"Modulo p: {c % key.p:,}^{dp:,} = {half.modulo_p:,} modulo {key.p:,}. "
            f"Modulo q: {c % key.q:,}^{dq:,} = {half.modulo_q:,} modulo {key.q:,}."
        ),
        (
            f"h = ({half.modulo_p:,} - {half.modulo_q:,}) * {inverse:,} = {half.h:,} modulo {key.p:,}, "
            f"and {half.modulo_q:,} + {half.h:,} * {key.q:,} = {half.message:,}."
        ),
        f"Products: {direct.products:,} and {halves.products:,}. Their cost, with b^2 for a product of b bits: "
        f"{direct.cost:,} and {halves.cost:,}, {direct.cost / halves.cost:.2f} times less."
        if halves.cost
        else "The halves need no product.",
        "",
        verdict(
            back == message == half.message,
            "The message came back, both ways.",
            "The message did not come back.",
            style,
        ),
    ]


def warning_lines(key: rsa.Key, messages: Iterable[int], style: Style) -> list[str]:
    """Why these keys protect nothing, with numbers."""
    first, second = messages
    c1, c2 = (rsa.encrypt(m, key.e, key.n) for m in (first, second))
    product = c1 * c2 % key.n
    found = rsa.broken(key.n, key.e)
    return [
        style.bold("What is missing"),
        f"The size: trial division finds {found.p:,} * {found.q:,} = {key.n:,}, and d = {found.d:,} after it.",
        f"The padding: {first:,} is {c1:,} every time, so whoever guesses the message can check the guess.",
        (
            f"And {c1:,} * {c2:,} = {product:,} modulo {key.n:,} decrypts to {first:,} * {second:,} = "
            f"{rsa.decrypt(product, key.d, key.n):,}, which nobody encrypted."
        ),
    ]
