"""Documents whose topics are known: invented news about two subjects, and documents drawn from LDA itself."""

import datetime

import numpy as np

from newstopics.documents import Collection, Document, digest_of
from newstopics.model import Limits

SEED = 2031
SAMPLE_LIMITS = Limits(phrase_count=10, phrase_npmi=0.5, min_documents=3, max_share=0.6)
SAMPLE_SETTINGS = {"alpha_sum": 1.0, "sweeps": 200, "burn_in": 100, "lag": 10}
SAMPLE_GRID = (2, 3, 4, 5, 6)

# Who, does what, to what: a sentence takes one of each. A pair of words is a compound.
SPRING = (
    ["capybara", "lifeguard", "attendant", "pelican"],
    ["soak", "float", "splash", "doze"],
    ["hot spring", "towel", "steam", "yuzu", "rubber duck", "bath"],
)
CHEESE = (
    ["runner", "judge", "cheesemonger", "referee"],
    ["roll", "chase", "measure", "taste"],
    ["cheese wheel", "cheddar", "hill", "finish line", "trophy", "rind"],
)
COMMON = (
    ["mayor", "reporter", "crowd", "neighbour"],
    ["say", "applaud", "ask", "wait"],
    ["valley", "saturday", "brass band", "umbrella"],
)
SUBJECTS = {"hot spring": SPRING, "cheese rolling": CHEESE}


def _sentence(
    rng: np.random.Generator, parts: tuple[list[str], list[str], list[str]]
) -> list[str]:
    return [word for part in parts for word in str(rng.choice(part)).split()]


def two_subjects(
    count: int = 60, seed: int = SEED
) -> tuple[Collection, list[str | None]]:
    """The Valley Courier: invented articles as lemmas, and the subject of each.

    One article in fifteen is about both subjects, half and half, and has None. The cheese rolling is the news
    of January and February, and the hot spring that of the weeks that follow.
    """
    rng = np.random.default_rng(seed)
    documents, subjects = [], []
    start = datetime.datetime(2031, 1, 6, 9, 30)
    for i in range(count):
        when = start + datetime.timedelta(days=2 * i)
        late = i / count
        name = "hot spring" if rng.random() < 0.15 + 0.8 * late else "cheese rolling"
        both = i % 15 == 14
        text: list[str] = []
        for s in range(int(rng.integers(8, 15))):
            if rng.random() < 0.25:
                parts = COMMON
            elif both:
                parts = (SPRING, CHEESE)[s % 2]
            else:
                parts = SUBJECTS[name]
            text += _sentence(rng, parts)
        title = _sentence(rng, SUBJECTS[name])
        documents.append(
            Document(
                i + 1, when.isoformat(timespec="minutes"), (tuple(title), tuple(text))
            )
        )
        subjects.append(None if both else name)
    return Collection("valley-courier", digest_of(documents), documents), subjects


def bars(
    side: int = 5,
    documents: int = 400,
    length: int = 100,
    alpha: float = 1.0,
    seed: int = 5,
) -> tuple[np.ndarray, np.ndarray]:
    """The bars of Griffiths and Steyvers (2004): known topics and documents drawn from them.

    The words are the cells of a square, and each topic is a row or a column of it, uniform over its cells.
    Returns the topics (2 side x side^2) and the document-word counts.
    """
    rng = np.random.default_rng(seed)
    topics = np.zeros((2 * side, side, side))
    for i in range(side):
        topics[i, i, :] = 1 / side
        topics[side + i, :, i] = 1 / side
    topics = topics.reshape(2 * side, side * side)
    shares = rng.dirichlet(np.full(2 * side, alpha), size=documents)
    counts = np.stack([rng.multinomial(length, row) for row in shares @ topics])
    return topics, counts
