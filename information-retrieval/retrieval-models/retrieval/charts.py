"""The precision-recall curves and the sweep of BM25 as SVG files, written without a library.

The colours follow the theme of the reader, light or dark. Each mark has a title, which a browser shows when
the pointer is over it, and the program prints the same numbers as a table.
"""

from collections.abc import Mapping, Sequence
from html import escape

from retrieval.metrics import RECALL_LEVELS

STYLE = """
  .surface { fill: #fcfcfb } .ink { fill: #0b0b0b } .muted { fill: #52514e }
  .grid { stroke: #e4e3df; stroke-width: 1 } .axis { stroke: #8a8983; stroke-width: 1 }
  text { font: 13px system-ui, sans-serif } .title { font-size: 16px; font-weight: 600 }
  .line { fill: none; stroke-width: 2; stroke-linejoin: round }
  .s1 { stroke: #2a78d6 } .s2 { stroke: #eb6834 } .s3 { stroke: #1baf7a }
  .dot { stroke: #fcfcfb; stroke-width: 2 } .d1 { fill: #2a78d6 } .d2 { fill: #eb6834 } .d3 { fill: #1baf7a }
  .best { fill: none; stroke: #0b0b0b; stroke-width: 2 }
  @media (prefers-color-scheme: dark) {
    .surface { fill: #1a1a19 } .ink { fill: #f0efec } .muted { fill: #c3c2b7 }
    .grid { stroke: #34332f } .axis { stroke: #8a8983 }
    .s1 { stroke: #3987e5 } .s2 { stroke: #d95926 } .s3 { stroke: #199e70 }
    .dot { stroke: #1a1a19 } .d1 { fill: #3987e5 } .d2 { fill: #d95926 } .d3 { fill: #199e70 }
    .best { stroke: #f0efec }
  }
"""
# One hue, from light to dark, for the cells of the sweep.
RAMP = ((222, 235, 250), (24, 79, 149))


def _svg(width: int, height: int, title: str, body: Sequence[str]) -> str:
    return "\n".join(
        [
            (
                f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" '
                f'height="{height}" role="img" aria-label="{escape(title)}">'
            ),
            f"<style>{STYLE}</style>",
            f'<rect class="surface" width="{width}" height="{height}"/>',
            f'<text class="ink title" x="24" y="32">{escape(title)}</text>',
            *body,
            "</svg>",
            "",
        ]
    )


def precision_recall(curves: Mapping[str, Sequence[float]], title: str) -> str:
    """One line per system, at most three, with a legend."""
    width, height = 720, 460
    left, top, right, bottom = 64, 96, 24, 56
    plot_w, plot_h = width - left - right, height - top - bottom

    def x(recall: float) -> float:
        return left + recall * plot_w

    def y(precision: float) -> float:
        return top + (1 - precision) * plot_h

    body = []
    for tick in range(0, 11, 2):
        value = tick / 10
        body += [
            f'<line class="grid" x1="{left}" x2="{width - right}" y1="{y(value):.1f}" y2="{y(value):.1f}"/>',
            f'<text class="muted" x="{left - 10}" y="{y(value) + 4:.1f}" text-anchor="end">{value:.1f}</text>',
            (
                f'<text class="muted" x="{x(value):.1f}" y="{height - bottom + 20}" '
                f'text-anchor="middle">{value:.1f}</text>'
            ),
        ]
    body += [
        f'<line class="axis" x1="{left}" x2="{width - right}" y1="{y(0):.1f}" y2="{y(0):.1f}"/>',
        f'<text class="muted" x="{left + plot_w / 2:.0f}" y="{height - 14}" text-anchor="middle">recall</text>',
        f'<text class="muted" x="24" y="{top - 18}">interpolated precision</text>',
    ]
    legend = 240
    for number, (name, values) in enumerate(curves.items(), 1):
        points = " ".join(
            f"{x(recall):.1f},{y(value):.1f}"
            for recall, value in zip(RECALL_LEVELS, values, strict=True)
        )
        body.append(f'<polyline class="line s{number}" points="{points}"/>')
        body += [
            f'<circle class="dot d{number}" cx="{x(recall):.1f}" cy="{y(value):.1f}" r="5">'
            f"<title>{escape(name)}: precision {value:.3f} at recall {recall:.1f}</title></circle>"
            for recall, value in zip(RECALL_LEVELS, values, strict=True)
        ]
        body += [
            f'<circle class="d{number}" cx="{legend}" cy="{top - 22}" r="5"/>',
            f'<text class="ink" x="{legend + 10}" y="{top - 18}">{escape(name)}</text>',
        ]
        legend += 40 + 8 * len(name)
    return _svg(width, height, title, body)


def heatmap(
    values: Mapping[tuple[float, float], float],
    marked: tuple[float, float],
    title: str,
) -> str:
    """A cell per pair of k1 and b, with its value written in it and a frame around the marked one."""
    k1_values = sorted({k1 for k1, _ in values})
    b_values = sorted({b for _, b in values})
    cell_w, cell_h, left, top = 72, 40, 64, 64
    width = max(left + cell_w * len(k1_values) + 24, 48 + 9 * len(title))
    height = top + cell_h * len(b_values) + 56
    low, high = min(values.values()), max(values.values())
    body = [f'<text class="muted" x="24" y="{top + 24}">b</text>']
    for row, b in enumerate(reversed(b_values)):
        middle = top + row * cell_h + cell_h / 2 + 5
        body.append(
            f'<text class="muted" x="{left - 8}" y="{middle:.0f}" text-anchor="end">{b:g}</text>'
        )
        for column, k1 in enumerate(k1_values):
            value = values[k1, b]
            share = (value - low) / (high - low) if high > low else 0.5
            red, green, blue = (
                round(a + (z - a) * share) for a, z in zip(*RAMP, strict=True)
            )
            x, y = left + column * cell_w, top + row * cell_h
            ink = "#ffffff" if share > 0.5 else "#0b0b0b"
            body += [
                (
                    f'<rect x="{x + 1}" y="{y + 1}" width="{cell_w - 2}" height="{cell_h - 2}" rx="4" '
                    f'fill="rgb({red},{green},{blue})"><title>k1 = {k1:g}, b = {b:g}: {value:.4f}</title></rect>'
                ),
                (
                    f'<text x="{x + cell_w / 2:.0f}" y="{middle:.0f}" text-anchor="middle" '
                    f'fill="{ink}">{value:.3f}</text>'
                ),
            ]
            if (k1, b) == marked:
                body.append(
                    f'<rect class="best" x="{x + 1}" y="{y + 1}" width="{cell_w - 2}" '
                    f'height="{cell_h - 2}" rx="4"/>'
                )
    body += [
        f'<text class="muted" x="{left + column * cell_w + cell_w / 2:.0f}" y="{height - 34}" '
        f'text-anchor="middle">{k1:g}</text>'
        for column, k1 in enumerate(k1_values)
    ]
    body.append(
        f'<text class="muted" x="{left + cell_w * len(k1_values) / 2:.0f}" y="{height - 12}" '
        'text-anchor="middle">k1</text>'
    )
    return _svg(width, height, title, body)
