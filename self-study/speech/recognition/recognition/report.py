"""The comparison as text: the errors, the effect of the normalisation, the speed and the worst sentences."""

import itertools

from recognition import evaluate, normalise, wer
from recognition.terminal import Style, percent, table


def errors(results: dict, level: str, style: Style) -> list[str]:
    scores = evaluate.score(results, level)
    words = scores[0].total.reference
    lines = [
        style.bold(
            f"Word error rate at level {level}: {len(results['references'])} sentences, {words} words, "
            f"{sum(results['audio_seconds']) / 60:.1f} min"
        )
    ]
    rows = []
    for scored in scores:
        c = scored.total
        low, high = evaluate.interval(scored)
        rows.append(
            [
                scored.recogniser,
                *(str(n) for n in (c.hits, c.substitutions, c.deletions, c.insertions)),
                percent(c.rate),
                f"{percent(low)} to {percent(high)}",
            ]
        )
    lines += table(
        ["recogniser", "hits", "subst.", "deleted", "inserted", "WER", "95% interval"],
        rows,
    )
    for first, second in itertools.combinations(scores, 2):
        gap, low, high = evaluate.difference(first, second)
        lines.append(
            style.dim(
                f"{first.recogniser} minus {second.recogniser}: {100 * gap:+.1f} points, "
                f"from {100 * low:+.1f} to {100 * high:+.1f}"
            )
        )
    for scored, rates in zip(scores, evaluate.rounds(results, level), strict=True):
        if len(rates) > 1:
            each = ", ".join(percent(rate) for rate in rates)
            lines.append(style.dim(f"{scored.recogniser}, WER of each round: {each}"))
    return lines


def levels(results: dict, style: Style) -> list[str]:
    """The same transcripts scored at each level."""
    scored = {level: evaluate.score(results, level) for level in normalise.LEVELS}
    rows = [
        [run["recogniser"]]
        + [percent(scored[level][k].total.rate) for level in normalise.LEVELS]
        for k, run in enumerate(results["runs"])
    ]
    return [
        style.bold("The same transcripts, with more normalisation from left to right"),
        *table(["recogniser", *normalise.LEVELS], rows),
    ]


def speed(results: dict, style: Style) -> list[str]:
    machine = results["machine"]
    rows = []
    for run in results["runs"]:
        seconds, factor = evaluate.speed(run, results["audio_seconds"])
        rows.append(
            [
                run["recogniser"],
                str(run["threads"]),
                f"{run['load_seconds']:.2f}",
                f"{seconds:.1f}",
                f"{factor:.3f}",
            ]
        )
    return [
        style.bold("Speed; a real-time factor below 1 is faster than the speech"),
        *table(
            ["recogniser", "threads", "load (s)", "recognise (s)", "real-time factor"],
            rows,
        ),
        style.dim(
            f"{machine['processor']}, {machine['logical_processors']} logical processors, "
            f"{machine['system']}, Python {machine['python']}; "
            f"each time is the median of {results['runs'][0]['repeat']} round(s)"
        ),
    ]


def worst(results: dict, level: str, count: int, style: Style) -> list[str]:
    """For each recogniser, the sentences with the highest rate and the most frequent substitutions."""
    lines = []
    for scored in evaluate.score(results, level):
        counts = scored.counts
        wrong = [k for k in range(len(counts)) if counts[k].errors]
        order = sorted(wrong, key=lambda k: -counts[k].rate)[:count]
        lines += ["", style.bold(f"{scored.recogniser}: the worst sentences")]
        for k in order:
            lines.append(f"sentence {k + 1}, {percent(counts[k].rate)}")
            lines += [f"  {line}" for line in wer.show(scored.steps[k])]
        common = [
            f"{a} -> {b} ({n})"
            for (a, b), n in scored.substitutions().most_common(count)
        ]
        lines.append(f"most frequent substitutions: {', '.join(common) or 'none'}")
    return lines


def full(results: dict, level: str, style: Style) -> list[str]:
    return [
        *errors(results, level, style),
        "",
        *levels(results, style),
        "",
        *speed(results, style),
    ]
