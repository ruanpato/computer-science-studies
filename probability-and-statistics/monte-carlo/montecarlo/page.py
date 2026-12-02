"""An interactive page about the central limit theorem: choose a source, move the size of the sample, watch the means.

The page is one HTML file without libraries. The means are drawn here, with the samplers of this work, and the page only
shows their histograms.
"""

import json
import math
from pathlib import Path

import numpy as np

from montecarlo import limit
from montecarlo.distributions import Distribution

SIZES = (1, 2, 3, 5, 10, 20, 50, 100, 200, 500)
BINS = 64


def window(one: Distribution) -> tuple[float, float]:
    """The part of the axis where single draws mostly are."""
    if not math.isfinite(one.variance):
        return -8.0, 8.0
    spread = math.sqrt(one.variance)
    low = one.mean - 3 * spread
    if one.discrete or one.name in ("exponential", "uniform"):
        low = max(low, -0.25 * spread)
    return low, one.mean + 4 * spread


def as_json(bars: limit.Bars) -> dict:
    heights = [round(float(one), 5) for one in bars.heights]
    return {"left": bars.left, "width": bars.width, "heights": heights}


def page_data(repeats: int, seed: int) -> list[dict]:
    rng = np.random.default_rng(seed)
    found = []
    for name, (one, about) in limit.SOURCES.items():
        known = math.isfinite(one.variance)
        low, high = window(one)
        steps = []
        for row in limit.study(one, SIZES, repeats, rng):
            raw = limit.density(one, row.size, row.means, low, high, BINS)
            z = None
            if known:
                error = row.expected_spread
                ends = (one.mean - 4 * error, one.mean + 4 * error)
                bars = limit.density(one, row.size, row.means, *ends, BINS)
                z = as_json(bars.in_errors(one.mean, error))
            steps.append(
                {
                    "n": row.size,
                    "raw": as_json(raw),
                    "z": z,
                    "spread": round(row.spread, 4) if known else None,
                    "expected": round(row.expected_spread, 4) if known else None,
                    "distance": round(row.distance, 4) if known else None,
                    "middle": round(limit.quartile_width(row.means), 3),
                }
            )
        mean = one.mean if known else None
        found.append(
            {"name": name, "about": about, "low": low, "high": high, "mean": mean, "steps": steps}
        )  # fmt: skip
    return found


TEMPLATE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>The central limit theorem</title>
<style>
  :root { color-scheme: light dark; --ink: #0b0b0b; --quiet: #52514e; --paper: #fcfcfb; --line: #d8d7d2; --bar: #2a78d6; --curve: #c2410c; }
  @media (prefers-color-scheme: dark) {
    :root { --ink: #f2f1ec; --quiet: #b3b1a9; --paper: #1a1a19; --line: #45443f; --bar: #5b9be8; --curve: #f0955a; }
  }
  body { margin: 0 auto; max-width: 46rem; padding: 1.5rem 1rem; background: var(--paper); color: var(--ink);
    font: 1rem/1.5 system-ui, sans-serif; }
  h1 { font-size: 1.4rem; margin: 0 0 .5rem; }
  p { margin: .5rem 0; color: var(--quiet); }
  .controls { display: grid; gap: .75rem; margin: 1rem 0; }
  label { display: flex; flex-wrap: wrap; gap: .5rem; align-items: center; }
  select { font: inherit; padding: .25rem; }
  input[type="range"] { flex: 1 1 12rem; }
  output { font-weight: 600; min-width: 5rem; }
  label.check { flex-wrap: nowrap; }
  svg { width: 100%; height: auto; display: block; }
  rect { fill: var(--bar); }
  polyline { fill: none; stroke: var(--curve); stroke-width: 2; }
  line { stroke: var(--line); }
  text { fill: var(--quiet); font-size: 16px; text-anchor: middle; }
</style>
</head>
<body>
<h1>The mean of n draws</h1>
<p id="about"></p>
<div class="controls">
  <label>Source <select id="source"></select></label>
  <label>Draws in each mean <input id="size" type="range" min="0" step="1"> <output id="shown" for="size"></output></label>
  <label class="check"><input id="scaled" type="checkbox"> Measure in standard errors from the true mean</label>
</div>
<svg id="chart" viewBox="0 0 640 320" role="img" aria-labelledby="facts"></svg>
<p id="facts" aria-live="polite"></p>
<p>Blue: the means of REPEATS samples. Orange: the normal curve of the theorem.</p>
<script>
const sources = DATA;
const get = (id) => document.getElementById(id);
const [source, size, scaled, chart] = ["source", "size", "scaled", "chart"].map(get);
sources.forEach((one, k) => source.add(new Option(one.name, k)));
size.max = sources[0].steps.length - 1;
size.value = 0;

function add(tag, attributes, text = "") {
  const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [name, value] of Object.entries(attributes)) node.setAttribute(name, value);
  node.textContent = text;
  chart.append(node);
}

function draw() {
  const one = sources[source.value];
  const step = one.steps[size.value];
  const normal = one.mean !== null;
  scaled.disabled = !normal;
  const unit = scaled.checked && normal;
  const [low, high] = unit ? [-4, 4] : [one.low, one.high];
  const bars = unit ? step.z : step.raw;
  const [mean, spread] = unit ? [0, 1] : [one.mean, step.expected];
  const curve = normal
    ? Array.from({ length: 321 }, (_, k) => {
        const x = low + ((high - low) * k) / 320;
        return Math.exp(-(((x - mean) / spread) ** 2) / 2) / (spread * Math.sqrt(2 * Math.PI));
      })
    : [];
  const top = Math.max(...bars.heights, ...curve) * 1.05;
  const across = (x) => ((x - low) / (high - low)) * 640;
  const width = Math.max(across(low + bars.width) - 1, 0.5);
  chart.replaceChildren();
  bars.heights.forEach((value, k) => {
    const tall = (value / top) * 290;
    add("rect", { x: across(bars.left + k * bars.width) + 0.5, y: 290 - tall, width, height: tall });
  });
  if (normal) {
    add("polyline", { points: curve.map((y, k) => `${k * 2},${290 - (y / top) * 290}`).join(" ") });
  }
  add("line", { x1: 0, x2: 640, y1: 290, y2: 290 });
  for (let k = 1; k < 8; k += 1) {
    add("text", { x: k * 80, y: 310 }, Number((low + ((high - low) * k) / 8).toPrecision(3)));
  }
  get("about").textContent = `One draw: ${one.about}.`;
  get("shown").textContent = `n = ${step.n}`;
  get("facts").textContent = normal
    ? `Standard deviation of the means: ${step.spread}; the theorem expects ${step.expected}. ` +
      `Largest gap to the normal distribution: ${step.distance}.`
    : `Half of the means are in a stretch ${step.middle} wide, for every n. There is no variance, and no theorem.`;
}

for (const control of [source, size, scaled]) control.addEventListener("input", draw);
draw();
</script>
</body>
</html>
"""


def write_page(folder: Path, seed: int, repeats: int = 20_000) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "limit.html"
    data = json.dumps(page_data(repeats, seed), separators=(",", ":"), allow_nan=False)
    text = TEMPLATE.replace("REPEATS", f"{repeats:,}").replace("DATA", data)
    path.write_text(text, encoding="utf-8", newline="\n")
    return path
