// The smaller parts, without a browser: the buttons of the animation with a clock that the test moves, the sentences of
// a run, the list of samples, the script that joins the modules, and the contrast of the colours.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { parse } from "../build/js/format.js";
import { Player } from "../build/js/player.js";
import { accepts, trace } from "../build/js/run.js";
import { SAMPLES } from "../build/js/samples.js";
import { describe, tell, verdict } from "../build/js/story.js";
import { join, sampleFiles } from "../scripts/build-page.js";

// ---- The animation ----

/** A clock that only moves when the test says so. */
class FakeClock {
  waiting = new Map();
  now = 0;
  set(action, milliseconds) {
    const timer = this.waiting.size + this.now + 1;
    this.waiting.set(timer, { action, at: this.now + milliseconds });
    return timer;
  }
  clear(timer) {
    this.waiting.delete(timer);
  }
  move(milliseconds) {
    this.now += milliseconds;
    for (const [timer, { action, at }] of [...this.waiting]) {
      if (at <= this.now) {
        this.waiting.delete(timer);
        action();
      }
    }
  }
}

function newPlayer(last) {
  const clock = new FakeClock();
  const seen = [];
  const player = new Player(clock, () => seen.push(player.position));
  player.load(last);
  return { clock, player, seen };
}

test("play goes one step per beat of the clock, and stops at the last step", () => {
  const { clock, player, seen } = newPlayer(3);
  player.play();
  assert.equal(player.playing, true);
  clock.move(999);
  assert.equal(player.position, 0);
  clock.move(1);
  assert.equal(player.position, 1);
  clock.move(1000);
  clock.move(1000);
  assert.equal(player.atEnd, true);
  assert.equal(player.playing, false);
  assert.equal(clock.waiting.size, 0);
  assert.deepEqual(seen, [0, 0, 1, 2, 3]);
});

test("pause holds the position, and play goes on from there", () => {
  const { clock, player } = newPlayer(5);
  player.play();
  clock.move(1000);
  player.pause();
  clock.move(60_000);
  assert.equal(player.position, 1);
  player.delay = 400;
  player.play();
  clock.move(400);
  assert.equal(player.position, 2);
});

test("a step by hand pauses, stays between the first and the last step, and play at the end starts over", () => {
  const { clock, player } = newPlayer(2);
  player.play();
  player.goTo(1);
  assert.equal(player.playing, false);
  clock.move(60_000);
  assert.equal(player.position, 1);
  player.goTo(Infinity);
  assert.equal(player.position, 2);
  player.goTo(player.position + 1);
  assert.equal(player.position, 2);
  player.play();
  assert.equal(player.position, 0);
  player.goTo(-1);
  assert.equal(player.position, 0);
});

test("a new word stops the run of the old one, and the empty word has nothing to play", () => {
  const { clock, player } = newPlayer(4);
  player.play();
  player.load(0);
  assert.equal(clock.waiting.size, 0);
  player.play();
  assert.equal(player.playing, false);
  assert.equal(player.atStart && player.atEnd, true);
});

// ---- The sentences ----

const story = (text, word) => {
  const { automaton } = parse(text);
  const steps = trace(automaton, word);
  return steps.map((_, i) => tell(automaton, word, steps, i));
};

test("the sentences of a run say each step, and the answer with its reason at the end", () => {
  const text = "start a\naccept c d\na x -> b\nb ε -> c\na y -> d c\n";
  assert.deepEqual(story(text, "x"), [
    "Before the first symbol: the start state, a.",
    "Symbol 1 of 1, x: from a to b. By ε-moves, also c. The word “x” is accepted: it can end in c, which accepts.",
  ]);
  assert.match(story(text, "y")[1], /it can end in c, d, which accept\.$/);
  assert.deepEqual(story(text, ""), [
    "Before the first symbol: the start state, a. The word ε, the empty word is rejected: it ends in a, and none accepts.",
  ]);
  assert.match(
    story(text, "xy")[2],
    /to nowhere, because there is no move\. The word “xy” is rejected: the run is stuck\.$/,
  );
  assert.match(
    story(text, "xyx")[2],
    /the run is stuck, and the last symbol is not read\.$/,
  );
});

test("the answer is not known before the last step", () => {
  const { automaton } = parse("start a\naccept a\na x -> a\n");
  const steps = trace(automaton, "xx");
  assert.deepEqual(
    steps.map((_, i) => verdict(automaton, steps, i)),
    [null, null, "accepted"],
  );
});

test("the summary says the kind, the sizes and the alphabet, or only its size when it is long", () => {
  const { automaton, kind } = parse("start a\na \\s -> b\na ε -> b\n");
  assert.equal(
    describe(automaton, kind),
    "Nondeterministic automaton with ε-moves (ε-NFA): 2 states, 0 accepting; alphabet {\\s}.",
  );
  const letters = [..."abcdefghijklmnopqrstuvwxyz"].join(" ");
  const long = parse(`start a\nalphabet ${letters}\n`);
  assert.match(
    describe(long.automaton, long.kind),
    /1 state, .* 26 symbols\.$/,
  );
});

// ---- The samples ----

test("the list has every sample of the toolkit once, with words that are accepted and words that are not", () => {
  const files = sampleFiles();
  assert.deepEqual(
    SAMPLES.map(({ file }) => file).sort(),
    Object.keys(files).sort(),
  );
  for (const { file, title, words } of SAMPLES) {
    const { automaton, kind } = parse(files[file]);
    const name = { dfa: "(DFA)", nfa: "(NFA)", enfa: "(ε-NFA)" }[kind];
    assert.ok(title.endsWith(name), title);
    const verdicts = words.map((word) => accepts(automaton, word));
    assert.equal(verdicts[0], true, `the first word of ${file}`);
    assert.ok(verdicts.includes(false), file);
  }
});

// ---- The script of the page ----

const joined = (modules) =>
  new Function(
    `${join("main", (name) => modules[name].join("\n"))}\nreturn mainModule;`,
  )();

test("the modules are joined in the order they need each other, and each keeps its own names", () => {
  const result = joined({
    main: [
      'import { double, value as two } from "./b.js";',
      'import { value } from "./c.js";',
      "const local = 'main';",
      "export const answer = [double(two), value, local];",
    ],
    b: [
      'import { value as three } from "./c.js";',
      "const local = 'b';",
      "export const value = 2;",
      "export function double(x) {",
      "  return local + x * 2 + three;",
      "}",
    ],
    c: ["export const value = 3;", "export {};"],
  });
  assert.deepEqual(result.answer, ["b43", 3, "main"]);
});

test("the script stops at an import or an export that it cannot join", () => {
  const refused = (line) =>
    assert.throws(() => joined({ main: [line] }), /^Error: main\.js: cannot/);
  refused('import * as all from "./b.js";');
  refused('import fs from "node:fs";');
  refused("export default 1;");
  refused('export { a } from "./b.js";');
  assert.throws(
    () =>
      joined({
        main: ['import { a } from "./b.js";'],
        b: ['import { x } from "./main.js";', "export const a = 1;"],
      }),
    /import each other/,
  );
});

// ---- The colours ----

/** The contrast of two colours, as WCAG 2 defines it. */
function contrast(a, b) {
  const luminance = (colour) => {
    const [red, green, blue] = [1, 3, 5].map((at) => {
      const c = parseInt(colour.slice(at, at + 2), 16) / 255;
      return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4;
    });
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue;
  };
  const [light, dark] = [luminance(a), luminance(b)].sort((x, y) => y - x);
  return (light + 0.05) / (dark + 0.05);
}

test("the texts have a contrast of at least 4.5 to 1 and the lines of at least 3 to 1, in light and in dark", () => {
  assert.equal(contrast("#000000", "#ffffff").toFixed(2), "21.00");
  const css = readFileSync(
    new URL("../public/style.css", import.meta.url),
    "utf8",
  );
  const themes = [...css.matchAll(/:root \{([^}]*)\}/g)].map(([, body]) =>
    Object.fromEntries(
      [...body.matchAll(/--([\w-]+): (#[0-9a-f]{6});/g)].map((m) => m.slice(1)),
    ),
  );
  assert.equal(themes.length, 2);
  const texts = [
    ["text", ["page", "panel", "state"]],
    ["muted", ["page", "panel"]],
    ["accent", ["page"]],
    ["on-accent", ["accent"]],
    ["on-active", ["active"]],
    ["active-line", ["page"]],
    ["accepted", ["panel"]],
    ["error", ["panel"]],
  ];
  const lines = [
    ["line", ["page"]],
    ["border", ["page", "panel"]],
    ["text", ["state"]],
    ["active-line", ["page", "panel"]],
    ["accent", ["panel"]],
  ];
  for (const theme of themes) {
    for (const [pairs, least] of [
      [texts, 4.5],
      [lines, 3],
    ]) {
      for (const [front, backs] of pairs) {
        for (const back of backs) {
          const value = contrast(theme[front], theme[back]);
          assert.ok(value >= least, `${front} on ${back}: ${value.toFixed(2)}`);
        }
      }
    }
  }
});
