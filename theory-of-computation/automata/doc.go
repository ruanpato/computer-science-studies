// Package automata builds, combines, determinises and minimises finite automata over an alphabet of
// runes.
//
// There are two types:
//
//   - [NFA] is a nondeterministic automaton that may have ε-moves. A deterministic automaton or an NFA
//     without ε-moves is an NFA too; [NFA.Kind] says which of the three models it fits.
//   - [DFA] is a deterministic automaton with a partial transition function: a missing transition goes
//     to an implicit dead state.
//
// The usual pipeline goes from a regular expression to the minimal DFA:
//
//	re, err := automata.ParseRegex("(a|b)*abb")
//	nfa := automata.Thompson(re, nil)       // ε-NFA by Thompson's construction
//	dfa := automata.Determinize(nfa)        // subset construction
//	min := automata.Minimize(dfa)           // partition refinement
//	min.Accepts("babb")                     // true
//
// Closure operations: [Union], [Concat] and [Star] work on NFAs with ε-moves; [Complement],
// [Intersect] and [Difference] work on DFAs with the product construction. [Equivalent] compares two
// automata and returns a shortest word on which they differ, and [ToRegex] turns a DFA back into a
// regular expression by state elimination.
//
// Accepting states may carry a tag, a non-negative integer. [Union] keeps tags, [Determinize] gives a
// DFA state the smallest tag among its NFA states, and [Minimize] never merges states with different
// tags. A lexical analyser generator uses the tag as the token of a rule and its value as the priority
// of that rule: the smaller tag wins.
//
// Automata are read from and written to a plain text format with [Parse] and [NFA.Format], and drawn
// with Graphviz from [NFA.Dot] and [DFA.Dot].
package automata
