package automata_test

import (
	"fmt"

	"github.com/ruanpato/computer-science-studies/theory-of-computation/automata"
)

// From a regular expression to the minimal DFA.
func Example() {
	re := automata.MustParseRegex("(a|b)*abb")
	nfa := automata.Thompson(re, nil)
	dfa := automata.Determinize(nfa)
	min := automata.Minimize(dfa)
	fmt.Println(nfa.NumStates(), dfa.NumStates(), min.NumStates())
	fmt.Println(min.Accepts("babb"), min.Accepts("abba"))
	// Output:
	// 14 5 4
	// true false
}

// Reading an automaton in the text format and running a word.
func ExampleParse() {
	n, kind, err := automata.Parse(`
start    locked
accept   open
locked c -> open
open   p -> locked
`)
	if err != nil {
		panic(err)
	}
	fmt.Println(kind, n.Accepts("cpc"), n.Accepts("cp"))
	// Output: dfa true false
}

// Tags keep the rule of each token through determinisation and minimisation; the smaller tag wins
// when two rules match the same word.
func ExampleUnion() {
	keyword := automata.Thompson(automata.MustParseRegex("if"), nil).SetTag(0)
	ident := automata.Thompson(automata.MustParseRegex("[a-z]+"), nil).SetTag(1)
	lexer := automata.Minimize(automata.Determinize(automata.Union(keyword, ident)))
	for _, word := range []string{"if", "iffy"} {
		q, _ := lexer.Run(word)
		fmt.Println(word, lexer.Tags[q])
	}
	// Output:
	// if 0
	// iffy 1
}

// A shortest word that tells two automata apart.
func ExampleEquivalent() {
	a := automata.Determinize(automata.Thompson(automata.MustParseRegex("a*b*"), nil))
	b := automata.Determinize(automata.Thompson(automata.MustParseRegex("(ab)*"), nil))
	fmt.Println(automata.Equivalent(a, b))
	// Output: false a
}

// State elimination turns a DFA back into an expression.
func ExampleToRegex() {
	d := automata.Determinize(automata.Thompson(automata.MustParseRegex("a(b|c)*"), nil))
	fmt.Println(automata.ToRegex(automata.Minimize(d)))
	// Output: a[bc]*
}
