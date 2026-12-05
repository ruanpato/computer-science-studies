"use strict";
(() => {
const SAMPLE_FILES = {
  "cat-on-keyboard.fa": "# Mingau the cat walks on a keyboard that only has the keys m, e, o and w.\n# This NFA accepts every walk that types \"meow\" somewhere: in state idle it\n# guesses, on each m, whether the meow starts there.\nkind     nfa\nalphabet m e o w\nstart    idle\naccept   meow\nidle     m -> idle m\nidle     e -> idle\nidle     o -> idle\nidle     w -> idle\nm        e -> me\nme       o -> meo\nmeo      w -> meow\nmeow     m -> meow\nmeow     e -> meow\nmeow     o -> meow\nmeow     w -> meow\n",
  "coffee-machine.fa": "# The espresso machine of Café Quântico takes quarters (q) and half coins (h)\n# and pours one espresso for exactly one real. It gives no change, so a coin\n# that would go past one real has nowhere to go and the word is rejected.\nkind     dfa\nalphabet q h\nstart    broke\naccept   espresso\nbroke    q -> c25\nbroke    h -> c50\nc25      q -> c50\nc25      h -> c75\nc50      q -> c75\nc50      h -> espresso\nc75      q -> espresso\n",
  "even-quarters.fa": "# The cashier of Café Quântico counts quarters (q) in pairs and ignores half\n# coins (h): this DFA accepts the words with an even number of q.\nkind     dfa\nalphabet q h\nstart    even\naccept   even\neven     q -> odd\neven     h -> even\nodd      q -> even\nodd      h -> odd\n",
  "third-from-last.fa": "# Robô Zé reads a bit string and lights a lamp when the third bit from the\n# end is a 1. The NFA guesses where that 1 is and checks that exactly two\n# bits follow. Four states here; its smallest DFA needs eight, because it has\n# to remember the last three bits.\nkind     nfa\nalphabet 0 1\nstart    wait\naccept   two\nwait     0 -> wait\nwait     1 -> wait got1\ngot1     0 -> one\ngot1     1 -> one\none      0 -> two\none      1 -> two\n",
  "turnstile.fa": "# The turnstile of the Parque das Capivaras: c is a coin, p a push. It is open\n# after a coin and locks again after a push; a second coin is kept as a tip.\n# Whoever drew it used two states for \"locked\" and two for \"open\", so it\n# minimises to two states.\nkind     dfa\nalphabet c p\nstart    locked\naccept   open tipped\nlocked   c -> open\nlocked   p -> locked\nopen     c -> tipped\nopen     p -> relocked\ntipped   c -> open\ntipped   p -> locked\nrelocked c -> tipped\nrelocked p -> relocked\n",
  "zorg-numbers.fa": "# Numbers on planet Zorg are written in binary: an optional sign, one or more\n# bits, and an optional fraction made of a point and one or more bits, as in\n# -101.01 or 11. The ε-move skips the sign.\nkind     enfa\nalphabet + - 0 1 .\nstates   begin sign int point frac\nstart    begin\naccept   int frac\nbegin    ε -> sign\nbegin    + -> sign\nbegin    - -> sign\nsign     0 -> int\nsign     1 -> int\nint      0 -> int\nint      1 -> int\nint      . -> point\npoint    0 -> frac\npoint    1 -> frac\nfrac     0 -> frac\nfrac     1 -> frac\n"
};

// automaton.ts
const automatonModule = (() => {
// The automaton of the page, with the rules of the toolkit in Go (../../automata/automata.go): states are numbers
// from 0, a symbol is one Unicode character, and the alphabet is sorted by code point.
/** The key of the ε-moves. A symbol is never an empty string. */
const EPSILON = "";
/** The kinds from the narrowest to the widest. */
const KINDS = ["dfa", "nfa", "enfa"];
function compareSymbols(a, b) {
    return (a.codePointAt(0) ?? -1) - (b.codePointAt(0) ?? -1);
}
/** The symbols without ε, sorted and each one once. */
function sortAlphabet(symbols) {
    const set = new Set(symbols);
    set.delete(EPSILON);
    return [...set].sort(compareSymbols);
}
class Automaton {
    alphabet;
    names = [];
    start = 0;
    accept = [];
    /** The tag of each state, a number from 0 up, or null. A tag may not fit in a double. */
    tags = [];
    /** delta[q] has, for each symbol or ε, the targets of q in increasing order. */
    delta = [];
    constructor(alphabet = []) {
        this.alphabet = sortAlphabet(alphabet);
    }
    get size() {
        return this.names.length;
    }
    addState(name = `q${this.size}`, accept = false, tag = null) {
        this.names.push(name);
        this.accept.push(accept);
        this.tags.push(tag);
        this.delta.push(new Map());
        return this.size - 1;
    }
    addMove(from, symbol, to) {
        if (symbol !== EPSILON && !this.alphabet.includes(symbol)) {
            this.alphabet = sortAlphabet([...this.alphabet, symbol]);
        }
        const targets = this.delta[from].get(symbol) ?? [];
        if (!targets.includes(to)) {
            this.delta[from].set(symbol, [...targets, to].sort((a, b) => a - b));
        }
    }
    targets(from, symbol) {
        return this.delta[from].get(symbol) ?? [];
    }
    /** The narrowest model that the automaton fits. */
    kind() {
        let kind = "dfa";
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
    setName(states) {
        return `{${states.map((q) => this.names[q]).join(",")}}`;
    }
}
return { EPSILON, KINDS, compareSymbols, sortAlphabet, Automaton };
})();

// run.ts
const runModule = (() => {
// The run of a word, as ../../automata/simulate.go does it: the set of all the states the automaton could be in,
// closed under the ε-moves after each symbol.
const { EPSILON } = automatonModule;
/** The states that ε-moves alone reach from the given ones, with these among them. */
function epsilonClosure(automaton, states) {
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
function move(automaton, states, symbol) {
    return increasing(new Set(states.flatMap((q) => [...automaton.targets(q, symbol)])));
}
function increasing(states) {
    return [...states].sort((a, b) => a - b);
}
function movesFrom(automaton, states, symbol) {
    return states.flatMap((from) => automaton.targets(from, symbol).map((to) => ({ from, symbol, to })));
}
/**
 * Every step of the run, starting with the one before any symbol. The run ends early when no state is left, so the
 * last step of a shorter run has no states.
 */
function trace(automaton, word) {
    const step = (symbol, read, moves) => {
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
        steps.push(step(symbol, move(automaton, states, symbol), movesFrom(automaton, states, symbol)));
    }
    return steps;
}
function acceptsAny(automaton, states) {
    return states.some((q) => automaton.accept[q]);
}
function accepts(automaton, word) {
    const steps = trace(automaton, word);
    return acceptsAny(automaton, steps[steps.length - 1].states);
}
return { epsilonClosure, move, trace, acceptsAny, accepts };
})();

// convert.ts
const convertModule = (() => {
// The subset construction and the minimisation, with the states in the order and with the names that the toolkit
// gives them in ../../automata/subset.go and ../../automata/minimize.go.
const { Automaton } = automatonModule;
const { acceptsAny, epsilonClosure, move } = runModule;
/** The subset construction found more sets than the caller wanted. */
class TooManyStates extends Error {
}
/**
 * A DFA for the same language. Each of its states stands for a set of states and is named after it. The empty set is
 * not a state, so moves may be missing. There can be 2^n sets, and the construction stops when it passes the limit.
 */
function determinize(automaton, limit = Infinity) {
    const dfa = new Automaton(automaton.alphabet);
    const sets = [];
    const numbers = new Map();
    const add = (set) => {
        const key = set.join(",");
        const known = numbers.get(key);
        if (known !== undefined) {
            return known;
        }
        if (sets.length >= limit) {
            throw new TooManyStates(`the DFA has more than ${limit} states`);
        }
        const q = dfa.addState(automaton.setName(set), acceptsAny(automaton, set), smallestTag(automaton, set));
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
function smallestTag(automaton, set) {
    let smallest = null;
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
function minimize(dfa) {
    const complete = keep(completed(dfa), breadthFirst);
    const blocks = refine(complete);
    const block = [];
    blocks.forEach((members, b) => members.forEach((q) => (block[q] = b)));
    const quotient = new Automaton(complete.alphabet);
    for (const members of blocks) {
        const [first] = members;
        quotient.addState(blockName(complete, members), complete.accept[first], complete.tags[first]);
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
function completed(dfa) {
    const out = keep(dfa, everyState);
    const missing = out.delta.flatMap((moves, q) => out.alphabet
        .filter((symbol) => !moves.has(symbol))
        .map((symbol) => ({ q, symbol })));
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
function refine(dfa) {
    let block = dfa.names.map((_, q) => `${dfa.accept[q]}/${dfa.tags[q]}`);
    let blocks = groups(block);
    for (;;) {
        const numbers = new Map();
        blocks.forEach((members, b) => numbers.set(block[members[0]], b));
        const number = (q) => numbers.get(block[q]);
        const next = dfa.names.map((_, q) => [
            number(q),
            ...dfa.alphabet.map((symbol) => number(dfa.targets(q, symbol)[0])),
        ].join(" "));
        const finer = groups(next);
        if (finer.length === blocks.length) {
            return blocks;
        }
        block = next;
        blocks = finer;
    }
}
/** The states with the same key, together. */
function groups(keys) {
    const found = new Map();
    keys.forEach((key, q) => found.set(key, [...(found.get(key) ?? []), q]));
    return [...found.values()];
}
// The longest name of a merged state; a longer one becomes the first name and how many more there are.
const MAX_BLOCK_NAME = 24;
function blockName(dfa, members) {
    const first = dfa.names[members[0]];
    if (members.length === 1) {
        return first;
    }
    const joined = dfa.setName(members);
    return [...joined].length <= MAX_BLOCK_NAME
        ? joined
        : `${first}+${members.length - 1}`;
}
function everyState(dfa) {
    return dfa.names.map((_, q) => q);
}
function breadthFirst(dfa) {
    const order = new Set([dfa.start]);
    for (const q of order) {
        for (const symbol of dfa.alphabet) {
            dfa.targets(q, symbol).forEach((to) => order.add(to));
        }
    }
    return [...order];
}
/** The start and the states from which an accepting state can be reached. */
function live(dfa) {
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
function keep(dfa, choose) {
    const order = choose(dfa);
    const numbers = new Map(order.map((q, i) => [q, i]));
    const out = new Automaton(dfa.alphabet);
    order.forEach((q) => out.addState(dfa.names[q], dfa.accept[q], dfa.tags[q]));
    out.start = numbers.get(dfa.start);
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
return { TooManyStates, determinize, minimize };
})();

// format.ts
const formatModule = (() => {
// The text format of the toolkit, read and written as ../../automata/format.go does, with the same messages for the
// same mistakes. The tests compare both on the answers that the toolkit recorded.
const { Automaton, EPSILON, KINDS, sortAlphabet } = automatonModule;
/** A mistake in a file, on a line counted from 1. */
class FormatError extends Error {
    line;
    constructor(line, message) {
        super(`line ${line}: ${message}`);
        this.line = line;
    }
}
// The white space of Go's strings.Fields, which is not the \s of JavaScript: U+0085 is in and U+FEFF is not.
const SPACES = /[\t\n\v\f\r \u0085\u00a0\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000]+/u;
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
const ESCAPED = new Map([...ESCAPES].map(([written, symbol]) => [symbol, written]));
function parse(text) {
    const automaton = new Automaton();
    const numbers = new Map();
    const state = (name) => {
        const known = numbers.get(name);
        if (known !== undefined) {
            return known;
        }
        const q = automaton.addState(name);
        numbers.set(name, q);
        return q;
    };
    const alphabet = [];
    const moves = [];
    let hasAlphabet = false;
    let hasStart = false;
    let declared = null;
    text.split("\n").forEach((source, index) => {
        const line = index + 1;
        const fail = (message) => {
            throw new FormatError(line, message);
        };
        if (source.length * 3 >= MAX_LINE &&
            new TextEncoder().encode(source).length >= MAX_LINE) {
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
                        fail("ε is the empty word, not a symbol: write \\ε for the letter ε");
                    }
                    alphabet.push(symbol);
                }
                break;
            case "states":
                if (automaton.size > 0) {
                    fail("the states line must come before any other line that names a state");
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
                const tag = parseTag(args[1]) ??
                    fail(`the tag ${quote(args[1])} is not a number from 0 up`);
                automaton.tags[state(args[0])] = tag;
                break;
            }
            default:
                fail(`${quote(keyword)} is not a keyword (kind, alphabet, states, start, accept, tag) nor a move like: q0 a -> q1`);
        }
    });
    if (!hasStart) {
        throw new FormatError(1, "no start state: add a line like: start q0");
    }
    automaton.alphabet = sortAlphabet(alphabet);
    for (const { line, from, symbol, written, targets } of moves) {
        if (hasAlphabet &&
            symbol !== EPSILON &&
            !automaton.alphabet.includes(symbol)) {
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
        const hint = kind === "dfa"
            ? "a dfa has at most one move per state and symbol, and no ε-moves"
            : "an nfa has no ε-moves; declare it enfa";
        throw new FormatError(1, `the file says ${kind}, but the automaton is an ${actual}: ${hint}`);
    }
    return { automaton, kind };
}
function parseKind(word) {
    if (word === "ε-nfa" || word === "epsilon-nfa") {
        return "enfa";
    }
    return KINDS.find((kind) => kind === word) ?? null;
}
function parseSymbol(field, fail) {
    if (field === "ε" || field === "eps") {
        return EPSILON;
    }
    const escaped = ESCAPES.get(field);
    if (escaped !== undefined) {
        return escaped;
    }
    if ([...field].length !== 1 || field === "\\") {
        fail(`${quote(field)} is not a symbol: a symbol is one character, or one of ε \\s \\t \\n \\# \\\\ \\ε`);
    }
    return field;
}
/** A whole number from 0 up that fits in the 64 bits of an int of Go, or null. */
function parseTag(field) {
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
function quote(text, mark = '"') {
    let out = mark;
    for (const c of text) {
        const code = c.codePointAt(0);
        if (c === mark) {
            out += `\\${c}`;
        }
        else if (CONTROL.has(c)) {
            out += CONTROL.get(c);
        }
        else if (c === " " || /[\p{L}\p{M}\p{N}\p{P}\p{S}]/u.test(c)) {
            out += c;
        }
        else if (code < 0x20 || code === 0x7f) {
            out += `\\x${code.toString(16).padStart(2, "0")}`;
        }
        else if (code < 0x10000) {
            out += `\\u${code.toString(16).padStart(4, "0")}`;
        }
        else {
            out += `\\U${code.toString(16).padStart(8, "0")}`;
        }
    }
    return out + mark;
}
/** A symbol as the format writes it. */
function formatSymbol(symbol) {
    return symbol === EPSILON ? "ε" : (ESCAPED.get(symbol) ?? symbol);
}
/** The automaton in the text format, with every line present. */
function format(automaton) {
    const { names, alphabet, accept, tags, delta, start } = automaton;
    const list = (label, words) => [label, ...words].join(" ");
    const lines = [
        list("kind    ", [automaton.kind()]),
        list("alphabet", alphabet.map(formatSymbol)),
        list("states  ", names),
        list("start   ", [names[start]]),
        list("accept  ", names.filter((_, q) => accept[q])),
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
return { FormatError, parse, quote, formatSymbol, format };
})();

// labels.ts
const labelsModule = (() => {
// The short texts of the drawing: the names that fit in a state and the symbols that fit on an arrow. Each one is
// measured with a fixed width per character, so that the drawing is the same in every browser and in the tests.
const { formatSymbol } = formatModule;
/** The size of the letters, and the width that a letter takes at most in a monospaced font of that size. */
const FONT_SIZE = 13;
const LETTER = FONT_SIZE * 0.625;
const MAX_NAME = 20;
const MAX_LABEL = 20;
// East Asian characters and emoji take the place of two letters.
const WIDE = /[\p{Script=Han}\p{Script=Hiragana}\p{Script=Katakana}\p{Script=Hangul}\p{Extended_Pictographic}\p{Regional_Indicator}]/u;
function textWidth(text) {
    return [...text].reduce((width, c) => width + (WIDE.test(c) ? 2 * LETTER + 2 : LETTER), 0);
}
/** Names of up to 20 characters. A longer one loses its middle, and gets its number when two become the same. */
function shortNames(names) {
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
function edgeLabel(symbols) {
    const all = symbols.map(formatSymbol);
    const plain = all.join(", ");
    if ([...plain].length <= MAX_LABEL) {
        return plain;
    }
    const parts = [];
    for (let i = 0; i < symbols.length;) {
        let end = i;
        while (end + 1 < symbols.length &&
            follows(symbols[end], symbols[end + 1])) {
            end += 1;
        }
        if (end - i >= 2) {
            parts.push({ text: `[${all[i]}-${all[end]}]`, count: end - i + 1 });
            i = end + 1;
        }
        else {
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
function follows(a, b) {
    const next = a.codePointAt(0) === (b.codePointAt(0) ?? 0) - 1;
    return (next &&
        [/[0-9]/, /[a-z]/, /[A-Z]/].some((set) => set.test(a) && set.test(b)));
}
return { FONT_SIZE, textWidth, shortNames, edgeLabel };
})();

// layout.ts
const layoutModule = (() => {
// The drawing of an automaton as numbers: where each state goes, the curve of each arrow and the place of its label.
// The states stand in columns by their distance from the start. Each arrow then takes the cheapest curve of a short
// list, where a curve costs more the more it bends, runs over states or comes close to other arrows, and each label
// takes the cheapest place along its arrow. Nothing here is random and nothing asks the browser for a measure, so one
// automaton always gives one drawing.
const { EPSILON } = automatonModule;
const { FONT_SIZE, edgeLabel, shortNames, textWidth } = labelsModule;
/** Half of the height of a state. */
const RADIUS = 24;
const LABEL_HEIGHT = FONT_SIZE + 4;
const SPACING = 8;
const HEAD = 9;
const START_LENGTH = 36;
/** The arrows of an automaton: the moves between the same two states are one. */
function edgesOf(automaton) {
    return automaton.delta.flatMap((_, from) => {
        const symbols = new Map();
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
function layout(automaton) {
    const edges = edgesOf(automaton);
    const columns = order(columnsOf(automaton, edges), edges);
    let best = null;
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
    return best;
}
/**
 * How many things are where they should not be: a label on a state or on another label, and an arrow over a state
 * that is not one of its ends.
 */
function conflicts({ states, edges }) {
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
function columnsOf(automaton, edges) {
    const column = new Map();
    const spread = (root, at) => {
        column.set(root, at);
        const found = [root];
        for (const q of found) {
            for (const { from, to } of edges) {
                if (from === q && !column.has(to)) {
                    column.set(to, column.get(q) + 1);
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
                .map(({ to }) => column.get(to));
            spread(q, known.length > 0 ? Math.max(0, Math.min(...known) - 1) : 0);
        }
    });
    const columns = [];
    for (const [q, at] of column) {
        (columns[at] ??= []).push(q);
    }
    return columns;
}
/** Orders the states of each column so that few of the arrows between neighbouring columns cross. */
function order(columns, edges) {
    const links = edges.filter(({ from, to }) => from !== to);
    const neighbours = new Map();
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
            const place = new Map(current[i].map((q, index) => {
                const places = (neighbours.get(q) ?? [])
                    .map((p) => beside.indexOf(p))
                    .filter((at) => at >= 0)
                    .map((at) => (at + 0.5) / beside.length);
                const own = (index + 0.5) / current[i].length;
                return [q, places.length > 0 ? mean(places) : own];
            }));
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
function mean(values) {
    return values.reduce((sum, value) => sum + value, 0) / values.length;
}
function crossings(columns, links) {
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
function placeStates(automaton, edges, columns, room) {
    const labels = shortNames(automaton.names);
    const halfWidth = labels.map((label) => Math.max(RADIUS, textWidth(label) / 2 + 11));
    const states = [];
    let x = 0;
    columns.forEach((column, i) => {
        const half = Math.max(...column.map((q) => halfWidth[q]));
        if (i > 0) {
            const before = columns[i - 1];
            const between = edges.filter(({ from, to }) => (before.includes(from) && column.includes(to)) ||
                (before.includes(to) && column.includes(from)));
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
function distance(state, p) {
    const flat = state.halfWidth - RADIUS;
    const dx = Math.max(Math.abs(p.x - state.x) - flat, 0);
    return Math.hypot(dx, p.y - state.y) - RADIUS;
}
/** The distance from a rectangle to the outline of a state; less than 0 when they overlap. */
function boxDistance(state, box) {
    const gap = (low, high, from, to) => Math.max(low - to, from - high, 0);
    const flat = state.halfWidth - RADIUS;
    const dx = gap(state.x - flat, state.x + flat, box.x, box.x + box.width);
    const dy = gap(state.y, state.y, box.y, box.y + box.height);
    return Math.hypot(dx, dy) - RADIUS;
}
function overlap(a, b) {
    return (a.x < b.x + b.width &&
        b.x < a.x + a.width &&
        a.y < b.y + b.height &&
        b.y < a.y + a.height);
}
// ---- Curves ----
function between(a, b, t) {
    return { x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t };
}
/** The two halves of a curve, split at t. */
function split([a, b, c, d], t) {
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
function pointAt(curve, t) {
    return split(curve, t)[1][0];
}
/** The first t, after the given one, where the point of the curve is out of something. */
function leaves(curve, after, isOut) {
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
        }
        else {
            inside = middle;
        }
    }
    return Math.min(outside, 1);
}
/** The arrow along a curve between the middles of two states, cut where it leaves the first and meets the second. */
function arrow(curve, from, to) {
    const back = [curve[3], curve[2], curve[1], curve[0]];
    const first = from ? leaves(curve, 0, (p) => distance(from, p) > 1) : 0;
    const tipAt = leaves(back, 0, (p) => distance(to, p) > 1.5);
    const tip = pointAt(back, tipAt);
    const neckAt = 1 - leaves(back, tipAt, (p) => Math.hypot(p.x - tip.x, p.y - tip.y) > HEAD);
    const neck = pointAt(curve, neckAt);
    const [start, b, c, end] = split(split(curve, neckAt)[0], Math.min(first / neckAt, 1))[1];
    const length = Math.hypot(tip.x - neck.x, tip.y - neck.y) || 1;
    const side = {
        x: ((neck.y - tip.y) / length) * (HEAD / 2),
        y: ((tip.x - neck.x) / length) * (HEAD / 2),
    };
    const left = { x: neck.x + side.x, y: neck.y + side.y };
    const right = { x: neck.x - side.x, y: neck.y - side.y };
    const visible = [start, b, c, end];
    const rough = Math.hypot(b.x - start.x, b.y - start.y) +
        Math.hypot(c.x - b.x, c.y - b.y) +
        Math.hypot(end.x - c.x, end.y - c.y);
    // The fastest that a cubic moves is three times its longest side per unit of t.
    const parts = Math.max(4, Math.ceil((1.5 * rough) / SPACING));
    const points = Array.from({ length: parts + 1 }, (_, i) => pointAt(visible, i / parts));
    points.push(tip);
    return {
        path: `M ${write(start)} C ${write(b)}, ${write(c)}, ${write(end)}`,
        head: `M ${write(tip)} L ${write(left)} L ${write(right)} Z`,
        points,
    };
}
function write({ x, y }) {
    return `${round(x)} ${round(y)}`;
}
function round(value) {
    return Math.round(value * 10) / 10 + 0; // + 0 turns -0 into 0
}
/** A curve from a to b whose middle is so many pixels to the left of the straight line, seen from a. */
function bent(a, b, height) {
    const length = Math.hypot(b.x - a.x, b.y - a.y);
    const side = {
        x: ((b.y - a.y) / length) * height * (4 / 3),
        y: (-(b.x - a.x) / length) * height * (4 / 3),
    };
    const control = (t) => {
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
function loop(state, direction) {
    const sideways = Math.sign(round(Math.cos(direction)));
    const middle = {
        x: state.x + sideways * (state.halfWidth - RADIUS),
        y: state.y,
    };
    const control = (angle) => ({
        x: middle.x + 96 * Math.cos(direction + angle),
        y: middle.y + 96 * Math.sin(direction + angle),
    });
    return [middle, control(-0.5), control(0.5), middle];
}
// How far from the straight line the middle of an arrow can be, in pixels.
const BENDS = [18, 32, 48, 66, 88, 114, 144, 180, 222, 270];
/** The curves that an arrow can take, with what each one costs before looking at what is around it. */
function curves(edge, states, bothWays) {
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
    cells = new Map();
    static key(i, j) {
        return i * 100000 + j;
    }
    static cellOf({ x, y }) {
        return Points.key(Math.floor(x / CELL), Math.floor(y / CELL));
    }
    add(id, points) {
        for (const p of points) {
            const key = Points.cellOf(p);
            this.cells.set(key, [...(this.cells.get(key) ?? []), { id, p }]);
        }
    }
    remove(id, points) {
        for (const key of new Set(points.map(Points.cellOf))) {
            const others = this.cells.get(key)?.filter((entry) => entry.id !== id);
            this.cells.set(key, others ?? []);
        }
    }
    inside(box) {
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
function around({ x, y }, radius) {
    return {
        x: x - radius,
        y: y - radius,
        width: 2 * radius,
        height: 2 * radius,
    };
}
// ---- The whole drawing ----
function draw(automaton, edges, columns, room) {
    const states = placeStates(automaton, edges, columns, room);
    const points = new Points();
    const first = states[automaton.start];
    const tail = { x: first.x - first.halfWidth - START_LENGTH, y: first.y };
    const start = arrow([tail, between(tail, first, 1 / 3), between(tail, first, 2 / 3), first], null, first);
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
function chooseArrows(edges, states, points) {
    const options = edges.map((edge) => {
        const back = edges.some((e) => e.from === edge.to && e.to === edge.from);
        return curves(edge, states, back).map(({ curve, cost }) => {
            const drawn = arrow(curve, states[edge.from], states[edge.to]);
            return { drawn, cost: cost + overStates(drawn, edge, states) };
        });
    });
    // The shortest arrows choose first. Then each one chooses again, knowing where the others went.
    const span = ({ from, to }) => Math.hypot(states[from].x - states[to].x, states[from].y - states[to].y);
    const turns = edges
        .map((_, i) => i)
        .sort((a, b) => span(edges[a]) - span(edges[b]) || a - b);
    const chosen = [];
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
function overStates(drawn, edge, states) {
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
function cheapest(options, cost) {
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
function chooseLabels(edges, states, arrows, points) {
    const options = edges.map((edge, i) => labelPlaces(edge, arrows[i]).map(({ box, cost }) => {
        const close = states.filter((state) => boxDistance(state, box) < 2);
        return {
            box,
            cost: cost + 500 * close.length + 12 * points.inside(box),
        };
    }));
    const boxes = [];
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
                const taken = boxes.filter((other, j) => j !== i && overlap(wide, other));
                return cost + 500 * taken.length;
            }).box;
            changed ||= best !== boxes[i];
            boxes[i] = best;
        });
    }
    return boxes;
}
function labelPlaces({ label }, { points }) {
    const width = textWidth(label) + 2;
    const chord = { from: points[0], to: points[points.length - 1] };
    const peak = points[Math.floor(points.length / 2)];
    const middle = between(chord.from, chord.to, 0.5);
    return GAPS.flatMap((gap) => PLACES.flatMap((t) => {
        const at = Math.round(t * (points.length - 1));
        const p = points[at];
        const a = points[Math.max(0, at - 1)];
        const b = points[Math.min(points.length - 1, at + 1)];
        const length = Math.hypot(b.x - a.x, b.y - a.y) || 1;
        const normal = { x: (b.y - a.y) / length, y: -(b.x - a.x) / length };
        return [1, -1].map((side) => {
            const n = { x: normal.x * side, y: normal.y * side };
            // The middle of the rectangle goes out until its nearest side clears the arrow.
            const reach = (Math.abs(n.x) * width + Math.abs(n.y) * LABEL_HEIGHT) / 2 + gap;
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
    }));
}
/** The rectangle that holds the whole drawing, with a margin. */
function cover(states, edges, start) {
    const margin = 10;
    const corners = [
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
return { RADIUS, edgesOf, layout, conflicts, distance, boxDistance, overlap };
})();

// player.ts
const playerModule = (() => {
// What the buttons of the animation do: a position that goes from 0, before any symbol, to the last step of the run, by
// hand or with a timer. It knows nothing of the page, and the tests give it a timer of their own.
class Player {
    clock;
    changed;
    position = 0;
    /** The time between two steps, in milliseconds. */
    delay = 1000;
    last = 0;
    timer = null;
    constructor(clock, changed) {
        this.clock = clock;
        this.changed = changed;
    }
    get playing() {
        return this.timer !== null;
    }
    get atStart() {
        return this.position === 0;
    }
    get atEnd() {
        return this.position === this.last;
    }
    /** Starts over with a run that has so many steps after the first. */
    load(last) {
        this.stop();
        this.last = last;
        this.position = 0;
        this.changed();
    }
    /** Plays to the end, from where the run is, or from the start when it is at the end. */
    play() {
        this.stop();
        if (this.atEnd) {
            this.position = 0;
        }
        this.wait();
        this.changed();
    }
    pause() {
        this.stop();
        this.changed();
    }
    /** Goes to a position by hand, which pauses. */
    goTo(position) {
        this.stop();
        this.position = Math.max(0, Math.min(position, this.last));
        this.changed();
    }
    wait() {
        if (!this.atEnd) {
            this.timer = this.clock.set(() => {
                this.timer = null;
                this.position += 1;
                this.wait();
                this.changed();
            }, this.delay);
        }
    }
    stop() {
        if (this.timer !== null) {
            this.clock.clear(this.timer);
            this.timer = null;
        }
    }
}
return { Player };
})();

// regex.ts
const regexModule = (() => {
// Regular expressions and Thompson's construction, as in ../../automata/regex.go and ../../automata/thompson.go: the
// same syntax, the same messages, and the same states in the same order.
const { Automaton, EPSILON, compareSymbols } = automatonModule;
const { quote } = formatModule;
/** A mistake in an expression, at a position counted from 1 in characters. */
class ExpressionError extends Error {
    column;
    constructor(column, message) {
        super(`column ${column}: ${message}`);
        this.column = column;
    }
}
const REPEATS = new Map([
    ["*", "star"],
    ["+", "plus"],
    ["?", "optional"],
]);
// What . and a negated class mean when there is no other alphabet: the printable ASCII, the tab and the newline.
const DEFAULT_ALPHABET = [
    "\t",
    "\n",
    ...Array.from({ length: 95 }, (_, i) => String.fromCharCode(0x20 + i)),
];
// A class with more symbols than this would fill the page with one label; the toolkit has no such limit.
const MAX_CLASS = 1000;
function parseExpression(source) {
    const chars = [...source];
    let at = 0;
    const fail = (message, position = at) => {
        throw new ExpressionError(position + 1, message);
    };
    function union() {
        const parts = [concat()];
        while (chars[at] === "|") {
            at += 1;
            parts.push(concat());
        }
        return parts.length === 1 ? parts[0] : { op: "union", parts };
    }
    function concat() {
        const parts = [];
        while (at < chars.length && chars[at] !== "|" && chars[at] !== ")") {
            parts.push(repeat());
        }
        if (parts.length === 0) {
            return { op: "epsilon" };
        }
        return parts.length === 1 ? parts[0] : { op: "concat", parts };
    }
    function repeat() {
        let part = atom();
        for (;;) {
            const op = REPEATS.get(chars[at]);
            if (op === undefined) {
                return part;
            }
            part = { op, part };
            at += 1;
        }
    }
    function atom() {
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
                return fail(`${quote(c, "'")} has nothing to repeat: escape it as \\${c} to match it`);
            case "]":
                return fail("unexpected ]: escape it as \\] to match it");
        }
        return { op: "symbol", symbol: symbol() };
    }
    /** One symbol, plain or after a backslash. */
    function symbol() {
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
            fail(`unknown escape \\${escaped}: only \\n, \\t and a backslash before punctuation are known`);
        }
        at += 2;
        return escaped === "n" ? "\n" : escaped === "t" ? "\t" : escaped;
    }
    function symbolClass() {
        const open = at;
        at += 1;
        const negated = chars[at] === "^";
        if (negated) {
            at += 1;
        }
        if (chars[at] === "]") {
            fail("empty class []: write ∅ for the empty language");
        }
        const symbols = new Set();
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
            const first = low.codePointAt(0);
            const last = high.codePointAt(0);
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
function inner(expression) {
    if ("parts" in expression) {
        return expression.parts;
    }
    return "part" in expression ? [expression.part] : [];
}
function writtenSymbols(expression) {
    if (expression.op === "symbol") {
        return [expression.symbol];
    }
    if (expression.op === "class") {
        return expression.symbols;
    }
    return inner(expression).flatMap(writtenSymbols);
}
function needsAlphabet(expression) {
    return (expression.op === "any" ||
        (expression.op === "class" && expression.negated) ||
        inner(expression).some(needsAlphabet));
}
/**
 * The ε-NFA of Thompson's construction: each part of the expression becomes a piece with one entry and one exit, and
 * ε-moves join the pieces. The alphabet is the given one and the symbols that the expression has.
 */
function thompson(expression, alphabet = []) {
    const given = alphabet.length === 0 && needsAlphabet(expression)
        ? DEFAULT_ALPHABET
        : alphabet;
    const automaton = new Automaton([...given, ...writtenSymbols(expression)]);
    /** Adds the piece of an expression and returns its entry and its exit. */
    function add(e) {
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
    function symbolsOf(e) {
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
return { ExpressionError, parseExpression, thompson };
})();

// samples.ts
const samplesModule = (() => {
// The sample automata of the page, in the order of its list. The files are those of ../../automata/examples, which the
// build puts in the page; here are their titles and some words to try, the first of them already typed.
const SAMPLES = [
    {
        file: "coffee-machine.fa",
        title: "The espresso machine (DFA)",
        words: ["qhq", "hh", "qhh", "qqqqq"],
    },
    {
        file: "even-quarters.fa",
        title: "An even number of quarters (DFA)",
        words: ["qhqh", "qqq", "hh", ""],
    },
    {
        file: "turnstile.fa",
        title: "The turnstile of the park (DFA)",
        words: ["pcpcc", "ccp", "c"],
    },
    {
        file: "cat-on-keyboard.fa",
        title: "A cat on a keyboard (NFA)",
        words: ["mmeow", "meme", "omeowe"],
    },
    {
        file: "third-from-last.fa",
        title: "The third bit from the end (NFA)",
        words: ["110100", "11010", "10"],
    },
    {
        file: "zorg-numbers.fa",
        title: "Numbers on planet Zorg (ε-NFA)",
        words: ["-10.1", "1.", "+11", ".1"],
    },
];
return { SAMPLES };
})();

// story.ts
const storyModule = (() => {
const { formatSymbol } = formatModule;
const { acceptsAny } = runModule;
const KIND_NAMES = {
    dfa: "Deterministic automaton (DFA)",
    nfa: "Nondeterministic automaton (NFA)",
    enfa: "Nondeterministic automaton with ε-moves (ε-NFA)",
};
function count(number, thing) {
    return `${number} ${thing}${number === 1 ? "" : "s"}`;
}
function describe(automaton, kind) {
    const accepting = automaton.accept.filter(Boolean).length;
    const alphabet = automaton.alphabet.map(formatSymbol);
    const shown = alphabet.length > 24
        ? count(alphabet.length, "symbol")
        : `{${alphabet.join(", ")}}`;
    return `${KIND_NAMES[kind]}: ${count(automaton.size, "state")}, ${accepting} accepting; alphabet ${shown}.`;
}
function showWord(word) {
    return word === "" ? "ε, the empty word" : `“${word}”`;
}
/** The answer of the run, which is known at its last step only. */
function verdict(automaton, steps, position) {
    if (position < steps.length - 1) {
        return null;
    }
    return acceptsAny(automaton, steps[position].states)
        ? "accepted"
        : "rejected";
}
/** What happened in one step of the run, where the automaton is now and, at the end, the answer and its reason. */
function tell(automaton, word, steps, position) {
    const { symbol, read, states } = steps[position];
    const length = [...word].length;
    const names = (list) => list.map((q) => automaton.names[q]).join(", ");
    const sentences = [];
    if (position === 0) {
        sentences.push(`Before the first symbol: the start state, ${names(read)}.`);
    }
    else {
        const from = names(steps[position - 1].states);
        sentences.push(`Symbol ${position} of ${length}, ${formatSymbol(symbol)}: from ${from} to ${names(read) || "nowhere, because there is no move"}.`);
    }
    const closed = states.filter((q) => !read.includes(q));
    if (closed.length > 0) {
        sentences.push(`By ε-moves, also ${names(closed)}.`);
    }
    const answer = verdict(automaton, steps, position);
    if (answer === "accepted") {
        const good = states.filter((q) => automaton.accept[q]);
        sentences.push(`The word ${showWord(word)} is accepted: it can end in ${names(good)}, which ${good.length === 1 ? "accepts" : "accept"}.`);
    }
    else if (answer === "rejected") {
        const unread = length - position;
        const reason = states.length > 0
            ? `it ends in ${names(states)}, and none accepts`
            : unread > 0
                ? `the run is stuck, and ${unread === 1 ? "the last symbol is" : `the last ${unread} symbols are`} not read`
                : "the run is stuck";
        sentences.push(`The word ${showWord(word)} is rejected: ${reason}.`);
    }
    return sentences.join(" ");
}
return { count, describe, showWord, verdict, tell };
})();

// view.ts
const viewModule = (() => {
// The parts of the page that are made for each automaton: the drawing, the transition table and the tape with the word.
// Names and symbols come from the file of the visitor, so they enter the page as text and never as markup.
const { EPSILON } = automatonModule;
const { formatSymbol } = formatModule;
const { RADIUS } = layoutModule;
function svg(tag, attributes, ...children) {
    const element = document.createElementNS("http://www.w3.org/2000/svg", tag);
    for (const [name, value] of Object.entries(attributes)) {
        element.setAttribute(name, String(value));
    }
    element.append(...children);
    return element;
}
function html(tag, attributes, ...children) {
    const element = document.createElement(tag);
    for (const [name, value] of Object.entries(attributes)) {
        element.setAttribute(name, value);
    }
    element.append(...children);
    return element;
}
/** A text in the middle of a rectangle, with the whole text as a tip when it was shortened. */
function caption(box, shown, whole) {
    const middle = { x: box.x + box.width / 2, y: box.y + box.height / 2 };
    const text = svg("text", middle, shown);
    return shown === whole ? [text] : [text, svg("title", {}, whole)];
}
function arrow({ path, head }) {
    return [
        svg("path", { class: "line", d: path }),
        svg("path", { class: "head", d: head }),
    ];
}
function outline(box, inset) {
    return svg("rect", {
        x: box.x + inset,
        y: box.y + inset,
        width: box.width - 2 * inset,
        height: box.height - 2 * inset,
        rx: RADIUS - inset,
    });
}
/** The drawing of the automaton. The states where the run is and the arrows it took get a class. */
function drawingView(automaton, drawing) {
    const { box } = drawing;
    const edges = drawing.edges.map((edge) => {
        const symbols = edge.symbols.map(formatSymbol).join(", ");
        return svg("g", { class: "edge" }, ...arrow(edge), ...caption(edge.box, edge.label, symbols));
    });
    const states = drawing.states.map((state, q) => {
        const around = {
            x: state.x - state.halfWidth,
            y: state.y - RADIUS,
            width: 2 * state.halfWidth,
            height: 2 * RADIUS,
        };
        return svg("g", { class: automaton.accept[q] ? "state accepting" : "state" }, outline(around, 0), ...(automaton.accept[q] ? [outline(around, 4)] : []), ...caption(around, state.label, automaton.names[q]));
    });
    const element = svg("svg", {
        role: "img",
        width: box.width,
        height: box.height,
        viewBox: `${box.x} ${box.y} ${box.width} ${box.height}`,
    }, svg("g", { class: "edge" }, ...arrow(drawing.start)), ...edges, ...states);
    return {
        element,
        show({ states: active, read, taken }) {
            states.forEach((state, q) => {
                state.classList.toggle("active", active.includes(q));
                state.classList.toggle("closure", active.includes(q) && !read.includes(q));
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
function tableView(automaton) {
    const { names, alphabet, accept, tags, delta, start } = automaton;
    const silent = delta.some((moves) => moves.has(EPSILON));
    const columns = silent ? [EPSILON, ...alphabet] : alphabet;
    const cells = names.map((_, q) => columns.map((symbol) => {
        const targets = automaton.targets(q, symbol);
        const text = targets.map((to) => names[to]).join(", ");
        return html("td", {}, text || "·");
    }));
    const rows = names.map((name, q) => {
        const marks = `${q === start ? "→" : ""}${accept[q] ? "*" : ""}`;
        const tag = tags[q] === null ? "" : ` [${tags[q]}]`;
        return html("tr", {}, html("td", { class: "marks" }, marks), html("th", { scope: "row" }, name + tag), ...cells[q]);
    });
    const element = html("table", {}, html("caption", {}, "The moves of each state. → is the start, * accepts and · is no move."), html("thead", {}, html("tr", {}, html("td", {}), html("th", { scope: "col" }, "state"), ...columns.map((symbol) => html("th", { scope: "col" }, formatSymbol(symbol))))), html("tbody", {}, ...rows));
    return {
        element,
        show({ states }, next) {
            rows.forEach((row, q) => {
                const active = states.includes(q);
                row.classList.toggle("active", active);
                if (active) {
                    row.setAttribute("aria-current", "true");
                }
                else {
                    row.removeAttribute("aria-current");
                }
                cells[q].forEach((cell, i) => cell.classList.toggle("next", active && columns[i] === next));
            });
        },
    };
}
/** The word, one cell per symbol, with the symbols read so far and the next one marked. */
function tapeView(word) {
    const symbols = [...word].map(formatSymbol);
    const cells = symbols.map((symbol) => html("li", {}, symbol));
    const element = html("ol", { class: "tape", "aria-hidden": "true" });
    element.append(...(cells.length > 0 ? cells : [html("li", { class: "empty" }, "ε")]));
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
return { drawingView, tableView, tapeView };
})();

// page.ts
const pageModule = (() => {
const { TooManyStates, determinize, minimize } = convertModule;
const { format, parse } = formatModule;
const { edgesOf, layout } = layoutModule;
const { Player } = playerModule;
const { parseExpression, thompson } = regexModule;
const { trace } = runModule;
const { SAMPLES } = samplesModule;
const { count, describe, showWord, tell, verdict } = storyModule;
const { drawingView, tableView, tapeView } = viewModule;
// The largest drawing that is still of use, and the largest DFA that the page builds.
const MAX_DRAWN = { states: 40, arrows: 100 };
const MAX_DFA = 400;
const MAX_FILE = 1_000_000;
// How long the page waits after a key before it reads the text of the automaton again, in milliseconds.
const TYPING = 200;
function byId(id) {
    const found = document.getElementById(id);
    if (found === null) {
        throw new Error(`public/index.html has no element with the id "${id}"`);
    }
    return found;
}
const elements = {
    sample: byId("sample"),
    about: byId("about"),
    form: byId("word-form"),
    word: byId("word"),
    words: byId("words"),
    play: byId("play"),
    back: byId("back"),
    step: byId("step"),
    reset: byId("reset"),
    controls: byId("controls"),
    speed: byId("speed"),
    tape: byId("tape"),
    answer: byId("answer"),
    status: byId("status"),
    result: byId("result"),
    drawing: byId("drawing"),
    summary: byId("summary"),
    forms: [...document.querySelectorAll("[name=form]")],
    formNote: byId("form-note"),
    table: byId("table"),
    text: byId("text"),
    textError: byId("text-error"),
    file: byId("file"),
    written: byId("written"),
    expressionForm: byId("expression-form"),
    expression: byId("expression"),
    expressionError: byId("expression-error"),
};
/** What the text of the visitor says, and the form of it that is on the page. */
let source;
let shown;
let views = [];
let tape = tapeView("");
let steps = [];
const player = new Player({
    set: (action, milliseconds) => window.setTimeout(action, milliseconds),
    clear: (timer) => window.clearTimeout(timer),
}, showStep);
// ---- The run ----
function loadWord() {
    const word = elements.word.value;
    steps = trace(shown, word);
    tape = tapeView(word);
    elements.tape.replaceChildren(tape.element);
    player.load(steps.length - 1);
}
function showStep() {
    const { position } = player;
    const word = elements.word.value;
    const step = steps[position];
    const next = [...word][position] ?? null;
    views.forEach((view) => view.show(step, next));
    tape.show(position);
    const answer = verdict(shown, steps, position);
    elements.result.dataset.answer = answer ?? "";
    elements.answer.textContent =
        answer === "accepted"
            ? "✔ accepted"
            : answer === "rejected"
                ? "✘ rejected"
                : player.playing
                    ? "reading…"
                    : "not read to the end";
    elements.status.textContent = tell(shown, word, steps, position);
    elements.play.textContent = player.playing ? "Pause" : "Play";
    // With the attribute "disabled" a button would drop the focus of whoever is using the keyboard.
    const disable = (button, disabled) => button.setAttribute("aria-disabled", String(disabled));
    disable(elements.back, player.atStart);
    disable(elements.reset, player.atStart);
    disable(elements.step, player.atEnd);
    followRun();
}
/** Scrolls a drawing that is wider than the page, so that the states of the run can be seen. */
function followRun() {
    const { drawing } = elements;
    const active = [...drawing.querySelectorAll(".state.active")];
    if (active.length === 0 || drawing.scrollWidth <= drawing.clientWidth) {
        return;
    }
    const frame = drawing.getBoundingClientRect();
    const boxes = active.map((state) => state.getBoundingClientRect());
    const left = Math.min(...boxes.map((box) => box.left));
    const right = Math.max(...boxes.map((box) => box.right));
    if (left < frame.left || right > frame.right) {
        const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
        drawing.scrollBy({
            left: (left + right) / 2 - (frame.left + frame.right) / 2,
            behavior: calm ? "auto" : "smooth",
        });
    }
}
// ---- The automaton ----
function chosenForm() {
    return elements.forms.find((input) => input.checked)?.value ?? "written";
}
/** Shows the form that is chosen: as written, the DFA of the subset construction, or the minimal DFA. */
function showForm() {
    const { automaton, kind } = source;
    let note = "";
    shown = automaton;
    try {
        const form = chosenForm();
        if (form !== "written") {
            const isDfa = automaton.kind() === "dfa";
            const dfa = isDfa && form === "minimal"
                ? automaton
                : determinize(automaton, MAX_DFA);
            shown = form === "minimal" ? minimize(dfa) : dfa;
            note = `As written it has ${count(automaton.size, "state")}; the ${form === "minimal" ? "smallest DFA" : "DFA of the subset construction"} has ${shown.size}.`;
        }
    }
    catch (error) {
        if (!(error instanceof TooManyStates)) {
            throw error;
        }
        elements.forms[0].checked = true;
        note = `The subset construction passed ${MAX_DFA} states, so the automaton is shown as written.`;
    }
    elements.formNote.textContent = note;
    const summary = describe(shown, shown === automaton ? kind : "dfa");
    elements.summary.textContent = summary;
    const arrows = edgesOf(shown).length;
    const table = tableView(shown);
    elements.table.replaceChildren(table.element);
    views = [table];
    if (shown.size > MAX_DRAWN.states || arrows > MAX_DRAWN.arrows) {
        const message = document.createElement("p");
        message.textContent = `${count(shown.size, "state")} and ${count(arrows, "arrow")} are too many to draw here: the page draws up to ${MAX_DRAWN.states} states and ${MAX_DRAWN.arrows} arrows. The word still runs, and the table shows where. The command fa dot of the toolkit writes a file for Graphviz.`;
        elements.drawing.replaceChildren(message);
    }
    else {
        const drawing = drawingView(shown, layout(shown));
        drawing.element.setAttribute("aria-label", `Drawing. ${summary} The transition table below says the same in words.`);
        elements.drawing.replaceChildren(drawing.element);
        views.push(drawing);
    }
    elements.written.textContent = format(shown);
    loadWord();
}
/** The lines of comment at the top of a file, as one text. */
function introduction(text) {
    const lines = text.split("\n").map((line) => line.trim());
    const end = lines.findIndex((line) => !line.startsWith("#"));
    return lines
        .slice(0, end < 0 ? lines.length : end)
        .map((line) => line.replace(/^#+\s*/, ""))
        .join(" ");
}
/** Reads the text of the automaton. A mistake leaves the last good one on the page, and the answer is false. */
function readText() {
    const text = elements.text.value;
    let message = "";
    try {
        source = parse(text);
    }
    catch (error) {
        message = error.message;
    }
    elements.textError.textContent = message
        ? `${message}. The page still shows the last automaton without mistakes.`
        : "";
    elements.text.setAttribute("aria-invalid", String(message !== ""));
    elements.result.classList.toggle("stale", message !== "");
    if (message === "") {
        elements.about.textContent = introduction(text);
        showForm();
    }
    return message === "";
}
/** Puts an automaton in the place of the one on the page, with the words to try. */
function replaceText(text, words) {
    elements.text.value = text;
    elements.forms[0].checked = true;
    elements.word.value = words[0] ?? "";
    elements.words.replaceChildren(...words.map((word) => {
        const item = document.createElement("li");
        const button = document.createElement("button");
        button.type = "button";
        button.textContent = word === "" ? "ε" : word;
        button.setAttribute("aria-label", `Try ${showWord(word)}`);
        button.addEventListener("click", () => {
            elements.word.value = word;
            loadWord();
        });
        item.append(button);
        return item;
    }));
    if (!readText()) {
        showForm();
    }
}
function chooseSample(file) {
    const sample = SAMPLES.find((each) => each.file === file);
    if (sample) {
        elements.sample.value = file;
        replaceText(SAMPLE_FILES[file], sample.words);
    }
}
function ownAutomaton() {
    elements.sample.value = "";
}
async function openFile(file) {
    ownAutomaton();
    if (file.size > MAX_FILE) {
        elements.textError.textContent = `${file.name} is too large: the page reads files of up to ${MAX_FILE / 1e6} MB.`;
        return;
    }
    // A byte order mark stays in the text, as it does for the toolkit, which says where it is.
    const decoder = new TextDecoder("utf-8", { ignoreBOM: true });
    replaceText(decoder.decode(await file.arrayBuffer()), []);
}
function buildExpression() {
    const expression = elements.expression.value;
    let message = "";
    try {
        const automaton = thompson(parseExpression(expression));
        ownAutomaton();
        replaceText(`# Thompson's construction of ${expression || "the empty expression"}\n${format(automaton)}`, []);
    }
    catch (error) {
        message = error.message;
    }
    elements.expressionError.textContent = message;
    elements.expression.setAttribute("aria-invalid", String(message !== ""));
}
// ---- The controls ----
elements.play.addEventListener("click", () => player.playing ? player.pause() : player.play());
elements.back.addEventListener("click", () => player.goTo(player.position - 1));
elements.step.addEventListener("click", () => player.goTo(player.position + 1));
elements.reset.addEventListener("click", () => player.goTo(0));
elements.controls.addEventListener("keydown", (event) => {
    const target = {
        ArrowLeft: player.position - 1,
        ArrowRight: player.position + 1,
        Home: 0,
        End: Infinity,
    }[event.key];
    const onButton = event.target instanceof HTMLButtonElement;
    const plain = !event.ctrlKey && !event.altKey && !event.metaKey;
    if (target !== undefined && onButton && plain) {
        event.preventDefault();
        player.goTo(target);
    }
});
elements.speed.addEventListener("change", () => {
    player.delay = Number(elements.speed.value);
});
elements.word.addEventListener("input", loadWord);
elements.form.addEventListener("submit", (event) => {
    event.preventDefault();
    player.goTo(0);
    player.play();
});
for (const { file, title } of SAMPLES) {
    elements.sample.append(new Option(title, file));
}
elements.sample.addEventListener("change", () => chooseSample(elements.sample.value));
elements.forms.forEach((input) => input.addEventListener("change", showForm));
let typing = 0;
elements.text.addEventListener("input", () => {
    ownAutomaton();
    window.clearTimeout(typing);
    typing = window.setTimeout(readText, TYPING);
});
elements.file.addEventListener("change", () => {
    const [file] = elements.file.files ?? [];
    if (file) {
        void openFile(file);
        elements.file.value = ""; // so that the same file can be opened again after a change
    }
});
elements.expressionForm.addEventListener("submit", (event) => {
    event.preventDefault();
    buildExpression();
});
player.delay = Number(elements.speed.value);
chooseSample(SAMPLES[0].file);
document.documentElement.classList.add("ready");
return {  };
})();
})();
