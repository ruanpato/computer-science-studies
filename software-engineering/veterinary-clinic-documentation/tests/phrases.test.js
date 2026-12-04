// The sentences of the test cases: what is read from each one, and what is not a sentence.
import assert from "node:assert/strict";
import { test } from "node:test";
import { LANGUAGES, readPhrase, templates } from "../scripts/phrases.js";
import { Visitor } from "../scripts/visitor.js";

const fill = (template, value) =>
  template.replace(/\{(\w+)\}/g, (_, name) => value(name));

test("A sentence gives what to do and the values, the same in the two languages", () => {
  const expected = {
    kind: "fill",
    check: false,
    values: { field: "CPF", value: "31415926590" },
  };
  assert.deepEqual(
    readPhrase('Fill in "CPF" with `31415926590`.', "en"),
    expected,
  );
  assert.deepEqual(
    readPhrase('Preencha "CPF" com `31415926590`.', "pt"),
    expected,
  );
});

test("Every sentence is read back as itself, and not as another one that looks like it", () => {
  for (const language of LANGUAGES) {
    const kinds = templates(language).map((template) => {
      const values = {};
      const sentence = fill(template, (name) => {
        values[name] = `the ${name}`;
        return values[name];
      });
      const phrase = readPhrase(sentence, language);
      assert.deepEqual(phrase?.values, values, sentence);
      return phrase.kind;
    });
    assert.equal(new Set(kinds).size, kinds.length, language);
  }
});

test("The visitor knows how to do every sentence", () => {
  for (const template of templates("en")) {
    const { kind } = readPhrase(
      fill(template, () => "x"),
      "en",
    );
    assert.equal(typeof Visitor.prototype[kind], "function", kind);
  }
});

test("A value may have quotation marks, periods and SQL between backticks", () => {
  const sql =
    "SELECT COUNT(*) FROM report WHERE report_description LIKE '%a.%'";
  assert.equal(
    readPhrase(`Run in the database: \`${sql}\``, "en").values.sql,
    sql,
  );
  assert.equal(
    readPhrase(
      'The column "Dono" of the table shows `Gertrudes <i>Ronrom</i>, "Zé"`.',
      "en",
    ).values.values,
    'Gertrudes <i>Ronrom</i>, "Zé"',
  );
});

test("What is almost a sentence is refused", () => {
  for (const sentence of [
    "Open index.php.",
    "Open `index.php`",
    "Open `index.php`. And then wait.",
    "Please open `index.php`.",
    "Open ``.",
    "Abra `index.php`.",
    "",
  ]) {
    assert.equal(readPhrase(sentence, "en"), null, sentence);
  }
});
