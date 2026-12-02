// Package cfg transforms context-free grammars, decides which words they generate, and runs pushdown
// automata.
//
// [Parse] reads a grammar in the text format of the compiler's front end, so the same file serves both
// works. A [Grammar] is a start symbol and a list of productions; every operation returns a new grammar
// and leaves its argument alone:
//
//	g, err := cfg.Parse("sums", `E -> E "+" x | x`)
//	ll, steps := cfg.RemoveLeftRecursion(g) // E -> x E'; E' -> "+" x E' | ε
//	cnf, steps := cfg.ToCNF(g)              // Chomsky normal form
//
// Three algorithms say whether a grammar generates a word, and the tests compare them:
//
//   - [NewCYK] builds the recogniser of Cocke, Younger and Kasami for a grammar in Chomsky normal form,
//     with its table and a parse tree;
//   - [NewChart] works on any grammar as written: it counts the parse trees of a word and returns two
//     different ones when they exist, which is how [Ambiguity] looks for ambiguous words;
//   - [Language] lists every word up to a length.
//
// A [PDA] is a pushdown automaton that accepts by final state or by empty stack. [ParsePDA] reads one
// from text, [PDA.Run] searches its computations breadth first, [FromGrammar] turns a grammar into an
// automaton, and [PDA.ToGrammar] goes back with the triple construction.
package cfg
