package sat

import (
	"math/rand/v2"
	"testing"
)

// messyFormula draws a formula whose clauses have from none to five literals, with repeated and opposite ones.
func messyFormula(r *rand.Rand) *Formula {
	f := &Formula{Vars: r.IntN(7) + 1}
	for range r.IntN(16) {
		c := Clause{}
		for range []int{1, 1, 2, 2, 2, 3, 3, 3, 3, 4, 5, 5, 6, 0}[r.IntN(14)] {
			l := r.IntN(f.Vars) + 1
			if r.IntN(2) == 0 {
				l = -l
			}
			c = append(c, l)
		}
		f.Clauses = append(f.Clauses, c)
	}
	return f
}

// tally makes sure that a property was tried on instances with both answers.
type tally struct{ yes, no int }

func (a *tally) add(yes bool) {
	if yes {
		a.yes++
	} else {
		a.no++
	}
}

func (a *tally) check(t *testing.T, least int) {
	t.Helper()
	if a.yes < least || a.no < least {
		t.Errorf("only %d instances with a solution and %d without one", a.yes, a.no)
	}
}

// The solver says what the brute force says, with every rule on and off, and its models are models.
func TestSolverAgainstBruteForce(t *testing.T) {
	var answers tally
	for seed := range uint64(3000) {
		r := NewRand(seed)
		f := messyFormula(r)
		if seed%3 == 0 {
			f, _ = Random(r, 12, r.IntN(70), 3)
		}
		_, count, err := BruteForce(f)
		if err != nil {
			t.Fatal(err)
		}
		answers.add(count > 0)
		for _, o := range everyOptions() {
			res := Solve(f, o)
			if (res.Status == Satisfiable) != (count > 0) || res.Status == Unknown {
				t.Fatalf("seed %d, %+v: %s, and there are %d models\n%s", seed, o, res.Status, count, f.CNF())
			}
			if count > 0 {
				if err := f.Check(res.Model); err != nil {
					t.Fatalf("seed %d, %+v: %v\n%s", seed, o, err, f.CNF())
				}
			}
		}
	}
	answers.check(t, 500)
}

// The formulas that are satisfiable or unsatisfiable by construction are so, by the brute force.
func TestConstructedFormulas(t *testing.T) {
	for seed := range uint64(400) {
		r := NewRand(seed)
		vars, width := r.IntN(8)+4, r.IntN(3)+1
		clauses := 1<<width + r.IntN(50)
		f, model, err := RandomSatisfiable(r, vars, clauses, width)
		if err != nil || f.Check(model) != nil || len(f.Clauses) != clauses {
			t.Fatalf("seed %d: %v %v", seed, err, f.Check(model))
		}
		g, err := RandomUnsatisfiable(r, vars, clauses, width)
		if err != nil || len(g.Clauses) != clauses {
			t.Fatalf("seed %d: %v", seed, err)
		}
		if _, count, _ := BruteForce(g); count != 0 {
			t.Fatalf("seed %d: the formula has %d models\n%s", seed, count, g.CNF())
		}
		for _, h := range []*Formula{f, g} {
			for _, c := range h.Clauses {
				if normal, always := c.Normal(); always || len(normal) != width {
					t.Fatalf("seed %d: the clause %v does not have %d variables", seed, c, width)
				}
			}
		}
	}
}
