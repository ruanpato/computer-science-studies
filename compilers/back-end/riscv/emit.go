// Package riscv generates RV32IM assembly from three-address code: instruction selection, register
// allocation by linear scan with spills to the stack, stack frames and the standard calling
// convention of RISC-V. The output assembles in RARS and uses only the base instructions, the M
// extension and the common pseudo-instructions (li, la, mv, j, ret, seqz, snez, beqz).
package riscv

import (
	"fmt"
	"slices"
	"strconv"
	"strings"

	"github.com/ruanpato/computer-science-studies/compilers/back-end/tac"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/types"
)

// Options change the code the back end writes.
type Options struct {
	Registers int  // how many of Allocatable to use, from 0 to all 14
	Comments  bool // write each instruction of three-address code as a comment above its assembly
}

// Line is one line of assembly: a label, an instruction or directive, or a comment alone.
type Line struct {
	Label   string
	Text    string // an instruction or a directive, such as "addi sp, sp, -16" or ".word 3"
	Comment string
}

// Instruction reports whether the line holds an instruction, not a label, directive or comment.
func (l Line) Instruction() bool { return l.Text != "" && !strings.HasPrefix(l.Text, ".") }

// Asm is a program in assembly.
type Asm struct {
	Lines  []Line
	Allocs []*Allocation // one per function, in the order of the code
	Frames map[string]Frame
}

// Frame is the layout of the stack frame of one function.
type Frame struct {
	Size    int      // bytes, a multiple of 16
	Saved   []string // the saved registers, at -12(s0), -16(s0), …, after ra at -4 and s0 at -8
	Spills  int      // words for spilled variables, below the saved registers
	OutArgs int      // words at the bottom of the frame for arguments past the eighth
}

// Instructions counts the instructions as written, a pseudo-instruction as one.
func (a *Asm) Instructions() int {
	n := 0
	for _, l := range a.Lines {
		if l.Instruction() {
			n++
		}
	}
	return n
}

func (a *Asm) String() string {
	var b strings.Builder
	for _, l := range a.Lines {
		switch {
		case l.Label != "":
			b.WriteString(l.Label + ":")
			if l.Comment != "" {
				b.WriteString("  # " + l.Comment)
			}
		case l.Text != "":
			text := "    " + l.Text
			if l.Comment != "" {
				text = fmt.Sprintf("%-32s # %s", text, l.Comment)
			}
			b.WriteString(text)
		case l.Comment != "":
			b.WriteString("    # " + l.Comment)
		}
		b.WriteString("\n")
	}
	return b.String()
}

// Symbols of the assembly. The names of the program get a prefix, so that a function called add or
// a global called sp cannot be taken for an instruction or a register: fn_ for a function and g_ for a
// global. The labels of a function end with its name: L3_dig, Lret_dig, Ldz1_dig.
func funcLabel(name string) string   { return "fn_" + name }
func globalLabel(name string) string { return "g_" + name }
func localLabel(fn, l string) string { return l + "_" + fn }

// Generate writes the assembly of a program.
func Generate(p *tac.Program, opt Options) (*Asm, error) {
	a := &Asm{Frames: map[string]Frame{}}
	var text []Line
	var messages []Line
	main := p.Func("main")
	if main == nil {
		return nil, fmt.Errorf("the program has no function main")
	}
	text = append(text,
		Line{Text: ".text"},
		Line{Comment: "Run main, then leave with its result as the exit status."},
		Line{Text: "jal ra, " + funcLabel("main")})
	if main.Result == types.Void {
		text = append(text, Line{Text: "li a0, 0", Comment: "main returns nothing: exit status 0"})
	}
	text = append(text,
		Line{Text: "li a7, 93", Comment: "exit, with the status in a0"},
		Line{Text: "ecall"})
	traps := 0
	for _, f := range p.Funcs {
		fg := &funcGen{f: f, opt: opt, traps: &traps}
		lines, msgs, err := fg.generate()
		if err != nil {
			return nil, err
		}
		a.Allocs = append(a.Allocs, fg.alloc)
		a.Frames[f.Name] = fg.frame
		text = append(text, Line{})
		text = append(text, lines...)
		messages = append(messages, msgs...)
	}
	if traps > 0 {
		text = append(text, Line{},
			Line{Label: "rt_error", Comment: "a runtime error: write the message at a1, a2 bytes long, and stop"},
			Line{Text: "li a0, 2", Comment: "standard error"},
			Line{Text: "li a7, 64", Comment: "write"},
			Line{Text: "ecall"},
			Line{Text: "li a0, 1", Comment: "exit status 1"},
			Line{Text: "li a7, 93"},
			Line{Text: "ecall"})
	}
	a.Lines = append(a.Lines, Line{Comment: "Compiled from Tatu by tatuc: RV32IM, for RARS."})
	if len(p.Globals) > 0 || len(messages) > 0 {
		a.Lines = append(a.Lines, Line{Text: ".data"})
		for _, g := range p.Globals {
			a.Lines = append(a.Lines, Line{Label: globalLabel(g.Name)}, Line{Text: ".word " + strconv.Itoa(int(g.Value))})
		}
		a.Lines = append(a.Lines, messages...)
		a.Lines = append(a.Lines, Line{})
	}
	a.Lines = append(a.Lines, text...)
	return a, nil
}

type funcGen struct {
	f     *tac.Func
	opt   Options
	alloc *Allocation
	frame Frame
	out   []Line
	pads  []Line // the code that each division check jumps to
	msgs  []Line
	traps *int
}

func (g *funcGen) emit(text string, comment ...string) {
	l := Line{Text: text}
	if len(comment) > 0 {
		l.Comment = comment[0]
	}
	g.out = append(g.out, l)
}

func fits12(v int64) bool { return v >= -2048 && v <= 2047 }

func (g *funcGen) generate() ([]Line, []Line, error) {
	f := g.f
	g.alloc = Allocate(f, g.opt.Registers)
	outArgs := 0
	for _, in := range f.Code {
		if in.Op == tac.Call && !in.Builtin {
			outArgs = max(outArgs, len(in.Args)-8)
		}
	}
	fr := Frame{Saved: g.alloc.Saved, OutArgs: outArgs}
	// The parameters past the eighth arrive on the stack, above the frame: one that is spilled stays
	// where the caller put it.
	next := -12 - 4*len(fr.Saved)
	for _, iv := range g.alloc.Intervals {
		if !iv.Spilled() {
			continue
		}
		if i := slices.Index(f.Params, iv.Var); i >= 8 {
			iv.Offset = 4 * (i - 8)
			continue
		}
		fr.Spills++
		iv.Offset = next
		next -= 4
	}
	fr.Size = (8 + 4*len(fr.Saved) + 4*fr.Spills + 4*fr.OutArgs + 15) / 16 * 16
	if fr.Size > 2032 {
		return nil, nil, fmt.Errorf("the frame of %s needs %d bytes; this back end handles frames of up to 2032", f.Name, fr.Size)
	}
	g.frame = fr
	F := fr.Size

	g.out = append(g.out, Line{Label: funcLabel(f.Name), Comment: g.f.Header()})
	g.describeFrame()
	g.emit(fmt.Sprintf("addi sp, sp, -%d", F), "prologue: make the frame")
	g.emit(fmt.Sprintf("sw ra, %d(sp)", F-4))
	g.emit(fmt.Sprintf("sw s0, %d(sp)", F-8))
	g.emit(fmt.Sprintf("addi s0, sp, %d", F), "s0 points to the top of the frame")
	for i, r := range fr.Saved {
		g.emit(fmt.Sprintf("sw %s, %d(s0)", r, -12-4*i))
	}
	for i, p := range f.Params {
		iv, ok := g.alloc.ByVar[p]
		if !ok || iv.Start >= 0 { // never read, or written before it is read: its argument is not needed
			continue
		}
		switch {
		case i < 8 && iv.Spilled():
			g.emit(fmt.Sprintf("sw a%d, %d(s0)", i, iv.Offset), "parameter "+p.Name)
		case i < 8:
			g.emit(fmt.Sprintf("mv %s, a%d", iv.Reg, i), "parameter "+p.Name)
		case !iv.Spilled():
			g.emit(fmt.Sprintf("lw %s, %d(s0)", iv.Reg, iv.Offset), "parameter "+p.Name+", from the stack")
		}
	}
	for i, in := range f.Code {
		if in.Op == tac.Label {
			g.out = append(g.out, Line{Label: localLabel(f.Name, in.Label)})
			continue
		}
		if g.opt.Comments {
			g.out = append(g.out, Line{Comment: in.String()})
		}
		g.instr(in, i == len(f.Code)-1)
	}
	g.out = append(g.out, Line{Label: localLabel(f.Name, "Lret"), Comment: "epilogue"})
	for i, r := range fr.Saved {
		g.emit(fmt.Sprintf("lw %s, %d(s0)", r, -12-4*i))
	}
	g.emit(fmt.Sprintf("lw ra, %d(sp)", F-4))
	g.emit(fmt.Sprintf("lw s0, %d(sp)", F-8))
	g.emit(fmt.Sprintf("addi sp, sp, %d", F))
	g.emit("ret")
	g.out = append(g.out, g.pads...)
	return g.out, g.msgs, nil
}

func (g *funcGen) describeFrame() {
	fr := g.frame
	parts := []string{fmt.Sprintf("frame %d bytes: ra -4(s0), s0 -8(s0)", fr.Size)}
	for i, r := range fr.Saved {
		parts = append(parts, fmt.Sprintf("%s %d(s0)", r, -12-4*i))
	}
	if fr.OutArgs > 0 {
		parts = append(parts, fmt.Sprintf("arguments at 0(sp): %d", fr.OutArgs))
	}
	g.out = append(g.out, Line{Comment: strings.Join(parts, ", ")})
	var places []string
	for _, iv := range g.alloc.Intervals {
		places = append(places, iv.Var.Name+" "+iv.Place())
	}
	if len(places) > 0 {
		g.out = append(g.out, Line{Comment: "variables: " + strings.Join(places, ", ")})
	}
}

// read makes an operand available in a register and returns the register: x0 for the constant 0, li
// into scratch for any other constant, the register of a variable, or a load into scratch for a
// spilled one.
func (g *funcGen) read(o tac.Operand, scratch string) string {
	if o.IsConst() {
		if o.Value == 0 {
			return "zero"
		}
		g.emit(fmt.Sprintf("li %s, %d", scratch, o.Value))
		return scratch
	}
	iv := g.alloc.ByVar[o.Var]
	if iv.Spilled() {
		g.emit(fmt.Sprintf("lw %s, %d(s0)", scratch, iv.Offset), "reload "+o.Var.Name)
		return scratch
	}
	return iv.Reg
}

// into loads an operand into a given register.
func (g *funcGen) into(reg string, o tac.Operand) {
	if o.IsConst() {
		g.emit(fmt.Sprintf("li %s, %d", reg, o.Value))
		return
	}
	iv := g.alloc.ByVar[o.Var]
	if iv.Spilled() {
		g.emit(fmt.Sprintf("lw %s, %d(s0)", reg, iv.Offset), "reload "+o.Var.Name)
	} else if iv.Reg != reg {
		g.emit(fmt.Sprintf("mv %s, %s", reg, iv.Reg))
	}
}

// target returns the register a result goes to, and a function to call after it is written: for a
// spilled variable the result goes to t5 and is then stored in the frame.
func (g *funcGen) target(v *tac.Var) (string, func()) {
	iv := g.alloc.ByVar[v]
	if iv.Spilled() {
		return "t5", func() { g.emit(fmt.Sprintf("sw t5, %d(s0)", iv.Offset), "spill "+v.Name) }
	}
	return iv.Reg, func() {}
}

var branches = map[tac.Op]string{tac.Eq: "beq", tac.Ne: "bne", tac.Lt: "blt", tac.Ge: "bge"}

func (g *funcGen) instr(in *tac.Instr, last bool) {
	f := g.f
	switch in.Op {
	case tac.Copy:
		r, done := g.target(in.Dst)
		g.into(r, in.A)
		done()
	case tac.Neg, tac.Not:
		a := g.read(in.A, "t3")
		r, done := g.target(in.Dst)
		if in.Op == tac.Neg {
			g.emit(fmt.Sprintf("sub %s, zero, %s", r, a))
		} else {
			g.emit(fmt.Sprintf("seqz %s, %s", r, a))
		}
		done()
	case tac.Load:
		r, done := g.target(in.Dst)
		g.emit("la t6, " + globalLabel(in.Global.Name))
		g.emit(fmt.Sprintf("lw %s, 0(t6)", r))
		done()
	case tac.Store:
		a := g.read(in.A, "t3")
		g.emit("la t6, " + globalLabel(in.Global.Name))
		g.emit(fmt.Sprintf("sw %s, 0(t6)", a))
	case tac.Goto:
		g.emit("j " + localLabel(f.Name, in.Label))
	case tac.If:
		a := g.read(in.A, "t3")
		b := g.read(in.B, "t4")
		rel := in.Rel
		if rel == tac.Gt || rel == tac.Le {
			a, b, rel = b, a, rel.Swap()
		}
		g.emit(fmt.Sprintf("%s %s, %s, %s", branches[rel], a, b, localLabel(f.Name, in.Label)))
	case tac.Call:
		g.call(in)
	case tac.Return:
		if in.HasValue {
			g.into("a0", in.A)
		}
		if !last {
			g.emit("j " + localLabel(f.Name, "Lret"))
		}
	default:
		g.binary(in)
	}
}

func (g *funcGen) binary(in *tac.Instr) {
	a := g.read(in.A, "t3")
	b, imm := "", int64(0)
	immediate := in.B.IsConst()
	if immediate {
		imm = int64(in.B.Value)
	}
	operand := func() string {
		if b == "" {
			b = g.read(in.B, "t4")
		}
		return b
	}
	switch in.Op {
	case tac.Div, tac.Mod:
		if !immediate || imm == 0 {
			g.divisionCheck(in, operand())
		}
		operand()
	case tac.Add, tac.Lt, tac.Ge:
		if !immediate || !fits12(imm) {
			operand()
		}
	case tac.Sub, tac.Eq, tac.Ne:
		if !immediate || !fits12(-imm) {
			operand()
		}
	default:
		operand()
	}
	r, done := g.target(in.Dst)
	ops := map[tac.Op]string{tac.Add: "add", tac.Sub: "sub", tac.Mul: "mul", tac.Div: "div", tac.Mod: "rem"}
	switch in.Op {
	case tac.Add:
		if b == "" {
			g.emit(fmt.Sprintf("addi %s, %s, %d", r, a, imm))
		} else {
			g.emit(fmt.Sprintf("add %s, %s, %s", r, a, b))
		}
	case tac.Sub:
		if b == "" {
			g.emit(fmt.Sprintf("addi %s, %s, %d", r, a, -imm))
		} else {
			g.emit(fmt.Sprintf("sub %s, %s, %s", r, a, b))
		}
	case tac.Mul, tac.Div, tac.Mod:
		g.emit(fmt.Sprintf("%s %s, %s, %s", ops[in.Op], r, a, b))
	case tac.Lt, tac.Ge:
		if b == "" {
			g.emit(fmt.Sprintf("slti %s, %s, %d", r, a, imm))
		} else {
			g.emit(fmt.Sprintf("slt %s, %s, %s", r, a, b))
		}
		if in.Op == tac.Ge {
			g.emit(fmt.Sprintf("xori %s, %s, 1", r, r))
		}
	case tac.Gt, tac.Le:
		g.emit(fmt.Sprintf("slt %s, %s, %s", r, b, a))
		if in.Op == tac.Le {
			g.emit(fmt.Sprintf("xori %s, %s, 1", r, r))
		}
	case tac.Eq, tac.Ne:
		set := map[tac.Op]string{tac.Eq: "seqz", tac.Ne: "snez"}[in.Op]
		switch {
		case b == "" && imm == 0:
			g.emit(fmt.Sprintf("%s %s, %s", set, r, a))
		case b == "":
			g.emit(fmt.Sprintf("addi %s, %s, %d", r, a, -imm))
			g.emit(fmt.Sprintf("%s %s, %s", set, r, r))
		default:
			g.emit(fmt.Sprintf("xor %s, %s, %s", r, a, b))
			g.emit(fmt.Sprintf("%s %s, %s", set, r, r))
		}
	}
	done()
}

// divisionCheck jumps to a message when the divisor is 0: RISC-V divides by zero without a trap, and
// Tatu stops the program with a runtime error, as the interpreter of the semantic analysis does.
func (g *funcGen) divisionCheck(in *tac.Instr, divisor string) {
	*g.traps++
	n := strconv.Itoa(*g.traps)
	pad := localLabel(g.f.Name, "Ldz"+n)
	msgLabel := "rt_message" + n
	text := in.Pos.String() + ": runtime error: division by zero"
	g.emit(fmt.Sprintf("beqz %s, %s", divisor, pad), "division by zero?")
	g.msgs = append(g.msgs, Line{Label: msgLabel}, Line{Text: fmt.Sprintf(".string %q", text+"\n")})
	g.pads = append(g.pads,
		Line{Label: pad},
		Line{Text: "la a1, " + msgLabel},
		Line{Text: fmt.Sprintf("li a2, %d", len(text)+1)},
		Line{Text: "j rt_error"})
}

func (g *funcGen) call(in *tac.Instr) {
	if in.Builtin {
		for i, arg := range in.Args {
			if i > 0 {
				g.emit("li a0, 32", "a space")
				g.emit("li a7, 11", "print a character")
				g.emit("ecall")
			}
			g.into("a0", arg)
			g.emit("li a7, 1", "print an int")
			g.emit("ecall")
		}
		g.emit("li a0, 10", "a new line")
		g.emit("li a7, 11")
		g.emit("ecall")
		return
	}
	for i, arg := range in.Args {
		if i < 8 {
			g.into("a"+strconv.Itoa(i), arg)
		} else {
			r := g.read(arg, "t3")
			g.emit(fmt.Sprintf("sw %s, %d(sp)", r, 4*(i-8)), fmt.Sprintf("argument %d, on the stack", i+1))
		}
	}
	g.emit("jal ra, " + funcLabel(in.Callee))
	if in.Dst != nil {
		r, done := g.target(in.Dst)
		g.emit(fmt.Sprintf("mv %s, a0", r))
		done()
	}
}
