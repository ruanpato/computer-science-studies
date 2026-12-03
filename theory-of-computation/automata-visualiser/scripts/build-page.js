// Makes the page: joins the modules that tsc wrote to build/js into one classic script, build/page/visualiser.js, with
// the sample automata of the toolkit inside, and copies public/ next to it. The three files of build/page/ are the
// whole page. They work from any static host, and also straight from the disk, where a browser loads a classic script
// but no module.
import {
  copyFileSync,
  mkdirSync,
  readFileSync,
  readdirSync,
  rmSync,
  writeFileSync,
} from "node:fs";
import { fileURLToPath } from "node:url";

const root = new URL("../", import.meta.url);
const examples = new URL("../automata/examples/", root);

/**
 * Joins the module of an entry and the modules it imports, each one in a function of its own, so that the same name in
 * two modules means two things. It knows the imports by name from "./<module>.js" and the exports of declarations,
 * which is what this work writes, and stops at any other.
 */
export function join(entry, read) {
  const done = new Map();
  const visit = (name) => {
    if (done.has(name)) {
      return;
    }
    done.set(name, ""); // the place of a module that is being read, for modules that import each other
    const exported = [];
    const lines = read(name)
      .split("\n")
      .map((line) => {
        const from = /^import \{ (.*) \} from "\.\/([a-z]+)\.js";$/.exec(line);
        if (from) {
          if (done.get(from[2]) === "") {
            throw new Error(`${from[2]}.js and ${name}.js import each other`);
          }
          visit(from[2]);
          return `const { ${from[1].replaceAll(" as ", ": ")} } = ${from[2]}Module;`;
        }
        const declared = /^export (?:function|const|class) (\w+)/.exec(line);
        if (declared) {
          exported.push(declared[1]);
          return line.slice("export ".length);
        }
        if (line === "export {};") {
          return "";
        }
        if (/^(import|export)\b/.test(line)) {
          throw new Error(`${name}.js: cannot join the line "${line}"`);
        }
        return line;
      });
    done.delete(name); // so that the modules it needs come before it
    done.set(
      name,
      `// ${name}.ts\nconst ${name}Module = (() => {\n${lines.join("\n").trim()}\nreturn { ${exported.join(", ")} };\n})();\n`,
    );
  };
  visit(entry);
  return [...done.values()].join("\n");
}

/** The text of each sample of the toolkit, by file name. */
export function sampleFiles() {
  const names = readdirSync(examples).filter((name) => name.endsWith(".fa"));
  return Object.fromEntries(
    names.sort().map((name) => {
      const text = readFileSync(new URL(name, examples), "utf8");
      return [name, text.replaceAll("\r\n", "\n")];
    }),
  );
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const page = new URL("build/page/", root);
  rmSync(page, { recursive: true, force: true });
  mkdirSync(page, { recursive: true });
  const modules = join("page", (name) =>
    readFileSync(new URL(`build/js/${name}.js`, root), "utf8"),
  );
  const samples = JSON.stringify(sampleFiles(), null, 2);
  writeFileSync(
    new URL("visualiser.js", page),
    `"use strict";\n(() => {\nconst SAMPLE_FILES = ${samples};\n\n${modules}})();\n`,
  );
  for (const name of readdirSync(new URL("public/", root))) {
    copyFileSync(new URL(`public/${name}`, root), new URL(name, page));
  }
  console.log(`wrote build/page/: ${readdirSync(page).sort().join(", ")}`);
}
