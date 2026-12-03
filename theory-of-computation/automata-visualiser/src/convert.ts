// The subset construction and the minimisation, with the states in the order and with the names that the toolkit
// gives them in ../../automata/subset.go and ../../automata/minimize.go.
import { Automaton } from "./automaton.js";
import { acceptsAny, epsilonClosure, move } from "./run.js";

/** The subset construction found more sets than the caller wanted. */
export class TooManyStates extends Error {}

/**
 * A DFA for the same language. Each of its states stands for a set of states and is named after it. The empty set is
 * not a state, so moves may be missing. There can be 2^n sets, and the construction stops when it passes the limit.
 */
export function determinize(automaton: Automaton, limit = Infinity): Automaton {
  const dfa = new Automaton(automaton.alphabet);
  const sets: number[][] = [];
  const numbers = new Map<string, number>();
  const add = (set: number[]): number => {
    const key = set.join(",");
    const known = numbers.get(key);
    if (known !== undefined) {
      return known;
    }
    if (sets.length >= limit) {
      throw new TooManyStates(`the DFA has more than ${limit} states`);
    }
    const q = dfa.addState(
      automaton.setName(set),
      acceptsAny(automaton, set),
      smallestTag(automaton, set),
    );
    numbers.set(key, q);
    sets.push(set);
    return q;
  };

  add(epsilonClosure(automaton, [automaton.start]));
  for (let q = 0; q < sets.length; q += 1) {
    for (const symbol of automaton.alphabet) {
      const reached = move(automaton, sets[q], symbol);
      if (reached.length > 0) {
        dfa.addMove(q, symbol, add(epsilonClosure(automaton, reached)));
      }
    }
  }
  return dfa;
}

function smallestTag(automaton: Automaton, set: number[]): bigint | null {
  let smallest: bigint | null = null;
  for (const q of set) {
    const tag = automaton.tags[q];
    if (tag !== null && (smallest === null || tag < smallest)) {
      smallest = tag;
    }
  }
  return smallest;
}

/**
 * The smallest DFA for the language of a DFA, without the state that rejects everything. Its states are numbered
 * breadth first from the start, the symbols in the order of the alphabet.
 */
export function minimize(dfa: Automaton): Automaton {
  const complete = keep(completed(dfa), breadthFirst);
  const blocks = refine(complete);

  const block: number[] = [];
  blocks.forEach((members, b) => members.forEach((q) => (block[q] = b)));
  const quotient = new Automaton(complete.alphabet);
  for (const members of blocks) {
    const [first] = members;
    quotient.addState(
      blockName(complete, members),
      complete.accept[first],
      complete.tags[first],
    );
  }
  quotient.start = block[complete.start];
  blocks.forEach(([first], b) => {
    for (const symbol of complete.alphabet) {
      quotient.addMove(b, symbol, block[complete.targets(first, symbol)[0]]);
    }
  });
  const smallest = keep(keep(quotient, live), breadthFirst);
  if (!smallest.accept.includes(true)) {
    smallest.delta[smallest.start].clear(); // the language is empty: one state, and no moves
  }
  return smallest;
}

/** A DFA with a move for every state and symbol: the missing ones go to a new state that rejects everything. */
function completed(dfa: Automaton): Automaton {
  const out = keep(dfa, everyState);
  const missing = out.delta.flatMap((moves, q) =>
    out.alphabet
      .filter((symbol) => !moves.has(symbol))
      .map((symbol) => ({ q, symbol })),
  );
  if (missing.length > 0) {
    let name = "dead";
    for (let i = 1; out.names.includes(name); i += 1) {
      name = `dead${i}`;
    }
    const dead = out.addState(name);
    missing.forEach(({ q, symbol }) => out.addMove(q, symbol, dead));
    out.alphabet.forEach((symbol) => out.addMove(dead, symbol, dead));
  }
  return out;
}

/** Moore's partition refinement: the blocks of equivalent states, in the order of their smallest states. */
function refine(dfa: Automaton): number[][] {
  let block = dfa.names.map((_, q) => `${dfa.accept[q]}/${dfa.tags[q]}`);
  let blocks = groups(block);
  for (;;) {
    const numbers = new Map<string, number>();
    blocks.forEach((members, b) => numbers.set(block[members[0]], b));
    const number = (q: number) => numbers.get(block[q]);
    const next = dfa.names.map((_, q) =>
      [
        number(q),
        ...dfa.alphabet.map((symbol) => number(dfa.targets(q, symbol)[0])),
      ].join(" "),
    );
    const finer = groups(next);
    if (finer.length === blocks.length) {
      return blocks;
    }
    block = next;
    blocks = finer;
  }
}

/** The states with the same key, together. */
function groups(keys: string[]): number[][] {
  const found = new Map<string, number[]>();
  keys.forEach((key, q) => found.set(key, [...(found.get(key) ?? []), q]));
  return [...found.values()];
}

// The longest name of a merged state; a longer one becomes the first name and how many more there are.
const MAX_BLOCK_NAME = 24;

function blockName(dfa: Automaton, members: number[]): string {
  const first = dfa.names[members[0]];
  if (members.length === 1) {
    return first;
  }
  const joined = dfa.setName(members);
  return [...joined].length <= MAX_BLOCK_NAME
    ? joined
    : `${first}+${members.length - 1}`;
}

function everyState(dfa: Automaton): number[] {
  return dfa.names.map((_, q) => q);
}

function breadthFirst(dfa: Automaton): number[] {
  const order = new Set([dfa.start]);
  for (const q of order) {
    for (const symbol of dfa.alphabet) {
      dfa.targets(q, symbol).forEach((to) => order.add(to));
    }
  }
  return [...order];
}

/** The start and the states from which an accepting state can be reached. */
function live(dfa: Automaton): number[] {
  const found = new Set(everyState(dfa).filter((q) => dfa.accept[q]));
  for (let before = -1; before !== found.size;) {
    before = found.size;
    dfa.delta.forEach((moves, q) => {
      if ([...moves.values()].some(([to]) => found.has(to))) {
        found.add(q);
      }
    });
  }
  return everyState(dfa).filter((q) => found.has(q) || q === dfa.start);
}

/** The automaton with the chosen states only, in the order chosen, and the moves between them. */
function keep(dfa: Automaton, choose: (dfa: Automaton) => number[]): Automaton {
  const order = choose(dfa);
  const numbers = new Map(order.map((q, i) => [q, i]));
  const out = new Automaton(dfa.alphabet);
  order.forEach((q) => out.addState(dfa.names[q], dfa.accept[q], dfa.tags[q]));
  out.start = numbers.get(dfa.start) as number;
  order.forEach((q, i) => {
    for (const [symbol, [target]] of dfa.delta[q]) {
      const to = numbers.get(target);
      if (to !== undefined) {
        out.addMove(i, symbol, to);
      }
    }
  });
  return out;
}
