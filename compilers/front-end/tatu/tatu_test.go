package tatu

import (
	"errors"
	"flag"
	"fmt"
	"math/rand/v2"
	"os"
	"path/filepath"
	"strings"
	"testing"

	"github.com/ruanpato/computer-science-studies/compilers/front-end/grammar"
	"github.com/ruanpato/computer-science-studies/compilers/front-end/parser"
)

var update = flag.Bool("update", false, "write the expected files again")

func golden(t *testing.T, path, got string) {
	t.Helper()
	if *update {
		if err := os.WriteFile(path, []byte(got), 0o644); err != nil {
			t.Fatal(err)
		}
		return
	}
	want, err := os.ReadFile(path)
	if err != nil {
		t.Fatalf("%v (run go test ./tatu -update to write it)", err)
	}
	if got != string(want) {
		t.Errorf("%s differs:\n--- got\n%s\n--- want\n%s", path, got, want)
	}
}

func withPositions(a *parser.AST) string { return parser.ASTLabel(a) + "  @" + a.Pos.String() }

// The grammar of Tatu builds an SLR(1) table without conflicts.
func TestGrammarIsSLR(t *testing.T) {
	g, table := Grammar(), Table()
	if len(table.Conflicts) != 0 {
		t.Fatalf("%d conflicts", len(table.Conflicts))
	}
	if len(g.Warnings) != 0 {
		t.Errorf("warnings: %v", g.Warnings)
	}
	if g.Lexer != "tatu" {
		t.Errorf("lexer %q", g.Lexer)
	}
}

// Each valid program parses, and its abstract syntax tree, with the position of each node, is the one
// in the .ast file next to it.
func TestValidPrograms(t *testing.T) {
	files, _ := filepath.Glob("testdata/valid/*.tatu")
	examples, _ := filepath.Glob("../examples/*.tatu")
	for _, f := range append(files, examples...) {
		if strings.HasSuffix(f, "oops.tatu") {
			continue
		}
		t.Run(filepath.Base(f), func(t *testing.T) {
			src, err := os.ReadFile(f)
			if err != nil {
				t.Fatal(err)
			}
			r, err := Parse(string(src))
			if err != nil {
				t.Fatal(err)
			}
			out := "testdata/valid/" + strings.TrimSuffix(filepath.Base(f), ".tatu") + ".ast"
			golden(t, out, parser.DrawAST(r.AST, withPositions))
		})
	}
}

// The programs of the lexer generator are Tatu too, and parse.
func TestLexerGeneratorPrograms(t *testing.T) {
	for _, f := range []string{
		"../../../theory-of-computation/lexer-generator/examples/fibonacci.tatu",
		"../../../theory-of-computation/lexer-generator/tatu/testdata/burrow.tatu",
	} {
		src, err := os.ReadFile(f)
		if err != nil {
			t.Fatal(err)
		}
		if _, err := Parse(string(src)); err != nil {
			t.Errorf("%s: %v", f, err)
		}
	}
}

// Each invalid program is rejected with the message in the .err file next to it: the line, the column,
// what came and what was expected.
func TestInvalidPrograms(t *testing.T) {
	files, _ := filepath.Glob("testdata/invalid/*.tatu")
	files = append(files, "../examples/oops.tatu")
	if len(files) < 10 {
		t.Fatalf("only %d invalid programs", len(files))
	}
	for _, f := range files {
		t.Run(filepath.Base(f), func(t *testing.T) {
			src, err := os.ReadFile(f)
			if err != nil {
				t.Fatal(err)
			}
			_, err = Parse(string(src))
			if err == nil {
				t.Fatal("accepted")
			}
			var se *parser.SyntaxError
			var le LexicalErrors
			if !errors.As(err, &se) && !errors.As(err, &le) {
				t.Fatalf("an error of type %T", err)
			}
			out := "testdata/invalid/" + strings.TrimSuffix(filepath.Base(f), ".tatu") + ".err"
			golden(t, out, err.Error()+"\n")
		})
	}
}

// Property: every node of the parse tree has one child per symbol of its production, with those symbols.
func TestParseTreeFollowsProductions(t *testing.T) {
	src, _ := os.ReadFile("../examples/burrows.tatu")
	r, err := Parse(string(src))
	if err != nil {
		t.Fatal(err)
	}
	g := r.Grammar
	var check func(n *parser.Node)
	check = func(n *parser.Node) {
		if n.Leaf() {
			return
		}
		p := g.Productions[n.Prod]
		if p.Left != n.Symbol || len(p.Right) != len(n.Children) {
			t.Fatalf("node %s does not match %s", g.Name(n.Symbol), g.FormatProduction(n.Prod))
		}
		for i, c := range n.Children {
			if c.Symbol != p.Right[i] {
				t.Fatalf("child %d of %s is %s", i, g.FormatProduction(n.Prod), g.Name(c.Symbol))
			}
			check(c)
		}
	}
	check(r.Tree)
}

// expr is a random expression of Tatu: the reference that the parser is compared with.
type expr struct {
	op          string // "" for a number
	value       int
	left, right *expr
}

var levels = [][]string{{"||"}, {"&&"}, {"==", "!="}, {"<", "<=", ">", ">="}, {"+", "-"}, {"*", "/", "%"}}

var opNames = map[string]string{"||": "Or", "&&": "And", "==": "Eq", "!=": "Ne", "<": "Lt", "<=": "Le", ">": "Gt", ">=": "Ge",
	"+": "Add", "-": "Sub", "*": "Mul", "/": "Div", "%": "Mod", "!": "Not", "neg": "Neg"}

func level(op string) int {
	for i, ops := range levels {
		for _, o := range ops {
			if o == op {
				return i
			}
		}
	}
	return len(levels) // unary operators and numbers bind tightest
}

func randomExpr(rng *rand.Rand, depth int) *expr {
	if depth == 0 || rng.IntN(4) == 0 {
		return &expr{value: rng.IntN(100)}
	}
	if rng.IntN(6) == 0 {
		op := "!"
		if rng.IntN(2) == 0 {
			op = "neg"
		}
		return &expr{op: op, left: randomExpr(rng, depth-1)}
	}
	ops := levels[rng.IntN(len(levels))]
	return &expr{op: ops[rng.IntN(len(ops))], left: randomExpr(rng, depth-1), right: randomExpr(rng, depth-1)}
}

// write prints an expression with only the parentheses that precedence and grouping need: binary
// operators group to the left, and comparisons do not chain, so a comparison inside a comparison is
// always in parentheses.
func (e *expr) write() string {
	switch {
	case e.op == "":
		return fmt.Sprint(e.value)
	case e.right == nil:
		sign := "!"
		if e.op == "neg" {
			sign = "-"
		}
		inner := e.left.write()
		if e.left.op != "" && e.left.right != nil {
			inner = "(" + inner + ")"
		}
		return sign + inner
	}
	left, right := e.left.write(), e.right.write()
	if level(e.left.op) < level(e.op) || (level(e.op) == 3 && level(e.left.op) == 3) {
		left = "(" + left + ")"
	}
	if level(e.right.op) <= level(e.op) && e.right.right != nil {
		right = "(" + right + ")"
	}
	return left + " " + e.op + " " + right
}

// draw is what the abstract syntax tree of the expression should be.
func (e *expr) draw() string {
	var b strings.Builder
	var walk func(e *expr, depth int)
	walk = func(e *expr, depth int) {
		b.WriteString(strings.Repeat(" ", depth))
		if e.op == "" {
			fmt.Fprintf(&b, "NUMBER %d\n", e.value)
			return
		}
		b.WriteString(opNames[e.op] + "\n")
		walk(e.left, depth+1)
		if e.right != nil {
			walk(e.right, depth+1)
		}
	}
	walk(e, 0)
	return b.String()
}

func drawIndented(a *parser.AST) string {
	var b strings.Builder
	var walk func(a *parser.AST, depth int)
	walk = func(a *parser.AST, depth int) {
		b.WriteString(strings.Repeat(" ", depth) + parser.ASTLabel(a) + "\n")
		for _, c := range a.Children {
			walk(c, depth+1)
		}
	}
	walk(a, 0)
	return b.String()
}

// Comparison: random expressions, written with as few parentheses as possible, parse back into the
// trees they were written from. This checks every level of precedence and the grouping to the left.
func TestPrecedenceAgainstReference(t *testing.T) {
	rng := rand.New(rand.NewPCG(2026, 62))
	for range 500 {
		e := randomExpr(rng, 5)
		src := "int x = " + e.write() + ";"
		r, err := Parse(src)
		if err != nil {
			t.Fatalf("%s: %v", src, err)
		}
		// Program → Global → INT, IDENT, the expression.
		got := drawIndented(r.AST.Children[0].Children[2])
		if got != e.draw() {
			t.Fatalf("%s\nparsed as\n%s\nwant\n%s", src, got, e.draw())
		}
	}
}

// A grammar that says %lexer tatu has to use the tokens of Tatu, each in one spelling.
func TestBindErrors(t *testing.T) {
	cases := []struct{ src, want string }{
		{"%lexer tatu\ns -> IDNET", "IDNET is not a token of Tatu"},
		{"%lexer tatu\ns -> \"&\"", `"&" is not one token of Tatu`},
		{"%lexer tatu\ns -> \"<=>\"", `"<=>" is not one token of Tatu`},
		{"%lexer tatu\ns -> \"(\" LPAREN", `"(" and LPAREN are the same token, LPAREN`},
		{"%lexer tatu\ns -> SPACE", "SPACE is dropped by the lexer"},
	}
	for _, c := range cases {
		g, err := grammar.Parse("t.grammar", c.src)
		if err != nil {
			t.Fatal(err)
		}
		if _, err := Bind(g); err == nil || !strings.Contains(err.Error(), c.want) {
			t.Errorf("%q: %v, want %q", c.src, err, c.want)
		}
	}
}

// A grammar for part of Tatu leaves some tokens without a terminal.
func TestUnusedToken(t *testing.T) {
	g, err := grammar.Parse("t.grammar", "%lexer tatu\ns -> s NUMBER | NUMBER")
	if err != nil {
		t.Fatal(err)
	}
	b, err := Bind(g)
	if err != nil {
		t.Fatal(err)
	}
	_, err = Tokens(g, b, "1 2\n x")
	if err == nil || err.Error() != `2:2: the grammar has no terminal for IDENT "x"` {
		t.Errorf("%v", err)
	}
}
