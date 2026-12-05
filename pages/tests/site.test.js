// The tests of site.js: the import map of the bus stop on jsDelivr, the check of a built site on small sites made
// here, and the two front pages, which have to link the same pages.
import assert from "node:assert/strict";
import { Buffer } from "node:buffer";
import { mkdirSync, mkdtempSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";

import { cdnAddress, checkSite, pointToCdn } from "../site.js";

const here = dirname(fileURLToPath(import.meta.url));
const CDN = "https://cdn.jsdelivr.net/npm/three@0.187.0";

const SCENE_PAGE = `<!doctype html>
<html lang="en">
  <head>
    <!-- copy-three.sh puts three.js in build/three, in the version of package-lock.json. -->
    <script type="importmap">
      {
        "imports": {
          "three": "./build/three/three.module.js",
          "three/addons/": "./build/three/addons/"
        }
      }
    </script>
  </head>
  <body>
    <p id="loading">
      The scene is loading. If this text stays here, run copy-three.sh.
    </p>
    <script type="module" src="./script.js"></script>
  </body>
</html>
`;

const FILES = {
  "three.module.js": Buffer.from("module"),
  "three.core.js": Buffer.from("core"),
  "addons/controls/OrbitControls.js": Buffer.from("controls"),
};

function site(files) {
  const folder = mkdtempSync(join(tmpdir(), "site-"));
  for (const [path, text] of Object.entries(files)) {
    mkdirSync(dirname(join(folder, path)), { recursive: true });
    writeFileSync(join(folder, path), text);
  }
  return folder;
}

// A small site that passes: a front page, a page with a script, and the bus stop on jsDelivr.
function goodSite() {
  return {
    ".nojekyll": "",
    "index.html":
      '<a href="a/">a</a> <a href="scene/">scene</a> <a href="https://example.org/">a link out</a>',
    "a/index.html":
      '<link rel="stylesheet" href="style.css"><script src="a.js"></script>',
    "a/style.css": "body {}",
    "a/a.js": 'import "./b.js";',
    "a/b.js": "",
    "scene/index.html": pointToCdn(SCENE_PAGE, "0.187.0", FILES),
    "scene/script.js":
      'import * as THREE from "three";\nimport { OrbitControls } from "three/addons/controls/OrbitControls.js";',
  };
}

test("each file of build/three has its address on jsDelivr: build/ for three.js, examples/jsm/ for the addons", () => {
  assert.equal(
    cdnAddress("0.187.0", "three.module.js"),
    `${CDN}/build/three.module.js`,
  );
  assert.equal(
    cdnAddress("0.187.0", "addons/libs/stats.module.js"),
    `${CDN}/examples/jsm/libs/stats.module.js`,
  );
});

test("the page of the bus stop gets an import map on jsDelivr, with a hash for every file", () => {
  const page = pointToCdn(SCENE_PAGE, "0.187.0", FILES);
  const map = JSON.parse(
    page.match(/<script type="importmap">([\s\S]*?)<\/script>/)[1],
  );
  assert.deepEqual(map.imports, {
    three: `${CDN}/build/three.module.js`,
    "three/addons/": `${CDN}/examples/jsm/`,
  });
  assert.deepEqual(Object.keys(map.integrity).sort(), [
    `${CDN}/build/three.core.js`,
    `${CDN}/build/three.module.js`,
    `${CDN}/examples/jsm/controls/OrbitControls.js`,
  ]);
  // The hash of the text "core", in the format of Subresource Integrity.
  assert.equal(
    map.integrity[`${CDN}/build/three.core.js`],
    "sha384-5vhDTkTucbbZ2xw1FUG5UKZX4ylIzOYWJfOWSg4gES3opeXst9AyUoOjdT8Ppm+m",
  );
  assert.doesNotMatch(page, /copy-three/);
  assert.match(page, /did not load\s+from jsDelivr/);
});

test("a page of the bus stop without an import map is an error", () => {
  assert.throws(
    () => pointToCdn("<html></html>", "0.187.0", FILES),
    /no import map/,
  );
});

test("a site where every link and every file is in place passes", () => {
  assert.deepEqual(checkSite(site(goodSite())), []);
});

test("a link to a page that is not in the site is reported", () => {
  const files = goodSite();
  files["index.html"] += ' <a href="missing/">missing</a>';
  assert.deepEqual(checkSite(site(files)), [
    "index.html: missing/ is not in the site",
  ]);
});

test("a script from another site is reported", () => {
  const files = goodSite();
  files["a/index.html"] +=
    '<script src="https://cdn.example.org/library.js"></script>';
  assert.deepEqual(checkSite(site(files)), [
    "a/index.html: <script> loads https://cdn.example.org/library.js from another site",
  ]);
});

test("a module that is imported but not in the site is reported", () => {
  const files = goodSite();
  delete files["a/b.js"];
  assert.deepEqual(checkSite(site(files)), [
    "a/a.js: imports ./b.js, which is not in the site",
  ]);
});

test("an import map that points somewhere other than three.js on jsDelivr is reported", () => {
  const files = goodSite();
  files["scene/index.html"] = files["scene/index.html"].replace(
    `"three": "${CDN}/build/three.module.js"`,
    '"three": "https://unpkg.com/three@0.187.0/build/three.module.js"',
  );
  const problems = checkSite(site(files));
  assert.ok(
    problems.includes(
      "scene/index.html: the import map sends three to https://unpkg.com/three@0.187.0/build/three.module.js, which is not three.js on jsDelivr",
    ),
    problems.join("\n"),
  );
});

test("a module from jsDelivr without a hash in the import map is reported", () => {
  const files = goodSite();
  files["scene/script.js"] +=
    '\nimport Stats from "three/addons/libs/stats.module.js";';
  assert.deepEqual(checkSite(site(files)), [
    `scene/script.js: imports ${CDN}/examples/jsm/libs/stats.module.js without a hash in the import map`,
  ]);
});

test("a page that no other page links to is reported, and so is a site without .nojekyll", () => {
  const files = goodSite();
  files["orphan/index.html"] = "<p>alone</p>";
  delete files[".nojekyll"];
  assert.deepEqual(checkSite(site(files)), [
    ".nojekyll is missing",
    "orphan/index.html: no page of the site links to it",
  ]);
});

test("the front pages in English and in Portuguese link the same pages, in the same order", () => {
  const links = (name) =>
    [
      ...readFileSync(join(here, "..", name), "utf8").matchAll(
        /<a\b[^>]*?href="([^"]+)"/g,
      ),
    ]
      .map((found) => found[1])
      .filter((href) => !href.startsWith("index"));
  const english = links("index.html");
  assert.equal(english.length, 11);
  assert.deepEqual(links("index.pt-BR.html"), english);
});
