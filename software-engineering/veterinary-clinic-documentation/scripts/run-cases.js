// Follows the test cases of docs/test-cases.md against the system, in Chromium, and says what came of each one.
//
//   node scripts/run-cases.js                      every case, a line for each
//   node scripts/run-cases.js TC-08 TC-18          some cases, with their steps
//   node scripts/run-cases.js --steps              every case, with its steps
//   node scripts/run-cases.js --language pt        with the sentences in Portuguese
//   node scripts/run-cases.js --expected           fail when a result is not the recorded one
//   node scripts/run-cases.js --record COMMIT      write docs/results.md and docs/results.pt-BR.md, of that version
//
// A case that fails is a finding about the system and not an error of the runner, so the exit status is 0, except with
// --expected. --no-color, the NO_COLOR variable or an output that is not a terminal turn the colours off.
import { writeFileSync } from "node:fs";
import path from "node:path";
import { parseArgs } from "node:util";
import {
  WORK,
  codeDigest,
  file,
  readDocuments,
  readFile,
  readResults,
  renderResults,
} from "./documents.js";
import { LANGUAGES } from "./phrases.js";
import { Visitor, runCase } from "./visitor.js";

function stop(message) {
  console.error(message);
  process.exit(2);
}

function readArguments() {
  try {
    return parseArgs({
      allowPositionals: true,
      options: {
        steps: { type: "boolean" },
        language: { type: "string", default: "en" },
        expected: { type: "boolean" },
        record: { type: "string" },
        "no-color": { type: "boolean" },
      },
    });
  } catch (error) {
    return stop(
      `${error.message}\nThe options are --steps, --language, --expected, --record and --no-color.`,
    );
  }
}

const { values: options, positionals: wanted } = readArguments();
const { language, expected, record } = options;
const colour =
  !options["no-color"] && !process.env.NO_COLOR && process.stdout.isTTY;
const paint = (code, text) =>
  colour ? `\u001b[${code}m${text}\u001b[0m` : text;
const PASS = paint("32", "ok  ");
const FAIL = paint("31", "FAIL");

if (!LANGUAGES.includes(language)) {
  stop(`--language takes ${LANGUAGES.join(" or ")}.`);
}
const problems = [];
const documents = readDocuments(language, problems);
if (problems.length) {
  stop(problems.join("\n"));
}
const known = documents.cases.map(({ id }) => id);
const unknown = wanted.filter((id) => !known.includes(id));
if (unknown.length) {
  stop(
    `There is no ${unknown.join(", ")}; the cases go from ${known[0]} to ${known.at(-1)}.`,
  );
}
if (
  record !== undefined &&
  (wanted.length || !/^[0-9a-f]{7,40}$/.test(record))
) {
  stop(
    "--record runs every case and takes the commit of the code, as in --record 1234abcd.",
  );
}

const cases = documents.cases.filter(
  ({ id }) => !wanted.length || wanted.includes(id),
);
const withSteps = options.steps || wanted.length > 0;

function tellStep(step, seen) {
  const mark = step.check || seen !== null ? (seen === null ? PASS : FAIL) : "";
  console.log(
    `  ${mark || "    "} ${step.check ? "  " : ""}${step.text}${seen ? `\n          there is: ${seen}` : ""}`,
  );
}

async function runAll() {
  const outcomes = {};
  const visitor = await Visitor.arrive();
  try {
    for (const each of cases) {
      if (withSteps) {
        console.log(
          `\n${paint("1", `${each.id}: ${each.title}`)} (${each.requirements.join(", ")})`,
        );
        outcomes[each.id] = await runCase(visitor, each, tellStep);
        continue;
      }
      const outcome = await runCase(visitor, each);
      outcomes[each.id] = outcome;
      console.log(`${outcome ? FAIL : PASS} ${each.id}: ${each.title}`);
      if (outcome) {
        console.log(
          `       ${each.steps[outcome.step].text}${outcome.seen ? `\n       there is: ${outcome.seen}` : ""}`,
        );
      }
    }
  } finally {
    await visitor.leave();
  }
  return outcomes;
}

/** The lines of the recorded results that are not those of this run. */
function differences(outcomes) {
  if (wanted.length) {
    const { passed } = readResults(language);
    return wanted.filter((id) => passed[id] !== (outcomes[id] === null));
  }
  // The same differences show in the two languages, so the first one that has any is enough.
  for (const each of LANGUAGES) {
    const recorded = readFile(file("results", each)).split("\n");
    const about = readResults(each);
    const now = renderResults(readDocuments(each), outcomes, about)
      .split("\n")
      .filter((line) => !recorded.includes(line));
    if (now.length) {
      return now.map((line) => `now: ${line}`);
    }
  }
  return [];
}

const outcomes = await runAll();
const failed = cases.filter(({ id }) => outcomes[id]).map(({ id }) => id);
console.log(
  `\n${cases.length - failed.length} of ${cases.length} cases pass.${failed.length ? ` These show what the system does not do: ${failed.join(", ")}.` : ""}`,
);

if (record !== undefined) {
  const date = new Date().toISOString().slice(0, 10);
  const about = { date, commit: record, digest: codeDigest() };
  for (const each of LANGUAGES) {
    const name = file("results", each);
    const text = renderResults(readDocuments(each), outcomes, about);
    writeFileSync(path.join(WORK, name), text);
    console.log(`wrote ${name}`);
  }
}
if (expected) {
  const different = differences(outcomes);
  if (different.length) {
    console.log(
      `The results are not the recorded ones. After a change that is meant, run with --record.\n${different.join("\n")}`,
    );
    process.exitCode = 1;
  } else {
    console.log("These are the recorded results.");
  }
}
