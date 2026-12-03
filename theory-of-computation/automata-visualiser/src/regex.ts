// Regular expressions and Thompson's construction, as in ../../automata/regex.go and ../../automata/thompson.go: the
// same syntax, the same messages, and the same states in the same order.
import { Automaton, EPSILON, compareSymbols } from "./automaton.js";
import { quote } from "./format.js";

/** A mistake in an expression, at a position counted from 1 in characters. */
export class ExpressionError extends Error {
  readonly column: number;

  constructor(column: number, message: string) {
    super(`column ${column}: ${message}`);
    this.column = column;
  }
}

export type Expression =
  | { op: "empty" | "epsilon" | "any" }
  | { op: "symbol"; symbol: string }
  | { op: "class"; negated: boolean; symbols: string[] }
  | { op: "concat" | "union"; parts: Expression[] }
  | { op: "star" | "plus" | "optional"; part: Expression };

const REPEATS = new Map([
  ["*", "star"],
  ["+", "plus"],
  ["?", "optional"],
] as const);

// What . and a negated class mean when there is no other alphabet: the printable ASCII, the tab and the newline.
const DEFAULT_ALPHABET = [
  "\t",
  "\n",
  ...Array.from({ length: 95 }, (_, i) => String.fromCharCode(0x20 + i)),
];

// A class with more symbols than this would fill the page with one label; the toolkit has no such limit.
const MAX_CLASS = 1000;

export function parseExpression(source: string): Expression {
  const chars = [...source];
  let at = 0;
  const fail = (message: string, position = at): never => {
    throw new ExpressionError(position + 1, message);
  };

  function union(): Expression {
    const parts = [concat()];
    while (chars[at] === "|") {
      at += 1;
      parts.push(concat());
    }
    return parts.length === 1 ? parts[0] : { op: "union", parts };
  }

  function concat(): Expression {
    const parts: Expression[] = [];
    while (at < chars.length && chars[at] !== "|" && chars[at] !== ")") {
      parts.push(repeat());
    }
    if (parts.length === 0) {
      return { op: "epsilon" };
    }
    return parts.length === 1 ? parts[0] : { op: "concat", parts };
  }

  function repeat(): Expression {
    let part = atom();
    for (;;) {
      const op = REPEATS.get(chars[at] as "*" | "+" | "?");
      if (op === undefined) {
        return part;
      }
      part = { op, part };
      at += 1;
    }
  }

  function atom(): Expression {
    const open = at;
    const c = chars[at];
    switch (c) {
      case "(": {
        at += 1;
        const inside = union();
        if (chars[at] !== ")") {
          fail("this ( is never closed", open);
        }
        at += 1;
        return inside;
      }
      case "[":
        return symbolClass();
      case ".":
        at += 1;
        return { op: "any" };
      case "ε":
        at += 1;
        return { op: "epsilon" };
      case "∅":
        at += 1;
        return { op: "empty" };
      case "*":
      case "+":
      case "?":
        return fail(
          `${quote(c, "'")} has nothing to repeat: escape it as \\${c} to match it`,
        );
      case "]":
        return fail("unexpected ]: escape it as \\] to match it");
    }
    return { op: "symbol", symbol: symbol() };
  }

  /** One symbol, plain or after a backslash. */
  function symbol(): string {
    const c = chars[at];
    if (c !== "\\") {
      at += 1;
      return c;
    }
    const escaped = chars[at + 1];
    if (escaped === undefined) {
      fail("a backslash ends the expression: write \\\\ for a backslash");
    }
    if (/^[A-Za-mo-su-z0-9]$/.test(escaped)) {
      fail(
        `unknown escape \\${escaped}: only \\n, \\t and a backslash before punctuation are known`,
      );
    }
    at += 2;
    return escaped === "n" ? "\n" : escaped === "t" ? "\t" : escaped;
  }

  function symbolClass(): Expression {
    const open = at;
    at += 1;
    const negated = chars[at] === "^";
    if (negated) {
      at += 1;
    }
    if (chars[at] === "]") {
      fail("empty class []: write ∅ for the empty language");
    }
    const symbols = new Set<string>();
    while (chars[at] !== "]") {
      if (at >= chars.length) {
        fail("this [ is never closed", open);
      }
      const low = symbol();
      let high = low;
      if (chars[at] === "-" && at + 1 < chars.length && chars[at + 1] !== "]") {
        at += 1;
        high = symbol();
        if (compareSymbols(high, low) < 0) {
          fail(`range ${low}-${high} is backwards`);
        }
      }
      const first = low.codePointAt(0) as number;
      const last = high.codePointAt(0) as number;
      if (last - first >= MAX_CLASS) {
        fail(`the page takes ranges of up to ${MAX_CLASS} symbols`);
      }
      for (let code = first; code <= last; code += 1) {
        symbols.add(String.fromCodePoint(code));
      }
    }
    at += 1;
    return { op: "class", negated, symbols: [...symbols].sort(compareSymbols) };
  }

  const expression = union();
  if (at < chars.length) {
    fail(`unexpected ${quote(chars[at], "'")}: a ) has no matching (`);
  }
  return expression;
}

/** The expressions inside of one. */
function inner(expression: Expression): Expression[] {
  if ("parts" in expression) {
    return expression.parts;
  }
  return "part" in expression ? [expression.part] : [];
}

function writtenSymbols(expression: Expression): string[] {
  if (expression.op === "symbol") {
    return [expression.symbol];
  }
  if (expression.op === "class") {
    return expression.symbols;
  }
  return inner(expression).flatMap(writtenSymbols);
}

function needsAlphabet(expression: Expression): boolean {
  return (
    expression.op === "any" ||
    (expression.op === "class" && expression.negated) ||
    inner(expression).some(needsAlphabet)
  );
}

/**
 * The ε-NFA of Thompson's construction: each part of the expression becomes a piece with one entry and one exit, and
 * ε-moves join the pieces. The alphabet is the given one and the symbols that the expression has.
 */
export function thompson(
  expression: Expression,
  alphabet: readonly string[] = [],
): Automaton {
  const given =
    alphabet.length === 0 && needsAlphabet(expression)
      ? DEFAULT_ALPHABET
      : alphabet;
  const automaton = new Automaton([...given, ...writtenSymbols(expression)]);

  /** Adds the piece of an expression and returns its entry and its exit. */
  function add(e: Expression): [entry: number, exit: number] {
    if (e.op === "concat") {
      const [first, ...rest] = e.parts;
      const [entry, end] = add(first);
      let exit = end;
      for (const part of rest) {
        const [next, nextExit] = add(part);
        automaton.addMove(exit, EPSILON, next);
        exit = nextExit;
      }
      return [entry, exit];
    }

    const entry = automaton.addState();
    const pieces = inner(e).map(add);
    const exit = automaton.addState();
    for (const [pieceEntry, pieceExit] of pieces) {
      automaton.addMove(entry, EPSILON, pieceEntry);
      automaton.addMove(pieceExit, EPSILON, exit);
      if (e.op === "star" || e.op === "plus") {
        automaton.addMove(pieceExit, EPSILON, pieceEntry);
      }
    }
    if (e.op === "star" || e.op === "optional" || e.op === "epsilon") {
      automaton.addMove(entry, EPSILON, exit);
    }
    for (const symbol of symbolsOf(e)) {
      automaton.addMove(entry, symbol, exit);
    }
    return [entry, exit];
  }

  function symbolsOf(e: Expression): string[] {
    switch (e.op) {
      case "symbol":
        return [e.symbol];
      case "any":
        return automaton.alphabet;
      case "class":
        return e.negated
          ? automaton.alphabet.filter((symbol) => !e.symbols.includes(symbol))
          : e.symbols;
      default:
        return [];
    }
  }

  const [entry, exit] = add(expression);
  automaton.start = entry;
  automaton.accept[exit] = true;
  return automaton;
}
