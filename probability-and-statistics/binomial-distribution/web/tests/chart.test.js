// The numbers the page writes, and the bars of the chart.
import assert from "node:assert/strict";
import { test } from "node:test";
import { distribution } from "../build/js/binomial.js";
import { chartSvg, chartText, visibleRange } from "../build/js/chart.js";
import {
  formatPercentage,
  formatProbability,
  symbol,
  words,
} from "../build/js/report.js";

test("writes six decimals as the C and Fortran programs do, and very small values in scientific notation", () => {
  assert.equal(formatProbability(0.0729), "0.072900");
  assert.equal(formatProbability(0.593126875), "0.593127");
  assert.equal(formatProbability(9.5367431640625e-27), "9.537e-27");
  assert.equal(formatProbability(0), "0");
  assert.equal(formatProbability(1), "1");
  assert.equal(formatPercentage(0.593126875), "59.31%");
  assert.equal(formatPercentage(1e-9), "< 0.01%");
  assert.equal(formatPercentage(1 - 1e-9), "> 99.99%");
  assert.equal(formatPercentage(1), "100.00%");
  assert.equal(symbol("atMost", 13), "P(X ≤ 13)");
  assert.equal(words("below", 1), "fewer than 1 success");
});

test("marks the bars the condition adds up; those from 18 on are too small to draw", () => {
  const pmf = distribution(20, 0.42);
  const marked = (svg) => svg.match(/class="bar counted"/g)?.length ?? 0;
  assert.equal(marked(chartSvg(pmf, 13, "exactly")), 1);
  assert.equal(marked(chartSvg(pmf, 13, "atLeast")), 5);
  assert.equal(marked(chartSvg(pmf, 13, "above")), 4);
  assert.match(chartSvg(pmf, 13, "exactly"), /^<svg [^>]*role="img"/);
});

test("draws only the likely numbers of successes for a large n, but always x", () => {
  const pmf = distribution(1000, 0.5);
  const { first, last } = visibleRange(pmf, 500, 1e-4);
  assert.ok(first > 400 && last < 600, `${first}..${last}`);
  assert.equal(visibleRange(pmf, 0, 1e-4).first, 0);
  assert.equal(visibleRange(pmf, 1000, 1e-4).last, 1000);
});

test("the text chart has one line per number of successes, with # for the counted ones", () => {
  assert.deepEqual(chartText(distribution(5, 0.1), 2, "atLeast", 20), [
    "0 | -------------------- 0.590490",
    "1 | -----------          0.328050",
    "2 | ##                   0.072900",
    "3 |                      0.008100",
  ]);
});

test("the text chart adds up groups of successes when there are too many for its lines, one group from x", () => {
  const pmf = distribution(1000, 0.5);
  const lines = chartText(pmf, 500, "atLeast", 20, 30);
  assert.ok(lines.length <= 30, `${lines.length} lines`);
  const counted = lines.filter((line) => line.includes("#"));
  assert.match(counted[0], /^500-503 \| #/);
  assert.ok(lines.every((line) => !line.includes("+")));
  const exactly = chartText(pmf, 500, "exactly", 20, 30);
  assert.ok(exactly.some((line) => /^500-503 \| \+/.test(line)));
});
