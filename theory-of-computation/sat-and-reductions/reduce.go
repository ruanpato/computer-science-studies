package sat

import (
	"fmt"
	"slices"
)

// ThreeSAT is the formula that ToThreeSAT makes from another one.
type ThreeSAT struct {
	Formula *Formula // each clause has three literals, of three different variables
	source  *Formula
	fresh   []fresh
}

// fresh is a new variable. A link of a chain is true when the two literals before it are false. A variable that
// only fills up a clause has no literals, and any value does.
type fresh struct {
	variable int
	before   []int
}

// ToThreeSAT returns a formula with exactly three literals in each clause, of three different variables, that has
// a model if and only if f has one. The first f.Vars variables are those of f.
//
// A repeated literal goes away, and so does a clause with a variable and its negation. A clause with more than
// three literals becomes a chain of clauses linked by new variables. A shorter one is filled up with new variables
// and repeated with every combination of their signs.
func ToThreeSAT(f *Formula) *ThreeSAT {
	t := &ThreeSAT{Formula: &Formula{Vars: f.Vars, Names: f.Names}, source: f}
	out := t.Formula
	add := func(before []int) int {
		out.Vars++
		t.fresh = append(t.fresh, fresh{out.Vars, before})
		return out.Vars
	}
	for _, clause := range f.Clauses {
		c, always := clause.Normal()
		if always {
			continue
		}
		// (a b c d e) becomes (a b y) (¬y c z) (¬z d e).
		for len(c) > 3 {
			link := add(slices.Clone(c[:2]))
			out.Clauses = append(out.Clauses, Clause{c[0], c[1], link})
			c = append(Clause{-link}, c[2:]...)
		}
		// (a b) becomes (a b y) (a b ¬y).
		fill := make([]int, 3-len(c))
		for i := range fill {
			fill[i] = add(nil)
		}
		for signs := range 1 << len(fill) {
			filled := slices.Clone(c)
			for i, v := range fill {
				if signs>>i&1 == 1 {
					v = -v
				}
				filled = append(filled, v)
			}
			out.Clauses = append(out.Clauses, filled)
		}
	}
	return t
}

// Extend turns a model of the first formula into one of the formula with three literals per clause.
func (t *ThreeSAT) Extend(m Model) Model {
	out := make(Model, t.Formula.Vars+1)
	copy(out, m)
	for _, v := range t.fresh {
		out[v.variable] = len(v.before) > 0 && !slices.ContainsFunc(v.before, out.True)
	}
	return out
}

// Back turns a model of the formula with three literals per clause into one of the first formula.
func (t *ThreeSAT) Back(m Model) Model { return slices.Clone(m[:t.source.Vars+1]) }

// CliqueOf is the graph that ToClique makes from a formula, and the size of the clique to look for.
type CliqueOf struct {
	Graph   *Graph
	K       int
	Clause  []int // the clause of each vertex, from 0; index 0 is not used
	Literal []int // the literal of each vertex
	source  *Formula
}

// ToClique returns a graph that has a clique with as many vertices as f has clauses if and only if f has a model.
// Each literal of each clause is a vertex, and two vertices are joined when they are in different clauses and one
// is not the negation of the other.
//
// The textbooks start from three literals per clause. The construction works with any number of them.
func ToClique(f *Formula) *CliqueOf {
	r := &CliqueOf{K: len(f.Clauses), Clause: []int{-1}, Literal: []int{0}, source: f}
	names := map[int]string{}
	for i, c := range f.Clauses {
		for _, l := range c {
			r.Clause, r.Literal = append(r.Clause, i), append(r.Literal, l)
			names[len(r.Literal)-1] = fmt.Sprintf("%s.%d", f.LiteralString(l), i+1)
		}
	}
	g := NewGraph(len(r.Literal) - 1)
	g.K, g.Names = r.K, names
	for u := 1; u <= g.N; u++ {
		for v := u + 1; v <= g.N; v++ {
			if r.Clause[u] != r.Clause[v] && r.Literal[u] != -r.Literal[v] {
				g.Connect(u, v)
			}
		}
	}
	r.Graph = g
	return r
}

// Extend turns a model of the formula into a clique with one true literal of each clause.
func (r *CliqueOf) Extend(m Model) []int {
	clique, last := []int{}, -1
	for v := 1; v <= r.Graph.N; v++ {
		if r.Clause[v] != last && m.True(r.Literal[v]) {
			clique, last = append(clique, v), r.Clause[v]
		}
	}
	return clique
}

// Back turns a clique into a model of the formula: its literals are true, and the variables without one are false.
func (r *CliqueOf) Back(clique []int) Model {
	m := make(Model, r.source.Vars+1)
	for _, v := range clique {
		if l := r.Literal[v]; l > 0 {
			m[l] = true
		}
	}
	return m
}

// CoverOf is the graph that ToCover makes from another one, and the size of the cover to look for.
type CoverOf struct {
	Graph  *Graph
	K      int // negative when the clique is larger than the graph; then there is no cover either
	clique int
}

// ToCover returns the complement of g, which has a vertex cover of at most g.N-k vertices if and only if g has a
// clique of k. The vertices outside a clique are a cover of the edges that g does not have.
func ToCover(g *Graph, k int) *CoverOf {
	h := g.Complement()
	h.K = max(g.N-k, -1)
	return &CoverOf{Graph: h, K: g.N - k, clique: k}
}

// Extend turns a clique into a vertex cover: the vertices that are not in it.
func (r *CoverOf) Extend(clique []int) []int { return r.others(clique) }

// Back turns a vertex cover into a clique of the size that was asked for: vertices that are not in the cover. A
// cover smaller than the size asked for has more of them than needed, and any will do.
func (r *CoverOf) Back(cover []int) []int {
	clique := r.others(cover)
	return clique[:min(max(r.clique, 0), len(clique))]
}

func (r *CoverOf) others(set []int) []int {
	out := []int{}
	for v := 1; v <= r.Graph.N; v++ {
		if !slices.Contains(set, v) {
			out = append(out, v)
		}
	}
	return out
}
