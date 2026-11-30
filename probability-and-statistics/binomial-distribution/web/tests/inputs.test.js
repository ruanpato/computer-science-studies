// What the form accepts in its three fields, and what it says about the rest.
import assert from "node:assert/strict";
import { test } from "node:test";
import { readInputs, readProbability } from "../build/js/inputs.js";

test("accepts whole numbers with spaces around them, and p with a point, a comma or a percent sign", () => {
  assert.deepEqual(
    readInputs({ trials: " 20 ", successes: "13", probability: "0,42" }),
    { ok: true, inputs: { trials: 20, successes: 13, probability: 0.42 } },
  );
  assert.equal(readProbability("0.42"), 0.42);
  assert.equal(readProbability(".5"), 0.5);
  assert.equal(readProbability("42%"), 0.42);
  assert.equal(readProbability("12,5 %"), 0.125);
  assert.equal(readProbability("1"), 1);
  assert.equal(readProbability("0"), 0);
});

test("rejects a p outside [0, 1] or written in another way", () => {
  for (const text of [
    "",
    "1.5",
    "-0.1",
    "abc",
    "1e-3",
    "0x1",
    "101%",
    "0.4.2",
  ]) {
    assert.equal(readProbability(text), undefined, text);
  }
});

test("rejects an n outside 1 to 1000 and an x outside 0 to n, with a message for each field", () => {
  const reading = readInputs({
    trials: "1001",
    successes: "2.5",
    probability: "nan",
  });
  assert.equal(reading.ok, false);
  assert.match(reading.errors.trials, /from 1 to 1000/);
  assert.match(reading.errors.successes, /from 0 to the number of trials/);
  assert.match(reading.errors.probability, /from 0 to 1/);

  assert.deepEqual(
    readInputs({ trials: "5", successes: "6", probability: "0.5" }),
    {
      ok: false,
      errors: {
        successes:
          "Type a whole number of successes from 0 to 5, the number of trials.",
      },
    },
  );
  for (const trials of ["0", "", "-3", "2.0", "1e2"]) {
    const result = readInputs({ trials, successes: "0", probability: "0.5" });
    assert.equal(result.ok, false, trials);
  }
});
