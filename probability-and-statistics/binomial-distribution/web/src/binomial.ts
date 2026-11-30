// The binomial distribution: the probability of each number of successes in n independent trials, and the
// five probabilities around a number of successes x that the calculator shows.

/** The largest number of trials the calculator accepts. */
export const MAX_TRIALS = 1000;

/** Which successes a probability counts: exactly x, at most x, fewer than x, at least x or more than x. */
export type Condition = "exactly" | "atMost" | "below" | "atLeast" | "above";

export const CONDITIONS: readonly Condition[] = [
  "exactly",
  "atMost",
  "below",
  "atLeast",
  "above",
];

/** P(X = x), P(X <= x), P(X < x), P(X >= x) and P(X > x). */
export type Probabilities = Record<Condition, number>;

/** ln(k!) for k from 0 to n, as running sums of ln(i). */
export function logFactorials(n: number): number[] {
  const table = [0];
  for (let i = 1; i <= n; i++) {
    table.push(table[i - 1] + Math.log(i));
  }
  return table;
}

/**
 * P(X = k) for every k from 0 to n, with probability of success p. Each term is computed as the
 * exponential of its logarithm, ln C(n, k) + k ln p + (n - k) ln(1 - p), so that neither the binomial
 * coefficient nor the powers overflow or underflow on their own when n is large.
 */
export function distribution(n: number, p: number): number[] {
  if (p === 0 || p === 1) {
    const certain = p === 0 ? 0 : n;
    return Array.from({ length: n + 1 }, (_, k) => (k === certain ? 1 : 0));
  }
  const logFactorial = logFactorials(n);
  const logSuccess = Math.log(p);
  const logFailure = Math.log1p(-p);
  return Array.from({ length: n + 1 }, (_, k) =>
    Math.exp(
      logFactorial[n] -
        logFactorial[k] -
        logFactorial[n - k] +
        k * logSuccess +
        (n - k) * logFailure,
    ),
  );
}

/** Whether a number of successes k is counted by the condition around x. */
export function counts(condition: Condition, x: number, k: number): boolean {
  switch (condition) {
    case "exactly":
      return k === x;
    case "atMost":
      return k <= x;
    case "below":
      return k < x;
    case "atLeast":
      return k >= x;
    case "above":
      return k > x;
  }
}

/** The five probabilities around x, each the sum of the terms of the distribution it counts. */
export function probabilitiesOf(
  pmf: readonly number[],
  x: number,
): Probabilities {
  const sum = (condition: Condition): number =>
    pmf.reduce(
      (total, term, k) => (counts(condition, x, k) ? total + term : total),
      0,
    );
  return {
    exactly: pmf[x] ?? 0,
    atMost: sum("atMost"),
    below: sum("below"),
    atLeast: sum("atLeast"),
    above: sum("above"),
  };
}

/** The five probabilities around x for n trials with probability of success p. */
export function probabilities(n: number, x: number, p: number): Probabilities {
  return probabilitiesOf(distribution(n, p), x);
}

/** The mean n p of the number of successes. */
export function mean(n: number, p: number): number {
  return n * p;
}

/** The variance n p (1 - p) of the number of successes. */
export function variance(n: number, p: number): number {
  return n * p * (1 - p);
}
