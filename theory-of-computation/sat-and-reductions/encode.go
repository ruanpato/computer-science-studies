package sat

// CliqueSAT is a formula that asks for a clique of a graph.
type CliqueSAT struct {
	Formula *Formula
	n, k    int
}

// CliqueToSAT returns a formula that has a model if and only if g has a clique of k vertices. Its variables say
// that vertex v is the i-th of the clique. The vertices come in increasing order, so that the formula has one model
// per clique and not one per order of its vertices.
func CliqueToSAT(g *Graph, k int) *CliqueSAT {
	k = max(k, 0)
	r := &CliqueSAT{Formula: &Formula{Vars: g.N * k}, n: g.N, k: k}
	f := r.Formula
	for i := range k {
		place := make([]int, g.N)
		for v := range place {
			place[v] = r.variable(i, v+1)
		}
		f.exactlyOne(place)
		for j := range i {
			for u := 1; u <= g.N; u++ {
				for v := 1; v <= g.N; v++ {
					if u >= v || !g.Edge(u, v) {
						f.Clauses = append(f.Clauses, Clause{-r.variable(j, u), -r.variable(i, v)})
					}
				}
			}
		}
	}
	return r
}

func (r *CliqueSAT) variable(i, v int) int { return i*r.n + v }

// Back turns a model of the formula into a clique.
func (r *CliqueSAT) Back(m Model) []int {
	clique := []int{}
	for x := 1; x < len(m); x++ {
		if m[x] {
			clique = append(clique, (x-1)%r.n+1)
		}
	}
	return clique
}

// ColouringSAT is a formula that asks for a colouring of a graph.
type ColouringSAT struct {
	Formula *Formula
	n, k    int
}

// ColouringToSAT returns a formula that has a model if and only if each vertex of g can get one of k colours, with
// different colours at the two ends of each edge.
func ColouringToSAT(g *Graph, k int) *ColouringSAT {
	k = max(k, 0)
	r := &ColouringSAT{Formula: &Formula{Vars: g.N * k}, n: g.N, k: k}
	for v := 1; v <= g.N; v++ {
		colours := make([]int, k)
		for c := range colours {
			colours[c] = r.variable(v, c+1)
		}
		r.Formula.exactlyOne(colours)
	}
	for _, e := range g.Edges() {
		for c := 1; c <= k; c++ {
			r.Formula.Clauses = append(r.Formula.Clauses, Clause{-r.variable(e[0], c), -r.variable(e[1], c)})
		}
	}
	return r
}

func (r *ColouringSAT) variable(v, colour int) int { return (v-1)*r.k + colour }

// Back turns a model of the formula into the colour of each vertex, from 1 to k; index 0 is not used.
func (r *ColouringSAT) Back(m Model) []int {
	colours := make([]int, r.n+1)
	for v := 1; v <= r.n; v++ {
		for c := 1; c <= r.k; c++ {
			if m[r.variable(v, c)] {
				colours[v] = c
			}
		}
	}
	return colours
}
