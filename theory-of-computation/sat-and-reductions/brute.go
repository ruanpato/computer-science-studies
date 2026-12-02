package sat

import (
	"fmt"
	"math/bits"
	"slices"
)

// Limits of the solvers that try everything.
const (
	MaxBruteVars    = 24
	MaxBruteSubsets = 50_000_000
)

// BruteForce tries the 2^n assignments of a formula and returns a model, or nil, and the number of models. The
// formula has MaxBruteVars variables at most.
func BruteForce(f *Formula) (Model, int, error) {
	if f.Vars > MaxBruteVars {
		return nil, 0, fmt.Errorf("%d variables are too many to try every assignment: the most is %d", f.Vars, MaxBruteVars)
	}
	type masks struct{ yes, no uint32 }
	clauses := make([]masks, len(f.Clauses))
	for i, c := range f.Clauses {
		for _, l := range c {
			if l > 0 {
				clauses[i].yes |= 1 << (l - 1)
			} else {
				clauses[i].no |= 1 << (-l - 1)
			}
		}
	}
	var model Model
	count := 0
next:
	for a := uint32(0); a < 1<<f.Vars; a++ {
		for _, c := range clauses {
			if a&c.yes == 0 && ^a&c.no == 0 {
				continue next
			}
		}
		count++
		if model == nil {
			model = make(Model, f.Vars+1)
			for v := 1; v <= f.Vars; v++ {
				model[v] = a>>(v-1)&1 == 1
			}
		}
	}
	return model, count, nil
}

// Subsets is the number of sets of k vertices among n, or MaxBruteSubsets+1 when it is more than that.
func Subsets(n, k int) int {
	if k < 0 || k > n {
		return 0
	}
	out := 1
	for i := 1; i <= min(k, n-k); i++ {
		out = out * (n - i + 1) / i
		if out > MaxBruteSubsets {
			return MaxBruteSubsets + 1
		}
	}
	return out
}

// subsets calls try with each set of k vertices, as a mask with vertex v in bit v-1, until it returns true, and
// returns that set. A k that no set of vertices has gives no set.
func (g *Graph) subsets(k int, try func(near []uint64, set uint64) bool) ([]int, bool, error) {
	if k < 0 || k > g.N {
		return nil, false, nil
	}
	if g.N > 63 || Subsets(g.N, k) > MaxBruteSubsets {
		return nil, false, fmt.Errorf("there are too many sets of %d vertices among %d to try them all", k, g.N)
	}
	near := make([]uint64, g.N)
	for _, e := range g.Edges() {
		near[e[0]-1] |= 1 << (e[1] - 1)
		near[e[1]-1] |= 1 << (e[0] - 1)
	}
	for set := uint64(1)<<k - 1; set < 1<<g.N; {
		if try(near, set) {
			out := []int{}
			for rest := set; rest != 0; rest &= rest - 1 {
				out = append(out, bits.TrailingZeros64(rest)+1)
			}
			return out, true, nil
		}
		if set == 0 {
			break
		}
		// The next larger number with as many ones.
		low := set & -set
		up := set + low
		set = up | (set^up)/low>>2
	}
	return nil, false, nil
}

// FindClique looks for a clique of k vertices by trying every set of that size, and tells whether there is one.
func (g *Graph) FindClique(k int) ([]int, bool, error) {
	return g.subsets(max(k, 0), func(near []uint64, set uint64) bool {
		for rest := set; rest != 0; rest &= rest - 1 {
			v := bits.TrailingZeros64(rest)
			if set&^near[v] != 1<<v {
				return false
			}
		}
		return true
	})
}

// FindCover looks for a set of at most k vertices that has an end of every edge, and tells whether there is one. A
// cover stays one with more vertices, so it tries the sets with exactly k of them.
func (g *Graph) FindCover(k int) ([]int, bool, error) {
	return g.subsets(min(k, g.N), func(near []uint64, set uint64) bool {
		for rest := (uint64(1)<<g.N - 1) &^ set; rest != 0; rest &= rest - 1 {
			if near[bits.TrailingZeros64(rest)]&^set != 0 {
				return false
			}
		}
		return true
	})
}

// SearchClique looks for a clique of k vertices without trying every set. It grows a clique by one vertex at a time
// and keeps the vertices that are joined to all of it. These are put in groups without edges inside, and a clique has
// at most one vertex of each group, so fewer groups than missing vertices end a branch.
func (g *Graph) SearchClique(k int) ([]int, bool) {
	all := make([]int, g.N)
	for i := range all {
		all[i] = i + 1
	}
	clique := []int{}
	var grow func(candidates []int) bool
	grow = func(candidates []int) bool {
		missing := k - len(clique)
		if missing <= 0 {
			return true
		}
		var groups [][]int
	place:
		for _, v := range candidates {
			for i, group := range groups {
				if !slices.ContainsFunc(group, func(u int) bool { return g.adj[u][v] }) {
					groups[i] = append(group, v)
					continue place
				}
			}
			groups = append(groups, []int{v})
		}
		// A clique with missing vertices has one in the groups from missing on.
		rest := slices.Concat(groups...)
		for i := len(groups) - 1; i >= missing-1; i-- {
			for _, v := range slices.Backward(groups[i]) {
				rest = rest[:len(rest)-1]
				var next []int
				for _, u := range rest {
					if g.adj[u][v] {
						next = append(next, u)
					}
				}
				clique = append(clique, v)
				if grow(next) {
					return true
				}
				clique = clique[:len(clique)-1]
			}
		}
		return false
	}
	if !grow(all) {
		return nil, false
	}
	slices.Sort(clique)
	return clique, true
}
