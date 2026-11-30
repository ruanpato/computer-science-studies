// The distribution of the web version against exact arithmetic with BigInt, and its properties.
import assert from "node:assert/strict";
import { test } from "node:test";
import {
  CONDITIONS,
  MAX_TRIALS,
  distribution,
  mean,
  probabilities,
  variance,
} from "../build/js/binomial.js";

function choose(n, k) {
  let result = 1n;
  for (let i = 1n; i <= BigInt(k); i++) {
    result = (result * (BigInt(n) - BigInt(k) + i)) / i;
  }
  return result;
}

const bits = (value) => value.toString(2).length;

// numerator / denominator as a double, with 64 bits of the quotient kept before the conversion.
function ratio(numerator, denominator) {
  if (numerator === 0n) {
    return 0;
  }
  const shift = bits(denominator) - bits(numerator) + 64;
  return Number((numerator << BigInt(shift)) / denominator) * 2 ** -shift;
}

// P(X = x) for p = t / 1000, exactly: C(n, x) t^x (1000 - t)^(n - x) / 1000^n.
function exactTerm(n, x, t) {
  return ratio(
    choose(n, x) *
      BigInt(t) ** BigInt(x) *
      (1000n - BigInt(t)) ** BigInt(n - x),
    1000n ** BigInt(n),
  );
}

const relative = (got, want) =>
  want === 0 ? Math.abs(got) : Math.abs(got - want) / Math.abs(want);

test("every P(X = x) for n up to 20 matches exact arithmetic within a relative 1e-12", () => {
  for (const t of [1, 100, 250, 333, 500, 730, 999]) {
    for (let n = 1; n <= 20; n++) {
      const pmf = distribution(n, t / 1000);
      for (let x = 0; x <= n; x++) {
        const want = exactTerm(n, x, t);
        assert.ok(
          relative(pmf[x], want) <= 1e-12,
          `n=${n} x=${x} p=${t / 1000}: ${pmf[x]} against ${want}`,
        );
      }
    }
  }
});

test("for n = 1000 the logarithms keep every term within a relative 1e-10 of exact arithmetic", () => {
  for (const t of [500, 970]) {
    const pmf = distribution(MAX_TRIALS, t / 1000);
    for (let x = 0; x <= MAX_TRIALS; x += 7) {
      const want = exactTerm(MAX_TRIALS, x, t);
      if (want > 1e-300) {
        assert.ok(
          relative(pmf[x], want) <= 1e-10,
          `x=${x}: ${pmf[x]} against ${want}`,
        );
      }
    }
  }
});

test("the terms add up to 1, and the mean and the variance are n p and n p (1 - p)", () => {
  for (const n of [1, 2, 7, 20, 100, 500, 1000]) {
    for (const p of [0.01, 0.3, 0.5, 0.97]) {
      const pmf = distribution(n, p);
      const total = pmf.reduce((sum, term) => sum + term, 0);
      const first = pmf.reduce((sum, term, k) => sum + k * term, 0);
      const second = pmf.reduce((sum, term, k) => sum + k * k * term, 0);
      assert.ok(Math.abs(total - 1) < 1e-9, `n=${n} p=${p}: sum ${total}`);
      assert.ok(Math.abs(first - mean(n, p)) < 1e-6, `n=${n} p=${p}: mean`);
      assert.ok(
        Math.abs(second - first ** 2 - variance(n, p)) < 1e-6,
        `n=${n} p=${p}: variance`,
      );
    }
  }
});

test("swapping successes and failures mirrors the distribution: P(X = k; p) = P(X = n - k; 1 - p)", () => {
  const left = distribution(37, 0.2);
  const right = distribution(37, 0.8);
  left.forEach((term, k) => assert.ok(relative(term, right[37 - k]) < 1e-12));
});

test("the five probabilities pair up to 1: P(X <= x) + P(X > x) and P(X < x) + P(X >= x)", () => {
  for (const [n, x, p] of [
    [5, 2, 0.1],
    [20, 13, 0.42],
    [20, 0, 0.5],
    [20, 20, 0.5],
    [1000, 550, 0.5],
  ]) {
    const values = probabilities(n, x, p);
    assert.ok(Math.abs(values.atMost + values.above - 1) < 1e-12);
    assert.ok(Math.abs(values.below + values.atLeast - 1) < 1e-12);
    assert.ok(Math.abs(values.atMost - values.below - values.exactly) < 1e-12);
  }
});

test("p = 0 and p = 1 put all the probability on 0 and on n successes", () => {
  assert.deepEqual(distribution(4, 0), [1, 0, 0, 0, 0]);
  assert.deepEqual(distribution(4, 1), [0, 0, 0, 0, 1]);
  assert.deepEqual(probabilities(15, 7, 0), {
    exactly: 0,
    atMost: 1,
    below: 1,
    atLeast: 0,
    above: 0,
  });
  assert.equal(CONDITIONS.length, 5);
});
