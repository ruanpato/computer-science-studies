// Joins the modules that tsc wrote to build/js into one classic script, build/page/binomial.js, and copies
// public/ next to it, so that build/page/index.html opens straight from the disk, with no web server: a
// browser does not load modules from file:// addresses. Each module is written with named imports from the
// others and named exports only, so joining means dropping the imports and the word "export".
import {
  copyFileSync,
  mkdirSync,
  readFileSync,
  readdirSync,
  writeFileSync,
} from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
// The modules in the order they need each other; page.js, which starts the page, comes last.
const MODULES = [
  "binomial.js",
  "report.js",
  "inputs.js",
  "chart.js",
  "scenarios.js",
  "page.js",
];

export function bundle(sources) {
  const body = sources.map(([name, source]) => {
    const lines = source
      .split("\n")
      .filter((line) => !/^import .* from "\.\/[a-z]+\.js";$/.test(line))
      .filter((line) => line !== "export {};")
      .map((line) => {
        if (/^export (async function|function|const|let|class) /.test(line)) {
          return line.slice("export ".length);
        }
        if (/^\s*(import|export)\b/.test(line)) {
          throw new Error(`${name}: cannot join the line "${line}"`);
        }
        return line;
      });
    return `// ${name}\n${lines.join("\n").trim()}\n`;
  });
  return `"use strict";\n(() => {\n${body.join("\n")}})();\n`;
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const sources = MODULES.map((name) => [
    name,
    readFileSync(join(root, "build/js", name), "utf8"),
  ]);
  const page = join(root, "build/page");
  mkdirSync(page, { recursive: true });
  writeFileSync(join(page, "binomial.js"), bundle(sources));
  for (const file of readdirSync(join(root, "public"))) {
    copyFileSync(join(root, "public", file), join(page, file));
  }
  console.log("wrote build/page/index.html, style.css and binomial.js");
}
