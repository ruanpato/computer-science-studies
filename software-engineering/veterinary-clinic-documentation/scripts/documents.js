// Reads the requirements, the use cases, the test cases and the results from the Markdown files, checks them against each
// other and between the two languages, and writes the two documents that come from the others: the traceability table and the
// results.
import { createHash } from "node:crypto";
import { existsSync, readFileSync, readdirSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { LANGUAGES, readPhrase, templates } from "./phrases.js";

export const WORK = fileURLToPath(new URL("..", import.meta.url));
export const CLINIC = path.join(WORK, "..", "veterinary-clinic");
const SUFFIX = { en: "", pt: ".pt-BR" };

const WORDS = {
  en: {
    requirements: "Requirements",
    state: "State",
    states: { met: true, "not met": false },
    results: { pass: true, fail: false },
  },
  pt: {
    requirements: "Requisitos",
    state: "Situação",
    states: { atendido: true, "não atendido": false },
    results: { passa: true, falha: false },
  },
};

export const file = (name, language) => `docs/${name}${SUFFIX[language]}.md`;
/** Reads a file of the work; the tests give another function, with texts that are wrong on purpose. */
export const readFile = (name) => readFileSync(path.join(WORK, name), "utf8");

/** The sections "### ID: title" of a document, each with its lines. */
function sections(text, prefix, problems, name) {
  const found = [];
  for (const line of text.split("\n")) {
    const heading = /^### ((?:N?FR|UC|TC)-\d\d): (.+)$/.exec(line);
    if (heading) {
      if (!heading[1].replace(/^N/, "").startsWith(prefix)) {
        problems.push(`${name}: ${heading[1]} does not belong here`);
      }
      found.push({ id: heading[1], title: heading[2], lines: [] });
    } else if (/^#{1,3} /.test(line)) {
      found.push({ lines: [] });
    } else {
      found.at(-1)?.lines.push(line);
    }
  }
  const named = found.filter(({ id }) => id);
  const ids = named.map(({ id }) => id);
  for (const id of ids.filter((each, index) => ids.indexOf(each) !== index)) {
    problems.push(`${name}: ${id} is there twice`);
  }
  return named;
}

const idsOf = (lines, label) => {
  const text = lines.join(" ").replace(/\s+/g, " ");
  const found = new RegExp(`- ${label}: ((?:(?:N?FR-\\d\\d)(?:, )?)+)\\.`).exec(
    text,
  );
  return found ? found[1].split(", ") : [];
};

/** The numbered steps of a case and the checks under them, in order. A long line may go on in the next one. */
function steps(section, language, problems, name) {
  const items = [];
  for (const line of section.lines) {
    const item = /^(\d+\.| {3,4}-) (.+)$/.exec(line);
    if (item) {
      items.push({ check: line.startsWith(" "), text: item[2] });
    } else if (/^ {3,}\S/.test(line) && items.length) {
      items.at(-1).text += ` ${line.trim()}`;
    }
  }
  return items.flatMap(({ check, text }) => {
    const step = readPhrase(text, language);
    if (!step) {
      problems.push(
        `${name}, ${section.id}: no sentence of the test cases reads "${text}"; they are:\n  ${templates(language).join("\n  ")}`,
      );
      return [];
    }
    if (step.check !== check) {
      problems.push(
        `${name}, ${section.id}: "${text}" is ${step.check ? "a check, and goes under a step" : "a step, and has a number"}`,
      );
    }
    return [{ ...step, text }];
  });
}

/** The documents of one language. What cannot be read goes to problems. */
export function readDocuments(language, problems = [], read = readFile) {
  const words = WORDS[language];
  const part = (name, prefix) => {
    const where = file(name, language);
    return sections(read(where), prefix, problems, where).map((each) => ({
      ...each,
      where,
    }));
  };
  const requirements = part("requirements", "FR").map((each) => {
    const found = new RegExp(`^- ${words.state}: ([^.]+)\\.`, "m").exec(
      each.lines.join("\n"),
    );
    if (!found || !(found[1] in words.states)) {
      problems.push(
        `${each.where}: ${each.id} needs a line "- ${words.state}:" with ${Object.keys(words.states).join(" or ")}`,
      );
    }
    return { id: each.id, title: each.title, met: words.states[found?.[1]] };
  });
  const useCases = part("use-cases", "UC").map((each) => ({
    id: each.id,
    title: each.title,
    requirements: idsOf(each.lines, words.requirements),
  }));
  const cases = part("test-cases", "TC").map((each) => ({
    id: each.id,
    title: each.title,
    requirements: idsOf(each.lines, words.requirements),
    steps: steps(each, language, problems, each.where),
  }));
  return { language, requirements, useCases, cases };
}

/** What the test plan says to type under "Senha" in the step "Log in as", for everyone of the sample data. */
export function logInPassword(language = "en", read = readFile) {
  const name = file("test-plan", language);
  const row =
    /^\| (?:Log in as|Entre como) .*"Senha" (?:with|com) `([^`]+)`/m.exec(
      read(name),
    );
  if (!row) {
    throw new Error(`${name} does not say what to type under "Senha"`);
  }
  return row[1];
}

const same = (one, other) => JSON.stringify(one) === JSON.stringify(other);

/** What is wrong in the requirements, the use cases and the test cases, as a list of sentences. */
export function checkDocuments(read = readFile) {
  const problems = [];
  const [en, pt] = LANGUAGES.map((each) => readDocuments(each, problems, read));
  for (const name of ["requirements", "useCases", "cases"]) {
    const ids = (documents) => documents[name].map(({ id }) => id);
    if (!same(ids(en), ids(pt))) {
      const only = (one, other) =>
        ids(one).filter((id) => !ids(other).includes(id));
      problems.push(
        `${name}: the two languages do not have the same identifiers in the same order; only in English: ${only(en, pt).join(", ") || "none"}; only in Portuguese: ${only(pt, en).join(", ") || "none"}`,
      );
      continue;
    }
    en[name].forEach((each, index) => {
      const other = pt[name][index];
      if (!same(each.requirements, other.requirements)) {
        problems.push(
          `${each.id}: the two languages name different requirements`,
        );
      }
      if (each.met !== other.met) {
        problems.push(`${each.id}: the two languages give different states`);
      }
      const meaning = ({ steps: list = [] }) =>
        list.map(({ kind, values }) => [kind, values]);
      if (!same(meaning(each), meaning(other))) {
        const at = meaning(each).findIndex(
          (step, i) => !same(step, meaning(other)[i]),
        );
        problems.push(
          `${each.id}: the steps are not the same in the two languages, from "${each.steps[at]?.text ?? "the end"}"`,
        );
      }
    });
  }
  const known = new Set(en.requirements.map(({ id }) => id));
  for (const each of [...en.useCases, ...en.cases]) {
    if (!each.requirements.length) {
      problems.push(`${each.id} names no requirement`);
    }
    for (const id of each.requirements.filter((one) => !known.has(one))) {
      problems.push(`${each.id} names ${id}, which does not exist`);
    }
  }
  for (const each of en.cases) {
    if (!each.steps.some(({ check }) => check)) {
      problems.push(`${each.id} checks nothing`);
    }
  }
  for (const id of known) {
    for (const [name, list] of [
      ["use case", en.useCases],
      ["test case", en.cases],
    ]) {
      if (!list.some(({ requirements }) => requirements.includes(id))) {
        problems.push(`${id} has no ${name}`);
      }
    }
  }
  return problems;
}

/** The anchor that GitHub gives to a heading. */
export const anchor = (heading) =>
  heading
    .trim()
    .toLowerCase()
    .replace(/[^\p{L}\p{N}\s_-]/gu, "")
    .replace(/\s/g, "-");

/** The links of every Markdown file of the work that lead to no file or to no heading. */
export function brokenLinks(read = readFile) {
  const names = [
    ...readdirSync(path.join(WORK, "docs")).map((name) => `docs/${name}`),
    "README.md",
    "README.pt-BR.md",
  ].filter((name) => name.endsWith(".md"));
  const broken = [];
  for (const name of names) {
    const text = read(name).replace(/```[\s\S]*?```/g, "");
    for (const [, link] of text.matchAll(/\]\(([^)\s]+)\)/g)) {
      if (/^[a-z]+:/.test(link)) {
        continue;
      }
      const [target, heading] = link.split("#");
      const full = path.join(WORK, path.dirname(name), target);
      const where = target ? full : path.join(WORK, name);
      if (!existsSync(where)) {
        broken.push(`${name}: ${link} leads to no file`);
      } else if (heading) {
        const inside = path.relative(WORK, where).replaceAll("\\", "/");
        const content = inside.startsWith("..")
          ? readFileSync(where, "utf8")
          : read(inside);
        const anchors = [...content.matchAll(/^#+ (.+)$/gm)].map((each) =>
          anchor(each[1]),
        );
        if (!anchors.includes(heading)) {
          broken.push(`${name}: ${link} leads to no heading`);
        }
      }
    }
  }
  return broken;
}

/** A short digest of the code that the cases run against: the pages, the style, the script and the SQL files. */
export function codeDigest() {
  const list = [
    ...readdirSync(CLINIC).filter((name) => /\.(php|sql|css|js)$/.test(name)),
    "tests/load.sh",
    "tests/test-passwords.sql",
  ].sort();
  const hash = createHash("sha256");
  for (const name of list) {
    hash
      .update(`${name}\0`)
      .update(readFileSync(path.join(CLINIC, name)))
      .update("\0");
  }
  return hash.digest("hex").slice(0, 16);
}

// ---- The documents that come from the others ----

const RESULTS = {
  en: {
    head: ["**English** · [Português](results.pt-BR.md)", "# Results"],
    intro: ({ date, commit, digest, passed, total }) =>
      `The test cases of [test-cases.md](test-cases.md) as they ran against the system, in its container, by the steps that
are written there. The runner writes this file; do not edit it.

- Date of the run: ${date}.
- Version of the code: commit \`${commit}\`, digest \`${digest}\`.
- Result: ${passed} of ${total} cases pass, and ${total - passed} fail.

A case that fails shows a requirement that the system does not meet. The run stops at the first check of a case that is
not true, and the last column says which one it was and what was there in its place.`,
    columns: "| Case | Result | What happened |",
    pass: "pass",
    fail: "fail",
    seen: (text, seen) => `expected: ${text}${seen && ` Seen: ${seen}.`}`,
  },
  pt: {
    head: ["[English](results.md) · **Português**", "# Resultados"],
    intro: ({ date, commit, digest, passed, total }) =>
      `Os casos de teste de [test-cases.pt-BR.md](test-cases.pt-BR.md) como rodaram no sistema, no container dele,
pelos passos que estão escritos lá. O executor grava este arquivo; não o edite.

- Data da execução: ${date}.
- Versão do código: commit \`${commit}\`, resumo \`${digest}\`.
- Resultado: ${passed} de ${total} casos passam, e ${total - passed} falham.

Um caso que falha mostra um requisito que o sistema não atende. A execução para na primeira conferência de um caso que
não é verdade, e a última coluna diz qual foi e o que havia no lugar.`,
    columns: "| Caso | Resultado | O que aconteceu |",
    pass: "passa",
    fail: "falha",
    seen: (text, seen) => `esperado: ${text}${seen && ` Visto: ${seen}.`}`,
  },
};

const inTable = (text) => text.replaceAll("|", "\\|");
const linkTo = (each, name, language) =>
  `[${each.id}](${name}${SUFFIX[language]}.md#${anchor(`${each.id}: ${each.title}`)})`;

/**
 * The results in one language. outcomes maps each case to null when it passes and to { step, seen } when it fails, with the
 * place of the check that failed and what was there.
 */
export function renderResults(documents, outcomes, about) {
  const { language, cases } = documents;
  const words = RESULTS[language];
  const passed = cases.filter(({ id }) => outcomes[id] === null).length;
  const rows = cases.map((each) => {
    const outcome = outcomes[each.id];
    const what = outcome
      ? words.seen(each.steps[outcome.step].text, outcome.seen)
      : "";
    const cells = [
      `${linkTo(each, "test-cases", language)} ${each.title}`,
      outcome ? `**${words.fail}**` : words.pass,
      what,
    ];
    return `| ${cells.map(inTable).join(" | ")} |`.replace(/ {2}\|$/, " |");
  });
  return `${words.head.join("\n\n")}\n\n${words.intro({ ...about, passed, total: cases.length })}\n\n${words.columns}\n|---|---|---|\n${rows.join("\n")}\n`;
}

/** The date, the version and the result of each case, from the recorded file. */
export function readResults(language, read = readFile) {
  const text = read(file("results", language));
  const words = WORDS[language].results;
  const [date] = /\d{4}-\d\d-\d\d/.exec(text) ?? [];
  const [, commit, digest] = /commit `(\w+)`, \w+ `(\w+)`/.exec(text) ?? [];
  const passed = {};
  for (const [, id, result] of text.matchAll(
    /^\| \[(TC-\d\d)\][^|]*\| \**(\w+)\** \|/gm,
  )) {
    passed[id] = words[result];
  }
  return { date, commit, digest, passed };
}

const TRACE = {
  en: {
    head: [
      "**English** · [Português](traceability.pt-BR.md)",
      "# Traceability",
    ],
    intro: `From each requirement to the use cases that need it, to the test cases that check it, and to what the last run says. It is
written from the other documents by \`node scripts/check.js --write\`; do not edit it. A requirement is met when all its
cases pass.`,
    columns: "| Requirement | Use cases | Test cases | State |",
    states: ["**not met**", "met"],
    back: "From the use cases",
    backColumns: "| Use case | Requirements | Met |",
  },
  pt: {
    head: ["[English](traceability.md) · **Português**", "# Rastreabilidade"],
    intro: `De cada requisito para os casos de uso que precisam dele, para os casos de teste que o conferem, e para o que a última
execução diz. É escrita a partir dos outros documentos por \`node scripts/check.js --write\`; não a edite. Um requisito é
atendido quando todos os seus casos passam.`,
    columns: "| Requisito | Casos de uso | Casos de teste | Situação |",
    states: ["**não atendido**", "atendido"],
    back: "A partir dos casos de uso",
    backColumns: "| Caso de uso | Requisitos | Atendidos |",
  },
};

export function renderTraceability(documents) {
  const { language, requirements, useCases, cases } = documents;
  const words = TRACE[language];
  const naming = (list, name, id) =>
    list
      .filter((each) => each.requirements.includes(id))
      .map((each) => linkTo(each, name, language))
      .join(", ");
  const rows = requirements.map((each) =>
    [
      `${linkTo(each, "requirements", language)} ${each.title}`,
      naming(useCases, "use-cases", each.id),
      naming(cases, "test-cases", each.id),
      words.states[Number(each.met)],
    ].join(" | "),
  );
  const met = (id) => requirements.find((each) => each.id === id)?.met;
  const backRows = useCases.map((each) =>
    [
      `${linkTo(each, "use-cases", language)} ${each.title}`,
      each.requirements.join(", "),
      `${each.requirements.filter(met).length} / ${each.requirements.length}`,
    ].join(" | "),
  );
  const table = (columns, lines) =>
    `${columns}\n${columns.replace(/ [^|]+ /g, "---")}\n${lines.map((line) => `| ${line} |`).join("\n")}\n`;
  return `${words.head.join("\n\n")}\n\n${words.intro}\n\n${table(words.columns, rows)}\n## ${words.back}\n\n${table(words.backColumns, backRows)}`;
}

/** What is wrong between the recorded results, the states of the requirements, the traceability table and the code. */
export function checkResults(read = readFile, digest = codeDigest()) {
  const problems = [];
  const results = {};
  for (const language of LANGUAGES) {
    const documents = readDocuments(language, [], read);
    results[language] = readResults(language, read);
    const { passed } = results[language];
    for (const { id } of documents.cases.filter(
      (each) => !(each.id in passed),
    )) {
      problems.push(`${file("results", language)}: ${id} has no result`);
    }
    for (const { id, met } of documents.requirements) {
      const own = documents.cases.filter(({ requirements }) =>
        requirements.includes(id),
      );
      const right = own.every((each) => passed[each.id]);
      if (met !== right) {
        const failed = own
          .filter((each) => !passed[each.id])
          .map((each) => each.id);
        problems.push(
          `${file("requirements", language)}: ${id} says that it is ${met ? "met" : "not met"}, and ${right ? "all its cases pass" : `${failed.join(", ")} fails`}`,
        );
      }
    }
    if (
      read(file("traceability", language)) !== renderTraceability(documents)
    ) {
      problems.push(
        `${file("traceability", language)} is not what the other documents say; node scripts/check.js --write writes it again`,
      );
    }
  }
  if (!same(results.en, results.pt)) {
    problems.push("the results are not the same in the two languages");
  }
  if (results.en.digest !== digest) {
    problems.push(
      `the results are of the code ${results.en.digest}, and the code is now ${digest}; run the cases again with --record`,
    );
  }
  return problems;
}
