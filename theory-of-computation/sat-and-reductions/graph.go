package sat

import (
	"fmt"
	"slices"
	"strconv"
)

// Graph is an undirected graph without loops over the vertices 1 to N.
type Graph struct {
	N     int
	K     int            // the size of the clique or of the cover that is asked about; -1 when there is none
	Names map[int]string // optional: what a vertex stands for
	adj   [][]bool
}

// NewGraph returns a graph with n vertices and no edges.
func NewGraph(n int) *Graph {
	g := &Graph{N: n, K: -1, adj: make([][]bool, n+1)}
	for v := range g.adj {
		g.adj[v] = make([]bool, n+1)
	}
	return g
}

// Connect puts an edge between two different vertices.
func (g *Graph) Connect(u, v int) { g.adj[u][v], g.adj[v][u] = true, true }

// Edge tells whether there is an edge between two vertices.
func (g *Graph) Edge(u, v int) bool { return g.adj[u][v] }

// Edges returns the edges, each once, with the smaller end first.
func (g *Graph) Edges() [][2]int {
	var out [][2]int
	for u := 1; u <= g.N; u++ {
		for v := u + 1; v <= g.N; v++ {
			if g.adj[u][v] {
				out = append(out, [2]int{u, v})
			}
		}
	}
	return out
}

// Complement returns the graph with the same vertices and the edges that are missing in this one.
func (g *Graph) Complement() *Graph {
	h := NewGraph(g.N)
	h.Names = g.Names
	for u := 1; u <= g.N; u++ {
		for v := u + 1; v <= g.N; v++ {
			if !g.adj[u][v] {
				h.Connect(u, v)
			}
		}
	}
	return h
}

// Name is the name of a vertex, or its number.
func (g *Graph) Name(v int) string {
	if name := g.Names[v]; name != "" {
		return name
	}
	return strconv.Itoa(v)
}

func (g *Graph) checkSet(set []int) error {
	for i, v := range set {
		if v < 1 || v > g.N {
			return fmt.Errorf("%d is not a vertex: there are %d", v, g.N)
		}
		if slices.Contains(set[:i], v) {
			return fmt.Errorf("vertex %s comes twice", g.Name(v))
		}
	}
	return nil
}

// CheckClique returns an error unless the vertices are different, at least k, and joined two by two.
func (g *Graph) CheckClique(set []int, k int) error {
	if err := g.checkSet(set); err != nil {
		return err
	}
	if len(set) < k {
		return fmt.Errorf("%d vertices are fewer than %d", len(set), k)
	}
	for i, u := range set {
		for _, v := range set[:i] {
			if !g.adj[u][v] {
				return fmt.Errorf("there is no edge between %s and %s", g.Name(v), g.Name(u))
			}
		}
	}
	return nil
}

// CheckCover returns an error unless the vertices are different, at most k, and every edge has an end among them.
func (g *Graph) CheckCover(set []int, k int) error {
	if err := g.checkSet(set); err != nil {
		return err
	}
	if len(set) > k {
		return fmt.Errorf("%d vertices are more than %d", len(set), k)
	}
	for _, e := range g.Edges() {
		if !slices.Contains(set, e[0]) && !slices.Contains(set, e[1]) {
			return fmt.Errorf("the edge between %s and %s is not covered", g.Name(e[0]), g.Name(e[1]))
		}
	}
	return nil
}

// CheckColouring returns an error unless colours[v] is from 1 to k for each vertex and differs at the two ends of
// each edge.
func (g *Graph) CheckColouring(colours []int, k int) error {
	if len(colours) != g.N+1 {
		return fmt.Errorf("%d colours for %d vertices", len(colours)-1, g.N)
	}
	for v := 1; v <= g.N; v++ {
		if colours[v] < 1 || colours[v] > k {
			return fmt.Errorf("%s has colour %d, which is not from 1 to %d", g.Name(v), colours[v], k)
		}
	}
	for _, e := range g.Edges() {
		if colours[e[0]] == colours[e[1]] {
			return fmt.Errorf("%s and %s are joined and have the same colour", g.Name(e[0]), g.Name(e[1]))
		}
	}
	return nil
}
