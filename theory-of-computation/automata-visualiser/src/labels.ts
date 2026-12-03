// The short texts of the drawing: the names that fit in a state and the symbols that fit on an arrow. Each one is
// measured with a fixed width per character, so that the drawing is the same in every browser and in the tests.
import { formatSymbol } from "./format.js";

/** The size of the letters, and the width that a letter takes at most in a monospaced font of that size. */
export const FONT_SIZE = 13;
const LETTER = FONT_SIZE * 0.625;

const MAX_NAME = 20;
const MAX_LABEL = 20;

// East Asian characters and emoji take the place of two letters.
const WIDE =
  /[\p{Script=Han}\p{Script=Hiragana}\p{Script=Katakana}\p{Script=Hangul}\p{Extended_Pictographic}\p{Regional_Indicator}]/u;

export function textWidth(text: string): number {
  return [...text].reduce(
    (width, c) => width + (WIDE.test(c) ? 2 * LETTER + 2 : LETTER),
    0,
  );
}

/** Names of up to 20 characters. A longer one loses its middle, and gets its number when two become the same. */
export function shortNames(names: readonly string[]): string[] {
  const short = names.map((name) => {
    const chars = [...name];
    return chars.length <= MAX_NAME
      ? name
      : `${chars.slice(0, 11).join("")}…${chars.slice(-8).join("")}`;
  });
  return short.map((name, q) => {
    if (name === names[q]) {
      return name;
    }
    const twin = short.some((other, p) => p !== q && other === name);
    return twin ? `${[...names[q]].slice(0, 11).join("")}… #${q}` : name;
  });
}

/**
 * The symbols of an arrow, separated by commas. When that is long, neighbours in the alphabet become a range, as in
 * [a-z], and the ones that still do not fit are counted.
 */
export function edgeLabel(symbols: readonly string[]): string {
  const all = symbols.map(formatSymbol);
  const plain = all.join(", ");
  if ([...plain].length <= MAX_LABEL) {
    return plain;
  }
  const parts: { text: string; count: number }[] = [];
  for (let i = 0; i < symbols.length;) {
    let end = i;
    while (
      end + 1 < symbols.length &&
      follows(symbols[end], symbols[end + 1])
    ) {
      end += 1;
    }
    if (end - i >= 2) {
      parts.push({ text: `[${all[i]}-${all[end]}]`, count: end - i + 1 });
      i = end + 1;
    } else {
      parts.push({ text: all[i], count: 1 });
      i += 1;
    }
  }
  const ranges = parts.map(({ text }) => text).join(", ");
  if ([...ranges].length <= MAX_LABEL) {
    return ranges;
  }
  let shown = "";
  let left = symbols.length;
  for (const { text, count } of parts) {
    const next = shown === "" ? text : `${shown}, ${text}`;
    const rest = left - count;
    if (shown !== "" && [...next].length + (rest > 0 ? 9 : 0) > MAX_LABEL) {
      return `${shown}, +${left} more`;
    }
    shown = next;
    left = rest;
  }
  return shown;
}

/** Whether two symbols are neighbours and both are digits, or both letters of one case: a reader knows those ranges. */
function follows(a: string, b: string): boolean {
  const next = a.codePointAt(0) === (b.codePointAt(0) ?? 0) - 1;
  return (
    next &&
    [/[0-9]/, /[a-z]/, /[A-Z]/].some((set) => set.test(a) && set.test(b))
  );
}
