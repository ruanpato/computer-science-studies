"""From Portuguese spelling to phones, by rules: the first half of a synthesiser that has no dictionary.

The rules follow the spelling of Brazilian Portuguese, which says most of the pronunciation: digraphs, "c" and "g"
before "e" and "i", "s" between vowels, "t" and "d" before "i", vowels closed by "m" and "n". What the spelling does
not say is guessed: "e" and "o" without an accent are closed, and "x" is the sound of "ch" apart from a few
positions.

`espeak` turns the phones of eSpeak NG into the same inventory, so that the two can be compared.
"""

import itertools
import re
from collections.abc import Sequence
from dataclasses import dataclass

from synthesis.siblings import normalise

ORAL = "aeéioóu"  # é and ó are the open vowels of "pé" and "pó"
NASAL = {"a": "ã", "e": "ẽ", "é": "ẽ", "i": "ĩ", "o": "õ", "ó": "õ", "u": "ũ"}
GLIDES = ("j", "w")
CONSONANTS = (
    *("p", "b", "t", "d", "k", "g", "tx", "dj"),
    *("f", "v", "s", "z", "x", "zh", "h"),
    *("m", "n", "nh", "l", "lh", "r"),
)
VOWELS = (*ORAL, *dict.fromkeys(NASAL.values()))
PHONES = (*VOWELS, *GLIDES, *CONSONANTS)

LETTERS = {
    "a": "a",
    "á": "a",
    "à": "a",
    "â": "a",
    "ã": "ã",
    "e": "e",
    "é": "é",
    "ê": "e",
    "i": "i",
    "í": "i",
    "y": "i",
    "o": "o",
    "ó": "ó",
    "ô": "o",
    "õ": "õ",
    "u": "u",
    "ú": "u",
    "ü": "u",
}
ACCENTS = "áéíóúâêô"
VOICED = "bdgvzmnlrj"
# Short words that lean on the next one: they have no stress, and their final vowels close.
WEAK = frozenset(
    [
        "a",
        "o",
        "as",
        "os",
        "e",
        "de",
        "do",
        "da",
        "dos",
        "das",
        "em",
        "no",
        "na",
        "nos",
        "nas",
        "que",
        "se",
        "me",
        "te",
        "lhe",
        "por",
        "com",
        "um",
        "ao",
        "aos",
        "à",
        "às",
    ]
)


@dataclass(frozen=True)
class Phone:
    symbol: str
    stressed: bool = False


@dataclass(frozen=True)
class Word:
    phones: tuple[Phone, ...]
    pause: str = ""  # the punctuation after the word, if any

    @property
    def symbols(self) -> list[str]:
        return [phone.symbol for phone in self.phones]


def _nuclei(word: str) -> list[int]:
    """The positions of the letters that are the vowel of a syllable; the others are glides or silent."""
    found: list[int] = []
    for k, letter in enumerate(word):
        if letter not in LETTERS:
            continue
        before, after = word[k - 1 : k], word[k + 1 :]
        if letter in "uü" and before in ("q", "g") and after[:1] in LETTERS and after:
            continue  # silent in "quero", and a glide in "quase" and in "água"
        previous = found and found[-1] == k - 1
        alone = re.match(r"nh|[lrzmn]($|[^aeiouáéíóúâêôãõhlr])", after)
        if letter in "iu" and previous and before != letter and not alone:
            continue  # the second half of a diphthong: "pai", "ouro"
        if letter in "oe" and before in ("ã", "õ"):
            continue  # "pão", "põe", "mãe"
        found.append(k)
    return found


def _stress(word: str, nuclei: Sequence[int]) -> int:
    """The position of the stressed vowel, by the rules that the written accents make an exception of."""
    for marks in (ACCENTS, "ãõ"):
        marked = [k for k in nuclei if word[k] in marks]
        if marked:
            return marked[-1]
    if len(nuclei) > 1 and re.search(r"[aeo]s?$|[ae]m$|ens$", word):
        return nuclei[-2]
    return nuclei[-1]


def _consonant(word: str, k: int) -> tuple[list[str], int]:
    """The phones of the consonant letters at k, and how many letters they take."""
    two, letter = word[k : k + 2], word[k]
    before, after = word[k - 1 : k], word[k + 1 : k + 2]
    soft = after != "" and after in "eéêií"
    if word[k : k + 3] == "tch":
        return ["tx"], 3
    pairs = {"ch": "x", "lh": "lh", "nh": "nh", "rr": "h", "ss": "s", "sç": "s"}
    if two in pairs:
        return [pairs[two]], 2
    if two in ("sc", "xc") and word[k + 2 : k + 3] and word[k + 2] in "eéêií":
        return ["s"], 2
    if letter in "qg" and after and after in "uü" and word[k + 2 : k + 3] in LETTERS:
        hard = "k" if letter == "q" else "g"
        if after == "u" and word[k + 2 : k + 3] and word[k + 2] in "eéêií":
            return [hard], 2
        return ([hard, "w"], 2) if word[k + 2 : k + 3] else ([hard], 1)
    if letter in "cg":
        hard, mild = ("k", "s") if letter == "c" else ("g", "zh")
        return [mild if soft else hard], 1
    if letter == "s":
        between = before in LETTERS and after in LETTERS and before and after
        return ["z" if between or (after and after in VOICED) else "s"], 1
    if letter == "z":
        return ["z" if after and (after in LETTERS or after in VOICED) else "s"], 1
    if letter == "x":
        if not after:
            return ["k", "s"], 1
        if after not in LETTERS:
            return ["s"], 1
        return ["z" if word[:k] == "e" else "x"], 1
    if letter == "r":
        return ["h" if not before or before in "nls" else "r"], 1
    if letter == "l":
        return ["l" if after in LETTERS and after else "w"], 1
    simple = {"ç": "s", "j": "zh", "h": None, "w": "w", "q": "k"}
    phone = simple.get(letter, letter)
    return ([phone] if phone in PHONES else []), 1


def word_phones(word: str) -> list[Phone]:
    """The phones of one lower-case word, with the stressed vowel marked."""
    nuclei = _nuclei(word)
    weak = word in WEAK or not nuclei
    stressed = -1 if weak else _stress(word, nuclei)
    last = nuclei[-1] if nuclei else -1
    phones: list[Phone] = []
    k = 0
    while k < len(word):
        letter = word[k]
        if letter not in LETTERS:
            symbols, taken = _consonant(word, k)
            phones += [Phone(symbol) for symbol in symbols]
            k += taken
            continue
        symbol = LETTERS[letter]
        tail = word[k + 1 :]
        if k not in nuclei:
            near = phones[-1].symbol if phones else ""
            symbol = {"e": "j", "i": "j", "o": "w", "u": "w"}.get(symbol, symbol)
            if near:
                phones.append(Phone(symbol))
            k += 1
            continue
        closes = k == last and k != stressed and tail in ("", "s")
        if closes and letter in "eo":
            symbol = "i" if letter == "e" else "u"
        nasal = re.match(r"[mn]($|s$|[^aeiouáéíóúâêôãõhmn])", tail)
        if nasal:
            symbol = NASAL.get(symbol, symbol)
        if symbol in "iĩ" and phones and phones[-1].symbol in ("t", "d"):
            phones[-1] = Phone("tx" if phones[-1].symbol == "t" else "dj")
        phones.append(Phone(symbol, k == stressed))
        if nasal:
            k += 1
            if tail in ("m", "ns") and symbol in ("ẽ", "ã"):
                phones.append(Phone("j" if symbol == "ẽ" else "w"))
        k += 1
    return phones


def transcribe(text: str) -> list[Word]:
    """The words of a text as phones, with numbers spelled out and the punctuation kept as pauses."""
    spelled = normalise.spell_numbers(text).lower()
    words: list[Word] = []
    for token in re.findall(r"[^\W\d_]+|[.,:;!?…]", spelled):
        if token[0].isalpha():
            phones = tuple(word_phones(token))
            if phones:
                words.append(Word(phones))
        elif words:
            words[-1] = Word(words[-1].phones, token)
    return _linked(words)


def _linked(words: list[Word]) -> list[Word]:
    """A final "s" is voiced by a voiced sound at the start of the next word: "mais alto" has a "z"."""
    found = list(words)
    for k, (word, after) in enumerate(itertools.pairwise(words)):
        first = after.phones[0].symbol
        voiced = first in (*VOWELS, *GLIDES, "zh", "dj") or first[0] in VOICED
        if not word.pause and word.phones[-1].symbol == "s" and voiced:
            found[k] = Word((*word.phones[:-1], Phone("z")))
    return found


# The symbols of eSpeak NG for Brazilian Portuguese that have a phone of this inventory.
_IPA = {
    "a": "a",
    "ɐ": "a",
    "e": "e",
    "ɛ": "é",
    "i": "i",
    "ɪ": "i",
    "y": "i",
    "o": "o",
    "ɔ": "ó",
    "u": "u",
    "ʊ": "u",
    "ə": "a",
    "j": "j",
    "w": "w",
    "ɡ": "g",
    "ʃ": "x",
    "ʒ": "zh",
    "x": "h",
    "ɾ": "r",
    "ʁ": "h",
    "ɲ": "nh",
    "ʎ": "lh",
    "ŋ": "n",
    **{c: c for c in "pbtdkfvszmnl"},
}


def broad(symbols: Sequence[str]) -> list[str]:
    """Glides as oral vowels, and only one of two equal vowels in a row: differences of notation, not of sound."""
    found: list[str] = []
    for symbol in symbols:
        symbol = {"j": "i", "w": "u"}.get(symbol, symbol)
        if found and found[-1] in NASAL.values():
            symbol = {"ĩ": "i", "ũ": "u"}.get(symbol, symbol)
        if not (found and found[-1] == symbol and symbol in VOWELS):
            found.append(symbol)
    return found


def espeak(symbols: Sequence[str]) -> list[list[str]]:
    """The words of a list of eSpeak NG phones in the inventory of this module, as `broad` writes them."""
    words: list[list[str]] = []
    for text in "".join(symbols).split():
        found: list[str] = []
        for c in text:
            if c == "̃" and found:
                found[-1] = NASAL.get(found[-1], found[-1])
            elif c in _IPA:
                found.append(_IPA[c])
        joined: list[str] = []
        for k, symbol in enumerate(found):
            after = found[k + 1] if k + 1 < len(found) else None
            if joined and symbol == "x" and joined[-1] == "t":
                joined[-1] = "tx"
            elif joined and symbol == "zh" and joined[-1] == "d":
                joined[-1] = "dj"
            elif joined and symbol == "n" and after not in (*VOWELS, *GLIDES):
                # A nasal consonant that closes a syllable is the nasal vowel of the other inventory.
                at = len(joined) - 1
                if joined[at] == "i" and at and joined[at - 1] in ORAL:
                    at -= 1
                joined[at] = NASAL.get(joined[at], joined[at])
            else:
                joined.append(symbol)
        if joined:
            words.append(broad(joined))
    return words
