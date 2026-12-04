// The checks of the documents. Each test changes one thing in a copy of them, in memory, and says what the check finds.
import assert from "node:assert/strict";
import { test } from "node:test";
import {
  anchor,
  brokenLinks,
  checkDocuments,
  checkResults,
  codeDigest,
  logInPassword,
  readDocuments,
  readFile,
  readResults,
  renderResults,
} from "../scripts/documents.js";

/** The documents with one piece of text changed in one file. The piece has to be there. */
function changed(name, from, to) {
  return (file) => {
    const text = readFile(file);
    if (file !== name) {
      return text;
    }
    assert.ok(text.includes(from), `${name} has no "${from}"`);
    return text.replace(from, to);
  };
}

/** The documents with the same change in the two languages, so that only its meaning is wrong. */
function changedInBoth(name, from, to) {
  return (file) =>
    file.startsWith(`docs/${name}.`)
      ? changed(file, from, to)(file)
      : readFile(file);
}

const finds = (problems, pattern) =>
  assert.ok(
    problems.some((each) => pattern.test(each)),
    `${pattern} is not in: ${problems.join("\n")}`,
  );

test("The documents as they are have no problem", () => {
  assert.deepEqual(checkDocuments(), []);
  assert.deepEqual(brokenLinks(), []);
  assert.deepEqual(checkResults(), []);
});

test("A case is read with its steps, its checks and the lines that go on in the next one", () => {
  const { cases } = readDocuments("en");
  const { steps } = cases.find(({ id }) => id === "TC-01");
  assert.deepEqual(
    steps.map(({ kind }) => kind),
    [
      "open",
      "isPage",
      "follow",
      "isPage",
      "fill",
      "fill",
      "fill",
      "fill",
      "fill",
      "fill",
      "fill",
      "press",
      "isPage",
      "query",
      "answers",
    ],
  );
  assert.match(
    steps.find(({ kind }) => kind === "query").values.sql,
    /^SELECT .* FROM user WHERE user_cpf = '31415926590'$/,
  );
});

test("A requirement without a test case is found", () => {
  const read = changedInBoth("test-cases", ": FR-18.", ": FR-17.");
  finds(checkDocuments(read), /^FR-18 has no test case$/);
});

test("A requirement without a use case is found", () => {
  const read = changedInBoth("use-cases", "FR-15, FR-16.", "FR-15.");
  finds(checkDocuments(read), /^FR-16 has no use case$/);
});

test("A test case that names a requirement that does not exist is found", () => {
  const read = changedInBoth("test-cases", ": FR-18.", ": FR-18, FR-99.");
  finds(checkDocuments(read), /^TC-20 names FR-99, which does not exist$/);
});

test("A test case that names no requirement, or that checks nothing, is found", () => {
  const without = changedInBoth("test-cases", ": FR-18.", ": .");
  finds(checkDocuments(without), /^TC-20 names no requirement$/);
  const read = (file) =>
    readFile(file).replace(
      /^ {3}- (The page|Abre a página) `schedule.+\n/gm,
      "",
    );
  finds(checkDocuments(read), /^TC-16 checks nothing$/);
});

test("An identifier that is only in one language is found", () => {
  const read = changed(
    "docs/requirements.pt-BR.md",
    "### FR-18:",
    "### FR-25:",
  );
  finds(
    checkDocuments(read),
    /only in English: FR-18; only in Portuguese: FR-25/,
  );
});

test("An identifier that is used twice is found", () => {
  const read = changed("docs/use-cases.md", "### UC-07:", "### UC-05:");
  finds(checkDocuments(read), /use-cases\.md: UC-05 is there twice/);
});

test("An identifier in the wrong document is found", () => {
  const read = changed("docs/use-cases.md", "### UC-07:", "### TC-33:");
  finds(checkDocuments(read), /use-cases\.md: TC-33 does not belong here/);
});

test("A value that is not the same in the two languages is found", () => {
  const read = changed(
    "docs/test-cases.pt-BR.md",
    "Consultas fechadas: 1",
    "Consultas fechadas: 2",
  );
  finds(
    checkDocuments(read),
    /^TC-13: the steps are not the same.*fechadas: 1/,
  );
});

test("A step that the runner would not understand is found, with the sentences that there are", () => {
  const read = changed(
    "docs/test-cases.md",
    'Press the button "13".',
    "Press 13, gently.",
  );
  finds(
    checkDocuments(read),
    /TC-18: no sentence of the test cases reads "Press 13, gently\."[^]*Press the button/,
  );
});

test("A check in the place of a step is found", () => {
  const read = changed(
    "docs/test-cases.md",
    "   - The page `schedule.php` opens.",
    "2. The page `schedule.php` opens.",
  );
  finds(checkDocuments(read), /is a check, and goes under a step/);
});

test("A state that the results do not show is found, in both directions", () => {
  const better = changed(
    "docs/requirements.md",
    "- State: not met. The page does not exist.",
    "- State: met.",
  );
  finds(checkResults(better), /FR-14 says that it is met, and TC-16 fails/);
  const worse = changed(
    "docs/requirements.md",
    "- State: met.",
    "- State: not met.",
  );
  finds(
    checkResults(worse),
    /FR-01 says that it is not met, and all its cases pass/,
  );
});

test("A requirement without a state is found", () => {
  const read = changed("docs/requirements.md", "- State: met.", "- State: hm.");
  finds(checkDocuments(read), /FR-01 needs a line "- State:" with met or not/);
});

test("A case without a result is found", () => {
  const read = changed("docs/results.md", "| [TC-08]", "| [TC-80]");
  finds(checkResults(read), /results\.md: TC-08 has no result/);
});

test("Results that are not the same in the two languages are found", () => {
  const read = changed("docs/results.pt-BR.md", "| **falha** |", "| passa |");
  finds(
    checkResults(read),
    /the results are not the same in the two languages/,
  );
});

test("Results of another version of the code are found", () => {
  finds(
    checkResults(readFile, "0123456789abcdef"),
    /and the code is now 0123456789abcdef; run the cases again/,
  );
  assert.match(codeDigest(), /^[0-9a-f]{16}$/);
});

test("An old traceability table is found", () => {
  const read = changed("docs/traceability.md", "TC-08", "TC-09");
  finds(checkResults(read), /traceability\.md is not what the other documents/);
});

test("A link to a file or to a heading that is not there is found", () => {
  const file = changed("docs/use-cases.md", "(requirements.md)", "(wishes.md)");
  finds(brokenLinks(file), /use-cases\.md: wishes\.md leads to no file/);
  const heading = changed(
    "docs/requirements.md",
    "(#nfr-07-a-password",
    "(#nfr-07-the-password",
  );
  finds(brokenLinks(heading), /#nfr-07-the-password.* leads to no heading/);
});

test("The runner types the password that the test plan gives to a person", () => {
  assert.equal(logInPassword("en"), logInPassword("pt"));
  const read = changed("docs/test-plan.md", "| Log in as `x` |", "| Enter |");
  assert.throws(() => logInPassword("en", read), /does not say what to type/);
});

test("A heading gets the anchor that GitHub gives it", () => {
  assert.equal(
    anchor('TC-24: O item "Sair" do menu encerra a sessão'),
    "tc-24-o-item-sair-do-menu-encerra-a-sessão",
  );
});

test("The results that are written are the results that are read", () => {
  const documents = readDocuments("en");
  const outcomes = Object.fromEntries(
    documents.cases.map(({ id }) => [id, null]),
  );
  outcomes["TC-01"] = { step: 14, seen: "`a | b`" };
  outcomes["TC-22"] = { step: 1, seen: "" };
  const about = { date: "2026-01-02", commit: "abcdef0", digest: "0011" };
  const text = renderResults(documents, outcomes, about);
  const { passed, ...rest } = readResults("en", () => text);
  assert.deepEqual(rest, about);
  for (const { id } of documents.cases) {
    assert.equal(passed[id], outcomes[id] === null, id);
  }
  assert.match(text, /30 of 32 cases pass, and 2 fail/);
  assert.match(text, /Seen: `a \\\| b`\. \|/);
  assert.match(text, /expected: The database refuses it\. \|/);
});
