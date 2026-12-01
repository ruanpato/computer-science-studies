package grammar

import (
	"strings"
	"testing"
)

const exprLL = `
E  -> T E'
E' -> "+" T E' | ε
T  -> F T'
T' -> "*" F T'
    | ε
F  -> "(" E ")" | id
`

func mustParse(t *testing.T, src string) *Grammar {
	t.Helper()
	g, err := Parse("test.grammar", src)
	if err != nil {
		t.Fatal(err)
	}
	return g
}

func symbol(t *testing.T, g *Grammar, name string) Symbol {
	t.Helper()
	if s, ok := g.Lookup(name); ok {
		return s
	}
	if s, ok := g.Literal(name); ok {
		return s
	}
	t.Fatalf("no symbol %s", name)
	return 0
}

// The sets of the expressions without left recursion, worked out by hand from the definitions.
func TestFirstAndFollowByHand(t *testing.T) {
	g := mustParse(t, exprLL)
	first := map[string]string{
		"E":  `{ "(", id }`,
		"E'": `{ "+", ε }`,
		"T":  `{ "(", id }`,
		"T'": `{ "*", ε }`,
		"F":  `{ "(", id }`,
	}
	follow := map[string]string{
		"E":  `{ ")", $ }`,
		"E'": `{ ")", $ }`,
		"T":  `{ "+", ")", $ }`,
		"T'": `{ "+", ")", $ }`,
		"F":  `{ "+", "*", ")", $ }`,
	}
	for name, want := range first {
		s := symbol(t, g, name)
		if got := g.FormatSet(g.First(s), g.Nullable(s)); got != want {
			t.Errorf("FIRST(%s) = %s, want %s", name, got, want)
		}
	}
	for name, want := range follow {
		s := symbol(t, g, name)
		if got := g.FormatSet(g.Follow(s), false); got != want {
			t.Errorf("FOLLOW(%s) = %s, want %s", name, got, want)
		}
	}
}

// The symbols are numbered terminals first, in order of appearance, then $, then the non-terminals with
// the augmented start symbol first; production 0 is the augmented one.
func TestNumbering(t *testing.T) {
	g := mustParse(t, `
E -> E "+" T @Add | T
T -> T "*" F @Mul | F
F -> "(" E ")" | id
`)
	var names []string
	for s := range g.Symbols {
		names = append(names, g.Name(Symbol(s)))
	}
	if got, want := strings.Join(names, " "), `"+" "*" "(" ")" id $ E' E T F`; got != want {
		t.Errorf("symbols: %s, want %s", got, want)
	}
	want := `  0  E' → E
  1  E → E "+" T
  2  E → T
  3  T → T "*" F
  4  T → F
  5  F → "(" E ")"
  6  F → id
`
	if got := g.String(); got != want {
		t.Errorf("productions:\n%s\nwant\n%s", got, want)
	}
	if g.Productions[1].Label != "Add" || g.Productions[2].Label != "" {
		t.Errorf("labels: %q %q", g.Productions[1].Label, g.Productions[2].Label)
	}
	if g.NumTerminals() != 6 || g.NumNonterminals() != 4 {
		t.Errorf("%d terminals and %d non-terminals", g.NumTerminals(), g.NumNonterminals())
	}
	if got := g.FormatItem(1, 1); got != `E → E · "+" T` {
		t.Errorf("item: %s", got)
	}
	if got := g.FormatItem(6, 1); got != `F → id ·` {
		t.Errorf("item: %s", got)
	}
}

func TestDirectives(t *testing.T) {
	g := mustParse(t, `
%start list
%lexer words
%list list
item -> x
list -> list item | ε
`)
	if g.Bare(g.Productions[0].Right[0]) != "list" {
		t.Errorf("start: %s", g.FormatProduction(0))
	}
	if g.Lexer != "words" || !g.Lists[symbol(t, g, "list")] {
		t.Errorf("lexer %q, lists %v", g.Lexer, g.Lists)
	}
	if len(g.Warnings) != 0 {
		t.Errorf("warnings: %v", g.Warnings)
	}
	if got := g.FormatProduction(3); got != "list → ε" {
		t.Errorf("ε-production: %s", got)
	}
}

func TestAugmentedNameAvoidsClashes(t *testing.T) {
	g := mustParse(t, "S -> S' a\nS' -> b\n")
	if got := g.Name(g.Start); got != "S''" {
		t.Errorf("augmented start symbol: %s", got)
	}
}

func TestUnreachableWarning(t *testing.T) {
	g := mustParse(t, "S -> a\nlost -> b\n")
	if len(g.Warnings) != 1 || !strings.Contains(g.Warnings[0].Error(), "test.grammar:2:1: lost is never reached") {
		t.Errorf("warnings: %v", g.Warnings)
	}
}

// Each mistake in a grammar file is reported at its line and column, with a hint.
func TestErrors(t *testing.T) {
	cases := []struct{ src, want string }{
		{"", "the grammar has no rules"},
		{"E T", `1:3: expected -> after E`},
		{"E -> \"+", "1:6: this literal has no closing quote"},
		{"E -> \"\"", "1:6: a literal cannot be empty"},
		{"E -> a |\n", "1:9: an empty alternative; write ε"},
		{"E -> a @X b", "1:11: the label @X must come after the last symbol"},
		{"E -> a @1", "1:8: a label is @ followed by a name"},
		{"E -> ε a", "1:8: ε stands alone"},
		{"E -> a\n | a", "2:4: this alternative repeats the one on line 1"},
		{"%begin E\nE -> a", "1:1: unknown directive %begin"},
		{"%start F\nE -> a", "1:8: %start names F, which has no rule"},
		{"%list F\nE -> a", "1:7: %list names F, which has no rule"},
		{"E -> E \"+\" E", "1:1: E derives no string of terminals"},
		{"E -> a -> b", "1:8: an arrow in the middle of an alternative"},
		{"E -> $", "1:6: $ is the end of the input"},
		{"-> a", "1:1: expected a rule"},
	}
	for _, c := range cases {
		_, err := Parse("bad.grammar", c.src)
		if err == nil || !strings.Contains(err.Error(), c.want) {
			t.Errorf("%q: got %v, want %q", c.src, err, c.want)
		}
	}
}

func TestSets(t *testing.T) {
	g := mustParse(t, "S -> a b c")
	s := g.NewSet()
	if !s.Add(1) || s.Add(1) || !s.Has(1) || s.Has(0) {
		t.Fatal("Add and Has")
	}
	o := g.NewSet()
	o.Add(2)
	if !s.Union(o) || s.Union(o) || s.Len() != 2 {
		t.Fatal("Union")
	}
	if c := s.Clone(); !c.Equal(s) || len(c.Members()) != 2 {
		t.Fatal("Clone, Equal and Members")
	}
}
