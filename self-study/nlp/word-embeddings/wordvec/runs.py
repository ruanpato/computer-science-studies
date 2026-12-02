"""A run of training from the text to the saved files: the vectors in the text format of word2vec and, next to them, a
JSON file with the settings, the curve of the loss and the analogies solved along the way."""

import json
from collections.abc import Callable
from dataclasses import asdict, dataclass, field, replace
from pathlib import Path

from wordvec import village
from wordvec.corpora import BUILD, WORK, read
from wordvec.evaluation import Pair, read_relations, solve, total
from wordvec.training import Settings, Training, train
from wordvec.vectors import Vectors
from wordvec.vocabulary import Vocabulary, encode

SAMPLES = WORK / "samples"
CHECKPOINTS = 10


@dataclass(frozen=True)
class Plan:
    """What to learn from and how. The defaults for each corpus are in PLANS.

    CBOW has a rate of its own. The gradient of the mean is shared among the neighbours, so each of them takes a small
    step, and the rate of skip-gram is too low for it. On Wikipedia, 0.2 was the best of eight rates on 5 million words.
    """

    corpus: str
    words: int
    min_count: int
    settings: Settings
    cbow_rate: float

    def of(self, model: str) -> "Plan":
        """The same plan with one of the two models, at its own rate."""
        rate = self.cbow_rate if model == "cbow" else self.settings.rate
        return replace(self, settings=replace(self.settings, model=model, rate=rate))


PLANS = {
    "wikipedia": Plan("wikipedia", 20_000_000, 25, Settings(epochs=3), 0.2),
    "bosque": Plan("bosque", 0, 5, Settings(epochs=10, subsample=1e-3), 0.2),
    "village": Plan("village", 0, 1, Settings(size=30, epochs=5, subsample=1e-2), 0.05),
}


@dataclass
class Run:
    plan: Plan
    vocabulary: int
    text_words: int
    examples: int
    seconds: float
    curve: list[tuple[float, float]]
    # The share of the training done, the analogies solved, and those among the first five answers.
    analogies: list[tuple[float, float, float]] = field(default_factory=list)


def relations_of(corpus: str) -> dict[str, list[Pair]]:
    if corpus == "village":
        return {"animal and its young": village.PAIRS}
    return read_relations(SAMPLES / "analogies.txt")


def groups_of(corpus: str) -> dict[str, tuple[str, ...]]:
    if corpus == "village":
        return dict(village.GROUPS)
    groups: dict[str, tuple[str, ...]] = {}
    name = ""
    path = SAMPLES / "word-groups.txt"
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith(":"):
            name = line[1:].strip()
            groups[name] = ()
        elif line.strip() and not line.startswith("#"):
            groups[name] += tuple(line.split())
    return groups


def learn(
    plan: Plan,
    say: Callable[[str], None] = lambda _: None,
    checkpoints: int = CHECKPOINTS,
) -> tuple[Vectors, Run]:
    """Reads the text, trains and measures the analogies `checkpoints` times along the way."""
    sentences = read(plan.corpus, plan.words, say)
    vocabulary = Vocabulary.build(sentences, plan.min_count)
    text = encode(sentences, vocabulary)
    del sentences
    say(
        f"{len(text):,} words of text, {len(vocabulary):,} in the vocabulary "
        f"(seen {plan.min_count} times or more)"
    )
    relations = relations_of(plan.corpus)
    analogies: list[tuple[float, float, float]] = []

    def progress(done: float, state: Training) -> None:
        if not checkpoints or done * checkpoints < len(analogies) + 1:
            return
        score = total(solve(Vectors(vocabulary.words, state.input), relations))
        asked = max(score.asked, 1)
        analogies.append((done, score.solved / asked, score.within / asked))
        say(
            f"{done:5.0%} of the training  loss {state.curve[-1][1]:.3f}  "
            f"analogies {score.solved / asked:.1%}"
        )

    state = train(text, vocabulary, plan.settings, progress)
    run = Run(
        plan,
        len(vocabulary),
        len(text),
        state.examples,
        state.seconds,
        state.curve,
        analogies,
    )
    return Vectors(vocabulary.words, state.input), run


def default_path(corpus: str, model: str) -> Path:
    return BUILD / f"{corpus}-{model}.txt"


def save(vectors: Vectors, run: Run, path: Path) -> None:
    vectors.save(path)
    path.with_suffix(".json").write_text(
        json.dumps(asdict(run), indent=1) + "\n", encoding="utf-8", newline="\n"
    )


def load_run(path: Path) -> Run | None:
    """The JSON file next to saved vectors, or None: vectors of another program do not have it."""
    path = path.with_suffix(".json")
    if not path.is_file():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    plan = data.pop("plan")
    settings = Settings(**plan.pop("settings"))
    for name in ("curve", "analogies"):
        data[name] = [tuple(point) for point in data[name]]
    return Run(plan=Plan(settings=settings, **plan), **data)
