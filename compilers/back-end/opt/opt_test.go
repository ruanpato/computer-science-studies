package opt_test

import (
	"fmt"
	"strings"
	"testing"

	"github.com/ruanpato/computer-science-studies/compilers/back-end/internal/randprog"
	"github.com/ruanpato/computer-science-studies/compilers/back-end/opt"
	"github.com/ruanpato/computer-science-studies/compilers/back-end/tac"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/interp"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/sema"
)

func optimise(t *testing.T, src string, passes ...opt.Pass) (*tac.Program, *opt.Report) {
	t.Helper()
	s, err := sema.Analyse(src, sema.Options{})
	if err != nil {
		t.Fatalf("%v\n%s", err, src)
	}
	p := tac.Generate(s.Tree)
	return p, opt.Optimise(p, passes)
}

func body(p *tac.Program, fn string) string {
	lines := strings.Split(strings.TrimSuffix(p.Func(fn).String(), "\n"), "\n")
	for i := range lines {
		lines[i] = strings.TrimSpace(lines[i])
	}
	return strings.Join(lines[1:], "; ")
}

// Each pass on its own, on code where its effect is worked out by hand.
func TestPasses(t *testing.T) {
	cases := []struct {
		name   string
		passes []opt.Pass
		src    string
		want   string
	}{
		{"fold computes constants and propagates them in the block", []opt.Pass{opt.Fold},
			"int main() { int rooms = 2 + 3 * 4; return rooms; }",
			"t1 = 12; rooms = 14; return 14"},
		{"fold applies the identities", []opt.Pass{opt.Fold},
			"int f(int x) { int a = x + 0; int b = 1 * a; int c = b - b; int d = x * 0; int e = x / 1; int g = x % 1; return a + c + d + e + g; } void main() { }",
			"a = x; b = x; c = 0; d = 0; e = x; g = 0; t4 = x; t3 = x; t2 = x + x; t1 = t2; return t2"},
		{"fold puts a constant on the right of a sum and of a comparison", []opt.Pass{opt.Fold},
			"bool f(int x) { int a = 3 + x; return 3 < x; } void main() { }",
			"a = x + 3; t1 = x > 3; return t1"},
		{"fold decides branches on constants", []opt.Pass{opt.Fold},
			"void main() { if (1 < 2) { print(1); } if (2 < 1) { print(2); } }",
			"call print(1); L1:; goto L2; call print(2); L2:; return"},
		{"fold does not divide by a constant 0, which stays a runtime error", []opt.Pass{opt.Fold},
			"int zero = 0; void main() { int z = zero; z = 0; print(5 / z); }",
			"z = @zero; z = 0; t1 = 5 / 0; call print(t1); return"},
		{"fold does not carry a value across blocks", []opt.Pass{opt.Fold},
			"void main() { int a = 4; while (a > 0) { a = a - 1; } }",
			"a = 4; L1:; if a <= 0 goto L2; a = a - 1; goto L1; L2:; return"},
		{"cse finds the same operation on unchanged operands", []opt.Pass{opt.CSE},
			"int f(int a, int b) { int x = a * b; int y = a * b; int z = b * a; return x + y + z; } void main() { }",
			"x = a * b; y = x; z = x; t2 = x + y; t1 = t2 + z; return t1"},
		{"cse forgets an operation when an operand changes", []opt.Pass{opt.CSE},
			"int f(int a, int b) { int x = a * b; a = a + 1; int y = a * b; return x + y; } void main() { }",
			"x = a * b; a = a + 1; y = a * b; t1 = x + y; return t1"},
		{"dce removes what nobody reads, but keeps calls and divisions by variables", []opt.Pass{opt.DCE},
			"int f(int n) { return n; } void main() { int a = 3 * 3; int b = f(2); int c = 7 / a; int d = 7 / 2; }",
			"a = 3 * 3; call f(2); c = 7 / a; return"},
		{"dce on a call only forgets its result", []opt.Pass{opt.DCE},
			"int f(int n) { return n; } void main() { int unused = f(1); }",
			"call f(1); return"},
		{"jumps removes what no path reaches and jumps that go nowhere", []opt.Pass{opt.Fold, opt.Jumps},
			"void main() { if (false) { print(1); } else { print(2); } }",
			"call print(2); return"},
		{"jumps sends a jump to a return straight to the return", []opt.Pass{opt.Jumps},
			"void main() { int i = 0; if (i > 0) { print(i); } else { print(0); } }",
			"i = 0; if i <= 0 goto L2; call print(i); return; L2:; call print(0); return"},
	}
	for _, c := range cases {
		t.Run(c.name, func(t *testing.T) {
			p, _ := optimise(t, c.src, c.passes...)
			fn := "main"
			if p.Func("f") != nil && !strings.HasPrefix(c.name, "dce") {
				fn = "f"
			}
			if got := body(p, fn); got != c.want {
				t.Errorf("got\n  %s\nwant\n  %s", got, c.want)
			}
		})
	}
}

// All the passes together reach a fixed point: running them again changes nothing.
func TestFixedPoint(t *testing.T) {
	for seed := range uint64(60) {
		src := randprog.Program(seed, randprog.Options{Functions: 2})
		p, _ := optimise(t, src, opt.All...)
		before := p.String()
		if r := opt.Optimise(p, opt.All); len(r.Changes) != 0 {
			t.Fatalf("seed %d: a second run changed %v", seed, r.Changes[0])
		}
		if p.String() != before {
			t.Fatalf("seed %d: a second run changed the code", seed)
		}
	}
}

// The optimiser never makes the code longer, and on the sample of leftovers it removes what the
// comments of the sample promise.
func TestReport(t *testing.T) {
	src := `bool debug = false;
int recipe(int beetles) {
    int per_night = 60 * 60 / 1200;
    int twice = beetles * per_night + 7;
    int again = beetles * per_night + 7;
    if (debug && beetles > 0) { print(1); }
    return twice + again + beetles * 0;
}
void main() { print(recipe(4)); }`
	s, _ := sema.Analyse(src, sema.Options{})
	p := tac.Generate(s.Tree)
	n := p.Count()
	r := opt.Optimise(p, opt.All)
	if p.Count() >= n || r.Count(opt.Fold) == 0 || r.Count(opt.CSE) == 0 || r.Count(opt.DCE) == 0 {
		t.Errorf("%d → %d instructions, changes %v", n, p.Count(), r.Changes)
	}
	if got := body(p, "recipe"); !strings.Contains(got, "t2 = beetles * 3; twice = t2 + 7; again = twice") {
		t.Errorf("recipe is\n  %s", got)
	}
	if _, err := opt.ParsePasses("fold,dce"); err != nil {
		t.Error(err)
	}
	if _, err := opt.ParsePasses("fold,unroll"); err == nil || !strings.Contains(err.Error(), `no pass "unroll"`) {
		t.Errorf("unknown pass: %v", err)
	}
}

// A comparison with a reference: for random programs, the code before and after each pass, and after
// all of them, prints what the interpreter of the semantic analysis prints, and stops with the same
// runtime error.
func TestOptimisedCodeMatchesTheInterpreter(t *testing.T) {
	sets := [][]opt.Pass{nil, {opt.Fold}, {opt.CSE}, {opt.DCE}, {opt.Jumps}, opt.All}
	for seed := range uint64(400) {
		src := randprog.Program(seed, randprog.Options{Functions: int(seed % 4), Traps: seed%5 == 0})
		s, err := sema.Analyse(src, sema.Options{})
		if err != nil {
			t.Fatalf("seed %d: %v", seed, err)
		}
		var out strings.Builder
		res, err := interp.Run(s.Tree, &out, interp.Options{})
		want := fmt.Sprintf("%s%v %d", out.String(), err, res.Value)
		for _, passes := range sets {
			p := tac.Generate(s.Tree)
			opt.Optimise(p, passes)
			var out strings.Builder
			res, err := tac.Run(p, &out, tac.RunOptions{})
			if got := fmt.Sprintf("%s%v %d", out.String(), err, res.Value); got != want {
				t.Fatalf("seed %d, passes %v: got\n%s\nwant\n%s\n%s", seed, passes, got, want, src)
			}
		}
	}
}
