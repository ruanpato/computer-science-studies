"""An invented text with known answers: groups of words that keep company, and animals whose young are called almost the
same.

Vila Marreca is a village of ducks. Half of the sentences are gossip about one of four subjects, and a subject has its own
words. The other half are about an animal and its age: the words around "patinho" are those of ducks (which go with
"pato" too) and those of the young (which go with every other young animal). The meaning of "patinho" is then "duck" plus
"young", which is what an analogy needs. The sentences are drawn at random from lists of words and have no grammar.
"""

import numpy as np

GROUPS = {
    "food": ("pastel", "brigadeiro", "pamonha", "pudim", "coxinha", "paçoca"),
    "music": ("sanfona", "pandeiro", "viola", "cavaquinho", "flauta", "zabumba"),
    "tools": ("martelo", "serrote", "alicate", "furadeira", "lixa", "parafuso"),
    "weather": ("chuva", "garoa", "trovoada", "geada", "neblina", "ventania"),
}
COMPANY = {
    "food": ("frita", "assa", "engorda", "recheio", "forno", "gula"),
    "music": ("afina", "toca", "desafina", "forró", "baile", "bis"),
    "tools": ("conserta", "aperta", "entorta", "oficina", "gambiarra", "dedo"),
    "weather": ("molha", "esfria", "varal", "capote", "telhado", "poça"),
}
# The animal, its young, and the words that go with both.
ANIMALS = {
    "pato": ("patinho", ("lagoa", "quaquá", "nada")),
    "gato": ("gatinho", ("janela", "miau", "arranha")),
    "sapo": ("sapinho", ("brejo", "coaxa", "mosca")),
    "coelho": ("coelhinho", ("toca-funda", "cenoura", "pula")),
    "porco": ("porquinho", ("lama", "ronca", "chiqueiro")),
    "bode": ("bodinho", ("cerca", "bale", "chifre")),
    "burro": ("burrinho", ("carroça", "empaca", "zurra")),
    "peru": ("peruzinho", ("terreiro", "gluglu", "estufa")),
}
AGES = (
    ("imposto", "reunião", "boleto", "ranzinza", "hipoteca"),
    ("mamadeira", "recreio", "soneca", "pirraça", "tabuada"),
)
FILLER = (
    "o",
    "a",
    "de",
    "na",
    "e",
    "que",
    "com",
    "do",
    "não",
    "vila",
    "hoje",
    "sempre",
)
PAIRS = [(animal, young) for animal, (young, _) in ANIMALS.items()]


def text(sentences: int = 12_000, seed: int = 7) -> list[list[str]]:
    """Sentences of nine words, the first half of them about a subject and the others about an animal, shuffled."""
    rng = np.random.default_rng(seed)

    def some(words: tuple[str, ...], number: int) -> list[str]:
        return [str(word) for word in rng.choice(words, number, replace=False)]

    written = []
    for number in range(sentences):
        if number % 2 == 0:
            subject = str(rng.choice(list(GROUPS)))
            words = some(GROUPS[subject], 2) + some(COMPANY[subject], 3)
        else:
            animal = str(rng.choice(list(ANIMALS)))
            young, kind = ANIMALS[animal]
            age = int(rng.integers(2))
            words = [(animal, young)[age], *some(kind, 2), *some(AGES[age], 2)]
        words += some(FILLER, 4)
        written.append([words[i] for i in rng.permutation(len(words))])
    return written
