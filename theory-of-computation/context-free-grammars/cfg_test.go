package cfg_test

import (
	"fmt"
	"math/big"
	"strings"
	"testing"

	cfg "github.com/ruanpato/computer-science-studies/theory-of-computation/context-free-grammars"
	"github.com/ruanpato/computer-science-studies/theory-of-computation/context-free-grammars/examples"
)

func parse(t *testing.T, text string) *cfg.Grammar {
	t.Helper()
	g, err := cfg.Parse("test.grammar", text)
	if err != nil {
		t.Fatal(err)
	}
	return g
}

func sample(t *testing.T, name string) string {
	t.Helper()
	data, err := examples.Files.ReadFile(name)
	if err != nil {
		t.Fatal(err)
	}
	return string(data)
}

func word(t *testing.T, g *cfg.Grammar, text string) []cfg.Symbol {
	t.Helper()
	w, err := g.Tokenize(text)
	if err != nil {
		t.Fatal(err)
	}
	return w
}

func words(list [][]cfg.Symbol) string {
	out := make([]string, len(list))
	for i, w := range list {
		out[i] = cfg.FormatWord(w)
	}
	return strings.Join(out, " ")
}

func wantFormat(t *testing.T, g *cfg.Grammar, want string) {
	t.Helper()
	if got := strings.TrimSpace(g.Format()); got != strings.TrimSpace(want) {
		t.Errorf("got\n%s\nwant\n%s", got, want)
	}
}

// A grammar written out and read again is the same grammar, with its start symbol and its lexer.
func TestFormatRoundTrip(t *testing.T) {
	files, err := examples.Files.ReadDir(".")
	if err != nil {
		t.Fatal(err)
	}
	for _, f := range files {
		if !strings.HasSuffix(f.Name(), ".grammar") {
			continue
		}
		g := parse(t, sample(t, f.Name()))
		if again := parse(t, g.Format()); again.Format() != g.Format() {
			t.Errorf("%s changed:\n%s\n%s", f.Name(), g.Format(), again.Format())
		}
	}
	g := parse(t, "%start B\n%lexer words\nA -> \"a\"\nB -> A B | ε\n")
	if g.Start.Name != "B" || g.Lexer != "words" {
		t.Errorf("start %s, lexer %q", g.Start, g.Lexer)
	}
	wantFormat(t, parse(t, g.Format()), "%lexer words\n%start B\nA -> \"a\"\nB -> A B\n   | ε")
}

// Reading a word takes the longest terminal at each place and says which terminals there are when none fits.
func TestTokenize(t *testing.T) {
	g := parse(t, `S -> "<" S | "<=" S | id S | ε`)
	if got := cfg.FormatSymbols(word(t, g, "<=id <<")); got != `"<=" id "<" "<"` {
		t.Error(got)
	}
	if _, err := g.Tokenize("id ?"); err == nil || !strings.Contains(err.Error(), `no terminal starts at '?'`) || !strings.Contains(err.Error(), "< <= id") {
		t.Error(err)
	}
}

// The symbols that derive no word go first: here that cuts the only path to C.
func TestRemoveUseless(t *testing.T) {
	nt := func(name string) cfg.Symbol { return cfg.Symbol{Kind: cfg.Nonterminal, Name: name} }
	a := cfg.Symbol{Kind: cfg.Literal, Name: "a"}
	g := &cfg.Grammar{Start: nt("S"), Productions: []cfg.Production{
		{Left: nt("S"), Right: []cfg.Symbol{a}},
		{Left: nt("S"), Right: []cfg.Symbol{nt("B"), nt("C")}},
		{Left: nt("B"), Right: []cfg.Symbol{nt("B"), a}},
		{Left: nt("C"), Right: []cfg.Symbol{a}},
	}}
	wantFormat(t, cfg.RemoveUseless(g), `S -> "a"`)
}

// Each rule that begins with itself becomes a rule and its tail, and nothing else changes.
func TestDirectLeftRecursion(t *testing.T) {
	g := parse(t, sample(t, "arithmetic.grammar"))
	if got := fmt.Sprint(cfg.LeftRecursions(g)); got != "[E ⇒ E (direct) T ⇒ T (direct)]" {
		t.Error(got)
	}
	out, steps := cfg.RemoveLeftRecursion(g)
	wantFormat(t, out, `
E  -> T E'
E' -> "+" T E'
    | ε
T  -> F T'
T' -> "*" F T'
    | ε
F  -> "(" E ")"
    | x`)
	if len(steps) != 2 {
		t.Errorf("%d steps", len(steps))
	}
}

// Indirect recursion: the alternatives of rumour go into tale, which then begins with itself.
func TestIndirectLeftRecursion(t *testing.T) {
	g := parse(t, sample(t, "gossip.grammar"))
	if got := fmt.Sprint(cfg.LeftRecursions(g)); got != "[rumour ⇒ tale ⇒ rumour (indirect) tale ⇒ tale (direct)]" {
		t.Error(got)
	}
	out, _ := cfg.RemoveLeftRecursion(g)
	wantFormat(t, out, `
rumour -> tale "allegedly"
        | "psst"
tale   -> "psst" "says" "who" tale'
        | "apparently" tale'
tale'  -> "allegedly" "says" "who" tale'
        | "and" tale'
        | ε`)
	if left := cfg.LeftRecursions(out); len(left) > 0 {
		t.Errorf("still left-recursive: %v", left)
	}
}

// A nullable symbol in front hides the recursion: A → B A "x" begins with A once B derives ε.
func TestHiddenLeftRecursion(t *testing.T) {
	g := parse(t, "A -> B A \"x\" | \"y\"\nB -> \"b\" | ε\n")
	if got := fmt.Sprint(cfg.LeftRecursions(g)); got != "[A ⇒ A (direct, hidden behind a nullable symbol)]" {
		t.Error(got)
	}
	out, _ := cfg.RemoveLeftRecursion(g)
	if left := cfg.LeftRecursions(out); len(left) > 0 {
		t.Errorf("still left-recursive: %v", left)
	}
	if d := cfg.Compare(g, out, 7); d != nil {
		t.Errorf("the language changed at %s", cfg.FormatWord(d.Word))
	}
}

// A grammar without left recursion is not touched, even with ε-productions.
func TestNoLeftRecursion(t *testing.T) {
	g := parse(t, sample(t, "balanced.grammar"))
	if out, steps := cfg.RemoveLeftRecursion(g); out != g || steps != nil {
		t.Errorf("changed:\n%s", out.Format())
	}
}

// The café orders need four stages to reach Chomsky normal form.
func TestCNFStages(t *testing.T) {
	g := parse(t, sample(t, "orders.grammar"))
	out, steps := cfg.ToCNF(g)
	var names []string
	for _, s := range steps {
		names = append(names, s.Name)
	}
	if got := strings.Join(names, " "); got != "TERM BIN DEL UNIT" {
		t.Error(got)
	}
	if err := cfg.CheckCNF(out); err != nil {
		t.Error(err)
	}
	if err := cfg.CheckCNF(g); err == nil || err.Error() != "order → size drink extras is neither A → B C nor A → a" {
		t.Error(err)
	}
}

// The empty word survives the normal form when the grammar has it, and does not appear when it has not.
// A start symbol that is in a right side gets a new one above it, so that ε cannot come back inside a word.
func TestCNFEmptyWord(t *testing.T) {
	for _, c := range []struct {
		text  string
		start string
		empty bool
	}{
		{`S -> "a" S "b" | ε`, "S0", true},
		{`S -> "a" S "b" | "a" "b"`, "S0", false},
		{`S -> "a" | ε`, "S", true},
		{`S -> ε`, "S", true},
		{"S -> A A\nA -> ε | \"a\"", "S", true},
		{"S -> A \"b\"\nA -> ε", "S", false},
		{"S0 -> S\nS -> S S0 | ε", "S00", true},
	} {
		g := parse(t, c.text)
		out, _ := cfg.ToCNF(g)
		if err := cfg.CheckCNF(out); err != nil {
			t.Errorf("%s: %v", c.text, err)
		}
		if out.Start.Name != c.start {
			t.Errorf("%s: start symbol %s", c.text, out.Start)
		}
		if got := cfg.Accepts(g, nil); got != c.empty {
			t.Errorf("%s: ε accepted: %v", c.text, got)
		}
		if d := cfg.Compare(g, out, 6); d != nil {
			t.Errorf("%s: the language changed at %s", c.text, cfg.FormatWord(d.Word))
		}
	}
}

// In x+x*x, the cells of x+x and of x*x differ in T: only a product is a term.
func TestCYKTable(t *testing.T) {
	g := parse(t, sample(t, "arithmetic.grammar"))
	cnf, _ := cfg.ToCNF(g)
	cyk, err := cfg.NewCYK(cnf)
	if err != nil {
		t.Fatal(err)
	}
	table := cyk.Run(word(t, g, "x+x*x"))
	if !table.Accepted() {
		t.Fatal("x+x*x rejected")
	}
	for _, c := range []struct {
		i, length int
		want      string
	}{{0, 5, "[E0 E]"}, {2, 3, "[E0 E T]"}, {0, 3, "[E0 E]"}, {1, 1, "[[+]]"}, {0, 1, "[E0 E T F]"}} {
		if got := fmt.Sprint(table.Cell(c.i, c.length)); got != c.want {
			t.Errorf("cell of %d terminals from %d on: %s, want %s", c.length, c.i, got, c.want)
		}
	}
	if err := table.Tree().Check(cnf); err != nil {
		t.Error(err)
	}
	if cyk.Run(word(t, g, "x+*x")).Accepted() {
		t.Error("x+*x accepted")
	}
	if _, err := cfg.NewCYK(g); err == nil {
		t.Error("a grammar that is not in normal form was accepted")
	}
}

// The short words of each sample are known one by one.
func TestLanguages(t *testing.T) {
	for _, c := range []struct {
		file string
		max  int
		want string
	}{
		{"balanced.grammar", 6, "ε () (()) ()() ((())) (()()) (())() ()(()) ()()()"},
		{"balanced-ambiguous.grammar", 4, "ε () (()) ()()"},
		{"palindromes.grammar", 3, "ε a r aa rr aaa ara rar rrr"},
		{"arithmetic.grammar", 3, "x (x) x+x x*x"},
	} {
		if got := words(cfg.Language(parse(t, sample(t, c.file)), c.max)); got != c.want {
			t.Errorf("%s: %s", c.file, got)
		}
	}
}

// With one rule, x+x+…+x has as many trees as there are ways to put the parentheses: the Catalan numbers.
func TestCountIsCatalan(t *testing.T) {
	g := parse(t, sample(t, "arithmetic-ambiguous.grammar"))
	unambiguous := parse(t, sample(t, "arithmetic.grammar"))
	for n, catalan := range []int64{1, 1, 2, 5, 14, 42, 132, 429} {
		text := "x" + strings.Repeat("+x", n)
		if got := cfg.NewChart(g, word(t, g, text)).Count(); got == nil || got.Cmp(big.NewInt(catalan)) != 0 {
			t.Errorf("%s: %v trees, want %d", text, got, catalan)
		}
		if got := cfg.NewChart(unambiguous, word(t, unambiguous, text)).Count(); got == nil || got.Int64() != 1 {
			t.Errorf("%s: %v trees in the unambiguous grammar", text, got)
		}
	}
}

// S → S S | ε derives itself, so each word has infinitely many trees, and two different ones are still found.
func TestInfinitelyManyTrees(t *testing.T) {
	g := parse(t, sample(t, "balanced-ambiguous.grammar"))
	for _, text := range []string{"", "()", "(())()"} {
		c := cfg.NewChart(g, word(t, g, text))
		if n := c.Count(); n != nil {
			t.Errorf("%q: %v trees", text, n)
		}
		trees := c.Trees()
		if len(trees) != 2 || trees[0].Draw() == trees[1].Draw() {
			t.Errorf("%q: %d trees", text, len(trees))
		}
	}
}

// The shortest ambiguous word of the one-rule expressions has two operators, and the two trees disagree on
// which goes first. The other sample grammars are unambiguous as far as the search goes.
func TestAmbiguity(t *testing.T) {
	c, _ := cfg.Ambiguity(parse(t, sample(t, "arithmetic-ambiguous.grammar")), 5)
	if c == nil || cfg.FormatWord(c.Word()) != "x+x+x" {
		t.Fatalf("got %v", c)
	}
	for _, name := range []string{"arithmetic", "balanced", "palindromes", "gossip", "orders"} {
		if c, _ := cfg.Ambiguity(parse(t, sample(t, name+".grammar")), 6); c != nil {
			t.Errorf("%s: %s has %v trees", name, cfg.FormatWord(c.Word()), c.Count())
		}
	}
}

// A tree gives its leftmost derivation, one production at a time.
func TestLeftmostDerivation(t *testing.T) {
	g := parse(t, sample(t, "balanced.grammar"))
	var forms []string
	for _, f := range cfg.NewChart(g, word(t, g, "()()")).Trees()[0].Leftmost() {
		forms = append(forms, strings.ReplaceAll(cfg.FormatSymbols(f), `"`, ""))
	}
	want := "S ⇒ ( S ) S ⇒ ( ) S ⇒ ( ) ( S ) S ⇒ ( ) ( ) S ⇒ ( ) ( )"
	if got := strings.Join(forms, " ⇒ "); got != want {
		t.Error(got)
	}
}

// A language is infinite only when a loop of the grammar that is in reach adds terminals.
func TestFinite(t *testing.T) {
	for text, want := range map[string]bool{
		`S -> "a" S | ε`:                                 false,
		"S -> A A\nA -> \"a\" | ε":                       true,
		"S -> S | \"a\"":                                 true, // a cycle that adds nothing
		"S -> A \"b\"\nA -> B \"c\" | \"d\"\nB -> \"e\"": true,
		"S -> \"a\" | A\nA -> \"b\" A \"c\" | \"d\"":     false,
		"S -> \"a\"\nA -> \"b\" A \"c\" | \"d\"":         true, // the loop is out of reach
	} {
		if got := cfg.Finite(parse(t, text)); got != want {
			t.Errorf("%s: finite %v", text, got)
		}
	}
}

// A drawing for Graphviz has an edge per child and the leaves on one line.
func TestTreeDot(t *testing.T) {
	g := parse(t, sample(t, "balanced.grammar"))
	dot := cfg.NewChart(g, word(t, g, "()")).Trees()[0].Dot()
	if !strings.Contains(dot, `n0 -> n1;`) || !strings.Contains(dot, "rank=same; n1; n3; n4; n6") {
		t.Error(dot)
	}
}
