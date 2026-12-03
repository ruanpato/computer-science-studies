// The text format of the toolkit, read and written as ../../automata/format.go does, with the same messages for the
// same mistakes. The tests compare both on the answers that the toolkit recorded.
import { Automaton, EPSILON, KINDS, sortAlphabet } from "./automaton.js";
import type { Kind } from "./automaton.js";

/** A mistake in a file, on a line counted from 1. */
export class FormatError extends Error {
  readonly line: number;

  constructor(line: number, message: string) {
    super(`line ${line}: ${message}`);
    this.line = line;
  }
}

// The white space of Go's strings.Fields, which is not the \s of JavaScript: U+0085 is in and U+FEFF is not.
const SPACES =
  /[\t\n\v\f\r \u0085\u00a0\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000]+/u;

// The longest line that Go's bufio.Scanner reads, in bytes.
const MAX_LINE = 64 * 1024;

const ESCAPES = new Map([
  ["\\s", " "],
  ["\\t", "\t"],
  ["\\n", "\n"],
  ["\\\\", "\\"],
  ["\\#", "#"],
  ["\\ε", "ε"],
]);
const ESCAPED = new Map(
  [...ESCAPES].map(([written, symbol]) => [symbol, written]),
);

interface MoveLine {
  line: number;
  from: number;
  symbol: string;
  written: string;
  targets: number[];
}

export interface Parsed {
  automaton: Automaton;
  /** The kind that the file declares, or the kind of the automaton when the file declares none. */
  kind: Kind;
}

export function parse(text: string): Parsed {
  const automaton = new Automaton();
  const numbers = new Map<string, number>();
  const state = (name: string): number => {
    const known = numbers.get(name);
    if (known !== undefined) {
      return known;
    }
    const q = automaton.addState(name);
    numbers.set(name, q);
    return q;
  };
  const alphabet: string[] = [];
  const moves: MoveLine[] = [];
  let hasAlphabet = false;
  let hasStart = false;
  let declared: Kind | null = null;

  text.split("\n").forEach((source, index) => {
    const line = index + 1;
    const fail = (message: string): never => {
      throw new FormatError(line, message);
    };
    if (
      source.length * 3 >= MAX_LINE &&
      new TextEncoder().encode(source).length >= MAX_LINE
    ) {
      throw new Error("bufio.Scanner: token too long");
    }
    let fields = source.split(SPACES).filter((field) => field !== "");
    const comment = fields.findIndex((field) => field.startsWith("#"));
    if (comment >= 0) {
      fields = fields.slice(0, comment);
    }
    if (fields.length === 0) {
      return;
    }
    if (fields[2] === "->") {
      if (fields.length === 3) {
        fail("the move has no target state after ->");
      }
      const symbol = parseSymbol(fields[1], fail);
      const from = state(fields[0]);
      const targets = fields.slice(3).map(state);
      moves.push({ line, from, symbol, written: fields[1], targets });
      return;
    }
    const [keyword, ...args] = fields;
    switch (keyword) {
      case "kind":
        if (args.length !== 1) {
          fail("kind takes one word: dfa, nfa or enfa");
        }
        declared =
          parseKind(args[0]) ??
          fail(`unknown kind ${quote(args[0])}: use dfa, nfa or enfa`);
        break;
      case "alphabet":
        hasAlphabet = true;
        for (const arg of args) {
          const symbol = parseSymbol(arg, fail);
          if (symbol === EPSILON) {
            fail(
              "ε is the empty word, not a symbol: write \\ε for the letter ε",
            );
          }
          alphabet.push(symbol);
        }
        break;
      case "states":
        if (automaton.size > 0) {
          fail(
            "the states line must come before any other line that names a state",
          );
        }
        for (const name of args) {
          if (numbers.has(name)) {
            fail(`state ${name} is listed twice`);
          }
          state(name);
        }
        break;
      case "start":
        if (args.length !== 1) {
          fail("start takes one state");
        }
        if (hasStart) {
          fail("there is already a start state: an automaton has one");
        }
        automaton.start = state(args[0]);
        hasStart = true;
        break;
      case "accept":
        for (const name of args) {
          automaton.accept[state(name)] = true;
        }
        break;
      case "tag": {
        if (args.length !== 2) {
          fail("tag takes a state and a number, as in: tag q3 0");
        }
        const tag =
          parseTag(args[1]) ??
          fail(`the tag ${quote(args[1])} is not a number from 0 up`);
        automaton.tags[state(args[0])] = tag;
        break;
      }
      default:
        fail(
          `${quote(keyword)} is not a keyword (kind, alphabet, states, start, accept, tag) nor a move like: q0 a -> q1`,
        );
    }
  });
  if (!hasStart) {
    throw new FormatError(1, "no start state: add a line like: start q0");
  }

  automaton.alphabet = sortAlphabet(alphabet);
  for (const { line, from, symbol, written, targets } of moves) {
    if (
      hasAlphabet &&
      symbol !== EPSILON &&
      !automaton.alphabet.includes(symbol)
    ) {
      throw new FormatError(line, `symbol ${written} is not in the alphabet`);
    }
    for (const to of targets) {
      automaton.addMove(from, symbol, to);
    }
  }
  automaton.names.forEach((name, q) => {
    if (automaton.tags[q] !== null && !automaton.accept[q]) {
      throw new FormatError(1, `state ${name} has a tag but does not accept`);
    }
  });
  const actual = automaton.kind();
  const kind = declared ?? actual;
  if (KINDS.indexOf(actual) > KINDS.indexOf(kind)) {
    const hint =
      kind === "dfa"
        ? "a dfa has at most one move per state and symbol, and no ε-moves"
        : "an nfa has no ε-moves; declare it enfa";
    throw new FormatError(
      1,
      `the file says ${kind}, but the automaton is an ${actual}: ${hint}`,
    );
  }
  return { automaton, kind };
}

function parseKind(word: string): Kind | null {
  if (word === "ε-nfa" || word === "epsilon-nfa") {
    return "enfa";
  }
  return KINDS.find((kind) => kind === word) ?? null;
}

function parseSymbol(field: string, fail: (message: string) => never): string {
  if (field === "ε" || field === "eps") {
    return EPSILON;
  }
  const escaped = ESCAPES.get(field);
  if (escaped !== undefined) {
    return escaped;
  }
  if ([...field].length !== 1 || field === "\\") {
    fail(
      `${quote(field)} is not a symbol: a symbol is one character, or one of ε \\s \\t \\n \\# \\\\ \\ε`,
    );
  }
  return field;
}

/** A whole number from 0 up that fits in the 64 bits of an int of Go, or null. */
function parseTag(field: string): bigint | null {
  if (!/^[+-]?[0-9]+$/.test(field)) {
    return null;
  }
  const digits = BigInt(field.replace(/^[+-]/, ""));
  const tag = field.startsWith("-") ? -digits : digits;
  return tag >= 0n && tag < 2n ** 63n ? tag : null;
}

const CONTROL = new Map([
  ["\x07", "\\a"],
  ["\b", "\\b"],
  ["\f", "\\f"],
  ["\n", "\\n"],
  ["\r", "\\r"],
  ["\t", "\\t"],
  ["\v", "\\v"],
  ["\\", "\\\\"],
]);

/** A text between quotation marks, with escapes for what cannot be seen, as %q writes it in Go. */
export function quote(text: string, mark = '"'): string {
  let out = mark;
  for (const c of text) {
    const code = c.codePointAt(0) as number;
    if (c === mark) {
      out += `\\${c}`;
    } else if (CONTROL.has(c)) {
      out += CONTROL.get(c);
    } else if (c === " " || /[\p{L}\p{M}\p{N}\p{P}\p{S}]/u.test(c)) {
      out += c;
    } else if (code < 0x20 || code === 0x7f) {
      out += `\\x${code.toString(16).padStart(2, "0")}`;
    } else if (code < 0x10000) {
      out += `\\u${code.toString(16).padStart(4, "0")}`;
    } else {
      out += `\\U${code.toString(16).padStart(8, "0")}`;
    }
  }
  return out + mark;
}

/** A symbol as the format writes it. */
export function formatSymbol(symbol: string): string {
  return symbol === EPSILON ? "ε" : (ESCAPED.get(symbol) ?? symbol);
}

/** The automaton in the text format, with every line present. */
export function format(automaton: Automaton): string {
  const { names, alphabet, accept, tags, delta, start } = automaton;
  const list = (label: string, words: string[]) => [label, ...words].join(" ");
  const lines = [
    list("kind    ", [automaton.kind()]),
    list("alphabet", alphabet.map(formatSymbol)),
    list("states  ", names),
    list("start   ", [names[start]]),
    list(
      "accept  ",
      names.filter((_, q) => accept[q]),
    ),
  ];
  names.forEach((name, q) => {
    if (tags[q] !== null) {
      lines.push(`tag      ${name} ${tags[q]}`);
    }
  });
  const width = Math.max(...names.map((name) => [...name].length));
  delta.forEach((moves, q) => {
    const from = names[q] + " ".repeat(width - [...names[q]].length);
    for (const symbol of [EPSILON, ...alphabet]) {
      const targets = moves.get(symbol);
      if (targets) {
        const to = targets.map((t) => names[t]).join(" ");
        lines.push(`${from} ${formatSymbol(symbol)} -> ${to}`);
      }
    }
  });
  return `${lines.join("\n")}\n`;
}
