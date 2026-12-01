package riscv_test

import (
	"fmt"
	"slices"
	"strings"
	"testing"

	"github.com/ruanpato/computer-science-studies/compilers/back-end/compiler"
	"github.com/ruanpato/computer-science-studies/compilers/back-end/internal/randprog"
	"github.com/ruanpato/computer-science-studies/compilers/back-end/opt"
	"github.com/ruanpato/computer-science-studies/compilers/back-end/riscv"
	"github.com/ruanpato/computer-science-studies/compilers/back-end/tac"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/sema"
)

func code(t *testing.T, src string, passes []opt.Pass) *tac.Program {
	t.Helper()
	s, err := sema.Analyse(src, sema.Options{})
	if err != nil {
		t.Fatalf("%v\n%s", err, src)
	}
	p := tac.Generate(s.Tree)
	opt.Optimise(p, passes)
	return p
}

// Linear scan on a small function, worked out by hand. The code is
//
//	0  c = a + b      a and b arrive at entry; a is read for the last time at 1, b at 2
//	1  d = c * a
//	2  t1 = d - b
//	3  return t1
//
// With t0 and t1 only: a gets t0 and b t1. At 0, c needs a register and none is free; b lives the
// longest, so b is spilled and c takes t1. At 1, a and c have ended and d takes t0; at 2, d has ended
// and t1 takes t0.
func TestLinearScanByHand(t *testing.T) {
	p := code(t, "int f(int a, int b) { int c = a + b; int d = c * a; return d - b; } void main() { }", nil)
	a := riscv.Allocate(p.Func("f"), 2)
	got := map[string]string{}
	for _, iv := range a.Intervals {
		got[iv.Var.Name] = fmt.Sprintf("%d–%d %s", iv.Start, iv.End, iv.Place())
	}
	want := map[string]string{"a": "-1–2 t0", "b": "-1–4 -1(s0)", "c": "1–2 t1", "d": "3–4 t0", "t1": "5–6 t0"}
	for name, w := range want {
		if strings.HasSuffix(w, "(s0)") {
			if !strings.HasSuffix(got[name], "(s0)") || !strings.HasPrefix(got[name], strings.Fields(w)[0]) {
				t.Errorf("%s: %s, want %s spilled", name, got[name], strings.Fields(w)[0])
			}
		} else if got[name] != w {
			t.Errorf("%s: %s, want %s", name, got[name], w)
		}
	}
}

// A variable live across a call takes a saved register; one that is not tries t0–t2 first; with no
// saved register to give, a variable live across a call is spilled.
func TestCallsNeedSavedRegisters(t *testing.T) {
	p := code(t, "int f(int n) { return n; } int g(int x) { int y = f(x); return x + y; } void main() { }", opt.All)
	for _, tc := range []struct {
		registers int
		want      string
	}{{14, "s1"}, {3, ""}} {
		a := riscv.Allocate(p.Func("g"), tc.registers)
		x := a.ByVar[p.Func("g").Params[0]]
		if !x.Crosses || x.Reg != tc.want {
			t.Errorf("%d registers: x crosses %v and lives in %s, want %q", tc.registers, x.Crosses, x.Place(), tc.want)
		}
	}
	f := riscv.Allocate(p.Func("f"), 14)
	if n := f.ByVar[p.Func("f").Params[0]]; n.Reg != "t0" {
		t.Errorf("n lives in %s, want t0", n.Place())
	}
}

// A property of every allocation, on the samples and on random programs, with every number of
// registers: two variables live at once never share a register, a variable live across a call is in a
// saved register or in the frame, only the allowed registers are used, and every saved register used
// is saved by the prologue.
func TestAllocationsAreSound(t *testing.T) {
	var programs []string
	for seed := range uint64(80) {
		programs = append(programs, randprog.Program(seed, randprog.Options{Functions: 3}))
	}
	for i, src := range programs {
		for _, passes := range [][]opt.Pass{nil, opt.All} {
			p := code(t, src, passes)
			for _, n := range []int{0, 1, 2, 3, 5, 14} {
				for _, f := range p.Funcs {
					a := riscv.Allocate(f, n)
					if msg := sound(a, riscv.Allocatable[:n]); msg != "" {
						t.Fatalf("program %d, %d registers, %s: %s\n%s", i, n, f.Name, msg, f)
					}
				}
			}
		}
	}
}

func sound(a *riscv.Allocation, pool []string) string {
	for i, x := range a.Intervals {
		if x.Spilled() {
			continue
		}
		if !slices.Contains(pool, x.Reg) {
			return fmt.Sprintf("%s got %s, which is not allowed", x.Var, x.Reg)
		}
		if x.Crosses && !strings.HasPrefix(x.Reg, "s") {
			return fmt.Sprintf("%s lives across a call in %s", x.Var, x.Reg)
		}
		if strings.HasPrefix(x.Reg, "s") && !slices.Contains(a.Saved, x.Reg) {
			return fmt.Sprintf("%s is not saved", x.Reg)
		}
		for _, y := range a.Intervals[i+1:] {
			if !y.Spilled() && y.Reg == x.Reg && x.Start <= y.End && y.Start <= x.End {
				return fmt.Sprintf("%s (%d–%d) and %s (%d–%d) share %s", x.Var, x.Start, x.End, y.Var, y.Start, y.End, x.Reg)
			}
		}
	}
	return ""
}

func asm(t *testing.T, src string, o compiler.Options) string {
	t.Helper()
	r, err := compiler.Compile(src, o)
	if err != nil {
		t.Fatal(err)
	}
	return plain(r.Asm.String())
}

// plain drops the comments and the indentation of the assembly, one instruction or label per line.
func plain(text string) string {
	var lines []string
	for _, l := range strings.Split(text, "\n") {
		if i := strings.IndexByte(l, '#'); i >= 0 {
			l = l[:i]
		}
		if l = strings.TrimSpace(l); l != "" {
			lines = append(lines, l)
		}
	}
	return strings.Join(lines, "\n")
}

// The instructions chosen for each operation: immediates where they fit, set-less-than for the
// comparisons, branches with their operands swapped for > and <=, a check before a division by a
// variable and none before a division by a constant.
func TestInstructionSelection(t *testing.T) {
	o := compiler.Default()
	o.Comments = false
	cases := []struct{ expr, want string }{
		{"x + 5", "addi t0, t0, 5"},
		{"x - 5", "addi t0, t0, -5"},
		{"x + 5000", "li t4, 5000\nadd t0, t0, t4"},
		{"x * y", "mul t0, t0, t1"},
		{"x / y", "beqz t1, Ldz1_f\ndiv t0, t0, t1"},
		{"x % 4", "li t4, 4\nrem t0, t0, t4"},
		{"-x", "sub t0, zero, t0"},
	}
	for _, c := range cases {
		src := fmt.Sprintf("int f(int x, int y) { return %s; } void main() { }", c.expr)
		got := asm(t, src, o)
		if !strings.Contains(got, c.want) {
			t.Errorf("%s: no %q in\n%s", c.expr, c.want, got)
		}
	}
	bools := []struct{ expr, want string }{
		{"x < 5", "slti t0, t0, 5"},
		{"x >= 5", "slti t0, t0, 5\nxori t0, t0, 1"},
		{"x > y", "slt t0, t1, t0"},
		{"x <= y", "slt t0, t1, t0\nxori t0, t0, 1"},
		{"x == 0", "seqz t0, t0"},
		{"x != 3", "addi t0, t0, -3\nsnez t0, t0"},
		{"x == y", "xor t0, t0, t1\nseqz t0, t0"},
	}
	for _, c := range bools {
		src := fmt.Sprintf("bool f(int x, int y) { return %s; } void main() { }", c.expr)
		if got := asm(t, src, o); !strings.Contains(got, c.want) {
			t.Errorf("%s: no %q in\n%s", c.expr, c.want, got)
		}
	}
	branches := []struct{ cond, want string }{
		{"x < y", "bge t0, t1, L1_f"},
		{"x > y", "bge t1, t0, L1_f"},
		{"x <= y", "blt t1, t0, L1_f"},
		{"x == 0", "bne t0, zero, L1_f"},
	}
	for _, c := range branches {
		src := fmt.Sprintf("void f(int x, int y) { if (%s) { print(1); } } void main() { }", c.cond)
		if got := asm(t, src, o); !strings.Contains(got, c.want) {
			t.Errorf("if (%s): no %q in\n%s", c.cond, c.want, got)
		}
	}
	if got := asm(t, "int f(int x) { return x / 4; } void main() { }", o); strings.Contains(got, "beqz") {
		t.Errorf("a division by 4 is checked:\n%s", got)
	}
}

// The calling convention and the frame: arguments in a0–a7 and past the eighth on the stack, the
// result in a0, ra and s0 saved at the top of a frame of a multiple of 16 bytes, the saved registers
// below them, restored before ret.
func TestCallingConvention(t *testing.T) {
	src := `int nine(int a, int b, int c, int d, int e, int f, int g, int h, int i) { return a + i; }
int keep(int x) { int y = nine(x, 2, 3, 4, 5, 6, 7, 8, 9); return x + y; }
void main() { print(keep(1)); }`
	o := compiler.Default()
	r, err := compiler.Compile(src, o)
	if err != nil {
		t.Fatal(err)
	}
	text := plain(r.Asm.String())
	for _, want := range []string{
		"li a1, 2",        // the second argument
		"li a7, 8",        // the eighth
		"li t3, 9",        // the ninth, through a scratch register
		"sw t3, 0(sp)",    // on the stack
		"lw t1, 0(s0)",    // where nine finds it
		"jal ra, fn_nine", // the call
		"mv s1, a0",       // x comes in a0 and lives across the call in s1
		"sw s1, -12(s0)",  // saved by keep
		"lw s1, -12(s0)",  // and restored
		"addi s0, sp, 16", // s0 is the top of the frame of keep: ra, s0, s1 and one argument
		"addi sp, sp, 16",
	} {
		if !strings.Contains(text, want) {
			t.Errorf("no %q in\n%s", want, text)
		}
	}
	for name, fr := range r.Asm.Frames {
		if fr.Size%16 != 0 || fr.Size < 8+4*len(fr.Saved)+4*fr.Spills+4*fr.OutArgs {
			t.Errorf("%s: frame of %d bytes for %+v", name, fr.Size, fr)
		}
	}
	if fr := r.Asm.Frames["keep"]; fr.OutArgs != 1 || len(fr.Saved) == 0 {
		t.Errorf("keep: %+v", fr)
	}
}

// The labels of the program cannot clash with instructions, registers or one another: a function
// called add and a global called sp are fine.
func TestNames(t *testing.T) {
	src := "int sp = 3; int add(int ra) { return ra + sp; } void main() { print(add(1)); }"
	text := asm(t, src, compiler.Default())
	for _, want := range []string{"fn_add:", "g_sp:", "jal ra, fn_add", "la t6, g_sp"} {
		if !strings.Contains(text, want) {
			t.Errorf("no %q in\n%s", want, text)
		}
	}
}

// A frame too large for the immediates of the prologue is an error, not wrong code.
func TestFrameLimit(t *testing.T) {
	var b strings.Builder
	b.WriteString("int f(int x) {\n")
	for i := range 600 {
		fmt.Fprintf(&b, "    int v%d = x + %d;\n", i, i)
	}
	b.WriteString("    return x")
	for i := range 600 {
		fmt.Fprintf(&b, " + v%d", i)
	}
	b.WriteString(";\n}\nvoid main() { }\n")
	o := compiler.Default()
	o.Passes, o.Registers = nil, 0
	if _, err := compiler.Compile(b.String(), o); err == nil || !strings.Contains(err.Error(), "frames of up to 2032") {
		t.Errorf("got %v", err)
	}
}
