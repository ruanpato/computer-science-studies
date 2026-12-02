package sat_test

import (
	"fmt"

	sat "github.com/ruanpato/computer-science-studies/theory-of-computation/sat-and-reductions"
)

// From a formula to a vertex cover, and from the cover back to a model.
func Example() {
	f, err := sat.ParseCNF(`
c var 1 tea
c var 2 coffee
c var 3 cake
p cnf 3 3
1 2 0
-1 2 0
-2 3 0`)
	if err != nil {
		panic(err)
	}
	three := sat.ToThreeSAT(f)
	clique := sat.ToClique(three.Formula)
	cover := sat.ToCover(clique.Graph, clique.K)
	fmt.Printf("%d clauses, %d vertices, a cover of %d\n", len(three.Formula.Clauses), cover.Graph.N, cover.K)

	set, found, err := cover.Graph.FindCover(cover.K)
	model := three.Back(clique.Back(cover.Back(set)))
	fmt.Println(found, err, f.Check(model))
	for v := 1; v <= f.Vars; v++ {
		fmt.Println(f.Names[v], model[v])
	}
	// Output:
	// 6 clauses, 18 vertices, a cover of 12
	// true <nil> <nil>
	// tea false
	// coffee true
	// cake true
}
