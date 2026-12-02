package sat

import (
	"fmt"
	"slices"
	"testing"
)

// The shapes that ToThreeSAT gives to clauses of each width.
func TestThreeSATClauses(t *testing.T) {
	for _, c := range []struct {
		clause string
		want   string
	}{
		{"0", "[[6 7 8] [-6 7 8] [6 -7 8] [-6 -7 8] [6 7 -8] [-6 7 -8] [6 -7 -8] [-6 -7 -8]]"},
		{"1 0", "[[1 6 7] [1 -6 7] [1 6 -7] [1 -6 -7]]"},
		{"1 -2 0", "[[1 -2 6] [1 -2 -6]]"},
		{"1 -2 3 0", "[[1 -2 3]]"},
		{"1 -2 3 4 0", "[[1 -2 6] [-6 3 4]]"},
		{"1 -2 3 4 5 0", "[[1 -2 6] [-6 3 7] [-7 4 5]]"},
		{"1 2 1 2 1 0", "[[1 2 6] [1 2 -6]]"},
		{"1 2 -1 0", "[]"},
	} {
		three := ToThreeSAT(parse(t, "p cnf 5 1\n"+c.clause))
		if got := fmt.Sprint(three.Formula.Clauses); got != c.want {
			t.Errorf("%s became %s, want %s", c.clause, got, c.want)
		}
	}
}

// SAT to 3-SAT: both formulas have a model or none has, solved by the brute force on each side. Every model of the
// first is extended to one of the second, and every model of the second is turned back into one of the first.
func TestThreeSATReduction(t *testing.T) {
	var answers tally
	for seed := range uint64(1500) {
		f := messyFormula(NewRand(seed))
		three := ToThreeSAT(f)
		for _, c := range three.Formula.Clauses {
			if normal, always := c.Normal(); always || len(normal) != 3 {
				t.Fatalf("seed %d: the clause %v does not have three variables", seed, c)
			}
		}
		for a := range 1 << f.Vars {
			m := make(Model, f.Vars+1)
			for v := 1; v <= f.Vars; v++ {
				m[v] = a>>(v-1)&1 == 1
			}
			before, after := f.Check(m), three.Formula.Check(three.Extend(m))
			if (before == nil) != (after == nil) {
				t.Fatalf("seed %d: %v is a model on one side only: %v, %v\n%s", seed, m, before, after, f.CNF())
			}
		}
		_, count, _ := BruteForce(f)
		answers.add(count > 0)
		if three.Formula.Vars <= 14 {
			_, other, err := BruteForce(three.Formula)
			if err != nil || (other > 0) != (count > 0) {
				t.Fatalf("seed %d: %d models and %d, %v\n%s", seed, count, other, err, f.CNF())
			}
		}
		// The models that the search finds with other rules are other models.
		for _, o := range everyOptions()[:6] {
			r := Solve(three.Formula, o)
			if (r.Status == Satisfiable) != (count > 0) {
				t.Fatalf("seed %d: %d models, and the 3-SAT formula is %s\n%s", seed, count, r.Status, f.CNF())
			}
			if count > 0 {
				if err := f.Check(three.Back(r.Model)); err != nil {
					t.Fatalf("seed %d: the model that came back: %v\n%s", seed, err, f.CNF())
				}
			}
		}
	}
	answers.check(t, 300)
}

// 3-SAT to clique and clique to vertex cover, with a brute force for each of the three problems: the answers are the
// same, and each solution is turned into one of the problem before and of the problem after.
func TestCliqueAndCoverReductions(t *testing.T) {
	var answers tally
	for seed := range uint64(600) {
		r := NewRand(seed)
		f, _ := Random(r, 3, r.IntN(9), 3)
		switch seed % 4 {
		case 1:
			f, _ = RandomUnsatisfiable(r, r.IntN(2)+3, 8, 3)
		case 2, 3: // with clauses of any width, which the construction takes too
			for f = messyFormula(r); len(f.Clauses) > 6; f = messyFormula(r) {
			}
		}
		model, count, _ := BruteForce(f)
		answers.add(count > 0)

		c := ToClique(f)
		clique, found, err := c.Graph.FindClique(c.K)
		if err != nil || found != (count > 0) {
			t.Fatalf("seed %d: %d models, and a clique of %d: %v %v\n%s", seed, count, c.K, found, err, f.CNF())
		}
		v := ToCover(c.Graph, c.K)
		cover, covered, err := v.Graph.FindCover(v.K)
		if err != nil || covered != found {
			t.Fatalf("seed %d: a clique %v, and a cover %v %v\n%s", seed, found, covered, err, f.CNF())
		}
		if !found {
			continue
		}
		for what, err := range map[string]error{
			"the clique":                          c.Graph.CheckClique(clique, c.K),
			"the cover":                           v.Graph.CheckCover(cover, v.K),
			"the clique as a model":               f.Check(c.Back(clique)),
			"the model as a clique":               c.Graph.CheckClique(c.Extend(model), c.K),
			"the clique as a cover":               v.Graph.CheckCover(v.Extend(clique), v.K),
			"the cover as a clique":               c.Graph.CheckClique(v.Back(cover), c.K),
			"the cover as a model, by the clique": f.Check(c.Back(v.Back(cover))),
		} {
			if err != nil {
				t.Fatalf("seed %d: %s: %v\n%s", seed, what, err, f.CNF())
			}
		}
	}
	answers.check(t, 100)
}

// Clique to vertex cover on random graphs that do not come from a formula, for every size, and a cover smaller than
// the size asked for.
func TestCoverOfRandomGraphs(t *testing.T) {
	var answers tally
	for seed := range uint64(150) {
		r := NewRand(seed)
		g := RandomGraph(r, r.IntN(9)+1, r.Float64())
		for k := range g.N + 3 {
			clique, found, err := g.FindClique(k)
			if err != nil {
				t.Fatal(err)
			}
			answers.add(found)
			if set, ok := g.SearchClique(k); ok != found || (ok && (len(set) != k || g.CheckClique(set, k) != nil)) {
				t.Fatalf("seed %d, k %d: a clique %v, and the search that grows one %v %v", seed, k, found, set, ok)
			}
			v := ToCover(g, k)
			cover, covered, err := v.Graph.FindCover(v.K)
			if err != nil || covered != found {
				t.Fatalf("seed %d, k %d: a clique %v, a cover %v %v\n%s", seed, k, found, covered, err, g.DIMACS())
			}
			if found && (v.Graph.CheckCover(v.Extend(clique), v.K) != nil || g.CheckClique(v.Back(cover), k) != nil) {
				t.Fatalf("seed %d, k %d: %v and %v\n%s", seed, k, clique, cover, g.DIMACS())
			}
			if smaller, ok, _ := v.Graph.FindCover(v.K - 1); ok {
				if back := v.Back(smaller); len(back) != k || g.CheckClique(back, k) != nil {
					t.Fatalf("seed %d, k %d: the cover %v gave %v", seed, k, smaller, back)
				}
			}
		}
	}
	answers.check(t, 200)
}

// Clique and colouring as formulas: the solver finds what trying everything finds.
func TestGraphsAsFormulas(t *testing.T) {
	var cliques, colourings tally
	for seed := range uint64(200) {
		r := NewRand(seed)
		g := RandomGraph(r, r.IntN(7)+1, r.Float64())
		for k := range 5 {
			_, found, _ := g.FindClique(k)
			cliques.add(found)
			c := CliqueToSAT(g, k)
			res := Solve(c.Formula, Options{})
			if (res.Status == Satisfiable) != found {
				t.Fatalf("seed %d, a clique of %d: %v, and the formula is %s\n%s", seed, k, found, res.Status, g.DIMACS())
			}
			if found {
				if set := c.Back(res.Model); len(set) != k || g.CheckClique(set, k) != nil || !slices.IsSorted(set) {
					t.Fatalf("seed %d: %v is not a clique of %d\n%s", seed, set, k, g.DIMACS())
				}
			}
			colours := make([]int, g.N+1)
			possible := colourByTrying(g, colours, 1, k)
			colourings.add(possible)
			d := ColouringToSAT(g, k)
			res = Solve(d.Formula, Options{})
			if (res.Status == Satisfiable) != possible {
				t.Fatalf("seed %d, %d colours: %v, and the formula is %s\n%s", seed, k, possible, res.Status, g.DIMACS())
			}
			if possible && g.CheckColouring(d.Back(res.Model), k) != nil {
				t.Fatalf("seed %d, %d colours: %v", seed, k, g.CheckColouring(d.Back(res.Model), k))
			}
		}
	}
	cliques.check(t, 100)
	colourings.check(t, 100)
}

// colourByTrying gives each colour to each vertex from v on and tells whether some choice is a colouring.
func colourByTrying(g *Graph, colours []int, v, k int) bool {
	if v > g.N {
		return g.CheckColouring(colours, k) == nil
	}
	for c := 1; c <= k; c++ {
		colours[v] = c
		if colourByTrying(g, colours, v+1, k) {
			return true
		}
	}
	return false
}
