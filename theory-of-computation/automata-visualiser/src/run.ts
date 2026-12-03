// The run of a word, as ../../automata/simulate.go does it: the set of all the states the automaton could be in,
// closed under the ε-moves after each symbol.
import { EPSILON } from "./automaton.js";
import type { Automaton } from "./automaton.js";

/** One move that the run took: an arrow of the drawing and the symbol, or ε. */
export interface Taken {
  from: number;
  symbol: string;
  to: number;
}

export interface Step {
  /** The symbol read, or ε for the step before any symbol. */
  symbol: string;
  /** The states right after the symbol, in increasing order; for the first step, the start state. */
  read: number[];
  /** The ε-closure of those states: where the automaton can be now. */
  states: number[];
  /** The moves on the symbol, and then the ε-moves of the closure. */
  taken: Taken[];
}

/** The states that ε-moves alone reach from the given ones, with these among them. */
export function epsilonClosure(
  automaton: Automaton,
  states: readonly number[],
): number[] {
  const seen = new Set(states);
  for (const q of seen) {
    // A set visits what is added to it on the way.
    for (const to of automaton.targets(q, EPSILON)) {
      seen.add(to);
    }
  }
  return increasing(seen);
}

/** The states that one move on the symbol reaches, without the ε-closure. */
export function move(
  automaton: Automaton,
  states: readonly number[],
  symbol: string,
): number[] {
  return increasing(
    new Set(states.flatMap((q) => [...automaton.targets(q, symbol)])),
  );
}

function increasing(states: Iterable<number>): number[] {
  return [...states].sort((a, b) => a - b);
}

function movesFrom(
  automaton: Automaton,
  states: readonly number[],
  symbol: string,
): Taken[] {
  return states.flatMap((from) =>
    automaton.targets(from, symbol).map((to) => ({ from, symbol, to })),
  );
}

/**
 * Every step of the run, starting with the one before any symbol. The run ends early when no state is left, so the
 * last step of a shorter run has no states.
 */
export function trace(automaton: Automaton, word: string): Step[] {
  const step = (symbol: string, read: number[], moves: Taken[]): Step => {
    const states = epsilonClosure(automaton, read);
    const taken = [...moves, ...movesFrom(automaton, states, EPSILON)];
    return { symbol, read, states, taken };
  };
  const steps = [step(EPSILON, [automaton.start], [])];
  for (const symbol of word) {
    const { states } = steps[steps.length - 1];
    if (states.length === 0) {
      break;
    }
    steps.push(
      step(
        symbol,
        move(automaton, states, symbol),
        movesFrom(automaton, states, symbol),
      ),
    );
  }
  return steps;
}

export function acceptsAny(
  automaton: Automaton,
  states: readonly number[],
): boolean {
  return states.some((q) => automaton.accept[q]);
}

export function accepts(automaton: Automaton, word: string): boolean {
  const steps = trace(automaton, word);
  return acceptsAny(automaton, steps[steps.length - 1].states);
}
