package sema

import (
	"slices"
	"strings"
	"testing"

	"github.com/ruanpato/computer-science-studies/compilers/front-end/tatu"
)

// Every production of the grammar of Tatu has one rule, and every rule a production.
func TestSchemeCoversTheGrammar(t *testing.T) {
	g := tatu.Grammar()
	rs := Scheme()
	if len(rs) != len(g.Productions) || len(rs) != 60 {
		t.Fatalf("%d rules for %d productions", len(rs), len(g.Productions))
	}
	if _, err := Bind(g, rules[1:]); err == nil || !strings.Contains(err.Error(), "no rule for program' → program") {
		t.Errorf("a missing rule gave %v", err)
	}
}

// The rules are well formed: each equation reads attributes that the symbols of its production have;
// each production defines every synthesized attribute of its head and every inherited attribute of
// each non-terminal of its body exactly once, and nothing else.
func TestSchemeIsWellFormed(t *testing.T) {
	g := tatu.Grammar()
	for p, r := range Scheme() {
		occ := Occurrences(g, p)
		has := func(ref Ref) bool {
			if !slices.Contains(occ, ref.Occurrence) {
				return false
			}
			for _, a := range AttributesOf(Base(ref.Occurrence)) {
				if a.Name == ref.Attr {
					return true
				}
			}
			return false
		}
		need := map[string]int{}
		for _, a := range AttributesOf(occ[0]) {
			if !a.Inherited {
				need[occ[0]+"."+a.Name] = 0
			}
		}
		for i, o := range occ[1:] {
			s := g.Productions[p].Right[i]
			if g.IsTerminal(s) {
				continue
			}
			for _, a := range AttributesOf(Base(o)) {
				if a.Inherited {
					need[o+"."+a.Name] = 0
				}
			}
		}
		for _, eq := range r.Equations {
			for _, u := range Uses(eq) {
				if !has(u) {
					t.Errorf("%s: %q reads %s, which the production has not", r.Production, eq, u)
				}
			}
			if def, ok := Defines(eq); ok {
				if _, wanted := need[def.String()]; !wanted {
					t.Errorf("%s: %q defines %s, which this production may not define", r.Production, eq, def)
				}
				need[def.String()]++
			}
		}
		for attr, n := range need {
			if n != 1 {
				t.Errorf("%s defines %s %d times", r.Production, attr, n)
			}
		}
	}
}

// The definition is L-attributed: no inherited attribute depends on anything right of its symbol. One
// equation reads a synthesized attribute of the symbol it defines an inherited attribute of, which the
// definition allows, and which makes the evaluator visit the declarations twice.
func TestSchemeIsLAttributed(t *testing.T) {
	g := tatu.Grammar()
	var earlier []Finding
	for p, r := range Scheme() {
		v, e := LAttributed(g, p, r)
		for _, f := range v {
			t.Errorf("%s: %q %s", r.Production, f.Equation, f.Message)
		}
		earlier = append(earlier, e...)
	}
	if len(earlier) != 1 || earlier[0].Production != 1 || !strings.HasPrefix(earlier[0].Equation, "decls.env = ") {
		t.Errorf("the equations that need an earlier pass: %+v", earlier)
	}
	// A rule that reads to the right is caught.
	bad := &Rule{Production: "x", Equations: []string{"sum₁.env = product.type"}}
	if v, _ := LAttributed(g, 40, bad); len(v) != 1 || !strings.Contains(v[0].Message, "right of sum₁") {
		t.Errorf("a dependency to the right gave %+v", v)
	}
}

// The subscripts that tell apart two occurrences of a symbol.
func TestOccurrences(t *testing.T) {
	g := tatu.Grammar()
	cases := map[int]string{
		1:  "program decls",
		26: `if "if" "(" expr ")" block₁ "else" block₂`,
		27: `if "if" "(" expr ")" block "else" if₁`,
		35: `relation sum₁ "<" sum₂`,
		40: `sum sum₁ "+" product`,
	}
	for p, want := range cases {
		if got := strings.Join(Occurrences(g, p), " "); got != want {
			t.Errorf("production %d: %s, want %s", p, got, want)
		}
	}
}

// The dependency graph of sum → sum₁ "+" product, drawn by hand: the environment goes down to both
// operands, the check reads both types, and the value and the node are built from both.
func TestDependenciesByHand(t *testing.T) {
	gr := Dependencies(Scheme()[40])
	want := [][2]string{
		{"sum.env", "sum₁.env"},
		{"sum.env", "product.env"},
		{"sum₁.type", "action 1"},
		{"product.type", "action 1"},
		{"sum₁.val", "sum.val"},
		{"product.val", "sum.val"},
		{"sum₁.node", "sum.node"},
		{"product.node", "sum.node"},
	}
	if !slices.Equal(gr.Edges, want) {
		t.Errorf("edges %v", gr.Edges)
	}
	if gr.Cycle || len(gr.Order) != len(gr.Nodes) || gr.Order[0] != "sum.env" {
		t.Errorf("order %v", gr.Order)
	}
	pos := func(n string) int { return slices.Index(gr.Order, n) }
	for _, e := range gr.Edges {
		if pos(e[0]) > pos(e[1]) {
			t.Errorf("%s comes after %s in %v", e[0], e[1], gr.Order)
		}
	}
	cyclic := Dependencies(&Rule{Equations: []string{"a.x = b.y", "b.y = a.x"}})
	if !cyclic.Cycle {
		t.Error("a cycle was not found")
	}
}

// The translation scheme of a local with a value: the environment of the expression is set right
// before it, and the checks, the declaration and the node come at the end, so that the initial value
// is read before the name exists.
func TestTranslationByHand(t *testing.T) {
	g := tatu.Grammar()
	got := Translation(g, 16, Scheme()[16])
	want := []Placement{
		{Before: 3, Equations: []string{"expr.env = stmt.env"}},
		{Before: 5, Equations: []string{
			"check type.type ≠ void and expr.type = type.type",
			"declare(stmt.env, IDENT.lexeme, local, type.type)",
			"stmt.returns = false",
			"stmt.node = Local(expr.node)",
		}},
	}
	if len(got) != len(want) {
		t.Fatalf("%+v", got)
	}
	for i := range want {
		if got[i].Before != want[i].Before || !slices.Equal(got[i].Equations, want[i].Equations) {
			t.Errorf("placement %d: %+v", i, got[i])
		}
	}
}
