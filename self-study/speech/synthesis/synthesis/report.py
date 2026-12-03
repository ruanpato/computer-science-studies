"""The comparison as text: speed, what the recognisers understood, and the worst sentences of each voice."""

from synthesis import compare
from synthesis.siblings import evaluate, recogniser_terminal, wer

Style = recogniser_terminal.Style
percent = recogniser_terminal.percent
table = recogniser_terminal.table

NETWORK = {"gtts"}


def speed(results: dict, style: Style) -> list[str]:
    machine = results["machine"]
    rows = []
    for found in results["engines"]:
        seconds, factor = evaluate.speed(found, found["audio_seconds"])
        bad = sum(bool(problems) for problems in found["problems"])
        total = len(found["problems"])
        rows.append(
            [
                found["engine"],
                "network" if found["engine"] in NETWORK else "offline",
                str(found["threads"] or "-"),
                f"{found['load_seconds']:.2f}",
                f"{seconds:.2f}",
                f"{sum(found['audio_seconds']):.1f}",
                f"{factor:.3f}",
                f"{total - bad} of {total}",
            ]
        )
    header = ["voice", "where", "threads", "load (s)", "synthesis (s)", "speech (s)"]
    return [
        style.bold("Speed; a real-time factor below 1 is faster than the speech"),
        *table([*header, "real-time factor", "files ok"], rows),
        style.dim(
            f"{machine['processor']}, {machine['logical_processors']} logical processors, "
            f"{machine['system']}, Python {machine['python']}; each time is the median of "
            f"{min(found['repeat'] for found in results['engines'])} round(s)"
        ),
    ]


def errors(results: dict, level: str, style: Style) -> list[str]:
    """The word error rate of each recogniser on each voice, with the interval over the sentences."""
    heard = compare.recogniser_names(results)
    if not heard:
        return ["No recogniser heard the files."]
    scored = {name: compare.scores(results, name, level) for name in heard}
    words = scored[heard[0]][0].total.reference
    rows = []
    for k, found in enumerate(results["engines"]):
        row = [found["engine"]]
        for name in heard:
            low, high = evaluate.interval(scored[name][k])
            rate = percent(scored[name][k].total.rate)
            row.append(f"{rate} ({100 * low:.1f} to {100 * high:.1f})")
        rows.append(row)
    return [
        style.bold(
            f"Word error rate of each recogniser on each voice, and its 95% interval: "
            f"{len(results['references'])} sentences, {words} words, level {level}"
        ),
        *table(["voice", *heard], rows),
    ]


def worst(results: dict, level: str, count: int, style: Style) -> list[str]:
    """For each voice, what its best listener missed most."""
    lines = []
    for k, found in enumerate(results["engines"]):
        options = [
            (name, compare.scores(results, name, level)[k])
            for name in compare.recogniser_names(results)
        ]
        name, scored = min(options, key=lambda one: one[1].total.rate)
        counts = scored.counts
        wrong = [at for at in range(len(counts)) if counts[at].errors]
        lines += ["", style.bold(f"{found['engine']}, heard by {name}")]
        for at in sorted(wrong, key=lambda at: -counts[at].rate)[:count]:
            lines.append(f"sentence {at + 1}, {percent(counts[at].rate)}")
            lines += [f"  {line}" for line in wer.show(scored.steps[at])]
        if not wrong:
            lines.append("every word understood")
    return lines


def full(results: dict, level: str, style: Style) -> list[str]:
    return [*speed(results, style), "", *errors(results, level, style)]
