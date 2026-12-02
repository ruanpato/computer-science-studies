package sat

import (
	"fmt"
	"math"
	"slices"
	"time"
)

// Point is what a sweep measures at one ratio of clauses to variables.
type Point struct {
	Ratio       float64
	Clauses     int
	Runs        int
	Satisfiable int
	Median      int           // of the decisions of each formula
	Most        int           // the most decisions
	Time        time.Duration // the mean time per formula; the only number that changes when a sweep is repeated
}

// Sweep solves random formulas with three literals per clause, runs of them at each ratio of clauses to variables.
// The formulas of a ratio depend on the seed and on the number of clauses, and not on the other ratios.
func Sweep(seed uint64, vars, runs int, ratios []float64, opts Options) ([]Point, error) {
	if runs < 1 {
		return nil, fmt.Errorf("%d formulas per ratio: at least one is needed", runs)
	}
	var out []Point
	for _, ratio := range ratios {
		p := Point{Ratio: ratio, Clauses: int(math.Round(ratio * float64(vars))), Runs: runs}
		r := NewRand(seed<<32 ^ uint64(p.Clauses))
		decisions := make([]int, runs)
		var spent time.Duration
		for i := range decisions {
			f, err := Random(r, vars, p.Clauses, 3)
			if err != nil {
				return nil, err
			}
			start := time.Now()
			res := Solve(f, opts)
			spent += time.Since(start)
			decisions[i] = res.Decisions
			if res.Status == Satisfiable {
				p.Satisfiable++
			}
		}
		slices.Sort(decisions)
		p.Median, p.Most = decisions[runs/2], decisions[runs-1]
		p.Time = spent / time.Duration(runs)
		out = append(out, p)
	}
	return out, nil
}
