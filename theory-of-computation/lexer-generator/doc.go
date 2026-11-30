// Package lexgen is a lexical analyser generator. It reads a token specification, in which each rule
// names a token and gives a regular expression for it, and builds the lexer that splits an input into
// those tokens.
//
// The pipeline reuses the automata package of this repository:
//
//	spec, err := lexgen.ParseSpec(text)   // definitions and rules, in priority order
//	lexer, err := lexgen.Compile(spec)    // Thompson's ε-NFA per rule, their union, the subset
//	                                      // construction and the minimal DFA, as a table over symbol classes
//	tokens, errs := lexer.Tokenize(src)   // longest match, then the rule written first
//
// The table can be run here, by [Lexer.Scanner] and [Lexer.Tokenize], or written out as a Go file with
// no dependencies by [Lexer.GoSource], or as JSON by [Lexer.JSON] for a scanner in another language.
package lexgen
