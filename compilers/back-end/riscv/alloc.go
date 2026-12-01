package riscv

import (
	"fmt"
	"slices"
	"strings"

	"github.com/ruanpato/computer-science-studies/compilers/back-end/tac"
)

// Allocatable lists the registers the allocator hands out, in the order it tries them: first the
// temporaries t0–t2, which a call may overwrite, then the saved registers s1–s11, which a function
// must give back as it found them. t3–t6 are kept as scratch for spilled values and addresses, a0–a7
// for arguments and results, s0 for the frame pointer.
var Allocatable = []string{"t0", "t1", "t2", "s1", "s2", "s3", "s4", "s5", "s6", "s7", "s8", "s9",
	"s10", "s11"}

// Interval is the live range of one variable, in points of the code: the instruction at index i reads
// its operands at point 2i and writes its result at point 2i+1, so a variable read for the last time
// by an instruction can give its register to the result of that same instruction. The parameters are
// written at point -1, on entry.
type Interval struct {
	Var        *tac.Var
	Start, End int
	Crosses    bool   // the variable is live across a call to a function, which may overwrite t0–t6
	Reg        string // the register, or "" when the variable is spilled
	Offset     int    // for a spilled variable: where it lives, from s0
}

// Spilled reports whether the variable lives in the stack frame.
func (iv *Interval) Spilled() bool { return iv.Reg == "" }

// Place is where the variable lives, as assembly writes it: a register or an offset from s0.
func (iv *Interval) Place() string {
	if iv.Spilled() {
		return fmt.Sprintf("%d(s0)", iv.Offset)
	}
	return iv.Reg
}

// Allocation is the result of register allocation for one function.
type Allocation struct {
	Func      *tac.Func
	Intervals []*Interval // sorted by start
	ByVar     map[*tac.Var]*Interval
	Saved     []string // the saved registers the function uses, which its prologue saves
	Steps     []string // what the allocator did, in order, for the alloc command
}

// Allocate gives each variable of the function a register or a place in the stack frame, by linear
// scan (Poletto and Sarkar, 1999): it walks the live intervals by their start, frees the registers of
// the intervals that ended, and gives the new interval a free register. A variable live across a call
// takes only a saved register. When no register is free, the interval among the active ones and the
// new one whose end is farthest is spilled: it lives in the frame for its whole range, and each use
// loads it into a scratch register. registers limits how many of Allocatable it may use.
func Allocate(f *tac.Func, registers int) *Allocation {
	pool := Allocatable[:min(max(registers, 0), len(Allocatable))]
	a := &Allocation{Func: f, ByVar: map[*tac.Var]*Interval{}}
	g := tac.Flow(f)
	g.Liveness()
	after := g.LiveAfter()

	extend := func(v *tac.Var, point int) {
		iv, ok := a.ByVar[v]
		if !ok {
			iv = &Interval{Var: v, Start: point, End: point}
			a.ByVar[v] = iv
			a.Intervals = append(a.Intervals, iv)
		}
		iv.Start, iv.End = min(iv.Start, point), max(iv.End, point)
	}
	for _, p := range f.Params {
		if g.Blocks[0].LiveIn[p.ID] {
			extend(p, -1)
		}
	}
	for i, in := range f.Code {
		for _, v := range in.Uses() {
			extend(v, 2*i)
		}
		if d := in.Def(); d != nil {
			extend(d, 2*i+1)
		}
		for _, v := range f.Vars {
			if after[i][v.ID] {
				extend(v, 2*i+1)
			}
		}
	}
	for i, in := range f.Code {
		if in.Op != tac.Call || in.Builtin {
			continue
		}
		for _, v := range f.Vars {
			if after[i][v.ID] && v != in.Dst {
				a.ByVar[v].Crosses = true
			}
		}
	}
	slices.SortStableFunc(a.Intervals, func(x, y *Interval) int {
		if x.Start != y.Start {
			return x.Start - y.Start
		}
		return x.Var.ID - y.Var.ID
	})

	saved := func(r string) bool { return strings.HasPrefix(r, "s") }
	free := map[string]bool{}
	for _, r := range pool {
		free[r] = true
	}
	var active []*Interval
	usedSaved := map[string]bool{}
	take := func(iv *Interval, r string) {
		iv.Reg = r
		free[r] = false
		if saved(r) {
			usedSaved[r] = true
		}
		active = append(active, iv)
	}
	spill := func(iv *Interval) {
		iv.Reg = "" // its offset is set with the frame
	}
	for _, iv := range a.Intervals {
		kept := active[:0]
		for _, old := range active {
			if old.End < iv.Start {
				free[old.Reg] = true
				a.Steps = append(a.Steps, fmt.Sprintf("%s: %s has ended, %s is free", at(iv.Start), old.Var, old.Reg))
			} else {
				kept = append(kept, old)
			}
		}
		active = kept
		reg := ""
		for _, r := range pool {
			if free[r] && (!iv.Crosses || saved(r)) {
				reg = r
				break
			}
		}
		if reg != "" {
			take(iv, reg)
			a.Steps = append(a.Steps, fmt.Sprintf("%s: %s gets %s", at(iv.Start), iv.Var, reg))
			continue
		}
		var victim *Interval
		for _, old := range active {
			if (!iv.Crosses || saved(old.Reg)) && (victim == nil || old.End > victim.End) {
				victim = old
			}
		}
		if victim != nil && victim.End > iv.End {
			r := victim.Reg
			spill(victim)
			active = slices.DeleteFunc(active, func(x *Interval) bool { return x == victim })
			take(iv, r)
			a.Steps = append(a.Steps, fmt.Sprintf("%s: %s; %s, which lives longer, is spilled and %s gets %s",
				at(iv.Start), none(iv), victim.Var, iv.Var, r))
		} else {
			spill(iv)
			a.Steps = append(a.Steps, fmt.Sprintf("%s: %s; %s is spilled", at(iv.Start), none(iv), iv.Var))
		}
	}
	for _, r := range Allocatable {
		if usedSaved[r] {
			a.Saved = append(a.Saved, r)
		}
	}
	return a
}

// Table writes the intervals: each variable, its range in instructions, whether it crosses a call and
// where it lives.
func (a *Allocation) Table() [][]string {
	var rows [][]string
	for _, iv := range a.Intervals {
		from := "entry"
		if iv.Start >= 0 {
			from = fmt.Sprint(iv.Start / 2)
		}
		to := fmt.Sprint(iv.End / 2)
		crosses := ""
		if iv.Crosses {
			crosses = "yes"
		}
		rows = append(rows, []string{iv.Var.Name, iv.Var.Kind.String(), from + "–" + to, crosses, iv.Place()})
	}
	return rows
}

// at names the instruction of a point: its index in the code, or entry for the parameters.
func at(point int) string {
	if point < 0 {
		return "entry"
	}
	return fmt.Sprint(point / 2)
}

// none says why an interval found no register.
func none(iv *Interval) string {
	if iv.Crosses {
		return iv.Var.Name + " lives across a call and no saved register is free"
	}
	return "no register is free"
}
