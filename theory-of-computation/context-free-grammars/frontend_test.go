package cfg_test

import (
	"testing"

	frontend "github.com/ruanpato/computer-science-studies/compilers/front-end/examples"
	"github.com/ruanpato/computer-science-studies/compilers/front-end/grammar"
	"github.com/ruanpato/computer-science-studies/compilers/front-end/lr"
	"github.com/ruanpato/computer-science-studies/compilers/front-end/parser"
	cfg "github.com/ruanpato/computer-science-studies/theory-of-computation/context-free-grammars"
)

func frontEndGrammar(t *testing.T, name string) (*grammar.Grammar, *cfg.Grammar) {
	t.Helper()
	data, err := frontend.Files.ReadFile(name)
	if err != nil {
		t.Fatal(err)
	}
	parsed, err := grammar.Parse(name, string(data))
	if err != nil {
		t.Fatal(err)
	}
	return parsed, cfg.FromParsed(parsed)
}

// The compiler's front end keeps the textbook expressions twice, with and without left recursion. Removing
// it from the first file gives the second, symbol by symbol.
func TestFrontEndExpressions(t *testing.T) {
	_, g := frontEndGrammar(t, "expr.grammar")
	_, ll := frontEndGrammar(t, "expr-ll.grammar")
	out, _ := cfg.RemoveLeftRecursion(g)
	wantFormat(t, out, ll.Format())
}

// On every string of up to five terminals, the SLR(1) parser of the front end and CYK give the same answer,
// for the grammar as written and without its left recursion.
func TestAgreesWithSLR(t *testing.T) {
	parsed, g := frontEndGrammar(t, "expr.grammar")
	table := lr.SLR(lr.LR0(parsed))
	var cyks []*cfg.CYK
	ll, _ := cfg.RemoveLeftRecursion(g)
	for _, h := range []*cfg.Grammar{g, ll} {
		cnf, _ := cfg.ToCNF(h)
		cyk, err := cfg.NewCYK(cnf)
		if err != nil {
			t.Fatal(err)
		}
		cyks = append(cyks, cyk)
	}
	terminals := parsed.Terminals()
	accepted := 0
	var try func(word []cfg.Symbol, tokens []parser.Token)
	try = func(word []cfg.Symbol, tokens []parser.Token) {
		end := parser.Token{Term: parsed.End}
		_, err := parser.Parse(table, append(tokens[:len(tokens):len(tokens)], end), parser.Options{})
		if err == nil {
			accepted++
		}
		for i, cyk := range cyks {
			if got := cyk.Run(word).Accepted(); got != (err == nil) {
				t.Errorf("%s, grammar %d: CYK says %v, the SLR parser %v", cfg.FormatWord(word), i, got, err)
			}
		}
		if len(word) == 5 {
			return
		}
		for _, s := range terminals {
			if s != parsed.End {
				try(append(word[:len(word):len(word)], cfg.FromSymbol(parsed, s)),
					append(tokens[:len(tokens):len(tokens)], parser.Token{Term: s}))
			}
		}
	}
	try([]cfg.Symbol{}, nil)
	if accepted != len(cfg.Language(g, 5)) {
		t.Errorf("the parser accepted %d strings, and the grammar has %d words", accepted, len(cfg.Language(g, 5)))
	}
}

// The grammar of Tatu loses its left recursion and reaches Chomsky normal form with its short words intact.
func TestTatuGrammar(t *testing.T) {
	_, g := frontEndGrammar(t, "tatu.grammar")
	ll, _ := cfg.RemoveLeftRecursion(g)
	if left := cfg.LeftRecursions(ll); len(left) > 0 {
		t.Errorf("still left-recursive: %v", left)
	}
	cnf, _ := cfg.ToCNF(g)
	if err := cfg.CheckCNF(cnf); err != nil {
		t.Error(err)
	}
	for _, h := range []*cfg.Grammar{ll, cnf} {
		if d := cfg.Compare(g, h, 8); d != nil {
			t.Errorf("%s is in one language only", cfg.FormatWord(d.Word))
		}
	}
	t.Logf("%d productions, %d without left recursion, %d in normal form", len(g.Productions), len(ll.Productions), len(cnf.Productions))
}

// The dangling else of the front end is found by the search for ambiguous words.
func TestDanglingElse(t *testing.T) {
	_, g := frontEndGrammar(t, "dangling-else.grammar")
	c, _ := cfg.Ambiguity(g, 9)
	if c == nil {
		t.Fatal("no ambiguous word")
	}
	if got := cfg.FormatWord(c.Word()); got != "if rain then if rain then dig else dig" {
		t.Error(got)
	}
}
