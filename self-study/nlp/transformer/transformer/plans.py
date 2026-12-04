"""The trainings of this work: one for each text and each kind of tokens."""

from collections.abc import Callable
from dataclasses import dataclass, replace
from pathlib import Path

from transformer.corpora import CORPORA, WORK
from transformer.evaluation import score, stream
from transformer.model import Config, Transformer
from transformer.storage import save
from transformer.tokens import Tokens, learn
from transformer.training import Run, Settings, fit, windows


@dataclass(frozen=True)
class Plan:
    """How one model is made. The vocabulary of the model comes from the tokens, so here its size is the one asked for."""

    corpus: str
    tokens: str
    vocabulary: int
    context: int
    width: int
    heads: int
    layers: int
    dropout: float
    settings: Settings

    @property
    def path(self) -> Path:
        return WORK / "build" / f"{self.corpus}-{self.tokens}.pt"


PLANS = {
    (plan.corpus, plan.tokens): plan
    for plan in (
        Plan("village", "subwords", 400, 64, 64, 4, 2, 0.0, Settings(800, rate=5e-3)),
        Plan("village", "characters", 0, 128, 64, 4, 2, 0.0, Settings(800, rate=5e-3)),
        Plan(
            *("machado", "subwords", 2048, 128, 192, 6, 4, 0.2),
            Settings(4000, rate=2e-3, every=200),
        ),
        Plan(
            *("machado", "characters", 0, 128, 192, 6, 4, 0.1),
            Settings(4000, rate=2e-3, every=200),
        ),
    )
}


def make(
    plan: Plan, report: Callable[[int, float, float], None] | None = None
) -> tuple[Transformer, Tokens, Run]:
    """Learn the vocabulary and train the model; the weights kept are those with the lowest loss on the validation text."""
    corpus = CORPORA[plan.corpus]()
    tokens = learn(plan.tokens, corpus.train, plan.vocabulary)
    model = Transformer(
        Config(
            tokens.size,
            plan.context,
            plan.width,
            plan.heads,
            plan.layers,
            plan.dropout,
        ),
        plan.settings.seed,
    )
    run = fit(
        model,
        windows(stream(tokens, corpus.train), plan.context, plan.settings.batch),
        plan.settings,
        lambda model: score(model, tokens, corpus.validation).loss,
        report,
    )
    return model, tokens, run


def make_and_save(
    plan: Plan, report: Callable[[int, float, float], None] | None = None
) -> tuple[Transformer, Tokens, Run]:
    made = make(plan, report)
    save(plan.path, *made)
    return made


def changed(plan: Plan, **changes: float | None) -> Plan:
    """The plan with the values that are not None, some of which belong to its settings."""
    given = {name: value for name, value in changes.items() if value is not None}
    inside = {k: v for k, v in given.items() if k in Settings.__dataclass_fields__}
    outside = {k: v for k, v in given.items() if k not in inside}
    return replace(plan, settings=replace(plan.settings, **inside), **outside)
