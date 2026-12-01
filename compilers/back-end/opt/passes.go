package opt

import (
	"fmt"

	"github.com/ruanpato/computer-science-studies/compilers/back-end/tac"
)

// fold propagates constants and copies forward inside each basic block, computes operations whose
// operands are all constants, applies the algebraic identities and decides branches on constants.
//
// Inside a block, after x = 7 every read of x is 7 until x is written again, and after x = y every
// read of x is y until x or y is written again. Across blocks nothing is assumed, because another path
// may reach the block with another value.
func fold(p *pass) {
	removed := map[*tac.Instr]bool{}
	blocks(p.f, func(code []*tac.Instr) {
		consts := map[*tac.Var]int32{}
		copies := map[*tac.Var]*tac.Var{} // copies[x] = y: x holds the value of y
		kill := func(v *tac.Var) {
			delete(consts, v)
			delete(copies, v)
			for k, s := range copies {
				if s == v {
					delete(copies, k)
				}
			}
		}
		for _, in := range code {
			if in.Op == tac.Label {
				continue
			}
			before := in.String()
			for _, o := range in.Operands() {
				if o.Var == nil {
					continue
				}
				if c, ok := consts[o.Var]; ok {
					*o = tac.C(c)
				} else if s, ok := copies[o.Var]; ok {
					*o = tac.V(s)
				}
			}
			if !simplify(in) {
				removed[in] = true
				p.note("removed %s, which never jumps", before)
				continue
			}
			if after := in.String(); after != before {
				p.note("%s  →  %s", before, after)
			}
			if d := in.Def(); d != nil {
				kill(d)
				if in.Op == tac.Copy {
					if in.A.IsConst() {
						consts[d] = in.A.Value
					} else if in.A.Var != d {
						copies[d] = in.A.Var
					}
				}
			}
		}
	})
	p.f.Code = without(p.f.Code, removed)
}

// simplify rewrites one instruction into a simpler one that computes the same: an operation on
// constants becomes a copy of its value, x + 0 becomes x, a comparison of a variable with itself
// becomes its answer, and a branch on constants becomes a jump. It returns false when the instruction
// can go, a branch that never jumps. A constant on the left of an operation that can swap its operands
// moves to the right, where an immediate of RISC-V can take it.
func simplify(in *tac.Instr) bool {
	switch {
	case in.Op == tac.If:
		if in.A.IsConst() && in.B.IsConst() || in.A.Var != nil && in.A.Var == in.B.Var {
			v, _ := tac.Fold(in.Rel, in.A.Value, in.B.Value)
			if in.A.Var != nil {
				v, _ = tac.Fold(in.Rel, 0, 0) // x rel x is 0 rel 0
			}
			if v == 0 {
				return false
			}
			*in = tac.Instr{Op: tac.Goto, Label: in.Label, Pos: in.Pos}
			return true
		}
		if in.A.IsConst() {
			in.A, in.B, in.Rel = in.B, in.A, in.Rel.Swap()
		}
	case in.Op == tac.Neg || in.Op == tac.Not:
		if in.A.IsConst() {
			v, _ := tac.Fold(in.Op, in.A.Value, 0)
			toCopy(in, tac.C(v))
		}
	case in.Op.Binary():
		a, b := in.A, in.B
		if a.IsConst() && b.IsConst() {
			if v, ok := tac.Fold(in.Op, a.Value, b.Value); ok {
				toCopy(in, tac.C(v))
			}
			return true
		}
		if a.IsConst() && in.Op.Commutative() {
			in.A, in.B = b, a
			a, b = b, a
		} else if a.IsConst() && in.Op.Relation() {
			in.A, in.B, in.Op = b, a, in.Op.Swap()
			a, b = b, a
		}
		same := a.Var != nil && a.Var == b.Var
		switch in.Op {
		case tac.Add:
			if b.Is(0) {
				toCopy(in, a)
			}
		case tac.Sub:
			if b.Is(0) {
				toCopy(in, a)
			} else if same {
				toCopy(in, tac.C(0))
			}
		case tac.Mul:
			if b.Is(1) {
				toCopy(in, a)
			} else if b.Is(0) {
				toCopy(in, tac.C(0))
			}
		case tac.Div:
			if b.Is(1) {
				toCopy(in, a)
			}
		case tac.Mod:
			if b.Is(1) || b.Is(-1) {
				toCopy(in, tac.C(0))
			}
		default:
			if same && in.Op.Relation() {
				v, _ := tac.Fold(in.Op, 0, 0)
				toCopy(in, tac.C(v))
			}
		}
	}
	return true
}

func toCopy(in *tac.Instr, a tac.Operand) {
	in.Op, in.A, in.B = tac.Copy, a, tac.Operand{}
}

func without(code []*tac.Instr, removed map[*tac.Instr]bool) []*tac.Instr {
	if len(removed) == 0 {
		return code
	}
	out := code[:0:0]
	for _, in := range code {
		if !removed[in] {
			out = append(out, in)
		}
	}
	return out
}

type expression struct {
	op   tac.Op
	a, b tac.Operand
}

// cse finds, inside each basic block, an operation computed again on the same operands while neither
// changed, and replaces the second computation by a copy of the first result: after t1 = a * b, the
// instruction t2 = a * b becomes t2 = t1. This is local value numbering, with the variables as the
// value numbers; fold then propagates the copy.
func cse(p *pass) {
	blocks(p.f, func(code []*tac.Instr) {
		avail := map[expression]*tac.Var{}
		for _, in := range code {
			computes := in.Op.Binary() || in.Op == tac.Neg || in.Op == tac.Not
			var e expression
			if computes {
				e = expression{in.Op, in.A, in.B}
				if in.Op.Commutative() && order(e.b) < order(e.a) {
					e.a, e.b = e.b, e.a
				}
				if held, ok := avail[e]; ok && held != in.Dst {
					before := in.String()
					toCopy(in, tac.V(held))
					p.note("%s  →  %s", before, in.String())
					computes = false
				}
			}
			d := in.Def()
			if d == nil {
				continue
			}
			for k, held := range avail {
				if held == d || k.a.Var == d || k.b.Var == d {
					delete(avail, k)
				}
			}
			if computes && e.a.Var != d && e.b.Var != d {
				avail[e] = d
			}
		}
	})
}

func order(o tac.Operand) int {
	if o.Var == nil {
		return -1
	}
	return o.Var.ID
}

// dce removes the assignments whose value no path reads before it is written again, as liveness finds
// them. An instruction that may stop the program, a division by a variable, stays: removing it would
// remove the runtime error. A call stays for what it does, and only forgets its result.
func dce(p *pass) {
	g := tac.Flow(p.f)
	g.Liveness()
	after := g.LiveAfter()
	removed := map[*tac.Instr]bool{}
	for i, in := range p.f.Code {
		d := in.Def()
		if d == nil {
			continue
		}
		if in.Op == tac.Copy && in.A.Var == d {
			removed[in] = true
			p.note("removed %s, a copy to itself", in)
			continue
		}
		if after[i][d.ID] {
			continue
		}
		switch {
		case in.Op == tac.Call:
			before := in.String()
			in.Dst = nil
			p.note("%s  →  %s, whose result is never read", before, in)
		case in.Pure():
			removed[in] = true
			p.note("removed %s, never read", in)
		}
	}
	p.f.Code = without(p.f.Code, removed)
}

// jumps tidies the control flow: it removes the blocks that no path from the entry reaches, turns a
// jump to a return into the return, names a place by the first of its labels, sends a jump to a jump
// straight to its end, turns "if c goto L1; goto L2; L1:" into "if not c goto L2; L1:",
// removes a jump to the next instruction, and then the labels no jump names.
func jumps(p *pass) {
	f := p.f
	g := tac.Flow(f)
	reach := g.Reachable()
	removed := map[*tac.Instr]bool{}
	for _, b := range g.Blocks {
		if reach[b.Index] {
			continue
		}
		n := 0
		for _, in := range b.Code {
			removed[in] = true
			if in.Op != tac.Label {
				n++
			}
		}
		if n > 0 {
			p.note("removed the block %s, which no path reaches (%s)", b.Name(), plural(n, "instruction"))
		}
	}
	f.Code = without(f.Code, removed)

	// w[L] is the index of the first instruction after label L that is not a label, and first[L] the
	// first label of the run of labels L is in: two labels in a row name one place.
	w, first := map[string]int{}, map[string]string{}
	for i, in := range f.Code {
		if in.Op == tac.Label {
			j := i
			for j < len(f.Code) && f.Code[j].Op == tac.Label {
				j++
			}
			w[in.Label] = j
			k := i
			for k > 0 && f.Code[k-1].Op == tac.Label {
				k--
			}
			first[in.Label] = f.Code[k].Label
		}
	}
	for i, in := range f.Code {
		// goto L, where L is a return, becomes that return.
		if in.Op == tac.Goto {
			if j, ok := w[in.Label]; ok && j < len(f.Code) && f.Code[j].Op == tac.Return {
				before := in.String()
				ret := *f.Code[j]
				f.Code[i] = &ret
				p.note("%s  →  %s, the instruction at %s", before, &ret, in.Label)
				continue
			}
		}
		if !in.Jump() {
			continue
		}
		if l := first[in.Label]; l != in.Label {
			before := in.String()
			in.Label = l
			p.note("%s  →  %s, the same place", before, in)
		}
		for hops := 0; hops < 10; hops++ {
			j, ok := w[in.Label]
			if !ok || j >= len(f.Code) || f.Code[j].Op != tac.Goto || f.Code[j].Label == in.Label {
				break
			}
			before, via := in.String(), in.Label
			in.Label = f.Code[j].Label
			p.note("%s  →  %s, since %s jumps to %s", before, in, via, in.Label)
		}
	}

	// next reports whether label l is among the labels right after instruction i.
	next := func(i int, l string) bool {
		for j := i + 1; j < len(f.Code) && f.Code[j].Op == tac.Label; j++ {
			if f.Code[j].Label == l {
				return true
			}
		}
		return false
	}
	removed = map[*tac.Instr]bool{}
	for i, in := range f.Code {
		if in.Op == tac.If && i+1 < len(f.Code) && f.Code[i+1].Op == tac.Goto && next(i+1, in.Label) {
			before := in.String()
			in.Rel, in.Label = in.Rel.Negate(), f.Code[i+1].Label
			removed[f.Code[i+1]] = true
			p.note("%s; goto %s  →  %s", before, in.Label, in)
			continue
		}
		if in.Jump() && !removed[in] && next(i, in.Label) {
			removed[in] = true
			p.note("removed %s, a jump to the next instruction", in)
		}
	}
	f.Code = without(f.Code, removed)

	used := map[string]bool{}
	for _, in := range f.Code {
		if in.Jump() {
			used[in.Label] = true
		}
	}
	removed = map[*tac.Instr]bool{}
	for _, in := range f.Code {
		if in.Op == tac.Label && !used[in.Label] {
			removed[in] = true
		}
	}
	if len(removed) > 0 {
		p.note("removed %s no jump names", plural(len(removed), "label"))
	}
	f.Code = without(f.Code, removed)
}

func plural(n int, word string) string {
	if n == 1 {
		return "1 " + word
	}
	return fmt.Sprintf("%d %ss", n, word)
}
