package tac_test

import (
	"io/fs"
	"strings"
	"testing"

	"github.com/ruanpato/computer-science-studies/compilers/back-end/examples"
	"github.com/ruanpato/computer-science-studies/compilers/back-end/tac"
	frontexamples "github.com/ruanpato/computer-science-studies/compilers/front-end/examples"
	semaexamples "github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/examples"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/interp"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/sema"
)

func generate(t *testing.T, src string) *tac.Program {
	t.Helper()
	s, err := sema.Analyse(src, sema.Options{})
	if err != nil {
		t.Fatalf("%v\n%s", err, src)
	}
	return tac.Generate(s.Tree)
}

func listing(lines ...string) string { return strings.Join(lines, "\n") + "\n" }

// The code each construct generates, worked out by hand from the translation in gen.go.
func TestGenerate(t *testing.T) {
	cases := []struct {
		name, src, want string
	}{
		{
			"operators get temporaries, the last one goes straight to the variable",
			"int main() { int rooms = 2 + 3 * 4; return rooms; }",
			listing("function main(): int", "    t1 = 3 * 4", "    rooms = 2 + t1", "    return rooms"),
		},
		{
			"globals are loaded and stored; a local without a value starts at 0",
			"int g = 5; void main() { int x; g = g + x; print(g, x); }",
			listing("global @g = 5", "", "function main(): void", "    x = 0", "    t2 = @g", "    t1 = t2 + x",
				"    @g = t1", "    t3 = @g", "    call print(t3, x)", "    return"),
		},
		{
			"&& and || as a value: jumping code that ends in 1 or 0",
			"bool f(int a, int b) { return a < b && b < 10 || a == 0; } void main() { }",
			listing("function f(a, b): bool", "    if a >= b goto L5", "    if b < 10 goto L4", "L5:",
				"    if a != 0 goto L2", "L4:", "L1:", "    t1 = 1", "    goto L3", "L2:", "    t1 = 0", "L3:",
				"    return t1", "", "function main(): void", "    return"),
		},
		{
			"a loop tests at the top; ! swaps the targets; else if nests",
			"void main() { int i = 0; while (i < 3 && !(i == 1)) { i = i + 1; } if (i > 0) { print(i); } else if (i < 0) { print(0); } else { print(1); } }",
			listing("function main(): void", "    i = 0", "L1:", "    if i >= 3 goto L2", "    if i == 1 goto L2",
				"    i = i + 1", "    goto L1", "L2:", "    if i <= 0 goto L4", "    call print(i)", "    goto L3",
				"L4:", "    if i >= 0 goto L6", "    call print(0)", "    goto L5", "L6:", "    call print(1)", "L5:",
				"L3:", "    return"),
		},
		{
			"two locals of one name in two blocks are two variables",
			"void main() { { int a = 1; print(a); } { int a = 2; print(-a); } }",
			listing("function main(): void", "    a = 1", "    call print(a)", "    a.2 = 2", "    t1 = -a.2",
				"    call print(t1)", "    return"),
		},
		{
			"a call as a statement drops its result; a bool condition is compared with 0",
			"bool tired(int h) { return h > 8; } void main() { tired(3); if (tired(9)) { print(1); } }",
			listing("function tired(h): bool", "    t1 = h > 8", "    return t1", "", "function main(): void",
				"    call tired(3)", "    t1 = call tired(9)", "    if t1 == 0 goto L1", "    call print(1)", "L1:",
				"    return"),
		},
		{
			"while (true) needs no test, and the end of an int function is never reached",
			"int f(int n) { while (true) { if (n > 3) { return n; } n = n + 1; } } void main() { print(f(0)); }",
			listing("function f(n): int", "L1:", "    if n <= 3 goto L3", "    return n", "L3:", "    n = n + 1",
				"    goto L1", "L2:", "    return 0", "", "function main(): void", "    t1 = call f(0)",
				"    call print(t1)", "    return"),
		},
	}
	for _, c := range cases {
		t.Run(c.name, func(t *testing.T) {
			if got := generate(t, c.src).String(); got != c.want {
				t.Errorf("got\n%s\nwant\n%s", got, c.want)
			}
		})
	}
}

// The basic blocks of a loop, their edges and the live variables, worked out by hand: s and i are live
// around the loop, and only s after it.
func TestFlowAndLiveness(t *testing.T) {
	p := generate(t, "void main() { int i = 0; int s = 0; while (i < 3) { s = s + i; i = i + 1; } print(s); }")
	g := tac.Flow(p.Funcs[0])
	g.Liveness()
	want := listing(
		"B0  from —  to L1", "  live in:  —", "    i = 0", "    s = 0", "  live out: i s",
		"L1  from B0, B2  to L2, B2", "  live in:  i s", "    if i >= 3 goto L2", "  live out: i s",
		"B2  from L1  to L1", "  live in:  i s", "    s = s + i", "    i = i + 1", "    goto L1", "  live out: i s",
		"L2  from L1  to —", "  live in:  s", "    call print(s)", "    return", "  live out: —")
	if got := g.String(); got != want {
		t.Errorf("got\n%s\nwant\n%s", got, want)
	}
	after := g.LiveAfter()
	// After "s = s + i" (index 5 of the code, labels counted) both are live; after the print, nothing.
	code := p.Funcs[0].Code
	for i, in := range code {
		names := strings.Join(g.Names(after[i]), " ")
		switch in.String() {
		case "s = s + i":
			if names != "i s" {
				t.Errorf("after %s: %q", in, names)
			}
		case "call print(s)", "return":
			if names != "" {
				t.Errorf("after %s: %q", in, names)
			}
		}
	}
	if dot := g.Dot(); !strings.Contains(dot, "b1 -> b3 [style=dashed]") && !strings.Contains(dot, "b1 -> b2 [style=dashed]") {
		t.Errorf("the fall-through edge of the branch is not dashed:\n%s", dot)
	}
}

func samples(t *testing.T) map[string]string {
	t.Helper()
	out := map[string]string{}
	for prefix, files := range map[string]fs.FS{"back-end": examples.Files, "semantic-analysis": semaexamples.Files,
		"front-end": frontexamples.Files} {
		names, _ := fs.Glob(files, "*.tatu")
		for _, n := range names {
			data, _ := fs.ReadFile(files, n)
			if _, err := sema.Analyse(string(data), sema.Options{}); err == nil {
				out[prefix+"/"+n] = string(data)
			}
		}
	}
	if len(out) < 8 {
		t.Fatalf("only %d sample programs", len(out))
	}
	return out
}

// Running the generated code prints what the interpreter of the semantic analysis prints, and stops at
// the same division by zero.
func TestRunMatchesTheInterpreter(t *testing.T) {
	for name, src := range samples(t) {
		s, _ := sema.Analyse(src, sema.Options{})
		var want, got strings.Builder
		wantRes, wantErr := interp.Run(s.Tree, &want, interp.Options{})
		gotRes, gotErr := tac.Run(tac.Generate(s.Tree), &got, tac.RunOptions{})
		if want.String() != got.String() {
			t.Errorf("%s printed\n%s\ninstead of\n%s", name, got.String(), want.String())
		}
		if (wantErr == nil) != (gotErr == nil) || wantErr != nil && wantErr.Error() != gotErr.Error() {
			t.Errorf("%s: error %v instead of %v", name, gotErr, wantErr)
		}
		if wantRes.Value != gotRes.Value || wantRes.HasInt != gotRes.HasInt {
			t.Errorf("%s returned %d instead of %d", name, gotRes.Value, wantRes.Value)
		}
	}
}

// The helpers of the instructions: what each reads and writes, which may trap and which are pure.
func TestInstructions(t *testing.T) {
	x := &tac.Var{ID: 0, Name: "x"}
	y := &tac.Var{ID: 1, Name: "y", Kind: tac.Local}
	div := &tac.Instr{Op: tac.Div, Dst: x, A: tac.V(y), B: tac.V(x)}
	if !div.MayTrap() || div.Pure() || div.String() != "x = y / x" {
		t.Errorf("division by a variable: trap %v, pure %v, %s", div.MayTrap(), div.Pure(), div)
	}
	byTwo := &tac.Instr{Op: tac.Mod, Dst: x, A: tac.V(y), B: tac.C(2)}
	if byTwo.MayTrap() || !byTwo.Pure() {
		t.Error("a remainder by the constant 2 cannot trap")
	}
	call := &tac.Instr{Op: tac.Call, Callee: "f", Args: []tac.Operand{tac.V(y), tac.C(3), tac.V(y)}}
	if uses := call.Uses(); len(uses) != 2 || call.Pure() {
		t.Errorf("a call reads %v and is pure: %v", uses, call.Pure())
	}
	for _, rel := range []tac.Op{tac.Eq, tac.Ne, tac.Lt, tac.Le, tac.Gt, tac.Ge} {
		for _, a := range []int32{-1, 0, 1} {
			v, _ := tac.Fold(rel, a, 0)
			n, _ := tac.Fold(rel.Negate(), a, 0)
			s, _ := tac.Fold(rel.Swap(), 0, a)
			if v == n || v != s {
				t.Errorf("%s with %d: negated %d, swapped %d", rel, a, n, s)
			}
		}
	}
}

// A clone can be changed without touching the original.
func TestClone(t *testing.T) {
	p := generate(t, "int main() { int a = 1 + 2; return a; }")
	q := p.Clone()
	q.Funcs[0].Code[0].A = tac.C(9)
	q.Funcs[0].Code[0].Dst.Name = "z"
	if p.String() == q.String() || !strings.Contains(p.String(), "a = 1 + 2") {
		t.Errorf("the original changed:\n%s", p)
	}
}

// A runtime error carries the position of the division, as the interpreter gives it.
func TestRuntimeError(t *testing.T) {
	p := generate(t, "int zero = 0;\nvoid main() {\n    print(7 / zero);\n}")
	var out strings.Builder
	_, err := tac.Run(p, &out, tac.RunOptions{})
	if err == nil || err.Error() != "3:13: runtime error: division by zero" {
		t.Errorf("got %v", err)
	}
	loop := generate(t, "void main() { while (true) { } }")
	if _, err := tac.Run(loop, &out, tac.RunOptions{MaxSteps: 100}); err == nil || !strings.Contains(err.Error(), "stopped after 100 steps") {
		t.Errorf("an endless loop gave %v", err)
	}
}
