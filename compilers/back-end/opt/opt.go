// Package opt improves three-address code without changing what the program does. It has four passes:
//
//   - fold: constant folding, with constant and copy propagation inside each basic block and the
//     algebraic identities, such as x + 0 = x; a branch on constants becomes a jump or goes away;
//   - cse: common-subexpression elimination inside each basic block, by value numbering;
//   - dce: dead-code elimination: assignments whose value is never read, by liveness;
//   - jumps: blocks that control never reaches, jumps to a return, to a jump or to the next
//     instruction, and labels no jump names.
//
// Optimise runs the chosen passes over and over until none of them changes the code.
package opt

import (
	"fmt"
	"strings"

	"github.com/ruanpato/computer-science-studies/compilers/back-end/tac"
)

// Pass names a pass.
type Pass string

const (
	Fold  Pass = "fold"
	CSE   Pass = "cse"
	DCE   Pass = "dce"
	Jumps Pass = "jumps"
)

// All is every pass, in the order a round runs them.
var All = []Pass{Fold, CSE, DCE, Jumps}

var descriptions = map[Pass]string{
	Fold:  "constant folding, with constant and copy propagation in each basic block",
	CSE:   "common-subexpression elimination in each basic block",
	DCE:   "dead-code elimination: assignments whose value is never read",
	Jumps: "unreachable blocks, jumps to the next instruction or to a jump, and unused labels",
}

// Describe says what a pass does.
func Describe(p Pass) string { return descriptions[p] }

// ParsePasses reads a list of passes separated by commas, such as "fold,dce". "all" is every pass and
// "none" is none.
func ParsePasses(text string) ([]Pass, error) {
	switch text {
	case "all":
		return All, nil
	case "none", "":
		return nil, nil
	}
	var out []Pass
	for _, name := range strings.Split(text, ",") {
		p := Pass(strings.TrimSpace(name))
		if _, ok := descriptions[p]; !ok {
			return nil, fmt.Errorf("there is no pass %q; the passes are fold, cse, dce and jumps", name)
		}
		out = append(out, p)
	}
	return out, nil
}

// Change is what one pass changed in one function in one round.
type Change struct {
	Round int
	Func  string
	Pass  Pass
	What  string // "folded 3 + 4 to 7", for example
}

// Report lists every change of a run of the optimiser.
type Report struct {
	Changes []Change
	Rounds  int
}

// Count is the number of changes made by one pass.
func (r *Report) Count(p Pass) int {
	n := 0
	for _, c := range r.Changes {
		if c.Pass == p {
			n++
		}
	}
	return n
}

type pass struct {
	name  Pass
	f     *tac.Func
	round int
	r     *Report
}

func (p *pass) note(format string, args ...any) {
	p.r.Changes = append(p.r.Changes, Change{Round: p.round, Func: p.f.Name, Pass: p.name,
		What: fmt.Sprintf(format, args...)})
}

// Optimise runs the passes over every function of the program, which it changes in place, until a
// round changes nothing.
func Optimise(p *tac.Program, passes []Pass) *Report {
	r := &Report{}
	for _, f := range p.Funcs {
		for round := 1; round <= 20; round++ {
			changed := false
			for _, name := range All {
				if !contains(passes, name) {
					continue
				}
				ps := &pass{name: name, f: f, round: round, r: r}
				before := len(r.Changes)
				switch name {
				case Fold:
					fold(ps)
				case CSE:
					cse(ps)
				case DCE:
					dce(ps)
				case Jumps:
					jumps(ps)
				}
				changed = changed || len(r.Changes) > before
			}
			r.Rounds = max(r.Rounds, round)
			if !changed {
				break
			}
		}
	}
	return r
}

func contains(ps []Pass, p Pass) bool {
	for _, q := range ps {
		if q == p {
			return true
		}
	}
	return false
}

// blocks calls visit with the instructions of each basic block of the function.
func blocks(f *tac.Func, visit func(code []*tac.Instr)) {
	for _, b := range tac.Flow(f).Blocks {
		visit(b.Code)
	}
}
