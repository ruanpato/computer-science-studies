// The page from end to end, without a browser: build/page/binomial.js runs in a sandbox with a small stand-in
// for the document, holding the elements of build/page/index.html with their first values, and the test
// types into the fields and clicks the examples as a visitor would.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import vm from "node:vm";
import { bundle } from "../scripts/bundle.js";

const page = new URL("../build/page/", import.meta.url);
const html = readFileSync(new URL("index.html", page), "utf8");
const script = readFileSync(new URL("binomial.js", page), "utf8");

class Element {
  constructor(tag, attributes = {}) {
    this.tag = tag;
    this.attributes = { ...attributes };
    this.value = attributes.value ?? "";
    this.children = [];
    this.textContent = "";
    this.innerHTML = "";
    this.className = attributes.class ?? "";
    this.listeners = {};
    const names = () => this.className.split(" ").filter(Boolean);
    this.classList = {
      add: (name) => {
        this.className = [...new Set([...names(), name])].join(" ");
      },
      remove: (name) => {
        this.className = names()
          .filter((each) => each !== name)
          .join(" ");
      },
      contains: (name) => names().includes(name),
    };
  }
  setAttribute(name, value) {
    this.attributes[name] = String(value);
  }
  addEventListener(type, listener) {
    (this.listeners[type] ??= []).push(listener);
  }
  dispatch(type) {
    for (const listener of this.listeners[type] ?? []) {
      listener({ type, preventDefault() {} });
    }
  }
  append(...children) {
    this.children.push(...children);
  }
  replaceChildren(...children) {
    this.children = children;
  }
  get text() {
    return (
      this.textContent + this.children.map((child) => child.text).join(" ")
    );
  }
}

// The elements of index.html that have an id, with their attributes; the select starts at its first option.
function loadDocument() {
  const elements = {};
  for (const match of html.matchAll(/<(\w+)\s([^>]*\bid="[^"]+"[^>]*)>/g)) {
    const attributes = Object.fromEntries(
      [...match[2].matchAll(/([\w-]+)="([^"]*)"/g)].map((pair) =>
        pair.slice(1),
      ),
    );
    const element = new Element(match[1], attributes);
    if (match[1] === "select") {
      element.value = "exactly";
    }
    elements[attributes.id] = element;
  }
  return {
    elements,
    readyState: "complete",
    getElementById: (id) => elements[id] ?? null,
    createElement: (tag) => new Element(tag),
  };
}

function open() {
  const document = loadDocument();
  vm.runInNewContext(script, { document });
  return document.elements;
}

function type(elements, id, value) {
  elements[id].value = value;
  elements[id].dispatch("input");
}

test("the page opens with Sir Pounce's numbers and shows P(X = 13) for n = 20 and p = 0.42", () => {
  const elements = open();
  assert.equal(
    elements.answer.textContent,
    "P(X = 13) = 0.021660, or 2.17%: the probability of exactly 13 successes in 20 trials.",
  );
  assert.equal(elements.failure.value, "0.580000");
  assert.equal(elements.probabilities.children.length, 5);
  assert.equal(elements.probabilities.children[0].className, "chosen");
  assert.match(elements.summary.text, /Mean n p 8\.4000/);
  assert.match(elements.chart.innerHTML, /^<svg /);
});

test("choosing another condition marks its row and its answer", () => {
  const elements = open();
  elements.condition.value = "atLeast";
  elements.condition.dispatch("change");
  assert.match(
    elements.answer.textContent,
    /^P\(X ≥ 13\) = 0\.032386, or 3\.24%/,
  );
  assert.deepEqual(
    elements.probabilities.children.map((row) => row.className),
    ["", "", "", "chosen", ""],
  );
});

test("a wrong value marks its field, says what to type and greys out the results, but q still follows p", () => {
  const elements = open();
  type(elements, "trials", "1001");
  assert.equal(elements.trials.attributes["aria-invalid"], "true");
  assert.match(elements["trials-error"].textContent, /from 1 to 1000/);
  assert.ok(elements.results.classList.contains("stale"));
  assert.equal(elements.failure.value, "0.580000");
  type(elements, "trials", "20");
  assert.equal(elements.trials.attributes["aria-invalid"], "false");
  assert.equal(elements["trials-error"].textContent, "");
  assert.ok(!elements.results.classList.contains("stale"));
});

test("each example fills the form and tells its story", () => {
  const elements = open();
  const buttons = elements.scenarios.children.map((item) => item.children[0]);
  assert.equal(buttons.length, 5);
  const popcorn = buttons.find(
    (button) => button.textContent === "Grandpa Olavo's popcorn",
  );
  popcorn.dispatch("click");
  assert.equal(elements.trials.value, "500");
  assert.equal(elements.condition.value, "below");
  assert.match(elements.story.textContent, /^Grandpa Olavo's popcorn machine/);
  assert.match(
    elements.answer.textContent,
    /^P\(X < 480\) = 0\.079797, or 7\.98%/,
  );
});

test("the joined script compiles, and joining stops at a line it cannot drop", () => {
  assert.doesNotThrow(() => new vm.Script(script));
  assert.doesNotMatch(script, /^\s*(import|export)\b/m);
  assert.throws(
    () => bundle([["broken.js", "export default 1;"]]),
    /broken\.js: cannot join the line "export default 1;"/,
  );
});
