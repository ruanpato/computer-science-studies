// Package tac is the three-address code of the Tatu compiler: the intermediate representation between
// the annotated syntax tree of the semantic analysis and the RISC-V assembly. Each instruction does one
// thing to at most three addresses, two operands and a result, and control flow is made of labels and
// jumps, so the optimiser and the back end see every value and every branch.
package tac

import (
	"fmt"
	"strconv"
	"strings"

	"github.com/ruanpato/computer-science-studies/compilers/front-end/parser"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/symtab"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/types"
)

// VarKind says where a variable of the code comes from.
type VarKind int

const (
	Temp  VarKind = iota // a value the generator made up: t1, t2, …
	Local                // a local variable of the source
	Param                // a parameter of the function
)

func (k VarKind) String() string { return [...]string{"temporary", "local", "parameter"}[k] }

// Var is a variable of one function: a temporary, a local or a parameter. The back end decides whether
// it lives in a register or in the stack frame. Globals are not variables of the code: they live in
// memory, and Load and Store move them.
type Var struct {
	ID   int // from 0, in the order the generator made the variables of the function
	Kind VarKind
	Name string         // t3 for a temporary; the name of the source, with .2 when a function has two
	Sym  *symtab.Symbol // the local or parameter of the symbol table; nil for a temporary
}

func (v *Var) String() string { return v.Name }

// Operand is a constant or a variable.
type Operand struct {
	Var   *Var  // nil for a constant
	Value int32 // the constant, when Var is nil
}

// C is a constant operand.
func C(v int32) Operand { return Operand{Value: v} }

// V is a variable operand.
func V(v *Var) Operand { return Operand{Var: v} }

// IsConst reports whether the operand is a constant.
func (o Operand) IsConst() bool { return o.Var == nil }

// Is reports whether the operand is the constant c.
func (o Operand) Is(c int32) bool { return o.Var == nil && o.Value == c }

func (o Operand) String() string {
	if o.Var != nil {
		return o.Var.Name
	}
	return strconv.Itoa(int(o.Value))
}

// Op is what an instruction does.
type Op int

const (
	Copy Op = iota // Dst = A
	Add            // Dst = A + B, and so on for the operators below
	Sub
	Mul
	Div
	Mod
	Eq // Dst = A == B, which is 1 or 0, and so on for the comparisons below
	Ne
	Lt
	Le
	Gt
	Ge
	Neg    // Dst = -A
	Not    // Dst = !A, for a bool: 1 when A is 0, else 0
	Load   // Dst = @Global
	Store  // @Global = A
	Label  // Label:
	Goto   // goto Label
	If     // if A Rel B goto Label
	Call   // Dst = call Callee(Args), or without Dst when the result is not used
	Return // return A, or return without a value when HasValue is false
)

var opSymbols = map[Op]string{Add: "+", Sub: "-", Mul: "*", Div: "/", Mod: "%", Eq: "==", Ne: "!=",
	Lt: "<", Le: "<=", Gt: ">", Ge: ">=", Neg: "-", Not: "!"}

var opNames = [...]string{"Copy", "Add", "Sub", "Mul", "Div", "Mod", "Eq", "Ne", "Lt", "Le", "Gt", "Ge",
	"Neg", "Not", "Load", "Store", "Label", "Goto", "If", "Call", "Return"}

func (o Op) String() string { return opNames[o] }

// Symbol is how an operator is written: "+" for Add.
func (o Op) Symbol() string { return opSymbols[o] }

// Binary reports whether the operation takes two operands and gives a value.
func (o Op) Binary() bool { return o >= Add && o <= Ge }

// Relation reports whether the operation is a comparison.
func (o Op) Relation() bool { return o >= Eq && o <= Ge }

// Commutative reports whether the operands of a binary operation can trade places.
func (o Op) Commutative() bool { return o == Add || o == Mul || o == Eq || o == Ne }

// Negate is the comparison that holds exactly when this one does not: Ge for Lt.
func (o Op) Negate() Op {
	return map[Op]Op{Eq: Ne, Ne: Eq, Lt: Ge, Ge: Lt, Gt: Le, Le: Gt}[o]
}

// Swap is the comparison that holds with the operands in the other order: Gt for Lt.
func (o Op) Swap() Op {
	return map[Op]Op{Eq: Eq, Ne: Ne, Lt: Gt, Gt: Lt, Le: Ge, Ge: Le}[o]
}

// Global is a global variable of the program, which lives in the data segment.
type Global struct {
	Name  string
	Sym   *symtab.Symbol
	Value int32 // its initial value
}

// Instr is one instruction of three-address code. Which fields mean something depends on Op; see the
// list of operations.
type Instr struct {
	Op       Op
	Dst      *Var
	A, B     Operand
	Rel      Op     // for If: the comparison, Eq … Ge
	Label    string // for Label, Goto and If
	Global   *Global
	Callee   string     // for Call: the name of the function, or print
	Builtin  bool       // for Call: the callee is the built-in print
	Args     []Operand  // for Call
	HasValue bool       // for Return: whether it returns A
	Pos      parser.Pos // the place in the source of the node that made the instruction
}

// Jump reports whether the instruction may jump: Goto and If.
func (in *Instr) Jump() bool { return in.Op == Goto || in.Op == If }

// Ends reports whether control never goes on to the next instruction: Goto and Return.
func (in *Instr) Ends() bool { return in.Op == Goto || in.Op == Return }

// Uses lists the variables the instruction reads, in order, each once per operand.
func (in *Instr) Uses() []*Var {
	var out []*Var
	add := func(o Operand) {
		if o.Var != nil {
			out = append(out, o.Var)
		}
	}
	switch {
	case in.Op == Copy || in.Op == Neg || in.Op == Not || in.Op == Store:
		add(in.A)
	case in.Op.Binary() || in.Op == If:
		add(in.A)
		add(in.B)
	case in.Op == Call:
		for _, a := range in.Args {
			add(a)
		}
	case in.Op == Return && in.HasValue:
		add(in.A)
	}
	return out
}

// Def is the variable the instruction writes, or nil.
func (in *Instr) Def() *Var { return in.Dst }

// Operands returns pointers to the operands the instruction reads, so that a pass can replace them.
func (in *Instr) Operands() []*Operand {
	switch {
	case in.Op == Copy || in.Op == Neg || in.Op == Not || in.Op == Store:
		return []*Operand{&in.A}
	case in.Op.Binary() || in.Op == If:
		return []*Operand{&in.A, &in.B}
	case in.Op == Call:
		out := make([]*Operand, len(in.Args))
		for i := range in.Args {
			out[i] = &in.Args[i]
		}
		return out
	case in.Op == Return && in.HasValue:
		return []*Operand{&in.A}
	}
	return nil
}

// MayTrap reports whether running the instruction may stop the program with a runtime error: a
// division or a remainder whose divisor is not a constant other than 0.
func (in *Instr) MayTrap() bool {
	return (in.Op == Div || in.Op == Mod) && (!in.B.IsConst() || in.B.Value == 0)
}

// Pure reports whether the instruction does nothing but compute its result, so that it can go when the
// result is never read.
func (in *Instr) Pure() bool {
	switch in.Op {
	case Copy, Neg, Not, Load:
		return true
	}
	return in.Op.Binary() && !in.MayTrap()
}

func (in *Instr) String() string {
	switch in.Op {
	case Copy:
		return fmt.Sprintf("%s = %s", in.Dst, in.A)
	case Neg, Not:
		return fmt.Sprintf("%s = %s%s", in.Dst, in.Op.Symbol(), in.A)
	case Load:
		return fmt.Sprintf("%s = @%s", in.Dst, in.Global.Name)
	case Store:
		return fmt.Sprintf("@%s = %s", in.Global.Name, in.A)
	case Label:
		return in.Label + ":"
	case Goto:
		return "goto " + in.Label
	case If:
		return fmt.Sprintf("if %s %s %s goto %s", in.A, in.Rel.Symbol(), in.B, in.Label)
	case Call:
		args := make([]string, len(in.Args))
		for i, a := range in.Args {
			args[i] = a.String()
		}
		call := "call " + in.Callee + "(" + strings.Join(args, ", ") + ")"
		if in.Dst != nil {
			return in.Dst.Name + " = " + call
		}
		return call
	case Return:
		if in.HasValue {
			return "return " + in.A.String()
		}
		return "return"
	}
	if in.Op.Binary() {
		return fmt.Sprintf("%s = %s %s %s", in.Dst, in.A, in.Op.Symbol(), in.B)
	}
	return "?" + in.Op.String()
}

// Func is the code of one function.
type Func struct {
	Name   string
	Sym    *symtab.Symbol
	Result types.Type
	Params []*Var // in order
	Vars   []*Var // every variable: the parameters, the locals and the temporaries
	Code   []*Instr
	temps  int
	labels int
}

// NewTemp makes a temporary.
func (f *Func) NewTemp() *Var {
	f.temps++
	v := &Var{ID: len(f.Vars), Kind: Temp, Name: "t" + strconv.Itoa(f.temps)}
	f.Vars = append(f.Vars, v)
	return v
}

// NewLabel makes a label of this function: L1, L2, …
func (f *Func) NewLabel() string {
	f.labels++
	return "L" + strconv.Itoa(f.labels)
}

// Emit adds an instruction at the end.
func (f *Func) Emit(in *Instr) { f.Code = append(f.Code, in) }

// Count is the number of instructions, labels left out.
func (f *Func) Count() int {
	n := 0
	for _, in := range f.Code {
		if in.Op != Label {
			n++
		}
	}
	return n
}

// Header is the first line of the function in a listing: its name, parameters and result.
func (f *Func) Header() string {
	params := make([]string, len(f.Params))
	for i, p := range f.Params {
		params[i] = p.Name
	}
	return fmt.Sprintf("function %s(%s): %s", f.Name, strings.Join(params, ", "), f.Result)
}

// String writes the function as a listing: the header, then one instruction per line, indented, with the
// labels flush left.
func (f *Func) String() string {
	var b strings.Builder
	b.WriteString(f.Header() + "\n")
	for _, in := range f.Code {
		if in.Op == Label {
			b.WriteString(in.String() + "\n")
		} else {
			b.WriteString("    " + in.String() + "\n")
		}
	}
	return b.String()
}

// Program is the three-address code of a program: its globals and its functions.
type Program struct {
	Globals []*Global
	Funcs   []*Func
}

// Func finds a function by name.
func (p *Program) Func(name string) *Func {
	for _, f := range p.Funcs {
		if f.Name == name {
			return f
		}
	}
	return nil
}

// Count is the number of instructions of every function.
func (p *Program) Count() int {
	n := 0
	for _, f := range p.Funcs {
		n += f.Count()
	}
	return n
}

// String writes the program: one line per global with its initial value, then each function.
func (p *Program) String() string {
	var b strings.Builder
	for _, g := range p.Globals {
		fmt.Fprintf(&b, "global @%s = %d\n", g.Name, g.Value)
	}
	for i, f := range p.Funcs {
		if i > 0 || len(p.Globals) > 0 {
			b.WriteString("\n")
		}
		b.WriteString(f.String())
	}
	return b.String()
}

// Clone copies the program, so that it can be optimised while the copy stays as it was. The variables
// are copied too, and the copy's instructions point to the copies.
func (p *Program) Clone() *Program {
	q := &Program{Globals: p.Globals}
	for _, f := range p.Funcs {
		g := &Func{Name: f.Name, Sym: f.Sym, Result: f.Result, temps: f.temps, labels: f.labels}
		vars := make(map[*Var]*Var, len(f.Vars))
		for _, v := range f.Vars {
			c := *v
			vars[v] = &c
			g.Vars = append(g.Vars, &c)
		}
		for _, v := range f.Params {
			g.Params = append(g.Params, vars[v])
		}
		op := func(o Operand) Operand {
			if o.Var != nil {
				o.Var = vars[o.Var]
			}
			return o
		}
		for _, in := range f.Code {
			c := *in
			if c.Dst != nil {
				c.Dst = vars[c.Dst]
			}
			c.A, c.B = op(c.A), op(c.B)
			if in.Args != nil {
				c.Args = make([]Operand, len(in.Args))
				for i, a := range in.Args {
					c.Args[i] = op(a)
				}
			}
			g.Code = append(g.Code, &c)
		}
		q.Funcs = append(q.Funcs, g)
	}
	return q
}
