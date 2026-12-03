// The parts of the page that are made for each automaton: the drawing, the transition table and the tape with the word.
// Names and symbols come from the file of the visitor, so they enter the page as text and never as markup.
import { EPSILON } from "./automaton.js";
import type { Automaton } from "./automaton.js";
import { formatSymbol } from "./format.js";
import { RADIUS } from "./layout.js";
import type { Arrow, Box, Drawing } from "./layout.js";
import type { Step } from "./run.js";

/** A part of the page that shows where the run is. The next symbol is null when there is none. */
export interface View {
  element: Element;
  show(step: Step, next: string | null): void;
}

function svg(
  tag: string,
  attributes: Record<string, string | number>,
  ...children: (Element | string)[]
): SVGElement {
  const element = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [name, value] of Object.entries(attributes)) {
    element.setAttribute(name, String(value));
  }
  element.append(...children);
  return element;
}

function html<K extends keyof HTMLElementTagNameMap>(
  tag: K,
  attributes: Record<string, string>,
  ...children: (Element | string)[]
): HTMLElementTagNameMap[K] {
  const element = document.createElement(tag);
  for (const [name, value] of Object.entries(attributes)) {
    element.setAttribute(name, value);
  }
  element.append(...children);
  return element;
}

/** A text in the middle of a rectangle, with the whole text as a tip when it was shortened. */
function caption(box: Box, shown: string, whole: string): Element[] {
  const middle = { x: box.x + box.width / 2, y: box.y + box.height / 2 };
  const text = svg("text", middle, shown);
  return shown === whole ? [text] : [text, svg("title", {}, whole)];
}

function arrow({ path, head }: Arrow): Element[] {
  return [
    svg("path", { class: "line", d: path }),
    svg("path", { class: "head", d: head }),
  ];
}

function outline(box: Box, inset: number): Element {
  return svg("rect", {
    x: box.x + inset,
    y: box.y + inset,
    width: box.width - 2 * inset,
    height: box.height - 2 * inset,
    rx: RADIUS - inset,
  });
}

/** The drawing of the automaton. The states where the run is and the arrows it took get a class. */
export function drawingView(automaton: Automaton, drawing: Drawing): View {
  const { box } = drawing;
  const edges = drawing.edges.map((edge) => {
    const symbols = edge.symbols.map(formatSymbol).join(", ");
    return svg(
      "g",
      { class: "edge" },
      ...arrow(edge),
      ...caption(edge.box, edge.label, symbols),
    );
  });
  const states = drawing.states.map((state, q) => {
    const around = {
      x: state.x - state.halfWidth,
      y: state.y - RADIUS,
      width: 2 * state.halfWidth,
      height: 2 * RADIUS,
    };
    return svg(
      "g",
      { class: automaton.accept[q] ? "state accepting" : "state" },
      outline(around, 0),
      ...(automaton.accept[q] ? [outline(around, 4)] : []),
      ...caption(around, state.label, automaton.names[q]),
    );
  });
  const element = svg(
    "svg",
    {
      role: "img",
      width: box.width,
      height: box.height,
      viewBox: `${box.x} ${box.y} ${box.width} ${box.height}`,
    },
    svg("g", { class: "edge" }, ...arrow(drawing.start)),
    ...edges,
    ...states,
  );
  return {
    element,
    show({ states: active, read, taken }) {
      states.forEach((state, q) => {
        state.classList.toggle("active", active.includes(q));
        state.classList.toggle(
          "closure",
          active.includes(q) && !read.includes(q),
        );
      });
      edges.forEach((edge, i) => {
        const { from, to } = drawing.edges[i];
        const moves = taken.filter((t) => t.from === from && t.to === to);
        const silent = moves.every(({ symbol }) => symbol === EPSILON);
        edge.classList.toggle("taken", moves.length > 0);
        edge.classList.toggle("closure", moves.length > 0 && silent);
      });
    },
  };
}

/** The transition table, marked as `fa info` marks it: → for the start, * for accepting and · for no move. */
export function tableView(automaton: Automaton): View {
  const { names, alphabet, accept, tags, delta, start } = automaton;
  const silent = delta.some((moves) => moves.has(EPSILON));
  const columns = silent ? [EPSILON, ...alphabet] : alphabet;
  const cells = names.map((_, q) =>
    columns.map((symbol) => {
      const targets = automaton.targets(q, symbol);
      const text = targets.map((to) => names[to]).join(", ");
      return html("td", {}, text || "·");
    }),
  );
  const rows = names.map((name, q) => {
    const marks = `${q === start ? "→" : ""}${accept[q] ? "*" : ""}`;
    const tag = tags[q] === null ? "" : ` [${tags[q]}]`;
    return html(
      "tr",
      {},
      html("td", { class: "marks" }, marks),
      html("th", { scope: "row" }, name + tag),
      ...cells[q],
    );
  });
  const element = html(
    "table",
    {},
    html(
      "caption",
      {},
      "The moves of each state. → is the start, * accepts and · is no move.",
    ),
    html(
      "thead",
      {},
      html(
        "tr",
        {},
        html("td", {}),
        html("th", { scope: "col" }, "state"),
        ...columns.map((symbol) =>
          html("th", { scope: "col" }, formatSymbol(symbol)),
        ),
      ),
    ),
    html("tbody", {}, ...rows),
  );
  return {
    element,
    show({ states }, next) {
      rows.forEach((row, q) => {
        const active = states.includes(q);
        row.classList.toggle("active", active);
        if (active) {
          row.setAttribute("aria-current", "true");
        } else {
          row.removeAttribute("aria-current");
        }
        cells[q].forEach((cell, i) =>
          cell.classList.toggle("next", active && columns[i] === next),
        );
      });
    },
  };
}

/** The word, one cell per symbol, with the symbols read so far and the next one marked. */
export function tapeView(word: string): {
  element: Element;
  show(position: number): void;
} {
  const symbols = [...word].map(formatSymbol);
  const cells = symbols.map((symbol) => html("li", {}, symbol));
  const element = html("ol", { class: "tape", "aria-hidden": "true" });
  element.append(
    ...(cells.length > 0 ? cells : [html("li", { class: "empty" }, "ε")]),
  );
  return {
    element,
    show(position) {
      cells.forEach((cell, i) => {
        cell.classList.toggle("read", i < position);
        cell.classList.toggle("last", i === position - 1);
      });
    },
  };
}
