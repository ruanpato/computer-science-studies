package tac

import (
	"strconv"

	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/annotated"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/symtab"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/types"
)

// Generate translates an annotated syntax tree without semantic errors into three-address code. The
// translation is direct, one node at a time, and leaves every improvement to the optimiser: a constant
// expression is computed by instructions, as written.
func Generate(prog *annotated.Node) *Program {
	p := &Program{}
	globals := map[*symtab.Symbol]*Global{}
	for _, d := range prog.Children {
		if d.Kind == annotated.Global {
			g := &Global{Name: d.Sym.Name, Sym: d.Sym, Value: d.Sym.Value}
			globals[d.Sym] = g
			p.Globals = append(p.Globals, g)
		}
	}
	for _, d := range prog.Children {
		if d.Kind == annotated.Function {
			p.Funcs = append(p.Funcs, generateFunc(d, globals))
		}
	}
	return p
}

type generator struct {
	f       *Func
	vars    map[*symtab.Symbol]*Var
	globals map[*symtab.Symbol]*Global
	names   map[string]int
}

func generateFunc(fn *annotated.Node, globals map[*symtab.Symbol]*Global) *Func {
	g := &generator{
		f:       &Func{Name: fn.Sym.Name, Sym: fn.Sym, Result: fn.Type},
		vars:    map[*symtab.Symbol]*Var{},
		globals: globals,
		names:   map[string]int{},
	}
	for _, p := range fn.Sym.Params {
		g.f.Params = append(g.f.Params, g.variable(p))
	}
	body := fn.Children[len(fn.Children)-1]
	g.stmt(body)
	if n := len(g.f.Code); n == 0 || !g.f.Code[n-1].Ends() {
		// The end of the body is reached only in a void function: the analysis checked that every
		// path of any other function returns. A return of 0 keeps the code well formed anyway.
		ret := &Instr{Op: Return, Pos: body.Pos}
		if fn.Type != types.Void {
			ret.HasValue, ret.A = true, C(0)
		}
		g.f.Emit(ret)
	}
	return g.f
}

// variable is the variable of a parameter or a local, made the first time it is needed. Two variables
// of one function with the same name, in different blocks, are told apart by a suffix: rooms, rooms.2.
func (g *generator) variable(sym *symtab.Symbol) *Var {
	if v, ok := g.vars[sym]; ok {
		return v
	}
	kind := Local
	if sym.Kind == symtab.Param {
		kind = Param
	}
	name := sym.Name
	g.names[name]++
	if n := g.names[name]; n > 1 {
		name += "." + strconv.Itoa(n)
	}
	v := &Var{ID: len(g.f.Vars), Kind: kind, Name: name, Sym: sym}
	g.f.Vars = append(g.f.Vars, v)
	g.vars[sym] = v
	return v
}

func (g *generator) emit(in *Instr) { g.f.Emit(in) }

func (g *generator) label(l string) { g.emit(&Instr{Op: Label, Label: l}) }

func (g *generator) stmt(n *annotated.Node) {
	switch n.Kind {
	case annotated.Block:
		for _, s := range n.Children {
			g.stmt(s)
		}
	case annotated.Local:
		v := g.variable(n.Sym)
		if len(n.Children) == 0 {
			g.emit(&Instr{Op: Copy, Dst: v, A: C(0), Pos: n.Pos})
		} else {
			g.into(v, n.Children[0])
		}
	case annotated.Assign:
		if n.Sym.Kind == symtab.Global {
			a := g.expr(n.Children[0])
			g.emit(&Instr{Op: Store, Global: g.globals[n.Sym], A: a, Pos: n.Pos})
		} else {
			g.into(g.variable(n.Sym), n.Children[0])
		}
	case annotated.Call:
		g.emit(g.callInstr(n, nil))
	case annotated.Return:
		ret := &Instr{Op: Return, Pos: n.Pos}
		if len(n.Children) > 0 {
			ret.HasValue, ret.A = true, g.expr(n.Children[0])
		}
		g.emit(ret)
	case annotated.If:
		end := g.f.NewLabel()
		if len(n.Children) == 3 {
			other := g.f.NewLabel()
			g.cond(n.Children[0], "", other)
			g.stmt(n.Children[1])
			if !g.ended() {
				g.emit(&Instr{Op: Goto, Label: end, Pos: n.Pos})
			}
			g.label(other)
			g.stmt(n.Children[2])
		} else {
			g.cond(n.Children[0], "", end)
			g.stmt(n.Children[1])
		}
		g.label(end)
	case annotated.While:
		top, end := g.f.NewLabel(), g.f.NewLabel()
		g.label(top)
		g.cond(n.Children[0], "", end)
		g.stmt(n.Children[1])
		g.emit(&Instr{Op: Goto, Label: top, Pos: n.Pos})
		g.label(end)
	default:
		panic("tac: no statement " + n.Kind.String())
	}
}

// ended reports whether the last instruction never goes on to the next one, so that a jump after it
// would never run.
func (g *generator) ended() bool {
	n := len(g.f.Code)
	return n > 0 && g.f.Code[n-1].Ends()
}

var ops = map[annotated.Kind]Op{annotated.Add: Add, annotated.Sub: Sub, annotated.Mul: Mul,
	annotated.Div: Div, annotated.Mod: Mod, annotated.Eq: Eq, annotated.Ne: Ne, annotated.Lt: Lt,
	annotated.Le: Le, annotated.Gt: Gt, annotated.Ge: Ge, annotated.Neg: Neg, annotated.Not: Not}

// into computes an expression straight into a variable, as x = a + b, instead of through a temporary.
func (g *generator) into(dst *Var, n *annotated.Node) {
	switch k := n.Kind; {
	case k == annotated.And || k == annotated.Or:
		g.logical(dst, n)
	case k.Binary():
		a := g.expr(n.Children[0])
		b := g.expr(n.Children[1])
		g.emit(&Instr{Op: ops[k], Dst: dst, A: a, B: b, Pos: n.Pos})
	case k.Unary():
		a := g.expr(n.Children[0])
		g.emit(&Instr{Op: ops[k], Dst: dst, A: a, Pos: n.Pos})
	case k == annotated.Call:
		g.emit(g.callInstr(n, dst))
	case k == annotated.Name && n.Sym.Kind == symtab.Global:
		g.emit(&Instr{Op: Load, Dst: dst, Global: g.globals[n.Sym], Pos: n.Pos})
	default:
		g.emit(&Instr{Op: Copy, Dst: dst, A: g.expr(n), Pos: n.Pos})
	}
}

// expr computes an expression and returns where its value is: a constant, a variable or a temporary.
func (g *generator) expr(n *annotated.Node) Operand {
	switch n.Kind {
	case annotated.Number, annotated.True, annotated.False:
		return C(n.Value)
	case annotated.Name:
		if n.Sym.Kind != symtab.Global {
			return V(g.variable(n.Sym))
		}
	}
	t := g.f.NewTemp()
	g.into(t, n)
	return V(t)
}

// logical computes && or || as a value, 1 or 0, with jumps, so that the right operand is not evaluated
// when the left one decides:
//
//	(cond, jumping to T or F)
//	T: dst = 1
//	   goto E
//	F: dst = 0
//	E:
func (g *generator) logical(dst *Var, n *annotated.Node) {
	yes, no, end := g.f.NewLabel(), g.f.NewLabel(), g.f.NewLabel()
	g.cond(n, "", no)
	g.label(yes)
	g.emit(&Instr{Op: Copy, Dst: dst, A: C(1), Pos: n.Pos})
	g.emit(&Instr{Op: Goto, Label: end, Pos: n.Pos})
	g.label(no)
	g.emit(&Instr{Op: Copy, Dst: dst, A: C(0), Pos: n.Pos})
	g.label(end)
}

// cond generates jumping code for a condition: control goes to the label yes when it holds and to no
// when it does not. An empty label means the next instruction, so at most one of the two jumps is
// written for a comparison. && and || jump past their right operand, and ! swaps the labels.
func (g *generator) cond(n *annotated.Node, yes, no string) {
	switch k := n.Kind; {
	case k == annotated.True || k == annotated.False:
		target := no
		if k == annotated.True {
			target = yes
		}
		if target != "" {
			g.emit(&Instr{Op: Goto, Label: target, Pos: n.Pos})
		}
	case k == annotated.And:
		skip := no
		if skip == "" {
			skip = g.f.NewLabel()
		}
		g.cond(n.Children[0], "", skip)
		g.cond(n.Children[1], yes, no)
		if no == "" {
			g.label(skip)
		}
	case k == annotated.Or:
		skip := yes
		if skip == "" {
			skip = g.f.NewLabel()
		}
		g.cond(n.Children[0], skip, "")
		g.cond(n.Children[1], yes, no)
		if yes == "" {
			g.label(skip)
		}
	case k == annotated.Not:
		g.cond(n.Children[0], no, yes)
	case k.Binary() && ops[k].Relation():
		a := g.expr(n.Children[0])
		b := g.expr(n.Children[1])
		g.branch(ops[k], a, b, yes, no, n)
	default:
		g.branch(Ne, g.expr(n), C(0), yes, no, n)
	}
}

func (g *generator) branch(rel Op, a, b Operand, yes, no string, n *annotated.Node) {
	switch {
	case yes != "" && no != "":
		g.emit(&Instr{Op: If, Rel: rel, A: a, B: b, Label: yes, Pos: n.Pos})
		g.emit(&Instr{Op: Goto, Label: no, Pos: n.Pos})
	case yes != "":
		g.emit(&Instr{Op: If, Rel: rel, A: a, B: b, Label: yes, Pos: n.Pos})
	case no != "":
		g.emit(&Instr{Op: If, Rel: rel.Negate(), A: a, B: b, Label: no, Pos: n.Pos})
	}
}

func (g *generator) callInstr(n *annotated.Node, dst *Var) *Instr {
	args := make([]Operand, len(n.Children))
	for i, c := range n.Children {
		args[i] = g.expr(c)
	}
	return &Instr{Op: Call, Dst: dst, Callee: n.Sym.Name, Builtin: n.Sym.Kind == symtab.Builtin,
		Args: args, Pos: n.Pos}
}
