// Package sat decides the satisfiability of formulas in conjunctive normal form and turns instances of NP-complete
// problems into each other, with their solutions.
//
// [ParseCNF] reads a formula in the DIMACS format and [Solve] looks for a model by the DPLL procedure:
//
//	f, err := sat.ParseCNF(text)
//	r := sat.Solve(f, sat.Options{})
//	r.Status      // Satisfiable or Unsatisfiable
//	r.Model       // a model, when there is one
//	r.Decisions   // how many literals the search had to guess
//
// A reduction returns the new instance and two functions: Extend turns a solution of the first instance into one of
// the second, and Back does the opposite.
//
//	three := sat.ToThreeSAT(f)                      // SAT to 3-SAT
//	clique := sat.ToClique(three.Formula)           // 3-SAT to clique
//	cover := sat.ToCover(clique.Graph, clique.K)    // clique to vertex cover
//	set, found, err := cover.Graph.FindCover(cover.K)
//	model := three.Back(clique.Back(cover.Back(set)))
//
// [CliqueToSAT] goes from a clique back to a formula, and [ColouringToSAT] and [Sudoku.ToSAT] give two other
// problems to the solver. [BruteForce], [Graph.FindClique] and [Graph.FindCover] try everything; the tests compare
// the rest with them. [Random], [RandomSatisfiable] and [RandomUnsatisfiable] draw formulas from a seed.
package sat
