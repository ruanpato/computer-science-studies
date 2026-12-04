// A scripted session, without input: one requirement from its sentence to the browser, one that the system does not meet, and
// what the check says when someone forgets a document. It fails when a step does not show what it says.
import assert from "node:assert/strict";
import {
  checkDocuments,
  file,
  readDocuments,
  readFile,
  readResults,
} from "./documents.js";
import { Visitor, runCase } from "./visitor.js";

const colour =
  !process.argv.includes("--no-color") &&
  !process.env.NO_COLOR &&
  process.stdout.isTTY;
const bold = (text) => (colour ? `\u001b[1m${text}\u001b[0m` : text);

let count = 0;
function step(text) {
  count += 1;
  console.log(`\n${bold(`== Step ${count}. ${text}`)}`);
}

const { requirements, useCases, cases } = readDocuments("en");
const { passed, date, commit } = readResults("en");
const name = ({ id, title }) => `${id} ${title}`;

/** Follows a requirement through the documents and gives its test case. */
function trace(id) {
  const requirement = requirements.find((each) => each.id === id);
  const needs = ({ requirements: list }) => list.includes(id);
  const own = cases.filter(needs);
  console.log(`   requirement  ${name(requirement)}`);
  for (const each of useCases.filter(needs)) {
    console.log(`   use case     ${name(each)}`);
  }
  for (const each of own) {
    console.log(`   test case    ${name(each)}`);
  }
  console.log(`   state        ${requirement.met ? "met" : "not met"}`);
  return own[0];
}

function tell({ check, text }, seen) {
  const mark = check ? (seen === null ? "yes" : "NO ") : "   ";
  console.log(`   ${mark}  ${check ? "  " : ""}${text}`);
  if (seen) {
    console.log(`            there is: ${seen}`);
  }
}

const visitor = await Visitor.arrive();
try {
  step("A requirement that the system meets, from the sentence to the test.");
  const good = trace("FR-17");

  step(`The browser follows the steps of ${good.id}, as they are written.`);
  assert.equal(await runCase(visitor, good, tell), null);

  step("A requirement that the system does not meet.");
  const bad = trace("FR-13");

  step(`${bad.id} fails, and shows why the one before had to post the number.`);
  assert.notEqual(await runCase(visitor, bad, tell), null);
} finally {
  await visitor.leave();
}

step("Someone takes a test case out of one language. The check says so.");
const problems = checkDocuments((each) =>
  each === file("test-cases", "pt")
    ? readFile(each).replace(/^### TC-18[^]*?(?=^### )/m, "")
    : readFile(each),
);
console.log(`   ${problems.join("\n   ")}`);
assert.match(problems.join(), /only in English: TC-18/);

step("What the documents say about the system.");
const met = requirements.filter((each) => each.met).length;
const passing = Object.values(passed).filter(Boolean).length;
console.log(`   recorded on ${date}, with the code of the commit ${commit}`);
console.log(
  `   ${passing} of ${cases.length} test cases pass, and ${met} of ${requirements.length} requirements are met`,
);
for (const each of requirements.filter((one) => !one.met)) {
  console.log(`   not met  ${name(each)}`);
}
