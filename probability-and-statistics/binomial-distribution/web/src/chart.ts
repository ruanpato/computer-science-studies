// The distribution as a bar chart: an SVG for the page and lines of text for the demo. The bars that the
// chosen probability counts are marked.
import { counts, type Condition } from "./binomial.js";
import { formatProbability, symbol } from "./report.js";

export interface Range {
  first: number;
  last: number;
}

/**
 * The numbers of successes worth drawing: from the first to the last whose probability is at least the
 * given share of the largest one, widened to include x. For a large n the rest are too small to see.
 */
export function visibleRange(
  pmf: readonly number[],
  x: number,
  share: number,
): Range {
  const largest = Math.max(...pmf);
  const shown = pmf
    .map((term, k) => (term >= largest * share ? k : -1))
    .filter((k) => k >= 0);
  return {
    first: Math.min(shown[0], x),
    last: Math.max(shown[shown.length - 1], x),
  };
}

/** A step for the labels of the horizontal axis that leaves at most ten of them. */
function tickStep(span: number): number {
  for (const step of [1, 2, 5, 10, 20, 50, 100, 200, 500]) {
    if (span / step <= 10) {
      return step;
    }
  }
  return 1000;
}

const WIDTH = 640;
const HEIGHT = 280;
const LEFT = 56;
const RIGHT = 12;
const TOP = 16;
const BOTTOM = 40;

/** The distribution as an SVG bar chart, with the bars that the condition around x counts marked. */
export function chartSvg(
  pmf: readonly number[],
  x: number,
  condition: Condition,
): string {
  const { first, last } = visibleRange(pmf, x, 1e-4);
  const largest = Math.max(...pmf.slice(first, last + 1));
  const plotWidth = WIDTH - LEFT - RIGHT;
  const plotHeight = HEIGHT - TOP - BOTTOM;
  const band = plotWidth / (last - first + 1);
  const barWidth = Math.max(band * 0.8, 0.5);
  const xOf = (k: number): number => LEFT + (k - first) * band + band / 2;
  const yOf = (value: number): number =>
    TOP + plotHeight - (value / largest) * plotHeight;
  const round = (value: number): string => value.toFixed(2);

  const parts: string[] = [];
  for (const fraction of [0, 0.5, 1]) {
    const y = round(yOf(largest * fraction));
    parts.push(
      `<line class="grid" x1="${LEFT}" x2="${WIDTH - RIGHT}" y1="${y}" y2="${y}"/>`,
      `<text class="label" x="${LEFT - 6}" y="${y}" text-anchor="end" dominant-baseline="middle">${fraction === 0 ? "0" : (largest * fraction).toPrecision(2)}</text>`,
    );
  }
  for (let k = first; k <= last; k++) {
    const top = yOf(pmf[k]);
    const kind = counts(condition, x, k) ? "bar counted" : "bar";
    parts.push(
      `<rect class="${kind}" x="${round(xOf(k) - barWidth / 2)}" y="${round(top)}" width="${round(barWidth)}" height="${round(TOP + plotHeight - top)}"><title>${k}: ${formatProbability(pmf[k])}</title></rect>`,
    );
  }
  const step = tickStep(last - first);
  const ticks = new Set<number>([x]);
  for (let k = Math.ceil(first / step) * step; k <= last; k += step) {
    if (Math.abs(k - x) * band >= 24) {
      ticks.add(k);
    }
  }
  for (const k of [...ticks].sort((a, b) => a - b)) {
    const kind = k === x ? "label chosen" : "label";
    parts.push(
      `<text class="${kind}" x="${round(xOf(k))}" y="${HEIGHT - BOTTOM + 16}" text-anchor="middle">${k}</text>`,
    );
  }
  parts.push(
    `<text class="label" x="${LEFT + plotWidth / 2}" y="${HEIGHT - 6}" text-anchor="middle">number of successes k</text>`,
  );
  const description = `The probability of each number of successes from ${first} to ${last}; the bars of ${symbol(condition, x)} are marked.`;
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${WIDTH} ${HEIGHT}" role="img" aria-label="${description}">${parts.join("")}</svg>`;
}

/**
 * The distribution as at most maxLines lines of text, each with a bar as long as its probability allows in
 * the given width: # when the condition around x counts it, - when it does not. When there are more numbers
 * of successes than lines, each line adds up a group of them, with one group starting at x, and a group
 * the condition counts only in part gets +.
 */
export function chartText(
  pmf: readonly number[],
  x: number,
  condition: Condition,
  width: number,
  maxLines = 30,
): string[] {
  const { first, last } = visibleRange(pmf, x, 0.01);
  const size = Math.ceil((last - first + 1) / maxLines);
  const start = x - Math.ceil((x - first) / size) * size;
  const groups: { from: number; to: number; total: number; mark: string }[] =
    [];
  for (let from = start; from <= last; from += size) {
    const ks: number[] = [];
    for (
      let k = Math.max(from, first);
      k <= Math.min(from + size - 1, last);
      k++
    ) {
      ks.push(k);
    }
    const counted = ks.filter((k) => counts(condition, x, k)).length;
    groups.push({
      from: ks[0],
      to: ks[ks.length - 1],
      total: ks.reduce((sum, k) => sum + pmf[k], 0),
      mark: counted === 0 ? "-" : counted === ks.length ? "#" : "+",
    });
  }
  const largest = Math.max(...groups.map((group) => group.total));
  const label = (group: { from: number; to: number }): string =>
    group.from === group.to ? String(group.from) : `${group.from}-${group.to}`;
  const labelWidth = Math.max(...groups.map((group) => label(group).length));
  return groups.map((group) => {
    const bar = group.mark.repeat(Math.round((group.total / largest) * width));
    return `${label(group).padStart(labelWidth)} | ${bar.padEnd(width)} ${formatProbability(group.total)}`;
  });
}
