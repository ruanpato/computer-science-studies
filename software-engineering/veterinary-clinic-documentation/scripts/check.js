// Checks the documents: every requirement has a use case and a test case, everything that is named exists, the two languages
// say the same, the links lead somewhere, and the states are those of the recorded results.
//
//   node scripts/check.js            check
//   node scripts/check.js --write    write the traceability table again, and check
import { writeFileSync } from "node:fs";
import path from "node:path";
import {
  WORK,
  brokenLinks,
  checkDocuments,
  checkResults,
  file,
  readDocuments,
  renderTraceability,
} from "./documents.js";
import { LANGUAGES } from "./phrases.js";

if (process.argv.includes("--write")) {
  for (const language of LANGUAGES) {
    const name = file("traceability", language);
    writeFileSync(
      path.join(WORK, name),
      renderTraceability(readDocuments(language)),
    );
    console.log(`wrote ${name}`);
  }
}
const problems = [...checkDocuments(), ...brokenLinks(), ...checkResults()];
for (const problem of problems) {
  console.log(`FAILED  ${problem}`);
}
const { requirements, useCases, cases } = readDocuments("en");
const met = requirements.filter((each) => each.met).length;
console.log(
  `${requirements.length} requirements (${met} met), ${useCases.length} use cases and ${cases.length} test cases, in ${LANGUAGES.length} languages: ${problems.length ? `${problems.length} problems` : "they agree"}`,
);
process.exitCode = problems.length ? 1 : 0;
