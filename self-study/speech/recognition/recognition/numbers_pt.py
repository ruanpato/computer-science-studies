"""Whole numbers spelled out in Brazilian Portuguese: 1789 is "mil setecentos e oitenta e nove".

Inside a group of three digits, "e" joins hundreds, tens and units. Between groups, "e" comes only before
the last group that is not zero, and only when it is below 100 or a whole number of hundreds: "mil e
duzentos", but "mil duzentos e trinta".
"""

UNITS = [
    "zero",
    "um",
    "dois",
    "três",
    "quatro",
    "cinco",
    "seis",
    "sete",
    "oito",
    "nove",
    "dez",
    "onze",
    "doze",
    "treze",
    "quatorze",
    "quinze",
    "dezesseis",
    "dezessete",
    "dezoito",
    "dezenove",
]
TENS = [
    "-",
    "-",
    "vinte",
    "trinta",
    "quarenta",
    "cinquenta",
    "sessenta",
    "setenta",
    "oitenta",
    "noventa",
]
HUNDREDS = [
    "-",
    "cento",
    "duzentos",
    "trezentos",
    "quatrocentos",
    "quinhentos",
    "seiscentos",
    "setecentos",
    "oitocentos",
    "novecentos",
]
SCALES = (("", ""), ("mil", "mil"), ("milhão", "milhões"), ("bilhão", "bilhões"))
LIMIT = 1000 ** len(SCALES)

ORDINAL_UNITS = [
    "-",
    "primeiro",
    "segundo",
    "terceiro",
    "quarto",
    "quinto",
    "sexto",
    "sétimo",
    "oitavo",
    "nono",
]
ORDINAL_TENS = [
    "-",
    "décimo",
    "vigésimo",
    "trigésimo",
    "quadragésimo",
    "quinquagésimo",
    "sexagésimo",
    "septuagésimo",
    "octogésimo",
    "nonagésimo",
]


def _group(n: int) -> str:
    """A number from 1 to 999."""
    if n == 100:
        return "cem"
    parts = []
    if n >= 100:
        parts.append(HUNDREDS[n // 100])
        n %= 100
    if n >= 20:
        parts.append(TENS[n // 10])
        n %= 10
    if n:
        parts.append(UNITS[n])
    return " e ".join(parts)


def cardinal(n: int) -> str:
    if not 0 <= n < LIMIT:
        raise ValueError(f"{n} is not between 0 and {LIMIT - 1}")
    if n == 0:
        return UNITS[0]
    groups = []
    for singular, plural in SCALES:
        n, value = divmod(n, 1000)
        groups.append((value, singular, plural))
    spoken = []
    for value, singular, plural in reversed(groups):
        if value == 0:
            continue
        if singular == "mil" and value == 1:
            spoken.append("mil")
        else:
            name = singular if value == 1 else plural
            spoken.append(f"{_group(value)} {name}".rstrip())
    last = next(value for value, _, _ in groups if value)
    if len(spoken) > 1 and (last < 100 or last % 100 == 0):
        spoken[-1] = f"e {spoken[-1]}"
    return " ".join(spoken)


def ordinal(n: int, feminine: bool = False) -> str:
    """1 is "primeiro" and 23, feminine, is "vigésima terceira"; from 1 to 99."""
    if not 1 <= n <= 99:
        raise ValueError(f"{n} is not between 1 and 99")
    tens, units = divmod(n, 10)
    words = ([ORDINAL_TENS[tens]] if tens else []) + (
        [ORDINAL_UNITS[units]] if units else []
    )
    return " ".join(word[:-1] + "a" if feminine else word for word in words)


def digits(text: str) -> str:
    """Each digit on its own, for numbers too long to be read as one."""
    return " ".join(UNITS[int(character)] for character in text)
