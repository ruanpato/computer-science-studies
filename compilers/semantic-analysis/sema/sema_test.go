package sema

import (
	"errors"
	"flag"
	"fmt"
	"math/rand/v2"
	"os"
	"path/filepath"
	"slices"
	"strings"
	"testing"

	"github.com/ruanpato/computer-science-studies/compilers/front-end/parser"
	"github.com/ruanpato/computer-science-studies/compilers/front-end/tatu"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/annotated"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/symtab"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/types"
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
		t.Fatalf("%v (run go test ./sema -update to write it)", err)
	}
	if got != string(want) {
		t.Errorf("%s differs:\n--- got\n%s\n--- want\n%s", path, got, want)
	}
}

func analyse(t *testing.T, src string) *Result {
	t.Helper()
	r, err := Analyse(src, Options{})
	if err != nil {
		t.Fatalf("%v\n%s", err, src)
	}
	return r
}

func read(t *testing.T, path string) string {
	t.Helper()
	b, err := os.ReadFile(path)
	if err != nil {
		t.Fatal(err)
	}
	return string(b)
}

// ValidPrograms are the programs that the analysis accepts: those of testdata/valid, the samples of
// this work and of the front end, and the program of the lexer generator that has a main.
func validPrograms() []string {
	files, _ := filepath.Glob("testdata/valid/*.tatu")
	return append(files,
		"../examples/winter.tatu",
		"../../front-end/examples/burrows.tatu",
		"../../front-end/examples/first-burrow.tatu",
		"../../front-end/tatu/testdata/valid/calls.tatu",
		"../../../theory-of-computation/lexer-generator/examples/fibonacci.tatu",
	)
}

// Each valid program is accepted, and its annotated tree, with the attributes and the position of
// each node, is the one in testdata/valid.
func TestValidPrograms(t *testing.T) {
	for _, f := range validPrograms() {
		t.Run(filepath.Base(f), func(t *testing.T) {
			r := analyse(t, read(t, f))
			out := "testdata/valid/" + strings.TrimSuffix(filepath.Base(f), ".tatu") + ".tree"
			golden(t, out, annotated.Draw(r.Tree, true))
		})
	}
}

type errorCase struct {
	name, src string
	want      []string
}

func errorCases(t *testing.T) []errorCase {
	var cases []errorCase
	var c *errorCase
	inErrors := false
	for line := range strings.SplitSeq(read(t, "testdata/errors.txt"), "\n") {
		switch {
		case strings.HasPrefix(line, "=== "):
			cases = append(cases, errorCase{name: line[4:]})
			c = &cases[len(cases)-1]
			inErrors = false
		case c == nil:
		case line == "---":
			inErrors = true
		case inErrors && line != "":
			c.want = append(c.want, line)
		case !inErrors:
			c.src += line + "\n"
		}
	}
	return cases
}

// Each program of testdata/errors.txt parses, and the analysis rejects it with the errors written
// there by hand: the line, the column and the message of each.
func TestSemanticErrors(t *testing.T) {
	cases := errorCases(t)
	if len(cases) < 30 {
		t.Fatalf("only %d cases", len(cases))
	}
	for _, c := range cases {
		t.Run(c.name, func(t *testing.T) {
			_, err := Analyse(c.src, Options{})
			var errs Errors
			if !errors.As(err, &errs) {
				t.Fatalf("error %v, of type %T", err, err)
			}
			var got []string
			for _, e := range errs {
				got = append(got, e.Pos.String()+": "+e.Message)
			}
			if !slices.Equal(got, c.want) {
				t.Errorf("got\n  %s\nwant\n  %s", strings.Join(got, "\n  "), strings.Join(c.want, "\n  "))
			}
		})
	}
}

// The sample with mistakes gives one error for each, in the order of the file.
func TestMistakesSample(t *testing.T) {
	_, err := Analyse(read(t, "../examples/mistakes.tatu"), Options{})
	want := strings.Join([]string{
		"3:6: semantic error: the initial value of the global deep must be a constant: literals and operators, without names or calls",
		"6:9: semantic error: the condition of if must be bool, not int",
		"7:5: semantic error: depth is int, but the value assigned to it is bool",
		"8:12: semantic error: the function snore is not declared",
		"12:19: semantic error: dig takes 1 argument, not 2",
		"13:9: semantic error: burrows is already declared in this scope, as the local at 12:9",
		"14:19: semantic error: the operands of + must be int, but the right one is bool",
	}, "\n")
	if err == nil || err.Error() != want {
		t.Errorf("got\n%v\nwant\n%s", err, want)
	}
}

// Syntax and lexical errors come from the front end, before any semantic rule runs.
func TestFrontEndErrors(t *testing.T) {
	_, err := Analyse("int main() { return 1 +; }", Options{})
	var se *parser.SyntaxError
	if !errors.As(err, &se) {
		t.Errorf("a syntax error gave %v", err)
	}
	_, err = Analyse("int preço = 1;", Options{})
	var le tatu.LexicalErrors
	if !errors.As(err, &le) {
		t.Errorf("a lexical error gave %v", err)
	}
}

// find returns the nodes of a tree that satisfy a condition, in depth-first order.
func find(root *annotated.Node, ok func(*annotated.Node) bool) []*annotated.Node {
	var out []*annotated.Node
	annotated.Walk(root, func(n *annotated.Node) bool {
		if ok(n) {
			out = append(out, n)
		}
		return true
	})
	return out
}

func at(root *annotated.Node, k annotated.Kind, line, col int) *annotated.Node {
	nodes := find(root, func(n *annotated.Node) bool {
		return n.Kind == k && n.Pos.Line == line && n.Pos.Column == col
	})
	if len(nodes) != 1 {
		panic(fmt.Sprintf("%d nodes %s at %d:%d", len(nodes), k, line, col))
	}
	return nodes[0]
}

// The attributes of small programs, worked out by hand.
func TestAttributesByHand(t *testing.T) {
	r := analyse(t, "int rooms = 2 + 3 * 4;\nvoid main() { }\n")
	g := r.Tree.Children[0]
	if g.Kind != annotated.Global || g.Sym.Name != "rooms" || !g.Const || g.Value != 14 || g.Sym.Value != 14 {
		t.Errorf("rooms: %s, value %d", annotated.Label(g), g.Sym.Value)
	}
	add, mul := g.Children[0], g.Children[0].Children[1]
	if add.Kind != annotated.Add || add.Type != types.Int || add.Value != 14 || mul.Kind != annotated.Mul || mul.Value != 12 {
		t.Errorf("2 + 3 * 4: %s, %s", annotated.Label(add), annotated.Label(mul))
	}

	// constants.tatu: each global, folded by hand.
	r = analyse(t, read(t, "testdata/valid/constants.tatu"))
	want := map[string]int32{"wrapped": -2147483648, "smallest": -2147483648, "still_smallest": -2147483648,
		"toward_zero": -3, "remainder": -1, "precedence": 5, "chained": 1}
	for _, s := range r.Table.Program.Symbols {
		if v, ok := want[s.Name]; ok && s.Value != v {
			t.Errorf("%s = %d, want %d", s.Name, s.Value, v)
		}
	}
	// wrapped + 1 reads a variable, so its value is not known before the program runs.
	if n := at(r.Tree, annotated.Add, 11, 27); n.Const || n.Type != types.Int {
		t.Errorf("wrapped + 1: %s", annotated.Label(n))
	}
	if n := at(r.Tree, annotated.Or, 8, 42); n.Type != types.Bool || !n.Const || n.Value != 1 {
		t.Errorf("the chain of comparisons: %s", annotated.Label(n))
	}

	// scopes.tatu: which declaration each acorns means, and the slots.
	r = analyse(t, read(t, "testdata/valid/scopes.tatu"))
	stash := r.Table.Program.Here("stash")
	if len(stash.Params) != 1 || len(stash.Locals) != 2 || stash.Locals[1].Name != "acorns" || stash.Locals[1].Slot != 1 {
		t.Errorf("stash: params %v, locals %v", stash.Params, stash.Locals)
	}
	if n := at(r.Tree, annotated.Name, 9, 22); n.Sym != stash.Locals[1] {
		t.Errorf("acorns at 9:22 means %s", annotated.Ref(n.Sym))
	}
	if n := at(r.Tree, annotated.Name, 12, 21); n.Sym != stash.Params[0] {
		t.Errorf("acorns at 12:21 means %s", annotated.Ref(n.Sym))
	}
	if n := at(r.Tree, annotated.Name, 16, 23); n.Sym.Kind != symtab.Global {
		t.Errorf("acorns at 16:23 means %s", annotated.Ref(n.Sym))
	}
	main := r.Table.Program.Here("main")
	if n := at(r.Tree, annotated.Name, 21, 12); n.Sym != main.Locals[0] || main.Locals[1].Slot != 1 {
		t.Errorf("total at 21:12 means %s", annotated.Ref(n.Sym))
	}
	if depth := at(r.Tree, annotated.Local, 7, 13).Sym.Scope.Depth; depth != 2 {
		t.Errorf("the acorns of the inner block is declared at depth %d", depth)
	}

	// returns.tatu: the returns attribute of each kind of statement.
	r = analyse(t, read(t, "testdata/valid/returns.tatu"))
	checks := []struct {
		k         annotated.Kind
		line, col int
		returns   bool
	}{
		{annotated.If, 3, 5, true}, {annotated.If, 5, 12, true}, {annotated.While, 13, 5, true},
		{annotated.If, 15, 9, false}, {annotated.Block, 20, 5, true}, {annotated.Function, 19, 5, true},
		{annotated.Function, 25, 6, true},
	}
	for _, c := range checks {
		if n := at(r.Tree, c.k, c.line, c.col); n.Returns != c.returns {
			t.Errorf("%s at %d:%d: returns=%v", c.k, c.line, c.col, n.Returns)
		}
	}
}

// The trace shows the two passes, the inherited attributes going down and the synthesized ones going
// up; the attributes of each node of the parse tree stay available after the evaluation.
func TestTrace(t *testing.T) {
	var lines []string
	trace := func(ev Event) {
		switch {
		case ev.Note != "":
			lines = append(lines, "note "+ev.Note)
		case ev.Enter:
			lines = append(lines, fmt.Sprintf("enter %d %s", ev.Production, strings.Join(ev.Attrs, " ")))
		default:
			lines = append(lines, fmt.Sprintf("leave %d %s", ev.Production, strings.Join(ev.Attrs, " ")))
		}
	}
	r, err := Analyse(read(t, "../../front-end/examples/first-burrow.tatu"), Options{Trace: trace})
	if err != nil {
		t.Fatal(err)
	}
	all := strings.Join(lines, "\n")
	for _, want := range []string{
		"note pass 1: decls.sigs",
		"note function main: int()",
		"enter 5 env=program",
		"enter 13 env=function main fn=main fresh=false",
		"enter 16 env=function main fn=main",
		"leave 43 type=int val=12 node=Mul",
		"leave 40 type=int val=14 node=Add",
		"leave 13 returns=true node=Block",
		"leave 1 node=Program",
	} {
		if !strings.Contains(all, want) {
			t.Errorf("the trace has no %q:\n%s", want, all)
		}
	}
	if strings.Contains(all, "enter 29 ") {
		t.Error("the copy rule expr → and is traced without Copies")
	}
	inh, syn := r.Attributes(r.Front.Tree)
	if len(inh) != 0 || !slices.Equal(syn, []string{"node=Program"}) {
		t.Errorf("the attributes of program: %v %v", inh, syn)
	}
}

// shape is a tree of kinds and positions, to compare the annotated tree with the abstract tree of the
// front end.
func shapeOfAnnotated(n *annotated.Node) string {
	parts := []string{fmt.Sprintf("%s@%s", n.Kind, n.Pos)}
	for _, c := range n.Children {
		parts = append(parts, shapeOfAnnotated(c))
	}
	return "(" + strings.Join(parts, " ") + ")"
}

// shapeOfFront writes the abstract tree of the front end the way the annotated tree has it: the type
// keywords and the names that a declaration, an assignment or a call carries in its symbol leave no
// node, IDENT is Name and NUMBER, TRUE and FALSE are Number, True and False.
func shapeOfFront(a *parser.AST) string {
	rename := map[string]string{"IDENT": "Name", "NUMBER": "Number", "TRUE": "True", "FALSE": "False"}
	name := a.Name
	if r, ok := rename[name]; ok {
		name = r
	}
	parts := []string{fmt.Sprintf("%s@%s", name, a.Pos)}
	named := map[string]bool{"Function": true, "Global": true, "Param": true, "Local": true, "Assign": true, "Call": true}
	droppedName := false
	for _, c := range a.Children {
		if c.Leaf() && (c.Name == "INT" || c.Name == "BOOL" || c.Name == "VOID") {
			continue
		}
		if c.Leaf() && c.Name == "IDENT" && named[a.Name] && !droppedName {
			droppedName = true
			continue
		}
		parts = append(parts, shapeOfFront(c))
	}
	return "(" + strings.Join(parts, " ") + ")"
}

// The annotated tree that the translation scheme builds has the shape and the positions of the
// abstract tree that the front end derives from the same parse tree by its labels and lists.
func TestShapeMatchesFrontEnd(t *testing.T) {
	for _, f := range validPrograms() {
		r := analyse(t, read(t, f))
		if got, want := shapeOfAnnotated(r.Tree), shapeOfFront(r.Front.AST); got != want {
			t.Errorf("%s:\nannotated %s\nfront end %s", f, got, want)
		}
	}
}

// expression writes a random expression of type t and computes its value apart from the analysis,
// in 64 bits cut to 32. Every operand is a literal or in parentheses.
func expression(rng *rand.Rand, t types.Type, depth int) (string, int64) {
	wrap := func(v int64) int64 { return int64(int32(v)) }
	b2i := func(c bool) int64 {
		if c {
			return 1
		}
		return 0
	}
	if depth == 0 || rng.IntN(4) == 0 {
		if t == types.Bool {
			if rng.IntN(2) == 0 {
				return "false", 0
			}
			return "true", 1
		}
		v := rng.Int64N(20)
		if rng.IntN(5) == 0 {
			v = rng.Int64N(1 << 31)
		}
		return fmt.Sprint(v), v
	}
	if t == types.Int {
		a, va := expression(rng, types.Int, depth-1)
		if rng.IntN(6) == 0 {
			return "(-" + a + ")", wrap(-va)
		}
		b, vb := expression(rng, types.Int, depth-1)
		op := []string{"+", "-", "*", "/", "%"}[rng.IntN(5)]
		for tries := 0; (op == "/" || op == "%") && vb == 0; tries++ {
			b, vb = expression(rng, types.Int, depth-1)
			if tries > 10 {
				b, vb = "1", 1
			}
		}
		var v int64
		switch op {
		case "+":
			v = va + vb
		case "-":
			v = va - vb
		case "*":
			v = va * vb
		case "/":
			v = va / vb
		case "%":
			v = va % vb
		}
		return "(" + a + " " + op + " " + b + ")", wrap(v)
	}
	switch rng.IntN(4) {
	case 0:
		a, va := expression(rng, types.Bool, depth-1)
		return "(!" + a + ")", 1 - va
	case 1:
		a, va := expression(rng, types.Bool, depth-1)
		b, vb := expression(rng, types.Bool, depth-1)
		if rng.IntN(2) == 0 {
			return "(" + a + " && " + b + ")", va & vb
		}
		return "(" + a + " || " + b + ")", va | vb
	case 2:
		operand := types.Int
		if rng.IntN(2) == 0 {
			operand = types.Bool
		}
		a, va := expression(rng, operand, depth-1)
		b, vb := expression(rng, operand, depth-1)
		if rng.IntN(2) == 0 {
			return "(" + a + " == " + b + ")", b2i(va == vb)
		}
		return "(" + a + " != " + b + ")", b2i(va != vb)
	}
	a, va := expression(rng, types.Int, depth-1)
	b, vb := expression(rng, types.Int, depth-1)
	op := []string{"<", "<=", ">", ">="}[rng.IntN(4)]
	v := map[string]bool{"<": va < vb, "<=": va <= vb, ">": va > vb, ">=": va >= vb}[op]
	return "(" + a + " " + op + " " + b + ")", b2i(v)
}

// The value that the analysis folds for 600 random constant expressions, of both types and every
// operator, is the one computed apart from it.
func TestFoldingMatchesReference(t *testing.T) {
	rng := rand.New(rand.NewPCG(63, 64))
	for i := range 600 {
		typ := types.Int
		if i%2 == 1 {
			typ = types.Bool
		}
		text, want := expression(rng, typ, 5)
		src := fmt.Sprintf("%s g = %s;\nvoid main() { }\n", typ, text)
		r, err := Analyse(src, Options{})
		if err != nil {
			t.Fatalf("%v\n%s", err, src)
		}
		g := r.Tree.Children[0]
		if !g.Const || int64(g.Value) != want || g.Children[0].Type != typ {
			t.Fatalf("%s\ngot %s, want %d", src, annotated.Label(g), want)
		}
	}
}

// Renaming any one use of a name in a valid program to a name nobody declared gives exactly one error,
// at that use: every use resolves through the symbol table, and the error type keeps one mistake from
// causing others.
func TestEachUseResolves(t *testing.T) {
	cases := 0
	for _, f := range validPrograms() {
		src := read(t, f)
		r := analyse(t, src)
		uses := find(r.Tree, func(n *annotated.Node) bool {
			return n.Kind == annotated.Name || n.Kind == annotated.Assign || n.Kind == annotated.Call
		})
		for _, n := range uses {
			off := n.Pos.Offset
			mutated := src[:off] + "zzz" + src[off+len(n.Sym.Name):]
			want := n.Pos.String() + ": semantic error: zzz is not declared"
			if n.Kind == annotated.Call {
				want = n.Pos.String() + ": semantic error: the function zzz is not declared"
			}
			_, err := Analyse(mutated, Options{})
			if err == nil || err.Error() != want {
				t.Errorf("%s: renaming %s at %s gave\n%v\nwant\n%s", f, n.Sym.Name, n.Pos, err, want)
			}
			cases++
		}
	}
	if cases < 100 {
		t.Errorf("only %d uses", cases)
	}
}
