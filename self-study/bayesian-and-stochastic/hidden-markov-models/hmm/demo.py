"""A scripted session: six scenes with invented data, each checked against the enumeration or a known value.

It stops with exit status 1 at the first check that fails.
"""

from typing import TextIO

import numpy as np

from hmm.brute_force import enumerate_paths
from hmm.decoding import decode, path_log_probability, posterior_decoding
from hmm.inference import forward_scaled, log_likelihood, posteriors
from hmm.learning import aligned, baum_welch, best_of_restarts
from hmm.model import load_model
from hmm.render import Style


def play(out: TextIO, style: Style) -> int:
    from hmm.cli import decode_report, likelihood_report, show_trellis
    from hmm.render import history_chart, model_tables

    scene = 0

    def title(text: str) -> None:
        nonlocal scene
        scene += 1
        print(style.bold(f"== Scene {scene}. {text}"), file=out)

    def say(*texts: str) -> None:
        for text in texts:
            print(f"   {text}", file=out)
        print(file=out)

    def show(lines: list[str]) -> None:
        for line in lines:
            print(f"   {line}".rstrip(), file=out)
        print(file=out)

    def check(ok: bool, text: str) -> bool:
        paint = style.green if ok else style.red
        print(paint(f"   {'checked' if ok else 'FAILED'}: {text}"), file=out)
        print(file=out)
        return ok

    weather = load_model("weather")
    title("The office has no windows, but it has a cat")
    say(
        "Nobody sees the weather. Everybody sees Sir Pounce: he naps by the skylight, hides in a box, or",
        "shakes himself over the printer. The weather follows a Markov chain, and each day's weather picks",
        "what the cat does.",
    )
    show(model_tables(weather, style))
    rows = [weather.initial.sum(), *weather.transition.sum(1), *weather.emission.sum(1)]
    if not check(np.allclose(rows, 1), "every row is a distribution: it adds up to 1"):
        return 1

    title("Likelihood: how probable is nap, box, splash?")
    say(
        "Forward adds, at each day, every way to arrive in a state. The last row adds up to P(sequence)."
    )
    seen = weather.encode(["nap", "box", "splash"])
    show(likelihood_report(weather, seen, style))
    b = weather.likelihoods(seen)
    every = enumerate_paths(weather.initial, weather.transition, b)
    forward = forward_scaled(weather.initial, weather.transition, b)
    ok = np.isclose(np.exp(forward.log_likelihood), 0.0244) and np.isclose(
        every.likelihood, 0.0244
    )
    if not check(ok, "forward and the 8 paths, one by one, both give 0.0244"):
        return 1

    title("Decoding: the weather that best explains the cat")
    say(
        "Viterbi is forward with max in place of the sum. Each node keeps its best arrival, and the path is",
        "read backwards from the best last node. '=' and the brackets mark it.",
    )
    show_trellis(weather, seen, 0, out, style)
    print(file=out)
    best = decode(weather, seen)
    ok = list(best.path) == list(every.best_path) == [0, 1, 1]
    ok = ok and np.isclose(np.exp(best.log_probability), 0.0084)
    if not check(
        ok, "sunny, rainy, rainy, with 0.0084, is also the best of the 8 paths"
    ):
        return 1

    title("The best states are not always the best path")
    say(
        "The coffee machine goes cold, heating, ready, and never skips a stage. Behind the door one hears",
        "silence, silence, beep, beep. Choosing the likeliest stage at each moment gives a path that the",
        "machine cannot follow; Viterbi compares whole paths.",
    )
    coffee = load_model("coffee")
    heard = coffee.encode(["silence", "silence", "beep", "beep"])
    show(decode_report(coffee, heard, style))
    choice, gamma = posterior_decoding(coffee, heard)
    reference = enumerate_paths(
        coffee.initial, coffee.transition, coffee.likelihoods(heard)
    )
    ok = path_log_probability(coffee, heard, choice) == -np.inf
    ok = ok and list(decode(coffee, heard).path) == list(reference.best_path)
    ok = ok and np.allclose(gamma, reference.gamma)
    if not check(
        ok,
        "the state-by-state path has probability zero; Viterbi and the posteriors match all 81 paths",
    ):
        return 1

    title("Captain Quindim, the parrot and the loaded die")
    say(
        "The parrot swaps the dice when nobody is looking. Here the true dice are known, because the program",
        "drew the 120 rolls itself, so the guesses can be marked.",
    )
    dice = load_model("dice")
    truth, rolls = dice.sample(120, np.random.default_rng(2026))
    show(decode_report(dice, rolls, style, truth))
    gamma = posteriors(dice.initial, dice.transition, dice.likelihoods(rolls)).gamma
    ok = np.allclose(gamma.sum(axis=1), 1) and np.mean(gamma.argmax(1) == truth) > 0.6
    if not check(
        ok, "the posteriors add up to 1 at each roll, and beat a coin toss by far"
    ):
        return 1

    title("Learning: the same die, from the rolls alone")
    say(
        "Baum-Welch starts from random tables and repeats two steps: count what the current model expects, and",
        "make the counts the new model. ln P(data) never goes down. Two starts, because each may stop at",
        "another local maximum.",
    )
    rng = np.random.default_rng(2026)
    _, rolls = dice.sample(2000, rng)
    fit, fits = best_of_restarts(dice.states, dice.symbols, [rolls], 2, rng, 200, 1e-4)
    show(history_chart(fit.history, style, rows=10))
    show(model_tables(aligned(fit.model, dice), style))
    reference_value = log_likelihood(dice, rolls)
    from_truth = baum_welch(dice, [rolls], 5)
    show(
        [
            "ln P(data) of each start: "
            + ", ".join(f"{one.history[-1]:.2f}" for one in fits),
            f"ln P(data) of the true model: {reference_value:.2f}",
        ]
    )
    ok = all(
        np.diff(one.history).min() >= -1e-9 * abs(one.history[-1])
        for one in [*fits, from_truth]
    )
    ok = ok and fit.history[-1] > fit.history[0]
    if not check(
        ok, "ln P(data) never went down, in any iteration of any of the starts"
    ):
        return 1

    print(style.bold(f"All {scene} scenes passed."), file=out)
    return 0
