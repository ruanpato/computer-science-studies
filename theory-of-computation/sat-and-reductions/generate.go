package sat

import (
	"fmt"
	"math/rand/v2"
	"slices"
)

// NewRand returns the random numbers of a seed. The same seed gives the same instances on every machine.
func NewRand(seed uint64) *rand.Rand { return rand.New(rand.NewPCG(seed, 0x5a7)) }

// MaxWidth is the most literals per clause of the random formulas.
const MaxWidth = 20

func checkSizes(vars, clauses, width int) error {
	switch {
	case width < 1 || width > MaxWidth:
		return fmt.Errorf("%d literals per clause: the number goes from 1 to %d", width, MaxWidth)
	case vars < width:
		return fmt.Errorf("%d variables are too few for clauses with %d different ones", vars, width)
	case vars > MaxVars || clauses < 0:
		return fmt.Errorf("%d variables and %d clauses: the variables go up to %d and the clauses from 0", vars, clauses, MaxVars)
	}
	return nil
}

func randomClause(r *rand.Rand, vars, width int) Clause {
	c := make(Clause, 0, width)
	for len(c) < width {
		v := r.IntN(vars) + 1
		if slices.Contains(c, v) || slices.Contains(c, -v) {
			continue
		}
		if r.IntN(2) == 0 {
			v = -v
		}
		c = append(c, v)
	}
	return c
}

// Random returns a formula whose clauses are drawn at random, each with width literals of different variables. A
// clause can come twice. Nothing says whether the formula has a model.
func Random(r *rand.Rand, vars, clauses, width int) (*Formula, error) {
	if err := checkSizes(vars, clauses, width); err != nil {
		return nil, err
	}
	f := &Formula{Vars: vars}
	for range clauses {
		f.Clauses = append(f.Clauses, randomClause(r, vars, width))
	}
	return f, nil
}

// RandomSatisfiable returns a random formula and a model that it has by construction: the model is drawn first, and
// a clause that it makes false is drawn again.
func RandomSatisfiable(r *rand.Rand, vars, clauses, width int) (*Formula, Model, error) {
	if err := checkSizes(vars, clauses, width); err != nil {
		return nil, nil, err
	}
	m := make(Model, vars+1)
	for v := 1; v <= vars; v++ {
		m[v] = r.IntN(2) == 1
	}
	f := &Formula{Vars: vars}
	for len(f.Clauses) < clauses {
		if c := randomClause(r, vars, width); slices.ContainsFunc(c, m.True) {
			f.Clauses = append(f.Clauses, c)
		}
	}
	return f, m, nil
}

// RandomUnsatisfiable returns a random formula that has no model by construction. It needs 2^width clauses at
// least, and more than width variables when there are more clauses than that.
//
// It starts from the empty clause, which is false, and replaces a clause C with the two clauses C ∨ x and C ∨ ¬x,
// which together say the same, until each has width literals. From there on it also takes a literal of C out of
// each of the two, which can only take models away.
func RandomUnsatisfiable(r *rand.Rand, vars, clauses, width int) (*Formula, error) {
	if err := checkSizes(vars, clauses, width); err != nil {
		return nil, err
	}
	if clauses < 1<<width {
		return nil, fmt.Errorf("fewer than %d clauses with %d literals each always have a model", 1<<width, width)
	}
	if clauses > 1<<width && vars == width {
		return nil, fmt.Errorf("more than %d clauses need %d variables at least", 1<<width, width+1)
	}
	split := func(c Clause, x int) Clause {
		out := append(slices.Clone(c), x)
		if len(out) > width {
			drop := r.IntN(len(c))
			out = slices.Delete(out, drop, drop+1)
		}
		return out
	}
	// The first 2^width splits go through the clauses in order, which makes them all as wide.
	list := []Clause{{}}
	for len(list) < clauses {
		i := 0
		if len(list) >= 1<<width {
			i = r.IntN(len(list))
		}
		c := list[i]
		x := r.IntN(vars) + 1
		for slices.Contains(c, x) || slices.Contains(c, -x) {
			x = r.IntN(vars) + 1
		}
		list = append(slices.Delete(list, i, i+1), split(c, x), split(c, -x))
	}
	r.Shuffle(len(list), func(i, j int) { list[i], list[j] = list[j], list[i] })
	for _, c := range list {
		r.Shuffle(len(c), func(i, j int) { c[i], c[j] = c[j], c[i] })
	}
	return &Formula{Vars: vars, Clauses: list}, nil
}

// Pigeonhole returns the formula that puts each of holes+1 pigeons in a hole, with at most one pigeon per hole. It
// has no model, and the steps of a DPLL search on it grow exponentially with the holes.
func Pigeonhole(holes int) *Formula {
	f := &Formula{Vars: (holes + 1) * holes, Names: map[int]string{}}
	in := func(pigeon, hole int) int { return pigeon*holes + hole + 1 }
	for p := range holes + 1 {
		some := Clause{}
		for h := range holes {
			some = append(some, in(p, h))
			f.Names[in(p, h)] = fmt.Sprintf("p%dh%d", p+1, h+1)
		}
		f.Clauses = append(f.Clauses, some)
	}
	for h := range holes {
		pigeons := make([]int, holes+1)
		for p := range pigeons {
			pigeons[p] = in(p, h)
		}
		f.atMostOne(pigeons)
	}
	return f
}

// RandomGraph returns a graph with n vertices in which each pair is joined with the given probability.
func RandomGraph(r *rand.Rand, n int, probability float64) *Graph {
	g := NewGraph(n)
	for u := 1; u <= n; u++ {
		for v := u + 1; v <= n; v++ {
			if r.Float64() < probability {
				g.Connect(u, v)
			}
		}
	}
	return g
}
