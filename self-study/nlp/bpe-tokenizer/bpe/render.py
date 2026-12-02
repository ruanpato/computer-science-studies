"""Coloured tokens, the steps of a training and the tables, as lines of text."""

from collections.abc import Sequence

from bpe.evaluate import SizeRow, TimeRow, UnitRow
from bpe.pieces import count_pieces
from bpe.reference import Row
from bpe.storage import escape
from bpe.tokenizer import Tokenizer
from bpe.train import count_pairs, train

BACKGROUNDS = ("42", "43", "44", "45", "46")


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

    def dim(self, text: str) -> str:
        return self._paint("2", text)

    def block(self, place: int, text: str) -> str:
        return self._paint(f"30;{BACKGROUNDS[place % len(BACKGROUNDS)]}", text)


def visible(token: bytes) -> str:
    """A token on one line: the space as an open box, and what is not a printable character as \\xNN."""
    return "␣".join(escape(part) for part in token.split(b" "))


def token_line(tokens: Sequence[bytes], style: Style) -> str:
    """The tokens side by side: one colour after another, or a bar between them when there are no colours."""
    if not style.enabled:
        return "|".join(visible(token) for token in tokens)
    return "".join(style.block(i, visible(token)) for i, token in enumerate(tokens))


def show_lines(tokenizer: Tokenizer, text: str, style: Style) -> list[str]:
    ids = tokenizer.encode(text)
    words = len(text.split())
    size = len(text.encode("utf-8"))
    rate = f", {len(ids) / words:.2f} per word" if words else ""
    return [
        token_line([tokenizer.tokens[i] for i in ids], style),
        style.dim(" ".join(map(str, ids))),
        f"{len(ids)} tokens for {words} words, {len(text)} characters and {size} bytes{rate}",
    ]


def explain_lines(
    text: str, merges: int, style: Style, top: int = 5
) -> tuple[list[str], Tokenizer]:
    """The training on one short text, step by step: the pairs counted, the one merged and what is left."""
    pieces = count_pieces([text])
    learned = train(pieces, merges)
    tokenizer = Tokenizer(learned, ())

    def state(steps: int) -> list[tuple[list[int], int]]:
        cut = tokenizer.first(steps)
        return [(cut.encode_piece(piece), n) for piece, n in pieces.items()]

    def written(steps: int) -> str:
        return "   ".join(
            (f"{n} x " if n > 1 else "")
            + token_line([tokenizer.tokens[i] for i in ids], style)
            for ids, n in state(steps)
        )

    lines = [f"{'start':<10}{written(0)}"]
    for step in range(len(learned) + 1):
        pairs = count_pairs(state(step))
        ranked = sorted(pairs, key=lambda pair: (-pairs[pair], pair))
        names = [
            f"{visible(tokenizer.tokens[a])}+{visible(tokenizer.tokens[b])} {pairs[a, b]}"
            for a, b in ranked[:top]
        ]
        if step < len(learned):
            names[0] = style.green(names[0])
        more = f"   and {len(ranked) - top} more" if len(ranked) > top else ""
        lines.append(f"{'':<10}pairs: {'   '.join(names) or 'none'}{more}")
        if step == len(learned):
            break
        token = visible(tokenizer.tokens[256 + step])
        lines.append("")
        lines.append(
            style.bold(
                f"merge {step + 1:<4}{token} becomes id {256 + step}, seen {learned[step].count} times"
            )
        )
        lines.append(f"{'':<10}{written(step + 1)}")
    reason = (
        f"stops after the {merges} merges asked for"
        if len(learned) == merges
        else "stops: no pair occurs twice"
    )
    return [*lines, "", f"{'end':<10}{reason}"], tokenizer


def size_table(rows: Sequence[SizeRow], style: Style) -> list[str]:
    return [
        style.bold(
            f"{'vocabulary':>10}{'tokens':>10}{'per word':>10}{'bytes each':>12}{'whole words':>13}"
        ),
        *(
            f"{row.size:>10,}{row.tokens:>10,}{row.per_word:>10.3f}"
            f"{row.bytes_per_token:>12.2f}{row.whole_words:>13.1%}"
            for row in rows
        ),
    ]


def unit_table(rows: Sequence[UnitRow], style: Style) -> list[str]:
    return [
        style.bold(
            f"{'unit':<12}{'vocabulary':>10}{'tokens':>10}{'per word':>10}{'not in vocabulary':>19}"
        ),
        *(
            f"{row.unit:<12}{row.vocabulary:>10,}{row.tokens:>10,}{row.per_word:>10.3f}{row.unseen:>19.2%}"
            for row in rows
        ),
    ]


def reference_table(rows: Sequence[Row], style: Style) -> list[str]:
    lines = [
        style.bold(
            f"{'':<38}{'':>7}{'ties in the order of the library':>34}{'ties in the own order':>34}"
        ),
        style.bold(
            f"{'learned from':<38}{'merges':>7}{'merges and test tokens':>34}{'merges shared':>16}{'test tokens':>18}"
        ),
    ]
    for row in rows:
        same = f"{'all equal' if row.same_order else 'DIFFERENT':>34}"
        tokens = f"{row.own_tokens:,} / {row.library_tokens:,}"
        lines.append(
            f"{row.text:<38}{row.merges:>7,}"
            + (style.green(same) if row.same_order else style.red(same))
            + f"{row.shared:>16,}{tokens:>18}"
        )
    return lines


def time_table(rows: Sequence[TimeRow], size: int, few: int, style: Style) -> list[str]:
    return [
        style.bold(
            f"{'':>7}{'':>11}{'different':>11}{f'{few} merges':>13}{f'{few} merges':>13}"
            f"{f'{size:,} ids':>13}{'encoding':>11}{'encoded':>11}"
        ),
        style.bold(
            f"{'texts':>7}{'bytes':>11}{'pieces':>11}{'recounting':>13}{'updating':>13}"
            f"{'updating':>13}{'':>11}{'per second':>11}"
        ),
        *(
            f"{row.texts:>7,}{row.size:>11,}{row.pieces:>11,}{row.naive:>11.2f} s"
            f"{row.incremental:>11.2f} s{row.full:>11.2f} s{row.encode:>9.2f} s"
            f"{row.size / row.encode / 1e6:>8.2f} MB"
            for row in rows
        ),
    ]
