// Reads the three fields of the calculator, n, x and p, from the text typed in them, and says what to type
// instead when a field cannot be used.
import { MAX_TRIALS } from "./binomial.js";

export type Field = "trials" | "successes" | "probability";

export interface Inputs {
  trials: number;
  successes: number;
  probability: number;
}

export type Reading =
  | { ok: true; inputs: Inputs }
  | { ok: false; errors: Partial<Record<Field, string>> };

const WHOLE = /^\d+$/;
// A decimal with a point or a comma, such as 0.42, 0,42 or .5, or a percentage such as 42%.
const DECIMAL = /^(\d+([.,]\d*)?|[.,]\d+)$/;
const PERCENTAGE = /^(\d+([.,]\d*)?|[.,]\d+)\s*%$/;

/** The probability written in the text, or undefined when the text is not a number in [0, 1]. */
export function readProbability(text: string): number | undefined {
  const clean = text.trim();
  let value: number;
  if (DECIMAL.test(clean)) {
    value = Number(clean.replace(",", "."));
  } else if (PERCENTAGE.test(clean)) {
    value = Number(clean.replace(",", ".").replace("%", "").trim()) / 100;
  } else {
    return undefined;
  }
  return value >= 0 && value <= 1 ? value : undefined;
}

/** The whole number written in the text, or undefined when it is not one from low to high. */
function readWhole(
  text: string,
  low: number,
  high: number,
): number | undefined {
  const clean = text.trim();
  if (!WHOLE.test(clean)) {
    return undefined;
  }
  const value = Number(clean);
  return value >= low && value <= high ? value : undefined;
}

/** The inputs written in the three fields, or a message for each field that cannot be used. */
export function readInputs(text: Record<Field, string>): Reading {
  const errors: Partial<Record<Field, string>> = {};
  const trials = readWhole(text.trials, 1, MAX_TRIALS);
  if (trials === undefined) {
    errors.trials = `Type a whole number of trials from 1 to ${MAX_TRIALS}.`;
  }
  const successes = readWhole(text.successes, 0, trials ?? MAX_TRIALS);
  if (successes === undefined) {
    errors.successes =
      trials === undefined
        ? "Type a whole number of successes, from 0 to the number of trials."
        : `Type a whole number of successes from 0 to ${trials}, the number of trials.`;
  }
  const probability = readProbability(text.probability);
  if (probability === undefined) {
    errors.probability =
      "Type a probability from 0 to 1, such as 0.42, 0,42 or 42%.";
  }
  if (
    trials === undefined ||
    successes === undefined ||
    probability === undefined
  ) {
    return { ok: false, errors };
  }
  return { ok: true, inputs: { trials, successes, probability } };
}
