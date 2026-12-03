// The page against the toolkit in Go: ../../automata/testdata/answers.json holds what the toolkit answers for its
// sample automata, for files with mistakes and for automata, words and expressions drawn from fixed seeds. Its own
// tests keep that file up to date, and here the page has to give the same answers, down to the text of the errors.
import assert from "node:assert/strict";
import { readFileSync, readdirSync } from "node:fs";
import { test } from "node:test";
import { determinize, minimize } from "../build/js/convert.js";
import { format, parse } from "../build/js/format.js";
import { parseExpression, thompson } from "../build/js/regex.js";
import { accepts, trace } from "../build/js/run.js";

const toolkit = new URL("../../automata/", import.meta.url);
const read = (path) => readFileSync(new URL(path, toolkit), "utf8");
const answers = JSON.parse(read("testdata/answers.json"));

/** What the page says of a file or an expression, with the fields that the toolkit recorded. */
function ask(entry) {
  let automaton, kind;
  try {
    if (entry.expr === undefined) {
      ({ automaton, kind } = parse(
        entry.text ?? read(`examples/${entry.file}`),
      ));
    } else {
      automaton = thompson(parseExpression(entry.expr), [
        ...(entry.alphabet ?? ""),
      ]);
      kind = automaton.kind();
    }
  } catch (error) {
    return { error: error.message };
  }
  const answer = { kind, format: format(automaton) };
  if (entry.dfa !== undefined) {
    const dfa = determinize(automaton);
    answer.dfa = format(dfa);
    answer.min = format(minimize(automaton.kind() === "dfa" ? automaton : dfa));
  }
  if (entry.runs !== undefined) {
    answer.runs = entry.runs.map(({ word }) => ({
      word,
      trace: trace(automaton, word).map((step) => step.states),
      accepted: accepts(automaton, word),
    }));
  }
  return answer;
}

function compare(entry) {
  const want = { ...entry };
  for (const asked of ["file", "text", "expr", "alphabet"]) {
    delete want[asked];
  }
  assert.deepEqual(
    ask(entry),
    want,
    `the page and the toolkit differ on ${JSON.stringify(entry.file ?? entry.text ?? entry.expr)}`,
  );
}

test("the recorded answers have every sample, accepted and rejected words, and mistakes", () => {
  const samples = readdirSync(new URL("examples/", toolkit)).filter((name) =>
    name.endsWith(".fa"),
  );
  assert.deepEqual(
    answers.files.filter(({ file }) => file).map(({ file }) => file),
    samples.sort(),
  );
  for (const { file, runs } of answers.files.filter((entry) => entry.file)) {
    const accepted = runs.filter((run) => run.accepted).length;
    assert.ok(accepted > 0 && accepted < runs.length, file);
  }
  for (const list of [answers.files, answers.expressions]) {
    assert.ok(list.filter(({ error }) => error).length >= 40);
    assert.ok(list.filter(({ error }) => !error).length >= 40);
  }
});

test("the page reads, runs, determinises and minimises the samples as the toolkit does", () => {
  answers.files.filter(({ file }) => file).forEach(compare);
});

test("the page reads every other file as the toolkit does, and refuses it with the same message", () => {
  answers.files.filter(({ file }) => !file).forEach(compare);
});

test("the page builds the same automaton from an expression, or gives the same message", () => {
  answers.expressions.forEach(compare);
});

test("tags and lines have the limits of Go: an int of 64 bits and a line of 64 KiB", () => {
  // These two are too long to record. They were compared by hand with `fa info`.
  const tagged = (tag) => parse(`start a\naccept a\ntag a ${tag}\n`);
  const largest = 2n ** 63n - 1n;
  assert.equal(tagged(largest).automaton.tags[0], largest);
  assert.throws(
    () => tagged(largest + 1n),
    new RegExp(`^Error: line 3: the tag "${largest + 1n}" is not a number`),
  );
  const line = (bytes) => parse(`start a\n#${"x".repeat(bytes - 1)}\n`);
  assert.equal(line(65535).automaton.size, 1);
  assert.throws(() => line(65536), /^Error: bufio\.Scanner: token too long$/);
  assert.throws(
    () => parse(`start a\n#${"é".repeat(32768)}\n`),
    /token too long$/,
  );
});
