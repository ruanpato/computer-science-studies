// The drawing of an automaton as numbers: where each state goes, the curve of each arrow and the place of its label.
// The states stand in columns by their distance from the start. Each arrow then takes the cheapest curve of a short
// list, where a curve costs more the more it bends, runs over states or comes close to other arrows, and each label
// takes the cheapest place along its arrow. Nothing here is random and nothing asks the browser for a measure, so one
// automaton always gives one drawing.
import { EPSILON } from "./automaton.js";
import type { Automaton } from "./automaton.js";
import { FONT_SIZE, edgeLabel, shortNames, textWidth } from "./labels.js";

export interface Point {
  x: number;
  y: number;
}

/** A rectangle by its top left corner. */
export interface Box extends Point {
  width: number;
  height: number;
}

/** A state is a circle, or a circle stretched to the sides when its name is long. */
export interface DrawnState extends Point {
  label: string;
  halfWidth: number;
}

export interface Arrow {
  /** The curve and the head, as the d of an SVG path. */
  path: string;
  head: string;
  /** Points of the curve, from one end to the other, at most SPACING apart. */
  points: Point[];
}

/** All the moves from one state to another, as one arrow. */
export interface DrawnEdge extends Arrow {
  from: number;
  to: number;
  symbols: string[];
  label: string;
  /** Where the label is, as the rectangle that its text fits in. */
  box: Box;
}

export interface Drawing {
  states: DrawnState[];
  edges: DrawnEdge[];
  start: Arrow;
  /** What the drawing covers. */
  box: Box;
}

/** Half of the height of a state. */
export const RADIUS = 24;

const LABEL_HEIGHT = FONT_SIZE + 4;
const SPACING = 8;
const HEAD = 9;
const START_LENGTH = 36;

type Cubic = [Point, Point, Point, Point];

interface Edge {
  from: number;
  to: number;
  symbols: string[];
  label: string;
}

/** The arrows of an automaton: the moves between the same two states are one. */
export function edgesOf(automaton: Automaton): Edge[] {
  return automaton.delta.flatMap((_, from) => {
    const symbols = new Map<number, string[]>();
    for (const symbol of [EPSILON, ...automaton.alphabet]) {
      for (const to of automaton.targets(from, symbol)) {
        symbols.set(to, [...(symbols.get(to) ?? []), symbol]);
      }
    }
    return [...symbols].map(([to, list]) => ({
      from,
      to,
      symbols: list,
      label: edgeLabel(list),
    }));
  });
}

export function layout(automaton: Automaton): Drawing {
  const edges = edgesOf(automaton);
  const columns = order(columnsOf(automaton, edges), edges);
  let best: Drawing | null = null;
  let fewest = Infinity;
  // A drawing whose labels do not fit is made again with more room between the states.
  for (const room of [1, 1.25, 1.6, 2, 2.5]) {
    const drawing = draw(automaton, edges, columns, room);
    const faults = conflicts(drawing);
    if (faults < fewest) {
      best = drawing;
      fewest = faults;
    }
    if (faults === 0) {
      break;
    }
  }
  return best as Drawing;
}

/**
 * How many things are where they should not be: a label on a state or on another label, and an arrow over a state
 * that is not one of its ends.
 */
export function conflicts({ states, edges }: Drawing): number {
  let count = 0;
  edges.forEach((edge, i) => {
    count += edges
      .slice(i + 1)
      .filter(({ box }) => overlap(edge.box, box)).length;
    states.forEach((state, q) => {
      const away = q !== edge.from && q !== edge.to;
      if (boxDistance(state, edge.box) < 1) {
        count += 1;
      }
      if (away && edge.points.some((p) => distance(state, p) < 2)) {
        count += 1;
      }
    });
  });
  return count;
}

// ---- Where the states go ----

/** The column of each state: its distance from the start, and the states that the start cannot reach near the rest. */
function columnsOf(automaton: Automaton, edges: Edge[]): number[][] {
  const column = new Map<number, number>();
  const spread = (root: number, at: number) => {
    column.set(root, at);
    const found = [root];
    for (const q of found) {
      for (const { from, to } of edges) {
        if (from === q && !column.has(to)) {
          column.set(to, (column.get(q) as number) + 1);
          found.push(to);
        }
      }
    }
  };
  spread(automaton.start, 0);
  automaton.names.forEach((_, q) => {
    if (!column.has(q)) {
      const known = edges
        .filter(({ from, to }) => from === q && column.has(to))
        .map(({ to }) => column.get(to) as number);
      spread(q, known.length > 0 ? Math.max(0, Math.min(...known) - 1) : 0);
    }
  });
  const columns: number[][] = [];
  for (const [q, at] of column) {
    (columns[at] ??= []).push(q);
  }
  return columns;
}

/** Orders the states of each column so that few of the arrows between neighbouring columns cross. */
function order(columns: number[][], edges: Edge[]): number[][] {
  const links = edges.filter(({ from, to }) => from !== to);
  const neighbours = new Map<number, number[]>();
  for (const { from, to } of links) {
    neighbours.set(from, [...(neighbours.get(from) ?? []), to]);
    neighbours.set(to, [...(neighbours.get(to) ?? []), from]);
  }
  let best = columns;
  let fewest = crossings(columns, links);
  let current = columns;
  for (let sweep = 0; sweep < 12 && fewest > 0; sweep += 1) {
    current = current.map((column) => [...column]);
    const forwards = sweep % 2 === 0;
    const turns = current.map((_, i) => i);
    for (const i of forwards ? turns : turns.reverse()) {
      const beside = current[i + (forwards ? -1 : 1)];
      if (beside === undefined) {
        continue;
      }
      // The place of a state is the mean place of its neighbours in the column beside.
      const place = new Map(
        current[i].map((q, index) => {
          const places = (neighbours.get(q) ?? [])
            .map((p) => beside.indexOf(p))
            .filter((at) => at >= 0)
            .map((at) => (at + 0.5) / beside.length);
          const own = (index + 0.5) / current[i].length;
          return [q, places.length > 0 ? mean(places) : own];
        }),
      );
      current[i].sort((a, b) => Number(place.get(a)) - Number(place.get(b)));
    }
    const count = crossings(current, links);
    if (count < fewest) {
      best = current;
      fewest = count;
    }
  }
  return best;
}

function mean(values: number[]): number {
  return values.reduce((sum, value) => sum + value, 0) / values.length;
}

function crossings(columns: number[][], links: Edge[]): number {
  let count = 0;
  for (let i = 0; i + 1 < columns.length; i += 1) {
    const pairs = links
      .map(({ from, to }) => [from, to])
      .map(([a, b]) => (columns[i].includes(a) ? [a, b] : [b, a]))
      .map(([a, b]) => [columns[i].indexOf(a), columns[i + 1].indexOf(b)])
      .filter(([a, b]) => a >= 0 && b >= 0);
    pairs.forEach(([a, b], k) => {
      count += pairs
        .slice(k + 1)
        .filter(([c, d]) => (a - c) * (b - d) < 0).length;
    });
  }
  return count;
}

function placeStates(
  automaton: Automaton,
  edges: Edge[],
  columns: number[][],
  room: number,
): DrawnState[] {
  const labels = shortNames(automaton.names);
  const halfWidth = labels.map((label) =>
    Math.max(RADIUS, textWidth(label) / 2 + 11),
  );
  const states: DrawnState[] = [];
  let x = 0;
  columns.forEach((column, i) => {
    const half = Math.max(...column.map((q) => halfWidth[q]));
    if (i > 0) {
      const before = columns[i - 1];
      const between = edges.filter(
        ({ from, to }) =>
          (before.includes(from) && column.includes(to)) ||
          (before.includes(to) && column.includes(from)),
      );
      const widest = Math.max(0, ...between.map((e) => textWidth(e.label)));
      x += Math.max(70, widest + 40) * room + half;
    }
    const step = 2 * RADIUS + 64 * room;
    column.forEach((q, index) => {
      const y = (index - (column.length - 1) / 2) * step;
      states[q] = { x, y, label: labels[q], halfWidth: halfWidth[q] };
    });
    x += half;
  });
  return states;
}

// ---- Distances ----

/** The distance from a point to the outline of a state; less than 0 inside of it. */
export function distance(state: DrawnState, p: Point): number {
  const flat = state.halfWidth - RADIUS;
  const dx = Math.max(Math.abs(p.x - state.x) - flat, 0);
  return Math.hypot(dx, p.y - state.y) - RADIUS;
}

/** The distance from a rectangle to the outline of a state; less than 0 when they overlap. */
export function boxDistance(state: DrawnState, box: Box): number {
  const gap = (low: number, high: number, from: number, to: number) =>
    Math.max(low - to, from - high, 0);
  const flat = state.halfWidth - RADIUS;
  const dx = gap(state.x - flat, state.x + flat, box.x, box.x + box.width);
  const dy = gap(state.y, state.y, box.y, box.y + box.height);
  return Math.hypot(dx, dy) - RADIUS;
}

export function overlap(a: Box, b: Box): boolean {
  return (
    a.x < b.x + b.width &&
    b.x < a.x + a.width &&
    a.y < b.y + b.height &&
    b.y < a.y + a.height
  );
}

// ---- Curves ----

function between(a: Point, b: Point, t: number): Point {
  return { x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t };
}

/** The two halves of a curve, split at t. */
function split([a, b, c, d]: Cubic, t: number): [Cubic, Cubic] {
  const ab = between(a, b, t);
  const bc = between(b, c, t);
  const cd = between(c, d, t);
  const abc = between(ab, bc, t);
  const bcd = between(bc, cd, t);
  const middle = between(abc, bcd, t);
  return [
    [a, ab, abc, middle],
    [middle, bcd, cd, d],
  ];
}

function pointAt(curve: Cubic, t: number): Point {
  return split(curve, t)[1][0];
}

/** The first t, after the given one, where the point of the curve is out of something. */
function leaves(
  curve: Cubic,
  after: number,
  isOut: (p: Point) => boolean,
): number {
  let inside = after;
  let outside = after + 0.02;
  while (outside < 1 && !isOut(pointAt(curve, outside))) {
    inside = outside;
    outside += 0.02;
  }
  for (let i = 0; i < 20; i += 1) {
    const middle = (inside + outside) / 2;
    if (isOut(pointAt(curve, middle))) {
      outside = middle;
    } else {
      inside = middle;
    }
  }
  return Math.min(outside, 1);
}

/** The arrow along a curve between the middles of two states, cut where it leaves the first and meets the second. */
function arrow(curve: Cubic, from: DrawnState | null, to: DrawnState): Arrow {
  const back: Cubic = [curve[3], curve[2], curve[1], curve[0]];
  const first = from ? leaves(curve, 0, (p) => distance(from, p) > 1) : 0;
  const tipAt = leaves(back, 0, (p) => distance(to, p) > 1.5);
  const tip = pointAt(back, tipAt);
  const neckAt =
    1 - leaves(back, tipAt, (p) => Math.hypot(p.x - tip.x, p.y - tip.y) > HEAD);
  const neck = pointAt(curve, neckAt);
  const [start, b, c, end] = split(
    split(curve, neckAt)[0],
    Math.min(first / neckAt, 1),
  )[1];

  const length = Math.hypot(tip.x - neck.x, tip.y - neck.y) || 1;
  const side = {
    x: ((neck.y - tip.y) / length) * (HEAD / 2),
    y: ((tip.x - neck.x) / length) * (HEAD / 2),
  };
  const left = { x: neck.x + side.x, y: neck.y + side.y };
  const right = { x: neck.x - side.x, y: neck.y - side.y };

  const visible: Cubic = [start, b, c, end];
  const rough =
    Math.hypot(b.x - start.x, b.y - start.y) +
    Math.hypot(c.x - b.x, c.y - b.y) +
    Math.hypot(end.x - c.x, end.y - c.y);
  // The fastest that a cubic moves is three times its longest side per unit of t.
  const parts = Math.max(4, Math.ceil((1.5 * rough) / SPACING));
  const points = Array.from({ length: parts + 1 }, (_, i) =>
    pointAt(visible, i / parts),
  );
  points.push(tip);
  return {
    path: `M ${write(start)} C ${write(b)}, ${write(c)}, ${write(end)}`,
    head: `M ${write(tip)} L ${write(left)} L ${write(right)} Z`,
    points,
  };
}

function write({ x, y }: Point): string {
  return `${round(x)} ${round(y)}`;
}

function round(value: number): number {
  return Math.round(value * 10) / 10 + 0; // + 0 turns -0 into 0
}

/** A curve from a to b whose middle is so many pixels to the left of the straight line, seen from a. */
function bent(a: Point, b: Point, height: number): Cubic {
  const length = Math.hypot(b.x - a.x, b.y - a.y);
  const side = {
    x: ((b.y - a.y) / length) * height * (4 / 3),
    y: (-(b.x - a.x) / length) * height * (4 / 3),
  };
  const control = (t: number): Point => {
    const p = between(a, b, t);
    return { x: p.x + side.x, y: p.y + side.y };
  };
  return [a, control(0.22), control(0.78), b];
}

const UP = -Math.PI / 2;
const DOWN = Math.PI / 2;

// The directions of a loop, the best first: above and below, and then the corners and the sides.
const LOOPS = [UP, DOWN, UP / 2, UP * 1.5, DOWN / 2, DOWN * 1.5, 0, Math.PI];

/** A curve out of a state and back into it. */
function loop(state: DrawnState, direction: number): Cubic {
  const sideways = Math.sign(round(Math.cos(direction)));
  const middle = {
    x: state.x + sideways * (state.halfWidth - RADIUS),
    y: state.y,
  };
  const control = (angle: number): Point => ({
    x: middle.x + 96 * Math.cos(direction + angle),
    y: middle.y + 96 * Math.sin(direction + angle),
  });
  return [middle, control(-0.5), control(0.5), middle];
}

// How far from the straight line the middle of an arrow can be, in pixels.
const BENDS = [18, 32, 48, 66, 88, 114, 144, 180, 222, 270];

/** The curves that an arrow can take, with what each one costs before looking at what is around it. */
function curves(
  edge: Edge,
  states: DrawnState[],
  bothWays: boolean,
): { curve: Cubic; cost: number }[] {
  const from = states[edge.from];
  const to = states[edge.to];
  if (edge.from === edge.to) {
    return LOOPS.map((direction, i) => ({
      curve: loop(from, direction),
      cost: i * 1.5,
    }));
  }
  // With arrows in both directions each one keeps to its left, so that the two never lie on each other.
  const bends = bothWays ? BENDS : [0, ...BENDS.flatMap((b) => [b, -b])];
  return bends.map((height) => ({
    curve: bent(from, to, height),
    cost: Math.abs(height) * 0.08 + (height < 0 ? 0.5 : 0),
  }));
}

// ---- What is already there ----

const CELL = 16;

/** The points of the arrows drawn so far, by the cell of a grid where they are. */
class Points {
  private cells = new Map<number, { id: number; p: Point }[]>();

  private static key(i: number, j: number): number {
    return i * 100000 + j;
  }

  private static cellOf({ x, y }: Point): number {
    return Points.key(Math.floor(x / CELL), Math.floor(y / CELL));
  }

  add(id: number, points: Point[]): void {
    for (const p of points) {
      const key = Points.cellOf(p);
      this.cells.set(key, [...(this.cells.get(key) ?? []), { id, p }]);
    }
  }

  remove(id: number, points: Point[]): void {
    for (const key of new Set(points.map(Points.cellOf))) {
      const others = this.cells.get(key)?.filter((entry) => entry.id !== id);
      this.cells.set(key, others ?? []);
    }
  }

  inside(box: Box): number {
    let count = 0;
    const right = box.x + box.width;
    const bottom = box.y + box.height;
    for (let i = Math.floor(box.x / CELL); i <= right / CELL; i += 1) {
      for (let j = Math.floor(box.y / CELL); j <= bottom / CELL; j += 1) {
        for (const { p } of this.cells.get(Points.key(i, j)) ?? []) {
          if (p.x > box.x && p.x < right && p.y > box.y && p.y < bottom) {
            count += 1;
          }
        }
      }
    }
    return count;
  }
}

function around({ x, y }: Point, radius: number): Box {
  return {
    x: x - radius,
    y: y - radius,
    width: 2 * radius,
    height: 2 * radius,
  };
}

// ---- The whole drawing ----

function draw(
  automaton: Automaton,
  edges: Edge[],
  columns: number[][],
  room: number,
): Drawing {
  const states = placeStates(automaton, edges, columns, room);
  const points = new Points();

  const first = states[automaton.start];
  const tail = { x: first.x - first.halfWidth - START_LENGTH, y: first.y };
  const start = arrow(
    [tail, between(tail, first, 1 / 3), between(tail, first, 2 / 3), first],
    null,
    first,
  );
  // The arrow of the start counts as several, so that the others keep away from it.
  points.add(-1, [...start.points, ...start.points, ...start.points]);

  const arrows = chooseArrows(edges, states, points);
  const boxes = chooseLabels(edges, states, arrows, points);
  const drawn = edges.map((edge, i) => ({
    ...edge,
    ...arrows[i],
    box: boxes[i],
  }));
  return { states, edges: drawn, start, box: cover(states, drawn, start) };
}

function chooseArrows(
  edges: Edge[],
  states: DrawnState[],
  points: Points,
): Arrow[] {
  const options = edges.map((edge) => {
    const back = edges.some((e) => e.from === edge.to && e.to === edge.from);
    return curves(edge, states, back).map(({ curve, cost }) => {
      const drawn = arrow(curve, states[edge.from], states[edge.to]);
      return { drawn, cost: cost + overStates(drawn, edge, states) };
    });
  });

  // The shortest arrows choose first. Then each one chooses again, knowing where the others went.
  const span = ({ from, to }: Edge) =>
    Math.hypot(states[from].x - states[to].x, states[from].y - states[to].y);
  const turns = edges
    .map((_, i) => i)
    .sort((a, b) => span(edges[a]) - span(edges[b]) || a - b);
  const chosen: Arrow[] = [];
  for (let pass = 0, changed = true; changed && pass < 6; pass += 1) {
    changed = false;
    for (const i of turns) {
      if (chosen[i]) {
        points.remove(i, chosen[i].points);
      }
      const ends = [states[edges[i].from], states[edges[i].to]];
      const best = cheapest(options[i], ({ drawn, cost }, limit) => {
        let total = cost;
        for (const p of drawn.points) {
          if (total >= limit) {
            break;
          }
          if (ends.every((state) => distance(state, p) > 20)) {
            total += points.inside(around(p, 9));
          }
        }
        return total;
      }).drawn;
      changed ||= best !== chosen[i];
      chosen[i] = best;
      points.add(i, best.points);
    }
  }
  return chosen;
}

/** What it costs an arrow to run over the states that are not its ends, or close to them. */
function overStates(drawn: Arrow, edge: Edge, states: DrawnState[]): number {
  let cost = 0;
  states.forEach((state, q) => {
    if (q !== edge.from && q !== edge.to) {
      for (const p of drawn.points) {
        const away = distance(state, p);
        cost += away < 3 ? 80 : away < 12 ? 6 : 0;
      }
    }
  });
  return cost;
}

/** The option that costs the least; the first one of several. The limit lets a cost stop when it is already too much. */
function cheapest<T>(
  options: T[],
  cost: (option: T, limit: number) => number,
): T {
  let best = options[0];
  let least = Infinity;
  for (const option of options) {
    const value = cost(option, least);
    if (value < least) {
      best = option;
      least = value;
    }
  }
  return best;
}

// The places of a label along its arrow, the best first, and how far from the arrow it can be.
const PLACES = [0.5, 0.42, 0.58, 0.34, 0.66, 0.26, 0.74, 0.18, 0.82];
const GAPS = [4, 12];

function chooseLabels(
  edges: Edge[],
  states: DrawnState[],
  arrows: Arrow[],
  points: Points,
): Box[] {
  const options = edges.map((edge, i) =>
    labelPlaces(edge, arrows[i]).map(({ box, cost }) => {
      const close = states.filter((state) => boxDistance(state, box) < 2);
      return {
        box,
        cost: cost + 500 * close.length + 12 * points.inside(box),
      };
    }),
  );
  const boxes: Box[] = [];
  for (let pass = 0, changed = true; changed && pass < 6; pass += 1) {
    changed = false;
    options.forEach((places, i) => {
      const best = cheapest(places, ({ box, cost }) => {
        const wide = {
          x: box.x - 3,
          y: box.y - 1,
          width: box.width + 6,
          height: box.height + 2,
        };
        const taken = boxes.filter(
          (other, j) => j !== i && overlap(wide, other),
        );
        return cost + 500 * taken.length;
      }).box;
      changed ||= best !== boxes[i];
      boxes[i] = best;
    });
  }
  return boxes;
}

function labelPlaces(
  { label }: Edge,
  { points }: Arrow,
): { box: Box; cost: number }[] {
  const width = textWidth(label) + 2;
  const chord = { from: points[0], to: points[points.length - 1] };
  const peak = points[Math.floor(points.length / 2)];
  const middle = between(chord.from, chord.to, 0.5);
  return GAPS.flatMap((gap) =>
    PLACES.flatMap((t) => {
      const at = Math.round(t * (points.length - 1));
      const p = points[at];
      const a = points[Math.max(0, at - 1)];
      const b = points[Math.min(points.length - 1, at + 1)];
      const length = Math.hypot(b.x - a.x, b.y - a.y) || 1;
      const normal = { x: (b.y - a.y) / length, y: -(b.x - a.x) / length };
      return [1, -1].map((side) => {
        const n = { x: normal.x * side, y: normal.y * side };
        // The middle of the rectangle goes out until its nearest side clears the arrow.
        const reach =
          (Math.abs(n.x) * width + Math.abs(n.y) * LABEL_HEIGHT) / 2 + gap;
        const box = {
          x: p.x + n.x * reach - width / 2,
          y: p.y + n.y * reach - LABEL_HEIGHT / 2,
          width,
          height: LABEL_HEIGHT,
        };
        // The outer side of a bent arrow, and above a straight one.
        const out = n.x * (peak.x - middle.x) + n.y * (peak.y - middle.y);
        const good = Math.abs(out) > 4 ? out > 0 : n.y < 0 || n.x > 0.9;
        return {
          box,
          cost: Math.abs(t - 0.5) * 12 + (good ? 0 : 4) + (gap - GAPS[0]),
        };
      });
    }),
  );
}

/** The rectangle that holds the whole drawing, with a margin. */
function cover(states: DrawnState[], edges: DrawnEdge[], start: Arrow): Box {
  const margin = 10;
  const corners: Point[] = [
    ...states.flatMap(({ x, y, halfWidth }) => [
      { x: x - halfWidth, y: y - RADIUS },
      { x: x + halfWidth, y: y + RADIUS },
    ]),
    ...edges.flatMap(({ box, points }) => [
      box,
      { x: box.x + box.width, y: box.y + box.height },
      ...points,
    ]),
    ...start.points,
  ];
  const x = Math.floor(Math.min(...corners.map((p) => p.x)) - margin);
  const y = Math.floor(Math.min(...corners.map((p) => p.y)) - margin);
  const right = Math.ceil(Math.max(...corners.map((p) => p.x)) + margin);
  const bottom = Math.ceil(Math.max(...corners.map((p) => p.y)) + margin);
  return { x, y, width: right - x, height: bottom - y };
}
