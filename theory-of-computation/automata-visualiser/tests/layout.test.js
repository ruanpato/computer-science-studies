// The geometry of the drawings, measured here and not with the functions that made them: the samples of the toolkit, their
// DFAs and minimal DFAs, its random automata and the automata of its expressions, 250 in all.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { Automaton } from "../build/js/automaton.js";
import { parse } from "../build/js/format.js";
import { edgeLabel, shortNames, textWidth } from "../build/js/labels.js";
import { RADIUS, edgesOf, layout } from "../build/js/layout.js";

const answers = JSON.parse(
  readFileSync(
    new URL("../../automata/testdata/answers.json", import.meta.url),
    "utf8",
  ),
);

/** Every automaton of the answers that the page would draw, with its drawing. */
const drawings = [...answers.files, ...answers.expressions]
  .filter((entry) => entry.dfa)
  .flatMap((entry, i) =>
    ["format", "dfa", "min"].map((form) => {
      const name = `${entry.file ?? entry.expr ?? `automaton ${i}`} (${form})`;
      return {
        name,
        text: entry[form],
        automaton: parse(entry[form]).automaton,
      };
    }),
  )
  .filter(({ automaton }) => automaton.size <= 40)
  .map((each) => ({ ...each, drawing: layout(each.automaton) }));

const forEach = (check) =>
  drawings.forEach((each) => check(each.drawing, each.name, each.automaton));

/** The distance between the lines that state A and B have in their middle; a circle has a line of length 0. */
function between(a, b) {
  const flat = a.halfWidth + b.halfWidth - 2 * RADIUS;
  return Math.hypot(Math.max(Math.abs(a.x - b.x) - flat, 0), a.y - b.y);
}

const asState = ({ x, y }) => ({ x, y, halfWidth: RADIUS });
const gap = (state, p) => between(state, asState(p)) - RADIUS;

test("no state is on another one, and there is room between them for an arrow", () => {
  assert.ok(drawings.length >= 250, `only ${drawings.length} drawings`);
  forEach(({ states }, name, automaton) => {
    assert.equal(states.length, automaton.size);
    states.forEach((a, q) => {
      for (const b of states.slice(q + 1)) {
        const room = between(a, b) - 2 * RADIUS;
        assert.ok(room >= 40, `${name}: ${a.label} and ${b.label}, ${room}`);
      }
    });
  });
});

test("every name fits in its state, also inside the second line of an accepting one", () => {
  forEach(({ states }, name) => {
    for (const { label, halfWidth } of states) {
      assert.ok(textWidth(label) <= 2 * (halfWidth - 5), `${name}: ${label}`);
    }
  });
});

test("there is one arrow for each pair of states with a move, with all its symbols", () => {
  forEach(({ edges }, name, automaton) => {
    const moves = automaton.delta.flatMap((map, from) =>
      [...map].flatMap(([symbol, list]) =>
        list.map((to) => `${from} ${to} ${symbol}`),
      ),
    );
    const drawn = edges.flatMap(({ from, to, symbols }) =>
      symbols.map((symbol) => `${from} ${to} ${symbol}`),
    );
    assert.deepEqual(drawn.sort(), moves.sort(), name);
    const pairs = new Set(edges.map(({ from, to }) => `${from} ${to}`));
    assert.equal(pairs.size, edges.length, name);
  });
});

test("an arrow goes from the outline of one state to the outline of the other, and a loop comes back", () => {
  forEach(({ states, edges, start }, name, automaton) => {
    for (const { from, to, label, points } of edges) {
      const what = `${name}: ${states[from].label} ${label} ${states[to].label}`;
      const first = gap(states[from], points[0]);
      const last = gap(states[to], points[points.length - 1]);
      assert.ok(first >= 0 && first < 3, `${what} starts at ${first}`);
      assert.ok(last >= 0 && last < 3, `${what} ends at ${last}`);
      if (from === to) {
        const farthest = Math.max(...points.map((p) => gap(states[from], p)));
        assert.ok(farthest > 25, `${what} is too small to see`);
      }
      const steps = points
        .slice(1)
        .map((p, i) => Math.hypot(p.x - points[i].x, p.y - points[i].y));
      assert.ok(Math.max(...steps) < 12, `${what} has a hole in its points`);
    }
    const tip = start.points[start.points.length - 1];
    const touch = gap(states[automaton.start], tip);
    assert.ok(touch >= 0 && touch < 3, `${name}: the start`);
  });
});

test("no arrow runs over a state that is not one of its ends", () => {
  forEach(({ states, edges }, name) => {
    for (const { from, to, points, label } of edges) {
      states.forEach((state, q) => {
        if (q !== from && q !== to) {
          const nearest = Math.min(...points.map((p) => gap(state, p)));
          const what = `${states[from].label} ${label} ${states[to].label}`;
          assert.ok(nearest > 1, `${name}: ${what} over ${state.label}`);
        }
      });
    }
  });
});

test("the arrows between two states, one in each direction, are apart", () => {
  let pairs = 0;
  forEach(({ edges }, name) => {
    for (const a of edges) {
      const b = edges.find((e) => e.from === a.to && e.to === a.from);
      if (b && a.from < a.to) {
        pairs += 1;
        const middle = a.points[Math.floor(a.points.length / 2)];
        const nearest = Math.min(
          ...b.points.map((p) => Math.hypot(p.x - middle.x, p.y - middle.y)),
        );
        assert.ok(nearest > 15, `${name}: ${a.label} and ${b.label}`);
      }
    }
  });
  assert.ok(pairs > 50, `only ${pairs} pairs`);
});

test("no label is on a state or on another label", () => {
  forEach(({ states, edges }, name) => {
    edges.forEach(({ box, label }, i) => {
      assert.ok(textWidth(label) <= box.width, `${name}: ${label}`);
      for (const other of edges.slice(i + 1)) {
        const apart =
          box.x + box.width <= other.box.x ||
          other.box.x + other.box.width <= box.x ||
          box.y + box.height <= other.box.y ||
          other.box.y + other.box.height <= box.y;
        assert.ok(apart, `${name}: ${label} and ${other.label}`);
      }
      // The points of the rectangle, four pixels apart.
      for (let x = box.x; x <= box.x + box.width; x += 4) {
        for (let y = box.y; y <= box.y + box.height; y += 4) {
          for (const state of states) {
            assert.ok(
              gap(state, { x, y }) > 0,
              `${name}: ${label} on ${state.label}`,
            );
          }
        }
      }
    });
  });
});

test("the box of the drawing holds everything", () => {
  forEach(({ states, edges, start, box }, name) => {
    const corners = [
      ...states.flatMap(({ x, y, halfWidth }) => [
        { x: x - halfWidth, y: y - RADIUS },
        { x: x + halfWidth, y: y + RADIUS },
      ]),
      ...edges.flatMap((edge) => [
        ...edge.points,
        edge.box,
        { x: edge.box.x + edge.box.width, y: edge.box.y + edge.box.height },
      ]),
      ...start.points,
    ];
    for (const { x, y } of corners) {
      assert.ok(x > box.x && x < box.x + box.width, name);
      assert.ok(y > box.y && y < box.y + box.height, name);
    }
    for (const { path, head } of [...edges, start]) {
      assert.match(path + head, /^[MCLZ0-9 .,-]+$/, name);
    }
  });
});

test("one automaton always gives the same drawing", () => {
  for (const { name, text, drawing } of drawings) {
    assert.deepEqual(layout(parse(text).automaton), drawing, name);
  }
});

test("an automaton of 40 states and 100 arrows, the largest that the page draws, is drawn without a state on another", () => {
  // A generator of Lehmer, so that the automaton is always the same one.
  let seed = 145;
  const draw = (n) => {
    seed = (seed * 48271) % (2 ** 31 - 1);
    return seed % n;
  };
  const automaton = new Automaton();
  for (let q = 0; q < 40; q += 1) {
    automaton.addState();
  }
  for (let q = 1; q < 40; q += 1) {
    automaton.addMove(draw(q), "a", q);
  }
  while (edgesOf(automaton).length < 100) {
    automaton.addMove(draw(40), "bc"[draw(2)], draw(40));
  }
  const { states, edges } = layout(automaton);
  assert.equal(edges.length, 100);
  states.forEach((a, q) =>
    states
      .slice(q + 1)
      .forEach((b) => assert.ok(between(a, b) - 2 * RADIUS >= 40)),
  );
});

test("a long name loses its middle, and two that become the same get their numbers", () => {
  assert.deepEqual(shortNames(["q0", "{locked,relocked}"]), [
    "q0",
    "{locked,relocked}",
  ]);
  assert.deepEqual(shortNames(["{idle,meow,m,me,meo}x"]), [
    "{idle,meow,…me,meo}x",
  ]);
  const twins = [
    "abcdefghijklmnop-1-qrstuvwxyz",
    "abcdefghijklmnop-2-qrstuvwxyz",
  ];
  assert.deepEqual(shortNames(["q", ...twins]), [
    "q",
    "abcdefghijk… #1",
    "abcdefghijk… #2",
  ]);
});

test("a label lists its symbols, and a long one uses ranges and counts what does not fit", () => {
  assert.equal(edgeLabel(["", "+", "-"]), "ε, +, -");
  assert.equal(edgeLabel([" ", "#", "ε"]), "\\s, \\#, \\ε");
  assert.equal(edgeLabel([..."0123456789"]), "[0-9]");
  assert.equal(edgeLabel([..."0123456789ABCabcdefgh"]), "[0-9], [A-C], [a-h]");
  const ascii = Array.from({ length: 95 }, (_, i) =>
    String.fromCharCode(32 + i),
  );
  const label = edgeLabel(ascii);
  assert.match(label, /, \+\d+ more$/);
  assert.ok(label.length <= 22, label);
});
