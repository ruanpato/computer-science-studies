// Builds and checks the site of GitHub Pages.
//
//   node site.js assemble        copies the pages that the works built, and the front page, into build/site/
//   node site.js check [folder]  checks a built site (build/site/ when no folder is given)
//
// In the copy of the bus stop, the import map points to three.js on jsDelivr, at the version of package-lock.json,
// with the hash of each file of the copy that copy-three.sh made. The check needs no network: every file that a page
// links or loads has to be in the site, and the only files from another site are those of three.js on jsDelivr, each
// with a hash in the import map.
import { createHash } from "node:crypto";
import {
  cpSync,
  existsSync,
  mkdirSync,
  readFileSync,
  readdirSync,
  rmSync,
  statSync,
  writeFileSync,
} from "node:fs";
import { dirname, join, posix, relative, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const root = resolve(here, "..");

export const SCENE = "computer-graphics/threejs-scene";
const GRAPHS = "algorithms-and-data-structures/graphs/graph-drawings";
const SEQUENCES = ["bfs", "dfs", "prim", "kruskal", "path", "market"];
const SCENE_FILES = [
  "index.html",
  "style.css",
  "script.js",
  "build-objects.js",
  "objects.js",
  "sand.js",
];

// What goes into the site: a file or folder of the repository, and where it goes in the site.
export const COPIES = [
  ["pages/index.html", "index.html"],
  ["pages/index.pt-BR.html", "index.pt-BR.html"],
  ["pages/style.css", "style.css"],
  ...SCENE_FILES.map((file) => [`${SCENE}/${file}`, `${SCENE}/${file}`]),
  [
    "theory-of-computation/automata-visualiser/build/page",
    "theory-of-computation/automata-visualiser",
  ],
  [
    "probability-and-statistics/binomial-distribution/web/build/page",
    "probability-and-statistics/binomial-distribution/web",
  ],
  [
    "self-study/machine-learning/support-vector-machines/build/road.html",
    "self-study/machine-learning/support-vector-machines/index.html",
  ],
  [
    "probability-and-statistics/monte-carlo/build/plots/limit.html",
    "probability-and-statistics/monte-carlo/index.html",
  ],
  ...SEQUENCES.map((name) => [
    `${GRAPHS}/build/demo/${name}/frames.html`,
    `${GRAPHS}/${name}/index.html`,
  ]),
];

export const CDN = "https://cdn.jsdelivr.net/npm/three@";
const IMPORT_MAP = /( *)<script type="importmap">\s*([\s\S]*?)\s*<\/script>/;

function sha384(bytes) {
  return "sha384-" + createHash("sha384").update(bytes).digest("base64");
}

function filesUnder(folder) {
  return readdirSync(folder, { recursive: true })
    .map((name) => join(folder, name))
    .filter((path) => statSync(path).isFile());
}

// The address on jsDelivr of a file of the copy in build/three: build/ for three.js, examples/jsm/ for the addons.
export function cdnAddress(version, local) {
  const path = local.startsWith("addons/")
    ? `examples/jsm/${local.slice("addons/".length)}`
    : `build/${local}`;
  return `${CDN}${version}/${path}`;
}

// The page of the bus stop with its import map on jsDelivr. `files` maps each path of build/three (without LICENSE)
// to its bytes.
export function pointToCdn(html, version, files) {
  const found = html.match(IMPORT_MAP);
  if (!found) throw new Error("the page of the bus stop has no import map");
  const indent = found[1];
  const imports = JSON.parse(found[2]).imports;
  const mapped = {};
  for (const [name, target] of Object.entries(imports)) {
    if (!target.startsWith("./build/three/")) {
      throw new Error(`the import map names ${target}, outside build/three`);
    }
    mapped[name] = cdnAddress(version, target.slice("./build/three/".length));
  }
  const integrity = {};
  for (const [local, bytes] of Object.entries(files).sort()) {
    integrity[cdnAddress(version, local)] = sha384(bytes);
  }
  const json = JSON.stringify({ imports: mapped, integrity }, null, 2)
    .split("\n")
    .map((line) => `${indent}  ${line}`)
    .join("\n");
  return html
    .replace(
      /( *)<!--[^>]*copy-three\.sh[^>]*-->\n/,
      `$1<!-- three.js ${version} comes from jsDelivr, and the hash of each file is checked. -->\n`,
    )
    .replace(
      IMPORT_MAP,
      `${indent}<script type="importmap">\n${json}\n${indent}</script>`,
    )
    .replace(
      /(<p id="loading">)[\s\S]*?(<\/p>)/,
      `$1\n${indent}  The scene is loading. If this text stays here, three.js did not load\n${indent}  from jsDelivr.\n${indent}$2`,
    );
}

function threeVersion() {
  const lock = JSON.parse(
    readFileSync(join(root, SCENE, "package-lock.json"), "utf8"),
  );
  return lock.packages["node_modules/three"].version;
}

export function assemble(site = join(here, "build", "site")) {
  const missing = COPIES.map(([from]) => from).filter(
    (from) => !existsSync(join(root, from)),
  );
  const three = join(root, SCENE, "build", "three");
  if (!existsSync(three)) missing.push(`${SCENE}/build/three`);
  if (missing.length) {
    throw new Error(
      `missing, build the works first (sh pages/build.sh does it):\n  ${missing.join("\n  ")}`,
    );
  }
  rmSync(site, { recursive: true, force: true });
  for (const [from, to] of COPIES) {
    mkdirSync(dirname(join(site, to)), { recursive: true });
    cpSync(join(root, from), join(site, to), { recursive: true });
  }
  writeFileSync(join(site, ".nojekyll"), "");

  const version = threeVersion();
  const revision = readFileSync(join(three, "three.core.js"), "utf8").match(
    /const REVISION = '(\d+)'/,
  );
  if (!revision || revision[1] !== version.split(".")[1]) {
    throw new Error(
      `build/three of the bus stop is not three.js ${version}: run ./run ${SCENE} build`,
    );
  }
  const files = {};
  for (const path of filesUnder(three)) {
    const local = relative(three, path).split("\\").join("/");
    if (local !== "LICENSE") files[local] = readFileSync(path);
  }
  const page = join(site, SCENE, "index.html");
  writeFileSync(page, pointToCdn(readFileSync(page, "utf8"), version, files));
  return site;
}

// --- The check of a built site ---

const ATTRIBUTE = /<([a-z][a-z0-9-]*)\b[^>]*?\s(?:src|href)\s*=\s*"([^"]*)"/gi;
const SPECIFIER =
  /(?:\bimport\s*(?:[\w*{}\s,$]+\s*from\s*)?|\bimport\s*\(\s*)["']([^"']+)["']/g;

function isExternal(address) {
  return /^[a-z][a-z0-9+.-]*:/i.test(address);
}

function withoutFragment(address) {
  return address.split("#")[0].split("?")[0];
}

// The file of the site that a relative address points to: a folder means its index.html.
function fileOf(site, fromFile, address) {
  const path = resolve(dirname(fromFile), decodeURIComponent(address));
  if (relative(site, path).startsWith("..")) return null;
  if (existsSync(path) && statSync(path).isDirectory()) {
    return join(path, "index.html");
  }
  return path;
}

function importMapOf(html) {
  const found = html.match(IMPORT_MAP);
  if (!found) return { imports: {}, integrity: {} };
  const map = JSON.parse(found[2]);
  return { imports: map.imports ?? {}, integrity: map.integrity ?? {} };
}

function resolveBare(specifier, imports) {
  let best = null;
  for (const name of Object.keys(imports)) {
    const matches = name.endsWith("/")
      ? specifier.startsWith(name)
      : specifier === name;
    if (matches && (!best || name.length > best.length)) best = name;
  }
  if (!best) return null;
  return imports[best] + specifier.slice(best.length);
}

function allowedCdn(address) {
  return /^https:\/\/cdn\.jsdelivr\.net\/npm\/three@\d+\.\d+\.\d+\/[\w./-]+\.js$/.test(
    address,
  );
}

export function checkSite(site) {
  const problems = [];
  const name = (path) => relative(site, path).split("\\").join("/");
  if (!existsSync(join(site, "index.html"))) {
    return [`${site} has no index.html: build the site first`];
  }
  if (!existsSync(join(site, ".nojekyll"))) {
    problems.push(".nojekyll is missing");
  }
  const files = filesUnder(site);
  const linked = new Set();
  const maps = new Map(); // folder -> import map of a page in it

  for (const file of files.filter((path) => path.endsWith(".html"))) {
    const html = readFileSync(file, "utf8");
    let map;
    try {
      map = importMapOf(html);
    } catch (error) {
      problems.push(
        `${name(file)}: the import map is not JSON (${error.message})`,
      );
      continue;
    }
    if (Object.keys(map.imports).length) maps.set(dirname(file), map);
    for (const [, tag, address] of html.matchAll(ATTRIBUTE)) {
      if (!address || address.startsWith("#") || address.startsWith("data:")) {
        continue;
      }
      if (isExternal(address)) {
        if (tag.toLowerCase() !== "a") {
          problems.push(
            `${name(file)}: <${tag}> loads ${address} from another site`,
          );
        }
        continue;
      }
      const path = fileOf(site, file, withoutFragment(address));
      if (!path || !existsSync(path)) {
        problems.push(`${name(file)}: ${address} is not in the site`);
      } else if (tag.toLowerCase() === "a") {
        linked.add(path);
      }
    }
    for (const [specifier, address] of Object.entries(map.imports)) {
      if (isExternal(address) && !allowedCdn(address.replace(/\/$/, "/x.js"))) {
        problems.push(
          `${name(file)}: the import map sends ${specifier} to ${address}, which is not three.js on jsDelivr`,
        );
      }
    }
    for (const address of Object.keys(map.integrity)) {
      if (!allowedCdn(address)) {
        problems.push(
          `${name(file)}: the import map has a hash for ${address}, which is not three.js on jsDelivr`,
        );
      }
    }
  }

  for (const file of files.filter((path) => path.endsWith(".js"))) {
    const code = readFileSync(file, "utf8");
    for (const [, specifier] of code.matchAll(SPECIFIER)) {
      if (specifier.startsWith(".") || specifier.startsWith("/")) {
        const path = fileOf(site, file, specifier);
        if (!path || !existsSync(path)) {
          problems.push(
            `${name(file)}: imports ${specifier}, which is not in the site`,
          );
        }
        continue;
      }
      const map = maps.get(dirname(file));
      const address = map && resolveBare(specifier, map.imports);
      if (!address) {
        problems.push(
          `${name(file)}: imports ${specifier}, which no import map of its folder names`,
        );
      } else if (isExternal(address)) {
        if (!allowedCdn(address)) {
          problems.push(
            `${name(file)}: imports ${address}, which is not three.js on jsDelivr`,
          );
        } else if (!map.integrity[address]) {
          problems.push(
            `${name(file)}: imports ${address} without a hash in the import map`,
          );
        }
      }
    }
  }

  for (const file of files.filter((path) => path.endsWith("index.html"))) {
    const folder = dirname(file);
    if (folder !== site && !linked.has(file)) {
      problems.push(`${name(file)}: no page of the site links to it`);
    }
  }
  return problems;
}

function main(args) {
  const [command, folder] = args;
  if (command === "assemble") {
    const site = assemble();
    console.log(
      `The site is in ${posix.join("pages", relative(here, site).split("\\").join("/"))}.`,
    );
  } else if (command === "check") {
    const site = resolve(folder ?? join(here, "build", "site"));
    const problems = checkSite(site);
    for (const problem of problems) console.error(`error: ${problem}`);
    if (problems.length) process.exit(1);
    console.log(
      `${filesUnder(site).length} files checked: every link and every file that a page loads is in the site, and only three.js comes from jsDelivr, with a hash.`,
    );
  } else {
    console.error("usage: node site.js assemble | node site.js check [folder]");
    process.exit(2);
  }
}

if (
  process.argv[1] &&
  resolve(process.argv[1]) === fileURLToPath(import.meta.url)
) {
  try {
    main(process.argv.slice(2));
  } catch (error) {
    console.error(`error: ${error.message}`);
    process.exit(1);
  }
}
