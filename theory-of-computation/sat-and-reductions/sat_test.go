package sat

import (
	"errors"
	"reflect"
	"strings"
	"testing"
)

func parse(t *testing.T, text string) *Formula {
	t.Helper()
	f, err := ParseCNF(text)
	if err != nil {
		t.Fatalf("%v in:\n%s", err, text)
	}
	return f
}

// everyOptions are the searches that have to agree on every formula.
func everyOptions() []Options {
	var out []Options
	for b := range Branches {
		for _, unit := range []bool{false, true} {
			for _, pure := range []bool{false, true} {
				out = append(out, Options{NoUnit: unit, NoPure: pure, Branch: Branch(b)})
			}
		}
	}
	return out
}

// Small formulas with known answers: the empty formula, empty, repeated and contradictory clauses among them. Every
// variant of the search gives the answer of the brute force.
func TestKnownFormulas(t *testing.T) {
	for _, c := range []struct {
		name, text string
		models     int
	}{
		{"nothing at all", "p cnf 0 0", 1},
		{"variables without clauses", "p cnf 3 0", 8},
		{"one empty clause", "p cnf 0 1\n0", 0},
		{"an empty clause among others", "p cnf 2 3\n1 2 0 0 -1 0", 0},
		{"one literal", "p cnf 1 1\n-1 0", 1},
		{"a literal and its negation", "p cnf 1 2\n1 0 -1 0", 0},
		{"a repeated literal is one literal", "p cnf 2 2\n1 1 1 0 -1 -1 2 2 0", 1},
		{"a repeated clause changes nothing", "p cnf 2 3\n1 2 0 1 2 0 2 1 0", 3},
		{"a tautology is always true", "p cnf 2 1\n1 -1 0", 4},
		{"a tautology does not force its other literal", "p cnf 2 2\n1 2 -1 0 -2 0", 2},
		{"a chain of implications", "p cnf 4 4\n1 0 -1 2 0 -2 3 0 -3 4 0", 1},
		{"every combination of two signs", "p cnf 2 4\n1 2 0 1 -2 0 -1 2 0 -1 -2 0", 0},
		{"exactly one of three", "p cnf 3 4\n1 2 3 0 -1 -2 0 -1 -3 0 -2 -3 0", 3},
	} {
		f := parse(t, c.text)
		model, count, err := BruteForce(f)
		if err != nil || count != c.models || (model != nil) != (count > 0) {
			t.Errorf("%s: the brute force found %d models (%v), want %d", c.name, count, err, c.models)
		}
		for _, o := range everyOptions() {
			r := Solve(f, o)
			if (r.Status == Satisfiable) != (c.models > 0) || r.Status == Unknown {
				t.Errorf("%s with %+v: %s, and it has %d models", c.name, o, r.Status, c.models)
			}
			if r.Status == Satisfiable {
				if err := f.Check(r.Model); err != nil {
					t.Errorf("%s with %+v: %v", c.name, o, err)
				}
			}
		}
	}
}

// Unit propagation and the pure literals solve some formulas alone, and a decision is counted once.
func TestCounts(t *testing.T) {
	for _, c := range []struct {
		name, text string
		opts       Options
		want       Stats
	}{
		{"units only", "p cnf 3 3\n1 0 -1 2 0 -2 -3 0", Options{}, Stats{Units: 3}},
		{"pure literals only: x1, and x2 and x3 by then are in no open clause", "p cnf 3 2\n1 2 -3 0 1 -2 3 0", Options{}, Stats{Pures: 1}},
		{"both values of one decision fail", "p cnf 2 4\n1 2 0 1 -2 0 -1 2 0 -1 -2 0", Options{}, Stats{Decisions: 1, Units: 2, Conflicts: 2, Depth: 1}},
		{"without unit propagation it takes a tree of three", "p cnf 2 4\n1 2 0 1 -2 0 -1 2 0 -1 -2 0", Options{NoUnit: true, NoPure: true}, Stats{Decisions: 3, Conflicts: 4, Depth: 2}},
	} {
		if r := Solve(parse(t, c.text), c.opts); r.Stats != c.want {
			t.Errorf("%s: %+v, want %+v", c.name, r.Stats, c.want)
		}
	}
}

// The limit on the decisions ends the search without an answer, and a search that ends before it is not disturbed.
func TestLimit(t *testing.T) {
	f := Pigeonhole(5)
	full := Solve(f, Options{})
	if r := Solve(f, Options{Limit: full.Decisions - 1}); r.Status != Unknown || r.Decisions != full.Decisions-1 || r.Model != nil {
		t.Errorf("one decision short: %+v", r)
	}
	if r := Solve(f, Options{Limit: full.Decisions}); r.Status != Unsatisfiable || r.Stats != full.Stats {
		t.Errorf("as many decisions as needed: %+v, want %+v", r, full)
	}
}

// The trace of a search has one event for each thing that it counts, and names clauses of the formula as it was
// written, with the tautologies that the search skips.
func TestTrace(t *testing.T) {
	f := parse(t, "p cnf 3 5\n3 -3 0 1 2 0 1 -2 0 -1 2 0 -1 -2 0")
	count := map[Kind]int{}
	var last Event
	r := Solve(f, Options{Trace: func(e Event) {
		count[e.Kind]++
		last = e
		if e.Clause == 0 {
			t.Errorf("%+v names the tautology", e)
		}
	}})
	got := Stats{Decisions: count[Decide], Units: count[Unit], Pures: count[Pure], Conflicts: count[Conflict], Depth: r.Depth}
	if got != r.Stats || count[Flip] != 1 || last.Kind != Conflict || last.Clause < 1 || last.Clause > 4 {
		t.Errorf("events %v, last %+v, stats %+v", count, last, r.Stats)
	}
}

// A file that is written and read again is the same formula, and one written over several lines or with a % at the
// end is read too.
func TestReadAndWriteCNF(t *testing.T) {
	f := parse(t, "c a party\nc var 2 big macaw\n\np cnf 3 3\r\n1 -2\n\t3 0 0\n-3 0\n%\n0\nrubbish")
	want := &Formula{Vars: 3, Clauses: []Clause{{1, -2, 3}, {}, {-3}}, Names: map[int]string{2: "big macaw"}}
	if !reflect.DeepEqual(f, want) {
		t.Errorf("read %+v, want %+v", f, want)
	}
	if again := parse(t, f.CNF("a comment")); !reflect.DeepEqual(again, f) {
		t.Errorf("written and read again: %+v", again)
	}
	if s := f.ClauseString(f.Clauses[0]); s != "x1 ∨ ¬big macaw ∨ x3" || f.ClauseString(Clause{}) != "□" {
		t.Errorf("a clause for people: %s", s)
	}
}

// Each mistake in a file is named with its line.
func TestMistakesInFiles(t *testing.T) {
	cnf := func(s string) error { _, err := ParseCNF(s); return err }
	graph := func(s string) error { _, err := ParseGraph(s); return err }
	for _, c := range []struct {
		read func(string) error
		text string
		line int
		want string
	}{
		{cnf, "", 1, `a formula starts with "p cnf VARIABLES CLAUSES"`},
		{cnf, "c only a comment\n", 1, "there is no header"},
		{cnf, "1 2 0\np cnf 2 1", 1, "has to come before this"},
		{cnf, "p cnf 2\n1 2 0", 1, `the header has the form "p cnf VARIABLES CLAUSES"`},
		{cnf, "p cnf two 1\n1 2 0", 1, "VARIABLES and CLAUSES are whole numbers from 0 up"},
		{cnf, "p cnf 2 -1\n", 1, "whole numbers from 0 up"},
		{cnf, "p cnf 99999999999999999999 1\n", 1, "whole numbers from 0 up"},
		{cnf, "p cnf 1000001 1\n", 1, "takes 1000000 at most"},
		{cnf, "p edge 2 1\ne 1 2", 1, `this file is of the kind "edge"`},
		{cnf, "problem cnf 2 1\n", 1, "the header has the form"},
		{cnf, "c x\np cnf 2 1\np cnf 2 1\n1 0", 3, "a second header; the first is on line 2"},
		{cnf, "p cnf 2 1\n1 3 0", 2, "literal 3 is beyond the 2 variables"},
		{cnf, "p cnf 2 1\n1 -3 0", 2, "literal -3 is beyond the 2 variables"},
		{cnf, "p cnf 2 1\n1 ¬2 0", 2, `"¬2" is not a literal`},
		{cnf, "p cnf 2 2\n1 0\n\n2\n1\n", 4, "this clause has no 0 at its end"},
		{cnf, "c x\np cnf 2 3\n1 0\n2 0", 2, "the header announces 3 clauses and the file has 2"},
		{cnf, "p cnf 2 1\n1 0\n2 0", 1, "the header announces 1 clauses and the file has 2"},
		{cnf, "p cnf 2 1\nc var 3 tapir\n1 0", 2, "a name for variable 3"},
		{graph, "", 1, "a graph starts with"},
		{graph, "e 1 2", 1, "has to come before this"},
		{graph, "p cnf 2 1\n", 1, `this file is of the kind "cnf"`},
		{graph, "p edge 5001 0\n", 1, "takes 5000 at most"},
		{graph, "p edge 2 1\ne 1 3", 2, "vertices from 1 to 2"},
		{graph, "p edge 2 1\ne 1", 2, "an edge has the form"},
		{graph, "p edge 2 1\ne 2 2", 2, "no loops"},
		{graph, "p edge 2 1\n1 2", 2, `and not with "1"`},
		{graph, "p edge 3 2\ne 1 2", 1, "the header announces 2 edges and the file has 1"},
		{graph, "c k many\np edge 3 0", 1, `"many" is not a size`},
		{graph, "p edge 1 0\np edge 1 0", 2, "a second header"},
	} {
		err := c.read(c.text)
		var at *ParseError
		if !errors.As(err, &at) || at.Line != c.line || !strings.Contains(at.Msg, c.want) {
			t.Errorf("%q: %v, want line %d and %q", c.text, err, c.line, c.want)
		}
	}
}

// Graphs are read, written, and read again as they were; an edge in both directions is one edge.
func TestReadAndWriteGraph(t *testing.T) {
	g, err := ParseGraph("c k 2\nc vertex 3 blue macaw\np col 4 4\ne 1 2\ne 2 1\ne 2 3\ne 3 2\n")
	if err != nil {
		t.Fatal(err)
	}
	if !reflect.DeepEqual(g.Edges(), [][2]int{{1, 2}, {2, 3}}) || g.K != 2 || g.Name(3) != "blue macaw" || g.Name(1) != "1" {
		t.Errorf("read %+v", g)
	}
	again, err := ParseGraph(g.DIMACS("a comment"))
	if err != nil || !reflect.DeepEqual(again, g) {
		t.Errorf("written and read again: %+v %v", again, err)
	}
	if twice := g.Complement().Complement(); !reflect.DeepEqual(twice.Edges(), g.Edges()) {
		t.Errorf("the complement of the complement has the edges %v", twice.Edges())
	}
}

// A triangle with a tail: cliques and covers of every size, with the sizes that no graph has.
func TestCliqueAndCoverBySubsets(t *testing.T) {
	g, err := ParseGraph("p edge 5 5\ne 1 2\ne 1 3\ne 2 3\ne 3 4\ne 4 5")
	if err != nil {
		t.Fatal(err)
	}
	for k, want := range map[int]bool{-1: true, 0: true, 1: true, 2: true, 3: true, 4: false, 5: false, 6: false} {
		set, found, err := g.FindClique(k)
		if err != nil || found != want || (found && g.CheckClique(set, k) != nil) {
			t.Errorf("a clique of %d: %v %v %v", k, set, found, err)
		}
	}
	for k, want := range map[int]bool{-1: false, 0: false, 2: false, 3: true, 4: true, 5: true, 9: true} {
		set, found, err := g.FindCover(k)
		if err != nil || found != want || (found && g.CheckCover(set, k) != nil) {
			t.Errorf("a cover of %d: %v %v %v", k, set, found, err)
		}
	}
	if set, found, _ := NewGraph(0).FindCover(0); !found || len(set) != 0 {
		t.Error("the graph without vertices is covered by no vertices")
	}
	if _, _, err := NewGraph(60).FindClique(30); err == nil {
		t.Error("no error for too many sets")
	}
	if _, _, err := NewGraph(64).FindCover(1); err == nil {
		t.Error("no error for too many vertices")
	}
}

// The checks of the solutions find what is wrong with a wrong one.
func TestChecksRefuseWrongSolutions(t *testing.T) {
	g, _ := ParseGraph("c vertex 1 tapir\np edge 3 2\ne 1 2\ne 2 3")
	f := parse(t, "p cnf 2 2\n1 0 -1 2 0")
	for i, c := range []struct {
		err  error
		want string
	}{
		{g.CheckClique([]int{1, 3}, 2), "no edge between tapir and 3"},
		{g.CheckClique([]int{1, 2}, 3), "fewer than 3"},
		{g.CheckClique([]int{1, 1}, 2), "comes twice"},
		{g.CheckClique([]int{4}, 1), "not a vertex"},
		{g.CheckCover([]int{1}, 1), "between 2 and 3 is not covered"},
		{g.CheckCover([]int{1, 2}, 1), "more than 1"},
		{g.CheckColouring([]int{0, 1, 1, 2}, 2), "have the same colour"},
		{g.CheckColouring([]int{0, 1, 3, 1}, 2), "not from 1 to 2"},
		{g.CheckColouring([]int{0, 1}, 2), "1 colours for 3 vertices"},
		{f.Check(Model{false, true, false}), "clause 2 is false: ¬x1 ∨ x2"},
		{f.Check(Model{false, true}), "the model has 1 variables"},
	} {
		if c.err == nil || !strings.Contains(c.err.Error(), c.want) {
			t.Errorf("%d: %v, want %q", i, c.err, c.want)
		}
	}
	for _, err := range []error{g.CheckClique([]int{2, 3}, 2), g.CheckCover([]int{2}, 1), g.CheckColouring([]int{0, 1, 2, 1}, 2), f.Check(Model{false, true, true})} {
		if err != nil {
			t.Errorf("a right solution: %v", err)
		}
	}
}

// The generators give what they promise, the same for the same seed, and say what sizes they cannot do.
func TestGenerators(t *testing.T) {
	a, _ := Random(NewRand(7), 10, 42, 3)
	b, _ := Random(NewRand(7), 10, 42, 3)
	c, _ := Random(NewRand(8), 10, 42, 3)
	if !reflect.DeepEqual(a, b) || reflect.DeepEqual(a, c) {
		t.Error("the same seed has to give the same formula, and another seed another one")
	}
	for _, f := range []func() (*Formula, error){
		func() (*Formula, error) { return Random(NewRand(1), 2, 5, 3) },
		func() (*Formula, error) { return Random(NewRand(1), 5, 5, 0) },
		func() (*Formula, error) { return Random(NewRand(1), 5, -1, 3) },
		func() (*Formula, error) { return RandomUnsatisfiable(NewRand(1), 5, 7, 3) },
		func() (*Formula, error) { return RandomUnsatisfiable(NewRand(1), 3, 9, 3) },
		func() (*Formula, error) { f, _, err := RandomSatisfiable(NewRand(1), 2, 5, 3); return f, err },
	} {
		if f, err := f(); err == nil {
			t.Errorf("no error for sizes that cannot be: %+v", f)
		}
	}
	if f, err := RandomUnsatisfiable(NewRand(1), 3, 8, 3); err != nil || len(f.Clauses) != 8 {
		t.Errorf("the eight clauses over three variables: %v %v", f, err)
	}
}

// The pigeons need a search with one conflict for each order of the holes: n! of them.
func TestPigeonhole(t *testing.T) {
	arrangements := 1
	for holes := range 8 {
		arrangements *= max(holes, 1)
		r := Solve(Pigeonhole(holes), Options{})
		if r.Status != Unsatisfiable || r.Conflicts != arrangements || r.Decisions != arrangements-1 {
			t.Errorf("%d pigeons in %d holes: %+v, want %d conflicts", holes+1, holes, r, arrangements)
		}
	}
}

// A sweep repeats itself except for the times, goes from always to never satisfiable, and a point does not depend
// on the others.
func TestSweep(t *testing.T) {
	sweep := func(ratios ...float64) []Point {
		points, err := Sweep(3, 20, 40, ratios, Options{})
		if err != nil {
			t.Fatal(err)
		}
		for i := range points {
			points[i].Time = 0
		}
		return points
	}
	all := sweep(1, 4.3, 9)
	if all[0].Satisfiable != 40 || all[2].Satisfiable != 0 || all[1].Satisfiable == 0 || all[1].Satisfiable == 40 {
		t.Errorf("%+v", all)
	}
	if all[1].Median <= all[0].Median || all[1].Median <= all[2].Median {
		t.Errorf("the middle is not the hardest: %+v", all)
	}
	if one := sweep(4.3); !reflect.DeepEqual(one[0], all[1]) {
		t.Errorf("alone %+v, with the others %+v", one[0], all[1])
	}
	if _, err := Sweep(1, 20, 0, []float64{1}, Options{}); err == nil {
		t.Error("no error for a sweep without formulas")
	}
}
