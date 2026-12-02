"""Tables of neighbours, of analogies and of measures as lines of text."""

from collections.abc import Iterable, Sequence

from wordvec.evaluation import Score, total

BAR = 20


class Style:
    """ANSI colours, or none with --no-color, the NO_COLOR variable or an output that is not a terminal."""

    def __init__(self, enabled: bool) -> None:
        self.enabled = enabled

    def _paint(self, code: str, text: str) -> str:
        return f"\033[{code}m{text}\033[0m" if self.enabled else text

    def bold(self, text: str) -> str:
        return self._paint("1", text)

    def green(self, text: str) -> str:
        return self._paint("32", text)

    def red(self, text: str) -> str:
        return self._paint("31", text)

    def cyan(self, text: str) -> str:
        return self._paint("36", text)

    def dim(self, text: str) -> str:
        return self._paint("2", text)


def ranking(found: Sequence[tuple[str, float]], style: Style) -> list[str]:
    """One line per word, with its cosine as a number and as a bar."""
    width = max((len(word) for word, _ in found), default=0)
    return [
        f"{place:>3}  {word:<{width}}  {cosine:6.3f}  "
        + style.cyan("█" * round(max(cosine, 0) * BAR))
        for place, (word, cosine) in enumerate(found, 1)
    ]


def percent(part: int, whole: int) -> str:
    return f"{part / whole:.1%}" if whole else "-"


def analogy_table(scores: Iterable[Score], style: Style) -> list[str]:
    scores = list(scores)
    rows = [*scores, total(scores)] if len(scores) > 1 else scores
    width = max(len(score.relation) for score in rows)
    head = f"{'relation':<{width}}{'questions':>14}{'solved':>9}{'in the top 5':>14}{'baseline':>10}"
    lines = [style.bold(head)]
    for score in rows:
        asked = f"{score.asked:,} of {score.total:,}"
        line = (
            f"{score.relation:<{width}}{asked:>14}{percent(score.solved, score.asked):>9}"
            f"{percent(score.within, score.asked):>14}{percent(score.baseline, score.asked):>10}"
        )
        lines.append(style.bold(line) if score.relation == "all" else line)
    return lines


def spark(values: Sequence[float]) -> str:
    """A line of blocks from the lowest to the highest value."""
    low, high = min(values), max(values)
    blocks = "▁▂▃▄▅▆▇█"
    return "".join(
        blocks[round((v - low) / (high - low) * 7) if high > low else 0] for v in values
    )
