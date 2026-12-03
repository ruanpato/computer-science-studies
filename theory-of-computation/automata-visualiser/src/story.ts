// What the page says in words: the automaton, and each step of a run. A screen reader says the same that the drawing
// shows.
import type { Automaton, Kind } from "./automaton.js";
import { formatSymbol } from "./format.js";
import { acceptsAny } from "./run.js";
import type { Step } from "./run.js";

const KIND_NAMES: Record<Kind, string> = {
  dfa: "Deterministic automaton (DFA)",
  nfa: "Nondeterministic automaton (NFA)",
  enfa: "Nondeterministic automaton with ε-moves (ε-NFA)",
};

export function count(number: number, thing: string): string {
  return `${number} ${thing}${number === 1 ? "" : "s"}`;
}

export function describe(automaton: Automaton, kind: Kind): string {
  const accepting = automaton.accept.filter(Boolean).length;
  const alphabet = automaton.alphabet.map(formatSymbol);
  const shown =
    alphabet.length > 24
      ? count(alphabet.length, "symbol")
      : `{${alphabet.join(", ")}}`;
  return `${KIND_NAMES[kind]}: ${count(automaton.size, "state")}, ${accepting} accepting; alphabet ${shown}.`;
}

export function showWord(word: string): string {
  return word === "" ? "ε, the empty word" : `“${word}”`;
}

export type Verdict = "accepted" | "rejected" | null;

/** The answer of the run, which is known at its last step only. */
export function verdict(
  automaton: Automaton,
  steps: Step[],
  position: number,
): Verdict {
  if (position < steps.length - 1) {
    return null;
  }
  return acceptsAny(automaton, steps[position].states)
    ? "accepted"
    : "rejected";
}

/** What happened in one step of the run, where the automaton is now and, at the end, the answer and its reason. */
export function tell(
  automaton: Automaton,
  word: string,
  steps: Step[],
  position: number,
): string {
  const { symbol, read, states } = steps[position];
  const length = [...word].length;
  const names = (list: number[]) =>
    list.map((q) => automaton.names[q]).join(", ");
  const sentences: string[] = [];
  if (position === 0) {
    sentences.push(`Before the first symbol: the start state, ${names(read)}.`);
  } else {
    const from = names(steps[position - 1].states);
    sentences.push(
      `Symbol ${position} of ${length}, ${formatSymbol(symbol)}: from ${from} to ${names(read) || "nowhere, because there is no move"}.`,
    );
  }
  const closed = states.filter((q) => !read.includes(q));
  if (closed.length > 0) {
    sentences.push(`By ε-moves, also ${names(closed)}.`);
  }

  const answer = verdict(automaton, steps, position);
  if (answer === "accepted") {
    const good = states.filter((q) => automaton.accept[q]);
    sentences.push(
      `The word ${showWord(word)} is accepted: it can end in ${names(good)}, which ${good.length === 1 ? "accepts" : "accept"}.`,
    );
  } else if (answer === "rejected") {
    const unread = length - position;
    const reason =
      states.length > 0
        ? `it ends in ${names(states)}, and none accepts`
        : unread > 0
          ? `the run is stuck, and ${unread === 1 ? "the last symbol is" : `the last ${unread} symbols are`} not read`
          : "the run is stuck";
    sentences.push(`The word ${showWord(word)} is rejected: ${reason}.`);
  }
  return sentences.join(" ");
}
