// The automaton of the page, with the rules of the toolkit in Go (../../automata/automata.go): states are numbers
// from 0, a symbol is one Unicode character, and the alphabet is sorted by code point.

/** The key of the ε-moves. A symbol is never an empty string. */
export const EPSILON = "";

export type Kind = "dfa" | "nfa" | "enfa";

/** The kinds from the narrowest to the widest. */
export const KINDS: readonly Kind[] = ["dfa", "nfa", "enfa"];

export function compareSymbols(a: string, b: string): number {
  return (a.codePointAt(0) ?? -1) - (b.codePointAt(0) ?? -1);
}

/** The symbols without ε, sorted and each one once. */
export function sortAlphabet(symbols: Iterable<string>): string[] {
  const set = new Set(symbols);
  set.delete(EPSILON);
  return [...set].sort(compareSymbols);
}

export class Automaton {
  alphabet: string[];
  names: string[] = [];
  start = 0;
  accept: boolean[] = [];
  /** The tag of each state, a number from 0 up, or null. A tag may not fit in a double. */
  tags: (bigint | null)[] = [];
  /** delta[q] has, for each symbol or ε, the targets of q in increasing order. */
  delta: Map<string, number[]>[] = [];

  constructor(alphabet: Iterable<string> = []) {
    this.alphabet = sortAlphabet(alphabet);
  }

  get size(): number {
    return this.names.length;
  }

  addState(name = `q${this.size}`, accept = false, tag: bigint | null = null) {
    this.names.push(name);
    this.accept.push(accept);
    this.tags.push(tag);
    this.delta.push(new Map());
    return this.size - 1;
  }

  addMove(from: number, symbol: string, to: number): void {
    if (symbol !== EPSILON && !this.alphabet.includes(symbol)) {
      this.alphabet = sortAlphabet([...this.alphabet, symbol]);
    }
    const targets = this.delta[from].get(symbol) ?? [];
    if (!targets.includes(to)) {
      this.delta[from].set(
        symbol,
        [...targets, to].sort((a, b) => a - b),
      );
    }
  }

  targets(from: number, symbol: string): readonly number[] {
    return this.delta[from].get(symbol) ?? [];
  }

  /** The narrowest model that the automaton fits. */
  kind(): Kind {
    let kind: Kind = "dfa";
    for (const moves of this.delta) {
      if (moves.has(EPSILON)) {
        return "enfa";
      }
      if ([...moves.values()].some((targets) => targets.length > 1)) {
        kind = "nfa";
      }
    }
    return kind;
  }

  /** The name of a set of states, as in {q0,q2}. */
  setName(states: readonly number[]): string {
    return `{${states.map((q) => this.names[q]).join(",")}}`;
  }
}
