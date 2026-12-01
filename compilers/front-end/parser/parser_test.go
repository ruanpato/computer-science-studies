package parser

import (
	"math/rand/v2"
	"strings"
	"testing"

	"github.com/ruanpato/computer-science-studies/compilers/front-end/grammar"
	"github.com/ruanpato/computer-science-studies/compilers/front-end/lr"
)

const expr = `
E -> E "+" T  @Add
   | T
T -> T "*" F  @Mul
   | F
F -> "(" E ")"
   | id
`

func setup(t *testing.T, src string) (*grammar.Grammar, *lr.Table) {
	t.Helper()
	g, err := grammar.Parse("test.grammar", src)
	if err != nil {
		t.Fatal(err)
	}
	return g, lr.SLR(lr.LR0(g))
}

func parseText(t *testing.T, g *grammar.Grammar, table *lr.Table, text string, opt Options) (*Node, error) {
	t.Helper()
	tokens, errs := Words(g, text)
	if len(errs) > 0 {
		t.Fatalf("lexical errors: %v", errs)
	}
	return Parse(table, tokens, opt)
}

// The moves on id * id + id are the ones the textbooks list for this table.
func TestTraceByHand(t *testing.T) {
	g, table := setup(t, expr)
	var moves []string
	_, err := parseText(t, g, table, "id * id + id", Options{Trace: func(s Step) { moves = append(moves, s.Action.String()) }})
	if err != nil {
		t.Fatal(err)
	}
	if got, want := strings.Join(moves, " "), "s5 r6 r4 s7 s5 r6 r3 r2 s6 s5 r6 r4 r1 acc"; got != want {
		t.Errorf("moves: %s\nwant:  %s", got, want)
	}
}

func TestTrees(t *testing.T) {
	g, table := setup(t, expr)
	tree, err := parseText(t, g, table, "id * ( id + id )", Options{})
	if err != nil {
		t.Fatal(err)
	}
	wantTree := `E (2)
└── T (3)
    ├── T (4)
    │   └── F (6)
    │       └── id id
    ├── "*"
    └── F (5)
        ├── "("
        ├── E (1)
        │   ├── E (2)
        │   │   └── T (4)
        │   │       └── F (6)
        │   │           └── id id
        │   ├── "+"
        │   └── T (4)
        │       └── F (6)
        │           └── id id
        └── ")"
`
	if got := DrawTree(tree, func(n *Node) string { return NodeLabel(g, n) }); got != wantTree {
		t.Errorf("parse tree:\n%s\nwant\n%s", got, wantTree)
	}
	wantAST := `Mul
├── id
└── Add
    ├── id
    └── id
`
	ast := Abstract(g, tree)
	if got := DrawAST(ast, ASTLabel); got != wantAST {
		t.Errorf("abstract tree:\n%s\nwant\n%s", got, wantAST)
	}
	if ast.Pos.Column != 4 || ast.Children[1].Pos.Column != 11 {
		t.Errorf("positions: %v %v", ast.Pos, ast.Children[1].Pos)
	}
}

// Each error names the token that came, where, and exactly the tokens that could have come instead.
func TestSyntaxErrors(t *testing.T) {
	g, table := setup(t, expr)
	cases := []struct{ text, want string }{
		{"id + * id", `1:6: syntax error: unexpected "*"; expected "(" or id`},
		{"( id", `1:5: syntax error: unexpected end of input; expected "+", "*" or ")"`},
		// SLR(1) would reduce on ")" here, but no shift follows those reductions, so ")" is not expected.
		{"id id", `1:4: syntax error: unexpected id; expected "+", "*" or end of input`},
		{"", `1:1: syntax error: unexpected end of input; expected "(" or id`},
		{"id\n  )", `2:3: syntax error: unexpected ")"; expected "+", "*" or end of input`},
	}
	for _, c := range cases {
		_, err := parseText(t, g, table, c.text, Options{})
		if err == nil || err.Error() != c.want {
			t.Errorf("%q: %v\nwant %s", c.text, err, c.want)
		}
	}
}

func TestWordsErrors(t *testing.T) {
	g, _ := setup(t, expr)
	tokens, errs := Words(g, "id +\n x*id")
	if len(errs) != 1 || errs[0].Error() != `2:2: unexpected "x"` {
		t.Errorf("errors: %v", errs)
	}
	if len(tokens) != 5 || tokens[4].Term != g.End || tokens[3].Pos.String() != "2:4" {
		t.Errorf("tokens: %v", tokens)
	}
}

// Lists written with left recursion come out flat, and labels name nodes.
func TestAbstractLists(t *testing.T) {
	g, table := setup(t, `
%list items
list  -> "[" items "]"  @List
items -> items "," item | item
item  -> n | list
`)
	tree, err := parseText(t, g, table, "[n, [n, n], [n]]", Options{})
	if err != nil {
		t.Fatal(err)
	}
	want := `List
├── n
├── List
│   ├── n
│   └── n
└── List
    └── n
`
	if got := DrawAST(Abstract(g, tree), ASTLabel); got != want {
		t.Errorf("abstract tree:\n%s\nwant\n%s", got, want)
	}
}

// An empty input of a grammar with an ε start keeps a root node.
func TestAbstractEmptyRoot(t *testing.T) {
	g, table := setup(t, "%list s\ns -> s x | ε\n")
	tree, err := parseText(t, g, table, "", Options{})
	if err != nil {
		t.Fatal(err)
	}
	if got := DrawAST(Abstract(g, tree), ASTLabel); got != "s\n" {
		t.Errorf("abstract tree: %q", got)
	}
	if got := DrawTree(tree, func(n *Node) string { return NodeLabel(g, n) }); got != "s (2) ε\n" {
		t.Errorf("parse tree: %q", got)
	}
}

// derive writes a random sentence of the grammar by expanding the leftmost non-terminal, preferring
// the shortest alternatives once the sentence grows long.
func derive(g *grammar.Grammar, rng *rand.Rand, s grammar.Symbol, budget *int) []grammar.Symbol {
	if g.IsTerminal(s) {
		return []grammar.Symbol{s}
	}
	prods := g.ProductionsOf(s)
	p := prods[rng.IntN(len(prods))]
	if *budget <= 0 {
		// Take the alternative with the fewest non-terminals.
		best := -1
		for _, q := range prods {
			n := 0
			for _, x := range g.Productions[q].Right {
				if !g.IsTerminal(x) {
					n++
				}
				if x == s {
					n += 10
				}
			}
			if best < 0 || n < best {
				best, p = n, q
			}
		}
	}
	*budget--
	var out []grammar.Symbol
	for _, x := range g.Productions[p].Right {
		out = append(out, derive(g, rng, x, budget)...)
	}
	return out
}

// Property: every sentence the grammar derives is accepted, and the leaves of its parse tree are the
// sentence again.
func TestDerivedSentencesParse(t *testing.T) {
	g, table := setup(t, expr)
	rng := rand.New(rand.NewPCG(62, 1))
	for range 300 {
		budget := 30
		sentence := derive(g, rng, g.Productions[0].Right[0], &budget)
		tokens := make([]Token, len(sentence))
		for i, s := range sentence {
			tokens[i] = Token{Term: s, Text: g.Bare(s), Pos: Pos{Line: 1, Column: i + 1}}
		}
		tree, err := Parse(table, tokens, Options{})
		if err != nil {
			t.Fatalf("%v: %v", sentence, err)
		}
		leaves := Yield(tree)
		if len(leaves) != len(tokens) {
			t.Fatalf("yield has %d tokens, want %d", len(leaves), len(tokens))
		}
		for i := range leaves {
			if leaves[i].Term != tokens[i].Term {
				t.Fatalf("yield differs at %d", i)
			}
		}
	}
}

// Property: removing one token from a sentence of id * ( id + id ) never crashes the parser, and an
// input it rejects names a place inside the input.
func TestDamagedSentences(t *testing.T) {
	g, table := setup(t, expr)
	tokens, _ := Words(g, "id * ( id + id )")
	for drop := range len(tokens) - 1 {
		damaged := append(append([]Token(nil), tokens[:drop]...), tokens[drop+1:]...)
		_, err := Parse(table, damaged, Options{})
		if err == nil {
			continue
		}
		se, ok := err.(*SyntaxError)
		if !ok || se.Found.Pos.Line != 1 || len(se.Expected) == 0 {
			t.Errorf("dropping token %d: %v", drop, err)
		}
	}
}
