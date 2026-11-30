// Reads lines of "n x p" and prints, for each, P(X = x), P(X <= x), P(X < x), P(X >= x) and P(X > x) as
// the module of the web version computes them, each as the shortest decimal that reads back as the same
// double. ../tests/compare.py runs it.
import { readFileSync } from "node:fs";
import { CONDITIONS, probabilities } from "../build/js/binomial.js";

for (const line of readFileSync(0, "utf8").split("\n")) {
  if (line.trim() === "") {
    continue;
  }
  const [n, x, p] = line.trim().split(/\s+/).map(Number);
  const values = probabilities(n, x, p);
  console.log(
    CONDITIONS.map((condition) => String(values[condition])).join(" "),
  );
}
