// The sample automata of the page, in the order of its list. The files are those of ../../automata/examples, which the
// build puts in the page; here are their titles and some words to try, the first of them already typed.

export interface Sample {
  file: string;
  title: string;
  words: string[];
}

export const SAMPLES: readonly Sample[] = [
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
