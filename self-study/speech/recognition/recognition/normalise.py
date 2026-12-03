"""Text normalisation: what is removed from a transcript and its reference before they are compared.

The two recognisers write differently: Vosk gives lower-case words without punctuation and spells numbers
out, and Whisper gives sentences with capitals, punctuation and digits. Compared as written, the same words
count as errors. Each level below adds one rule to the one before it:

raw        the text as it is, split at white space
plain      lower case; every character that is not a letter, a digit or a combining mark becomes a space
numbers    plain, after numbers, ordinals, percentages, money and a few units are spelled out
accents    numbers, without accents: "avó", "avô" and "avo" become one word

`numbers` is the level of the results; the others show how much of a rate is spelling. The rules are the
same for the reference and for every recogniser.
"""

import re
import unicodedata

from recognition import numbers_pt

RAW = "raw"
PLAIN = "plain"
NUMBERS = "numbers"
ACCENTS = "accents"
LEVELS = (RAW, PLAIN, NUMBERS, ACCENTS)

# 1.234.567 or 1234567, then an optional decimal part after a comma.
_NUMBER = r"(?P<whole>\d{1,3}(?:\.\d{3})+(?!\d)|\d+)(?:,(?P<fraction>\d+))?"
_MONEY = re.compile(r"(?P<sign>R\$|US\$|€)\s*" + _NUMBER)
_ORDINAL = re.compile(r"\b(?P<number>\d{1,2})\s?(?P<mark>[ºª°])(?![CF])")
_MEASURE = re.compile(_NUMBER + r"\s?(?P<unit>%|°C|km/h|km²|km|cm|mm|kg|m)(?![\w/])")
_PLAIN_NUMBER = re.compile(_NUMBER)

MONEY = {"R$": ("real", "reais"), "US$": ("dólar", "dólares"), "€": ("euro", "euros")}
UNITS = {
    "%": ("por cento", "por cento"),
    "°C": ("grau celsius", "graus celsius"),
    "km/h": ("quilômetro por hora", "quilômetros por hora"),
    "km²": ("quilômetro quadrado", "quilômetros quadrados"),
    "km": ("quilômetro", "quilômetros"),
    "cm": ("centímetro", "centímetros"),
    "mm": ("milímetro", "milímetros"),
    "kg": ("quilo", "quilos"),
    "m": ("metro", "metros"),
}

# A digit does not say its gender, so "2 galinhas" becomes "dois galinhas" while a voice says "duas". The
# feminine forms of the numbers from two on are written as the masculine ones, on both sides. The second
# spelling of 14 is also written as the first.
SAME_NUMBER = {
    "duas": "dois",
    "catorze": "quatorze",
    **{word[:-2] + "as": word for word in numbers_pt.HUNDREDS[2:]},
}


def _spoken(whole: str, fraction: str | None) -> str:
    digits = whole.replace(".", "")
    value = int(digits)
    long = value >= numbers_pt.LIMIT or (len(digits) > 1 and digits[0] == "0")
    words = numbers_pt.digits(digits) if long else numbers_pt.cardinal(value)
    if fraction is None:
        return words
    zeros = len(fraction) - len(fraction.lstrip("0"))
    rest = fraction[zeros:]
    tail = numbers_pt.digits("0" * zeros).split()
    if rest:
        small = len(rest) <= 3
        tail.append(
            numbers_pt.cardinal(int(rest)) if small else numbers_pt.digits(rest)
        )
    return f"{words} vírgula {' '.join(tail)}"


def _with_name(match: re.Match, names: tuple[str, str]) -> str:
    """The number and the name of what it counts: "1,5 m" is "um vírgula cinco metro", as below two."""
    whole, fraction = match["whole"], match["fraction"]
    singular = whole == "1" or (whole == "0" and fraction is not None)
    return f" {_spoken(whole, fraction)} {names[0 if singular else 1]} "


def _price(match: re.Match) -> str:
    """Two decimals are cents: "R$ 2,50" is "dois reais e cinquenta centavos"."""
    whole, fraction = match["whole"], match["fraction"]
    names = MONEY[match["sign"]]
    if fraction is None or len(fraction) != 2:
        return _with_name(match, names)
    text = f" {_spoken(whole, None)} {names[0 if whole == '1' else 1]} "
    cents = int(fraction)
    if cents:
        name = "centavo" if cents == 1 else "centavos"
        text += f"e {numbers_pt.cardinal(cents)} {name} "
    return text


def spell_numbers(text: str) -> str:
    """The text with the numbers written in digits spelled out."""
    text = _MONEY.sub(_price, text)
    text = _ORDINAL.sub(
        lambda m: (
            f" {numbers_pt.ordinal(int(m['number']), m['mark'] == 'ª')} "
            if int(m["number"])
            else m[0]
        ),
        text,
    )
    text = _MEASURE.sub(lambda m: _with_name(m, UNITS[m["unit"]]), text)
    return _PLAIN_NUMBER.sub(lambda m: f" {_spoken(m['whole'], m['fraction'])} ", text)


def fold(text: str) -> str:
    """The text without accents and cedillas."""
    decomposed = unicodedata.normalize("NFD", text)
    kept = "".join(c for c in decomposed if not unicodedata.combining(c))
    return unicodedata.normalize("NFC", kept)


def normalise(text: str, level: str = NUMBERS) -> str:
    """The words of the text at a level, separated by single spaces."""
    if level not in LEVELS:
        raise ValueError(f"no level {level!r}; the levels are {', '.join(LEVELS)}")
    text = unicodedata.normalize("NFC", text)
    if level == RAW:
        return " ".join(text.split())
    if level in (NUMBERS, ACCENTS):
        text = spell_numbers(text)
    text = text.lower()
    text = "".join(c if c.isalnum() or unicodedata.combining(c) else " " for c in text)
    words = text.split()
    if level in (NUMBERS, ACCENTS):
        words = [SAME_NUMBER.get(word, word) for word in words]
    text = " ".join(words)
    return fold(text) if level == ACCENTS else text
