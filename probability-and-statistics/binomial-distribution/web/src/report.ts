// How the calculator writes its numbers and names its five probabilities, on the page and in the demo.
import type { Condition } from "./binomial.js";

/** Six decimals, as the programs in C and Fortran print; scientific notation below one in a million. */
export function formatProbability(value: number): string {
  if (value === 0 || value === 1) {
    return String(value);
  }
  return value < 1e-6 ? value.toExponential(3) : value.toFixed(6);
}

/** Two decimals of a percentage; a value above 0 that would show as 0.00% shows as "< 0.01%". */
export function formatPercentage(value: number): string {
  if (value > 0 && value < 0.00005) {
    return "< 0.01%";
  }
  if (value < 1 && value > 0.99995) {
    return "> 99.99%";
  }
  return `${(value * 100).toFixed(2)}%`;
}

const SYMBOLS: Record<Condition, string> = {
  exactly: "=",
  atMost: "≤",
  below: "<",
  atLeast: "≥",
  above: ">",
};

const WORDS: Record<Condition, string> = {
  exactly: "exactly",
  atMost: "at most",
  below: "fewer than",
  atLeast: "at least",
  above: "more than",
};

/** The probability in symbols, such as "P(X ≤ 13)". */
export function symbol(condition: Condition, x: number): string {
  return `P(X ${SYMBOLS[condition]} ${x})`;
}

/** The successes a probability counts, in words, such as "at most 13 successes". */
export function words(condition: Condition, x: number): string {
  return `${WORDS[condition]} ${x} ${x === 1 ? "success" : "successes"}`;
}
