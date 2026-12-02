"""A scripted session: nine scenes, each one checked.

It stops with exit status 1 at the first check that fails.
"""

import io
from typing import TextIO

import numpy as np

from bayesnet import cli, exact, library, render, report, separation
from beta_binomial.beta import Beta, update
from markov.render import Style


def play(out: TextIO, style: Style) -> int:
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
        return bool(ok)

    def question(name: str) -> tuple:
        network, usual = library.load(name), library.QUESTIONS[name]
        return network, usual.query, network.evidence(usual.evidence)

    title("Five small tables instead of a big one")
    alarm, burglary, calls = question("alarm")
    say(
        "An alarm goes off for burglars and for earthquakes, and two neighbours may call when they hear it. Each variable",
        "only needs a table that says how it depends on its parents.",
    )
    show([render.describe(alarm), "", *render.structure(alarm, style)])
    joint = exact.joint_table(alarm)
    if not check(
        abs(joint.table.sum() - 1) < 1e-12,
        "the products of the tables give 32 worlds whose probabilities add up to 1",
    ):
        return 1

    title("Both neighbours call")
    show(cli.steps_report(alarm, burglary, calls, "min-fill", style))
    answer = exact.elimination(alarm, burglary, calls)
    slow = exact.enumeration(alarm, burglary, calls)
    if not check(
        np.allclose(answer.probabilities, slow.probabilities, rtol=0, atol=1e-12),
        f"enumeration says the same, with {slow.multiplications} multiplications instead of {answer.multiplications}",
    ):
        return 1

    title("Three ways of guessing")
    say(
        "The same question with 20,000 random worlds for each sampler. Both calls together are rare: 2 worlds in 1,000.",
    )
    _, verdicts = report.compare(alarm, burglary, calls, 20_000, 2026)
    states = alarm[burglary].states
    show(render.verdict_table(states, answer, verdicts, style))
    if not check(
        all(v.agrees for v in verdicts) and verdicts[2].healthy,
        f"all are within {report.LIMIT} standard errors of the exact answer, and only Gibbs had many useful worlds",
    ):
        return 1

    title("More samples, smaller errors")
    say(
        "What was the mood of Sir Pounce, the office cat, if there is coffee on the rug and the memo blames the intern?",
        "Forty runs of each sampler, as the samples grow.",
    )
    cat, mood, traces = question("cat")
    counts = (100, 300, 1000, 3000, 10_000)
    results = report.growth(cat, mood, traces, counts, 40, 2026)
    show(cli.grow_report(cat, mood, traces, results, 40, style))
    if not check(
        all(0.5 < one.measured[-1] / one.expected[-1] < 2 for one in results),
        "with 10,000 samples each error is the one that theory expects",
    ):
        return 1

    title("Learning one thing explains another away")
    say(
        "Burglars and earthquakes know nothing of each other. Once the alarm goes off, an earthquake makes a burglar less",
        "likely.",
    )
    show(cli.separated_report(alarm, burglary, "Earthquake", (), style))
    show(cli.separated_report(alarm, burglary, "Earthquake", ("Alarm",), style))
    ringing = exact.elimination(alarm, burglary, {"Alarm": 0}).probabilities[0]
    quake = exact.elimination(alarm, burglary, {"Alarm": 0, "Earthquake": 0})
    say(
        f"P(Burglary=yes | Alarm=yes) = {ringing:.4f}, and with an earthquake too it is {quake.probabilities[0]:.4f}."
    )
    if not check(
        separation.separated(alarm, burglary, "Earthquake", ())
        and not separation.separated(alarm, burglary, "Earthquake", ("Alarm",))
        and quake.probabilities[0] < ringing / 10,
        "the arrows alone say when the two are independent, and the numbers agree",
    ):
        return 1

    title("An afternoon at the prompt")
    say("The same session as 'explore cat', with the lines typed by a script.")
    typed = io.StringIO("Rug=coffee\nMemo=intern Walk=floor\nwhy Mood Mug\nquit\n")
    screen = io.StringIO()
    status = cli.explore(cat, typed, screen, style)
    show(screen.getvalue().splitlines())
    found = exact.elimination(cat, "Crash", cat.evidence({"Rug": "coffee"}))
    if not check(
        status == 0
        and "observed" in screen.getvalue()
        and found.probabilities[0] > 0.5,
        "each observation changed what is believed about everything else",
    ):
        return 1

    title("The order of elimination")
    say(
        "Everybody whispers by the coffee machine. What did the first colleague hear? The secret ties them all together,",
        "and eliminating it first needs a table with a cell for every combination of what they heard.",
    )
    show(cli.gossip_report([4, 8, 12, 16], style, timed=False))
    trials = {t.how: t for t in report.race_orders(*report.gossip_question(16))}
    if not check(
        trials["forward"].largest == 2**17 and trials["min-fill"].largest == 4,
        "with 16 colleagues the largest table has 131,072 numbers, or 4",
    ):
        return 1

    title("A sampler that cannot leave the corridor")
    say(
        "A lamp with two switches is on when they disagree. Gibbs sampling changes one switch at a time, and one switch",
        "alone would turn the lamp off, which is not what was observed.",
    )
    lamp, upstairs, light = question("lamp")
    stuck = cli.query_report(lamp, upstairs, light, ("gibbs",), 20_000, 2026, (), style)
    show(stuck)
    say("Drawing both switches together solves it:")
    both = [("Upstairs", "Downstairs")]
    show(cli.query_report(lamp, upstairs, light, ("gibbs",), 20_000, 2026, both, style))
    _, (bad,) = report.compare(lamp, upstairs, light, 20_000, 2026, ("gibbs",))
    _, (good,) = report.compare(lamp, upstairs, light, 20_000, 2026, ("gibbs",), both)
    if not check(
        not bad.healthy and good.healthy and good.agrees,
        "R-hat rejects the first run, and the second one agrees with the exact answer",
    ):
        return 1

    title("An old friend, drawn as a network")
    say(
        "Sir Pounce broke 13 mugs in 20 walks. With the Beta(4, 6) prior of the Beta-Binomial model on 200 values of the",
        "rate, the network has to find the mean of Beta(17, 13).",
    )
    network = library.proportion(200, 4, 6, 20)
    walks = {f"Walk{k:02}": int(k > 13) for k in range(1, 21)}
    rates = np.array([float(state) for state in network["Rate"].states])
    posterior = exact.elimination(network, "Rate", walks).probabilities
    mean = float(posterior @ rates)
    closed = update(Beta(4, 6), 13, 20).mean
    say(f"network {mean:.8f}, closed form {closed:.8f}")
    if not check(abs(mean - closed) < 1e-6, "both means agree to six decimal places"):
        return 1

    print(style.bold(f"All {scene} scenes passed."), file=out)
    return 0
