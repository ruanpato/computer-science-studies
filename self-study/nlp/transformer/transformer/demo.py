"""A scripted session on the radio of Vila Marreca: seven scenes, each checked. It needs no file.

It stops with exit status 1 at the first check that fails.
"""

import math
from typing import TextIO

import numpy as np
import torch
from torch.nn import functional as F

from transformer import attention, village
from transformer.corpora import village_corpus
from transformer.evaluation import Ngrams, score
from transformer.generation import distribution, generate
from transformer.model import Transformer
from transformer.plans import PLANS, make
from transformer.render import (
    Style,
    attention_map,
    curve_lines,
    legend,
    score_table,
    strongest,
)
from transformer.tokens import Tokens, visible

ENDING = " avise"  # what comes next is the owner, written once before, some twenty tokens ago


def split(bulletin: str) -> tuple[str, str]:
    """A bulletin until the last verb, and the owner with the full stop."""
    at = bulletin.rindex(ENDING) + len(ENDING)
    return bulletin[:at], bulletin[at:]


def finishes(model: Transformer, tokens: Tokens, bulletin: str) -> bool:
    """Whether the best token at each step writes the right owner."""
    start, end = split(bulletin)
    wanted = tokens.encode(end)
    ids = [tokens.end_of_text, *tokens.encode(start)]
    return list(generate(model, ids, len(wanted), temperature=0)) == wanted


def ngram_finishes(ngrams: Ngrams, bulletin: str) -> bool:
    """The same for an n-gram model, given the right tokens before each guess."""
    names, targets = ngrams.names(bulletin), ngrams.counts.vocab.targets
    first = len(ngrams.names(split(bulletin)[0]))
    return all(
        targets[int(np.argmax(ngrams.model.distribution(names[i - 3 : i])))] == names[i]
        for i in range(first, len(names))
    )


def play(out: TextIO, style: Style) -> int:
    scene = 0

    def title(text: str) -> None:
        nonlocal scene
        scene += 1
        print(style.bold(f"== Scene {scene}. {text}"), file=out, flush=True)

    def show(*lines: str) -> None:
        for line in lines:
            print(f"   {line}".rstrip(), file=out)
        print(file=out, flush=True)

    def check(ok: bool, text: str) -> bool:
        paint = style.green if ok else style.red
        print(paint(f"   {'checked' if ok else 'FAILED'}: {text}"), file=out)
        print(file=out, flush=True)
        return ok

    title("Attention by hand")
    query = np.array([[1.0, 0.0]])
    key = np.array([[2.0, 0.0], [0.0, 2.0], [1.0, 1.0]])
    value = np.array([[10.0], [20.0], [30.0]])
    mixed, weights = attention.attention(query, key, value)
    show(
        "One question, q = (1, 0), and three places that answer with the values 10, 20 and 30:",
        "",
        f"{'place':<7}{'key':<9}{'q . k':>6}{'/ sqrt 2':>10}{'softmax':>9}",
        *(
            f"{i + 1:<7}{f'({k[0]:.0f}, {k[1]:.0f})':<9}{k @ query[0]:>6.0f}{k @ query[0] / math.sqrt(2):>10.3f}{w:>9.3f}"
            for i, (k, w) in enumerate(zip(key, weights[0], strict=True))
        ),
        "",
        f"The answer is the mean of the values with these weights: {mixed[0, 0]:.3f}.",
    )
    library = F.scaled_dot_product_attention(
        *(torch.from_numpy(x)[None] for x in (query, key, value))
    )
    if not check(
        bool(np.allclose(library[0].numpy(), mixed)),
        "scaled_dot_product_attention of PyTorch gives the same",
    ):
        return 1

    title("The radio of Vila Marreca")
    corpus = village_corpus()
    plan = PLANS["village", "subwords"]
    show(
        *corpus.train[:3],
        "",
        f"{len(village.OWNERS)} owners, {len(village.THINGS)} things, {len(village.PLACES)} places and"
        f" {len(village.WEATHERS)} kinds of weather are drawn. The end repeats the thing and the owner, which is too",
        "far back for an n-gram. Nothing else is left to chance, so the surprise of a bulletin is known:",
        f"ln({' x '.join(str(len(options)) for options in village.DRAWS)}) = {village.surprise():.3f} nats.",
    )
    heard = set(corpus.train)
    if not check(
        not heard & {*corpus.validation, *corpus.test},
        f"the {len(corpus.test)} test bulletins are not among the {len(heard):,} of the training",
    ):
        return 1

    title("Training")
    model, tokens, run = make(plan)
    found = score(model, tokens, corpus.test)
    per_bulletin = found.nats / len(corpus.test)
    show(
        f"{model.config.layers} layers of {model.config.heads} heads, width {model.config.width},"
        f" {model.parameters_count:,} parameters, {plan.settings.steps} steps in {run.seconds:.0f} s.",
        *curve_lines(run.curve, run.best, style),
        "",
        f"On the test bulletins it is surprised by {per_bulletin:.2f} nats each. The draws alone carry {village.surprise():.2f}.",
    )
    if not check(
        per_bulletin < 1.25 * village.surprise(),
        "that is less than 25% above the surprise of the draws",
    ):
        return 1

    title("Nobody looks ahead")
    ids = torch.tensor([[tokens.end_of_text, *tokens.encode(corpus.test[0])]])
    place = ids.shape[1] // 2
    other = ids.clone()
    other[0, place] = (other[0, place] + 1) % tokens.end_of_text
    with torch.inference_mode():
        change = (model(ids) - model(other))[0].abs().amax(dim=1)
    show(
        f"Token {place} of a bulletin of {ids.shape[1]} is exchanged for another. Largest change in the scores:",
        f"  positions 0 to {place - 1}: {float(change[:place].max()):.1e}",
        f"  positions {place} to {ids.shape[1] - 1}: {float(change[place:].max()):.1e}",
    )
    if not check(
        float(change[:place].max()) < 1e-4 and float(change[place:].max()) > 0.1,
        "the causal mask keeps the past as it was",
    ):
        return 1

    title("Where the model looks")
    start, end = split(corpus.test[0])
    ids = torch.tensor([[tokens.end_of_text, *tokens.encode(start)]])
    owner = len(tokens.encode(corpus.test[0][: len(end) - 2]))  # " a pata Gertrudes."
    names = [visible(tokens, token) for token in ids[0].tolist()]
    maps = model.attention_maps(ids)[:, 0].numpy()
    on_owner = maps[:, :, -1, 1 : owner + 1].sum(axis=-1)
    layer, head = np.unravel_index(int(np.argmax(on_owner)), on_owner.shape)
    show(
        f"The bulletin stops at '{start.split()[-1]}', and the owner comes next. Layer {layer + 1}, head {head + 1}:",
        "",
        *attention_map(maps[layer, head], names, names, style),
        "",
        legend(),
        f"The last position looks at {strongest(maps[layer, head], names, -1)}.",
    )
    if not check(
        float(on_owner[layer, head]) > 0.3,
        f"{on_owner[layer, head]:.0%} of what this head takes at '{start.split()[-1]}' comes from the owner",
    ):
        return 1

    title("The distance that an n-gram does not cross")
    ngrams = Ngrams(tokens, corpus.train, 4)
    ngrams.choose_discount(corpus.validation)
    name = f"{tokens.size} {tokens.kind}"
    some = corpus.test[:40]
    right = sum(finishes(model, tokens, text) for text in some)
    right_ngram = sum(ngram_finishes(ngrams, text) for text in some)
    show(
        *score_table(
            [
                ("4-gram, Kneser-Ney", name, ngrams.score(corpus.test)),
                ("transformer", name, found),
            ],
            style,
        ),
        "",
        f"Who should be told? The transformer names the owner in {right} of {len(some)} test bulletins, and the 4-gram, which",
        f"sees three tokens, in {right_ngram}. Eight owners leave {len(some) // 8} to luck.",
    )
    if not check(
        right >= 3 * len(some) // 4 and right_ngram <= len(some) // 2,
        "the transformer finds the owner, and the 4-gram guesses",
    ):
        return 1

    title("New bulletins")
    with torch.inference_mode():
        scores = model(torch.tensor([[tokens.end_of_text]]))[0, -1]
    shares = [
        (label, distribution(scores, temperature, top_k))
        for label, temperature, top_k in (
            ("temperature 1", 1.0, None),
            ("temperature 0.5", 0.5, None),
            ("top-k 1", 1.0, 1),
        )
    ]
    best = torch.topk(scores, 3).indices.tolist()
    begin = [tokens.end_of_text]
    texts = [
        [
            tokens.decode(
                list(generate(model, begin, 60, 0.8, 20, seed, cache, stop=begin[0]))
            )
            for seed in range(3)
        ]
        for cache in (True, False)
    ]
    show(
        "How the first token is drawn:",
        f"{'':<17}" + "".join(f"{visible(tokens, i)!r:>14}" for i in best),
        *(
            f"{label:<17}" + "".join(f"{float(chances[i]):>14.1%}" for i in best)
            for label, chances in shares
        ),
        "",
        *texts[0],
    )
    if not check(
        texts[0] == texts[1],
        "the cache of keys and values does not change the texts",
    ):
        return 1
    print(style.bold(f"{scene} scenes, all checked."), file=out)
    return 0
