// The page from end to end in Chromium: build/page/ is served as a static host serves it, under a path of its own, and
// the tests type, click and press keys as a visitor does. The answers come from the toolkit in Go.
import assert from "node:assert/strict";
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";
import { after, afterEach, before, beforeEach, test } from "node:test";
import { SAMPLES } from "../build/js/samples.js";
import { Page, serve } from "./browser.js";

const answers = JSON.parse(
  readFileSync(
    new URL("../../automata/testdata/answers.json", import.meta.url),
    "utf8",
  ),
);
const folder = new URL("../build/page/", import.meta.url);

let site;
let page;

before(async () => {
  site = await serve(folder);
  page = await Page.open(site.url);
});
after(async () => {
  await page?.close();
  site?.close();
});
beforeEach(async () => {
  await page.prefer({});
  await page.resize(1100, 900);
  await page.go(site.url);
});
afterEach(() => {
  assert.deepEqual(page.messages, [], "the console is empty");
  const failed = [...page.requests.values()].filter((r) => r.status !== 200);
  assert.deepEqual(failed, [], "every request has an answer");
});

// ---- What a visitor does and sees ----

const choose = (selector, value) =>
  page.run(
    (query, wanted) => {
      const element = document.querySelector(query);
      element.value = wanted;
      element.dispatchEvent(new Event("change", { bubbles: true }));
    },
    selector,
    value,
  );

const type = (selector, text) =>
  page.run(
    (query, value) => {
      const element = document.querySelector(query);
      element.value = value;
      element.dispatchEvent(new Event("input", { bubbles: true }));
    },
    selector,
    text,
  );

/** What the page shows of the run: the states that are marked in the drawing and in the table, and the texts. */
const look = () =>
  page.run(() => {
    const texts = (query) =>
      [...document.querySelectorAll(query)].map((each) => each.textContent);
    const text = (id) => document.getElementById(id).textContent;
    return {
      drawn: texts(".state.active text"),
      closure: texts(".state.closure text"),
      rows: texts("tr[aria-current=true] th"),
      taken: texts(".edge.taken text"),
      read: texts(".tape .read").join(""),
      answer: text("answer"),
      status: text("status"),
      play: text("play"),
      focus: document.activeElement.id,
    };
  });

const states = () =>
  page.run(() =>
    [...document.querySelectorAll(".state text")].map((t) => t.textContent),
  );

/** Types an automaton and waits until the page has read it, which it does a moment after the last key. */
let written = 0;
const ownText = async (text) => {
  written += 1;
  await type("#text", `# Text ${written}\n${text}`);
  await page.until(
    (about) => document.getElementById("about").textContent === about,
    `Text ${written}`,
  );
};

// ---- Loading ----

test("the page is three files that load from any path of a static host, and asks for nothing else", async () => {
  const urls = [...page.requests.values()].map(({ url }) => url);
  assert.deepEqual(
    urls.filter((url) => !url.startsWith("data:")).sort(),
    ["", "style.css", "visualiser.js"].map((name) => site.url + name),
  );
});

test("the page also opens straight from the disk, without a server", async () => {
  await page.go(new URL("index.html", folder).href);
  assert.equal((await states()).length, 5);
  await page.click("#play");
  await page.press("End");
  assert.equal((await look()).answer, "✔ accepted");
});

test("the list has every sample of the toolkit, and each one is drawn with all its states", async () => {
  const options = await page.run(() =>
    [...document.getElementById("sample").options]
      .filter((option) => option.value)
      .map((option) => option.value),
  );
  const samples = answers.files.filter(({ file }) => file);
  assert.deepEqual([...options].sort(), samples.map(({ file }) => file).sort());
  for (const { file, format } of samples) {
    await choose("#sample", file);
    const names = /^states +(.*)$/m.exec(format)[1].split(" ");
    assert.deepEqual(await states(), names, file);
  }
});

// ---- The run ----

test("every recorded word gets the answer of the toolkit, and marks the same states after each symbol", async () => {
  for (const { file, format, runs } of answers.files.filter((e) => e.file)) {
    await choose("#sample", file);
    const names = /^states +(.*)$/m.exec(format)[1].split(" ");
    for (const { word, trace, accepted } of runs) {
      await type("#word", word);
      const seen = await page.run((steps) => {
        const marked = [];
        for (let i = 0; i < steps; i += 1) {
          marked.push(
            [...document.querySelectorAll(".state.active text")].map(
              (t) => t.textContent,
            ),
          );
          document.getElementById("step").click();
        }
        return {
          marked,
          answer: document.getElementById("answer").textContent,
        };
      }, trace.length);
      const want = trace.map((set) => set.map((q) => names[q]));
      assert.deepEqual(seen.marked, want, `${file} on "${word}"`);
      assert.equal(
        seen.answer,
        accepted ? "✔ accepted" : "✘ rejected",
        `${file} on "${word}"`,
      );
    }
  }
});

test("an ε-NFA shows the set of states, the ones reached by ε-moves apart, and tells each step in words", async () => {
  await choose("#sample", "zorg-numbers.fa");
  let seen = await look();
  assert.deepEqual(seen.drawn, ["begin", "sign"]);
  assert.deepEqual(seen.closure, ["sign"]);
  assert.deepEqual(seen.rows, ["begin", "sign"]);
  assert.deepEqual(seen.taken, ["ε, +, -"]);
  assert.equal(
    seen.status,
    "Before the first symbol: the start state, begin. By ε-moves, also sign.",
  );
  await page.click("#step");
  seen = await look();
  assert.deepEqual(seen.drawn, ["sign"]);
  assert.equal(seen.read, "-");
  assert.equal(seen.status, "Symbol 1 of 5, -: from begin, sign to sign.");
  await page.click("#step");
  await page.click("#back");
  assert.deepEqual((await look()).drawn, ["sign"]);
  await page.click("#reset");
  assert.deepEqual((await look()).drawn, ["begin", "sign"]);
});

test("play goes to the answer by itself, and pause holds the run where it is", async () => {
  await choose("#sample", "cat-on-keyboard.fa");
  await choose("#speed", "400");
  // Both clicks in one turn of the page, so that no timer can fire between them.
  const paused = await page.run(() => {
    const play = document.getElementById("play");
    play.click();
    const label = play.textContent;
    play.click();
    return [label, play.textContent];
  });
  assert.deepEqual(paused, ["Pause", "Play"]);
  assert.equal((await look()).answer, "not read to the end");
  await page.click("#play");
  await page.until(
    () => document.getElementById("answer").textContent === "✔ accepted",
  );
  const { play, status, read } = await look();
  assert.equal(play, "Play");
  assert.equal(read, "mmeow");
  assert.match(status, /The word “mmeow” is accepted: it can end in meow/);
});

test("a word with a symbol that has no move is rejected where it gets stuck", async () => {
  await type("#word", "hxqq");
  await page.click("#step");
  await page.click("#step");
  const { drawn, answer, status, read } = await look();
  assert.deepEqual(drawn, []);
  assert.equal(answer, "✘ rejected");
  assert.equal(read, "hx");
  assert.equal(
    status,
    "Symbol 2 of 4, x: from c50 to nowhere, because there is no move. The word “hxqq” is rejected: the run is stuck, and the last 2 symbols are not read.",
  );
});

// ---- The keyboard and the preferences of the visitor ----

test("a visitor can do everything with the keyboard, and the focus stays where it was", async () => {
  await page.press("Tab");
  assert.equal((await look()).focus, "sample");
  await page.press("Tab"); // the choice of the form
  await page.press("Tab");
  assert.equal((await look()).focus, "word");
  await page.write("qhqh"); // in the place of the word that was there, which Tab selected
  while ((await look()).focus !== "play") {
    await page.press("Tab");
  }
  await page.press("End");
  assert.equal((await look()).answer, "✘ rejected");
  await page.press("Home");
  await page.press("ArrowRight");
  await page.press("ArrowRight");
  await page.press("ArrowLeft");
  let seen = await look();
  assert.equal(seen.read.length, 1);
  assert.equal(seen.focus, "play");

  await page.press("Tab");
  await page.press("Tab");
  assert.equal((await look()).focus, "step");
  for (let i = 0; i < 6; i += 1) {
    await page.press(" "); // past the end: the button stays, says that it is disabled and keeps the focus
  }
  seen = await look();
  assert.equal(seen.focus, "step");
  assert.equal(seen.answer, "✘ rejected");
  assert.equal(
    await page.run(() =>
      document.getElementById("step").getAttribute("aria-disabled"),
    ),
    "true",
  );
});

test("Enter in the word plays it from the start", async () => {
  await choose("#speed", "400");
  await page.run(() => document.getElementById("word").focus());
  await page.press("Enter");
  await page.until(
    () => document.getElementById("answer").textContent === "✔ accepted",
  );
});

test("a screen reader finds a name for every control, the drawing and the step in words", async () => {
  const spoken = await page.spoken();
  const roles = ["button", "textbox", "combobox", "radio", "image"];
  const controls = spoken.filter(({ role }) => roles.includes(role));
  assert.ok(controls.length > 15);
  assert.deepEqual(
    controls.filter(({ name }) => name.trim() === ""),
    [],
  );
  const image = spoken.find(({ role }) => role === "image");
  assert.match(
    image.name,
    /^Drawing\. Deterministic automaton \(DFA\): 5 states, 1 accepting; alphabet \{h, q\}\./,
  );
  assert.ok(spoken.some(({ role }) => role === "status"));
});

test("who prefers less motion gets no transition, and the run still plays", async () => {
  const transition = () =>
    page.run(
      () =>
        getComputedStyle(document.querySelector(".state rect"))
          .transitionDuration,
    );
  assert.match(await transition(), /0\.2s/);
  await page.prefer({ "prefers-reduced-motion": "reduce" });
  assert.equal(await transition(), "0s");
  await choose("#speed", "400");
  await page.click("#play");
  await page.until(
    () => document.getElementById("answer").textContent === "✔ accepted",
  );
});

test("the drawing follows the run when it is wider than the window, and the page never scrolls sideways", async () => {
  await page.prefer({ "prefers-reduced-motion": "reduce" });
  await page.resize(360, 700);
  for (const { file } of SAMPLES) {
    await choose("#sample", file);
    const fits = await page.run(() => {
      const root = document.documentElement;
      return root.scrollWidth <= root.clientWidth;
    });
    assert.ok(fits, `${file} at 360 pixels`);
  }
  await choose("#sample", "cat-on-keyboard.fa");
  const position = () =>
    page.run(() => document.getElementById("drawing").scrollLeft);
  assert.equal(await position(), 0);
  await page.run(() => document.getElementById("play").focus());
  await page.press("End");
  assert.ok((await position()) > 0);
});

// ---- Other forms and other automata ----

test("the page shows the DFA and the minimal DFA of the toolkit, and the same word runs in them", async () => {
  for (const { file, dfa, min } of answers.files.filter((e) => e.file)) {
    await choose("#sample", file);
    for (const [form, want] of [
      ["dfa", dfa],
      ["minimal", min],
    ]) {
      await page.click(`[value=${form}]`);
      const written = await page.run(
        () => document.getElementById("written").textContent,
      );
      assert.equal(written, want, `${file} as ${form}`);
    }
  }
  await choose("#sample", "third-from-last.fa");
  await page.click("[value=dfa]");
  assert.equal(
    await page.run(() => document.getElementById("form-note").textContent),
    "As written it has 4 states; the DFA of the subset construction has 8.",
  );
  await page.run(() => document.getElementById("play").focus());
  await page.press("End");
  const { drawn, answer } = await look();
  assert.equal(drawn.length, 1);
  assert.equal(answer, "✔ accepted");
});

test("an expression becomes the automaton of Thompson's construction, and a mistake gets a message", async () => {
  await page.click("#expression-form button");
  assert.equal((await states()).length, 14);
  await type("#word", "ababb");
  await page.run(() => document.getElementById("play").focus());
  await page.press("End");
  assert.equal((await look()).answer, "✔ accepted");

  await type("#expression", "(ab");
  await page.click("#expression-form button");
  assert.equal(
    await page.run(
      () => document.getElementById("expression-error").textContent,
    ),
    "column 1: this ( is never closed",
  );
  assert.equal((await states()).length, 14);
});

test("a mistake in the text gets the message of the toolkit, and the last drawing stays", async () => {
  await type("#text", "start a\na x -> b\na xy -> b\n");
  await page.until(
    () =>
      document.getElementById("text").getAttribute("aria-invalid") === "true",
  );
  const seen = await page.run(() => ({
    error: document.getElementById("text-error").textContent,
    stale: document.getElementById("result").classList.contains("stale"),
    sample: document.getElementById("sample").value,
  }));
  assert.match(seen.error, /^line 3: "xy" is not a symbol: .* still shows the/);
  assert.equal(seen.stale, true);
  assert.equal(seen.sample, "");
  assert.equal((await states()).length, 5);

  await ownText("start a\na x -> b\naccept b\n");
  assert.deepEqual(await states(), ["a", "b"]);
  assert.equal(
    await page.run(() => document.getElementById("text-error").textContent),
    "",
  );
});

test("a name that looks like HTML is a name: it is shown as it is and makes no element", async () => {
  const name = "<img/src=x/onerror=alert(1)>";
  const script = "</text><script>alert(2)</script>";
  await ownText(
    `start ${name}\naccept ${script}\n${name} < -> ${script}\n${script} & -> "'>\n`,
  );
  await type("#word", "<");
  await page.run(() => document.getElementById("play").focus());
  await page.press("End");
  const { status, rows } = await look();
  assert.ok(status.includes(`from ${name} to ${script}.`), status);
  assert.deepEqual(rows, [script]);
  const made = await page.run(() => ({
    images: document.querySelectorAll("img").length,
    scripts: document.querySelectorAll("script").length,
    titles: [...document.querySelectorAll(".state title")].map(
      (title) => title.textContent,
    ),
  }));
  assert.deepEqual(made, { images: 0, scripts: 1, titles: [name, script] });
  // The console has no dialog and no error, and there was no request for "x": afterEach looks at both.
});

test("a file is read as the toolkit reads it, with its byte order mark and its Windows line ends", async () => {
  const temporary = mkdtempSync(path.join(tmpdir(), "automata-file-"));
  try {
    const good = path.join(temporary, "good.fa");
    writeFileSync(good, "# From a file\r\nstart a\r\naccept b\r\na é -> b\r\n");
    await page.chooseFile("#file", [good]);
    await page.until(
      () => document.getElementById("about").textContent === "From a file",
    );
    assert.deepEqual(await states(), ["a", "b"]);

    const marked = path.join(temporary, "marked.fa");
    writeFileSync(marked, "﻿start a\n");
    await page.chooseFile("#file", [marked]);
    await page.until(() =>
      document
        .getElementById("text-error")
        .textContent.startsWith('line 1: "\\ufeffstart" is not a keyword'),
    );
  } finally {
    rmSync(temporary, { recursive: true, force: true });
  }
});

test("an automaton that is too large to draw still runs, and a DFA that grows too much is not built", async () => {
  // The symbol 12 places from the end is an a: 13 states as written, and 4096 in the DFA.
  const chain = Array.from({ length: 11 }, (_, i) => `q${i + 1} a b`)
    .flatMap((line, i) => {
      const [from] = line.split(" ");
      return [`${from} a -> q${i + 2}`, `${from} b -> q${i + 2}`];
    })
    .join("\n");
  await ownText(`start q0\naccept q12\nq0 a -> q0 q1\nq0 b -> q0\n${chain}\n`);
  await page.click("[value=dfa]");
  const note = await page.run(() => ({
    text: document.getElementById("form-note").textContent,
    form: document.querySelector("[name=form]:checked").value,
  }));
  assert.deepEqual(note, {
    text: "The subset construction passed 400 states, so the automaton is shown as written.",
    form: "written",
  });

  const ring = Array.from(
    { length: 41 },
    (_, i) => `s${i} a -> s${(i + 1) % 41}`,
  );
  await ownText(`start s0\naccept s2\n${ring.join("\n")}\n`);
  await page.until(() =>
    document
      .getElementById("drawing")
      .textContent.startsWith("41 states and 41 arrows are too many to draw"),
  );
  await type("#word", "aa");
  await page.run(() => document.getElementById("play").focus());
  await page.press("End");
  const { rows, answer } = await look();
  assert.deepEqual(rows, ["s2"]);
  assert.equal(answer, "✔ accepted");
});

// ---- The drawing, as the browser measures it ----

test("in the browser every text fits where the layout put it: names in their states, labels in their places", async () => {
  const measure = () =>
    page.run(() => {
      const wrong = [];
      const inside = (inner, outer) =>
        inner.x >= outer.x - 0.5 &&
        inner.x + inner.width <= outer.x + outer.width + 0.5;
      for (const state of document.querySelectorAll(".state")) {
        const name = state.querySelector("text");
        const rects = state.querySelectorAll("rect");
        if (!inside(name.getBBox(), rects[rects.length - 1].getBBox())) {
          wrong.push(`the name ${name.textContent} does not fit its state`);
        }
      }
      const labels = [...document.querySelectorAll(".edge text")];
      const boxes = labels.map((label) => label.getBBox());
      const rects = [...document.querySelectorAll(".state rect:first-child")];
      boxes.forEach((a, i) => {
        const hits = (b) =>
          a.x < b.x + b.width &&
          b.x < a.x + a.width &&
          a.y < b.y + b.height &&
          b.y < a.y + a.height;
        if (boxes.slice(i + 1).some(hits)) {
          wrong.push(`the label ${labels[i].textContent} is on another label`);
        }
        // The corners of a state are round, so a label may be in the corner of its rectangle.
        const on = rects
          .map((rect) => rect.getBBox())
          .filter(hits)
          .filter((b) => {
            const flat = b.width / 2 - 24;
            const x = b.x + b.width / 2;
            const y = b.y + b.height / 2;
            const dx = Math.max(a.x - x - flat, x - flat - a.x - a.width, 0);
            const dy = Math.max(a.y - y, y - a.y - a.height, 0);
            return Math.hypot(dx, dy) < 24;
          });
        if (on.length > 0) {
          wrong.push(`the label ${labels[i].textContent} is on a state`);
        }
      });
      return wrong;
    });
  for (const { file } of SAMPLES) {
    await choose("#sample", file);
    for (const form of ["written", "dfa", "minimal"]) {
      await page.click(`[value=${form}]`);
      assert.deepEqual(await measure(), [], `${file} as ${form}`);
    }
  }
  await ownText(
    "start 開始\naccept 😺😺😺😺\n開始 猫 -> WWWWWWWWWWWWWWWWWWWW\n開始 😺 -> 😺😺😺😺\nWWWWWWWWWWWWWWWWWWWW W -> 😺😺😺😺 開始\n",
  );
  assert.deepEqual(await measure(), []);
});
