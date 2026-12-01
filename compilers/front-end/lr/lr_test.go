package lr

import (
	"fmt"
	"strings"
	"testing"

	"github.com/ruanpato/computer-science-studies/compilers/front-end/grammar"
)

const expr = `
E -> E "+" T | T
T -> T "*" F | F
F -> "(" E ")" | id
`

func mustParse(t *testing.T, src string) *grammar.Grammar {
	t.Helper()
	g, err := grammar.Parse("test.grammar", src)
	if err != nil {
		t.Fatal(err)
	}
	return g
}

func formatItems(g *grammar.Grammar, items []Item) string {
	var parts []string
	for _, it := range items {
		parts = append(parts, g.FormatItem(it.Prod, it.Dot))
	}
	return strings.Join(parts, "; ")
}

// The canonical collection of the expression grammar, computed by hand with closure and goto: twelve
// states, numbered as in the textbooks.
func TestLR0ItemsByHand(t *testing.T) {
	g := mustParse(t, expr)
	a := LR0(g)
	kernels := []string{
		`E' → · E`,
		`E' → E ·; E → E · "+" T`,
		`E → T ·; T → T · "*" F`,
		`T → F ·`,
		`F → "(" · E ")"`,
		`F → id ·`,
		`E → E "+" · T`,
		`T → T "*" · F`,
		`F → "(" E · ")"; E → E · "+" T`,
		`E → E "+" T ·; T → T · "*" F`,
		`T → T "*" F ·`,
		`F → "(" E ")" ·`,
	}
	if len(a.States) != len(kernels) {
		t.Fatalf("%d states, want %d", len(a.States), len(kernels))
	}
	for i, want := range kernels {
		st := a.States[i]
		if got := formatItems(g, st.Items[:st.Kernel]); got != want {
			t.Errorf("kernel of I%d: %s, want %s", i, got, want)
		}
	}
	wantI0 := `E' → · E; E → · E "+" T; E → · T; T → · T "*" F; T → · F; F → · "(" E ")"; F → · id`
	if got := formatItems(g, a.States[0].Items); got != wantI0 {
		t.Errorf("closure of I0:\n%s\nwant\n%s", got, wantI0)
	}
	wantI7 := `T → T "*" · F; F → · "(" E ")"; F → · id`
	if got := formatItems(g, a.States[7].Items); got != wantI7 {
		t.Errorf("closure of I7:\n%s\nwant\n%s", got, wantI7)
	}
	gotos := map[[2]int]string{{0, 1}: "E", {0, 4}: `"("`, {4, 8}: "E", {4, 2}: "T", {6, 9}: "T", {8, 11}: `")"`, {9, 7}: `"*"`}
	for edge, sym := range gotos {
		s, _ := g.Lookup(sym)
		if strings.HasPrefix(sym, `"`) {
			s, _ = g.Literal(strings.Trim(sym, `"`))
		}
		if to := a.Goto(edge[0], s); to != edge[1] {
			t.Errorf("goto(I%d, %s) = %d, want %d", edge[0], sym, to, edge[1])
		}
	}
}

// renderTable writes a table as rows of cells, actions then gotos, with . for an empty cell.
func renderTable(t *Table) string {
	g := t.G
	var b strings.Builder
	for s := range t.NumStates() {
		var cells []string
		for _, term := range g.Terminals() {
			c := t.Action(s, term).String()
			if c == "" {
				c = "."
			}
			cells = append(cells, c)
		}
		for _, nt := range g.Nonterminals()[1:] {
			c := "."
			if to := t.Goto(s, nt); to >= 0 {
				c = fmt.Sprint(to)
			}
			cells = append(cells, c)
		}
		fmt.Fprintf(&b, "%d: %s\n", s, strings.Join(cells, " "))
	}
	return b.String()
}

// The SLR(1) table of the expression grammar, filled in by hand: shifts from the gotos on terminals,
// reductions on FOLLOW of the left side, accept in I1 on $. Columns: + * ( ) id $ | E T F.
func TestSLRTableByHand(t *testing.T) {
	g := mustParse(t, expr)
	table := SLR(LR0(g))
	want := `0: . . s4 . s5 . 1 2 3
1: s6 . . . . acc . . .
2: r2 s7 . r2 . r2 . . .
3: r4 r4 . r4 . r4 . . .
4: . . s4 . s5 . 8 2 3
5: r6 r6 . r6 . r6 . . .
6: . . s4 . s5 . . 9 3
7: . . s4 . s5 . . . 10
8: s6 . . s11 . . . . .
9: r1 s7 . r1 . r1 . . .
10: r3 r3 . r3 . r3 . . .
11: r5 r5 . r5 . r5 . . .
`
	if got := renderTable(table); got != want {
		t.Errorf("SLR table:\n%s\nwant\n%s", got, want)
	}
	if len(table.Conflicts) != 0 {
		t.Errorf("conflicts: %v", table.Conflicts)
	}
	actions, gotos := table.Cells()
	if actions != 36 || gotos != 9 {
		t.Errorf("%d action cells and %d goto cells, want 36 and 9", actions, gotos)
	}
}

// Without lookahead, I2 and I9 both reduce and shift "*": the expression grammar is not LR(0).
func TestLR0TableConflicts(t *testing.T) {
	g := mustParse(t, expr)
	table := LR0Table(LR0(g))
	var got []string
	for _, c := range table.Conflicts {
		got = append(got, fmt.Sprintf("I%d %s %s", c.State, g.Name(c.Terminal), c.Kind()))
	}
	if want := `I2 "*" shift/reduce; I9 "*" shift/reduce`; strings.Join(got, "; ") != want {
		t.Errorf("conflicts: %s, want %s", strings.Join(got, "; "), want)
	}
}

func conflictSummary(g *grammar.Grammar, t *Table) string {
	var parts []string
	for _, c := range t.Conflicts {
		var acts []string
		for i, a := range c.Actions {
			acts = append(acts, a.String()+" ["+formatItems(g, c.Items[i])+"]")
		}
		parts = append(parts, fmt.Sprintf("I%d on %s: %s: %s", c.State, g.Name(c.Terminal), c.Kind(), strings.Join(acts, " / ")))
	}
	return strings.Join(parts, "\n")
}

// The dangling else: one shift/reduce conflict on "else", settled by shifting.
func TestDanglingElse(t *testing.T) {
	g := mustParse(t, `
S -> "if" C "then" S | "if" C "then" S "else" S | x
C -> c
`)
	table := SLR(LR0(g))
	if len(table.Conflicts) != 1 {
		t.Fatalf("conflicts:\n%s", conflictSummary(g, table))
	}
	c := table.Conflicts[0]
	if g.Name(c.Terminal) != `"else"` || c.Kind() != "shift/reduce" || c.Actions[0].Kind != Shift {
		t.Errorf("conflict:\n%s", conflictSummary(g, table))
	}
	if got := table.Action(c.State, c.Terminal); got.Kind != Shift {
		t.Errorf("chosen action %s, want the shift", got)
	}
	if !strings.Contains(conflictSummary(g, table), `r1 [S → "if" C "then" S ·]`) {
		t.Errorf("the reduction should name its item:\n%s", conflictSummary(g, table))
	}
}

// The pointer assignments are LALR(1) but not SLR(1).
func TestPointersSLRAgainstLALR(t *testing.T) {
	g := mustParse(t, `
S -> L "=" R | R
L -> "*" R | id
R -> L
`)
	a := LR0(g)
	slr := SLR(a)
	if len(slr.Conflicts) != 1 || slr.Conflicts[0].Kind() != "shift/reduce" || g.Name(slr.Conflicts[0].Terminal) != `"="` {
		t.Errorf("SLR conflicts:\n%s", conflictSummary(g, slr))
	}
	lalr := LALR(a, LR1(g))
	if len(lalr.Conflicts) != 0 || lalr.NumStates() != len(a.States) {
		t.Errorf("LALR: %d states, conflicts:\n%s", lalr.NumStates(), conflictSummary(g, lalr))
	}
}

// The grammar S → C C, C → c C | d has ten canonical LR(1) states, which merge into seven LALR(1)
// states, the same seven as the LR(0) automaton.
func TestCanonicalLR1AndLALRSizes(t *testing.T) {
	g := mustParse(t, "S -> C C\nC -> c C | d\n")
	rows := Compare(g)
	got := map[Method]int{}
	for _, r := range rows {
		got[r.Method] = r.States
		if r.ShiftReduce+r.ReduceReduce != 0 {
			t.Errorf("%s has conflicts", r.Method)
		}
	}
	if got[LR0Method] != 7 || got[SLR1] != 7 || got[LALR1] != 7 || got[Canonical1] != 10 {
		t.Errorf("states: %v", got)
	}
}

// zib is a drink and a snack: a reduce/reduce conflict that every method keeps.
func TestReduceReduce(t *testing.T) {
	g := mustParse(t, `
order -> drink "please" | snack "please"
drink -> "zib"
snack -> "zib"
`)
	for _, r := range Compare(g) {
		// LR(0) reduces on every terminal, so its one state with two complete items conflicts in three
		// columns: "please", "zib" and $.
		want := 1
		if r.Method == LR0Method {
			want = 3
		}
		if r.ReduceReduce != want {
			t.Errorf("%s: %d reduce/reduce conflicts, want %d", r.Method, r.ReduceReduce, want)
		}
	}
	table := SLR(LR0(g))
	c := table.Conflicts[0]
	if c.Actions[0] != (Action{Reduce, 3}) || c.Actions[1] != (Action{Reduce, 4}) {
		t.Errorf("the production written first should win: %v", c.Actions)
	}
}

func TestDot(t *testing.T) {
	g := mustParse(t, expr)
	dot := LR0(g).Dot()
	for _, want := range []string{`digraph "test"`, `I0 -> I5 [label="id"]`, `I8 -> I11 [label="\")\""]`, "peripheries=2", `E' → · E\l────\l`} {
		if !strings.Contains(dot, want) {
			t.Errorf("dot output lacks %s:\n%s", want, dot)
		}
	}
}
