"""Text pictures for the terminal, in ASCII: a waveform envelope, a spectrogram and a pitch track."""

import itertools

import numpy as np

SHADES = " .:-=+*#%@"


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


def _columns(values: np.ndarray, width: int) -> list[np.ndarray]:
    """The last axis cut into at most `width` nearly equal pieces."""
    count = values.shape[-1]
    edges = np.linspace(0, count, min(width, count) + 1).round().astype(int)
    return [values[..., start:end] for start, end in itertools.pairwise(edges)]


def waveform(samples: np.ndarray, width: int = 64, height: int = 9) -> list[str]:
    """The envelope of the signal: for each column, a bar from its lowest to its highest sample."""
    samples = np.asarray(samples, dtype=np.float64)
    peak = max(float(np.max(np.abs(samples))), 1e-12)
    pieces = _columns(samples, width)
    half = height // 2
    lows = [int(np.round(piece.min() / peak * half)) for piece in pieces]
    highs = [int(np.round(piece.max() / peak * half)) for piece in pieces]
    lines = []
    for level in range(half, -half - 1, -1):
        row = "".join(
            "#" if low <= level <= high else ("-" if level == 0 else " ")
            for low, high in zip(lows, highs, strict=True)
        )
        label = f"{level / half * peak:+.2f}" if level in (half, 0, -half) else ""
        lines.append(f"{label:>6} |{row}")
    return lines


def spectrogram(
    db: np.ndarray,
    top_hz: float,
    width: int = 64,
    height: int = 16,
    floor_db: float = 60.0,
) -> list[str]:
    """The spectrogram in shades from ' ' (floor_db below the loudest) to '@' (the loudest), low bins below.

    Each character holds the loudest value of the bins and frames it covers.
    """
    db = np.asarray(db, dtype=np.float64)
    top = db.max()
    level = np.clip((db - (top - floor_db)) / floor_db, 0.0, 1.0)
    rows = _columns(level.T, height)  # cut the bins into rows
    lines = []
    for index in range(len(rows) - 1, -1, -1):
        band = rows[index].max(axis=-1)  # one value per frame
        cells = [piece.max() for piece in _columns(band, width)]
        text = "".join(
            SHADES[min(int(c * len(SHADES)), len(SHADES) - 1)] for c in cells
        )
        if index == len(rows) - 1:
            label = f"{top_hz:>6.0f}"
        elif index in (len(rows) // 2, 0):
            label = f"{top_hz * index / len(rows):>6.0f}"
        else:
            label = ""
        lines.append(f"{label:>6} |{text}")
    return lines


def track(
    values: np.ndarray, low: float, high: float, width: int = 64, height: int = 8
) -> list[str]:
    """A line chart of values from low to high, with '.' where a value is 0 (an unvoiced frame)."""
    values = np.asarray(values, dtype=np.float64)
    cells = []
    for piece in _columns(values, width):
        voiced = piece[piece > 0]
        cells.append(float(np.median(voiced)) if voiced.size else 0.0)
    lines = []
    for row in range(height - 1, -1, -1):
        bottom = low + (high - low) * row / height
        top = low + (high - low) * (row + 1) / height
        text = "".join(
            "*"
            if bottom <= cell < top or (row == height - 1 and cell >= high)
            else ("." if cell == 0 and row == 0 else " ")
            for cell in cells
        )
        label = (
            f"{high:>6.0f}"
            if row == height - 1
            else (f"{low:>6.0f}" if row == 0 else "")
        )
        lines.append(f"{label:>6} |{text}")
    return lines
