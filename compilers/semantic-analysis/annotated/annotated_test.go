package annotated

import (
	"strings"
	"testing"

	"github.com/ruanpato/computer-science-studies/compilers/front-end/parser"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/types"
)

// Fold follows the arithmetic of RV32: wrap around, division toward zero, and the one overflow of a
// division.
func TestFold(t *testing.T) {
	const minInt = -2147483648
	cases := []struct {
		k       Kind
		a, b    int32
		want    int32
		divides bool
	}{
		{Add, 2147483647, 1, minInt, true}, {Sub, minInt, 1, 2147483647, true}, {Mul, 65536, 65536, 0, true},
		{Div, -7, 2, -3, true}, {Mod, -7, 2, -1, true}, {Div, 7, -2, -3, true}, {Mod, 7, -2, 1, true},
		{Div, minInt, -1, minInt, true}, {Mod, minInt, -1, 0, true}, {Div, 1, 0, 0, false}, {Mod, 1, 0, 0, false},
		{Neg, minInt, 0, minInt, true}, {Not, 0, 0, 1, true}, {Not, 1, 0, 0, true},
		{Lt, -1, 0, 1, true}, {Ge, 3, 4, 0, true}, {Eq, 5, 5, 1, true}, {Ne, 5, 5, 0, true},
		{And, 1, 0, 0, true}, {Or, 0, 1, 1, true},
	}
	for _, c := range cases {
		got, ok := Fold(c.k, c.a, c.b)
		if got != c.want || ok != c.divides {
			t.Errorf("%d %s %d = %d (%v), want %d", c.a, c.k.Operator(), c.b, got, ok, c.want)
		}
	}
}

// The kinds and their groups.
func TestKinds(t *testing.T) {
	for _, k := range []Kind{Program, Global, Function, Block, If, Call, Add, Neg, Name, False} {
		if got, ok := KindOf(k.String()); !ok || got != k {
			t.Errorf("%s", k)
		}
	}
	if !Add.Binary() || Add.Unary() || !Neg.Unary() || Call.Binary() || !Call.Expression() || !Call.Statement() || Block.Expression() || !Name.Expression() {
		t.Error("groups")
	}
}

// A small tree drawn with its attributes, and for Graphviz.
func TestDraw(t *testing.T) {
	num := &Node{Kind: Number, Type: types.Int, Const: true, Value: 7, Pos: parser.Pos{Line: 1, Column: 20}}
	neg := &Node{Kind: Neg, Type: types.Int, Const: true, Value: -7, Pos: parser.Pos{Line: 1, Column: 19}, Children: []*Node{num}}
	ret := &Node{Kind: Return, Returns: true, Pos: parser.Pos{Line: 1, Column: 12}, Children: []*Node{neg}}
	got := Draw(ret, true)
	want := "Return  returns=true  @1:12\n└── Neg  type=int  value=-7  @1:19\n    └── Number 7  type=int  value=7  @1:20\n"
	if got != want {
		t.Errorf("got\n%s", got)
	}
	dot := Dot(ret, "x")
	for _, w := range []string{`digraph "x"`, `n1 [label="Neg\ltype=int\lvalue=-7\l@1:19\l", style=rounded]`, "n0 -> n1;"} {
		if !strings.Contains(dot, w) {
			t.Errorf("no %s in\n%s", w, dot)
		}
	}
}
