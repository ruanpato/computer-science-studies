package interp

import (
	"errors"
	"fmt"
	"math/rand/v2"
	"os"
	"strings"
	"testing"

	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/sema"
)

func run(t *testing.T, src string, opt Options) (string, Result, error) {
	t.Helper()
	r, err := sema.Analyse(src, sema.Options{})
	if err != nil {
		t.Fatalf("%v\n%s", err, src)
	}
	var out strings.Builder
	res, err := Run(r.Tree, &out, opt)
	return out.String(), res, err
}

// The sample programs print what was worked out by hand from their source.
func TestSamplePrograms(t *testing.T) {
	cases := []struct {
		file, out string
		value     int32
		hasInt    bool
	}{
		{"../examples/winter.tatu", "1 0 -20\n2 5\n3 0 -20\n4 5\n18\n", 0, false},
		{"../../front-end/examples/burrows.tatu", "-10\n9\n", 0, false},
		{"../../front-end/examples/first-burrow.tatu", "", 14, true},
		{"../../front-end/tatu/testdata/valid/calls.tatu", "24 -8\n", 0, false},
		{"../../../theory-of-computation/lexer-generator/examples/fibonacci.tatu", "6\n", 0, false},
		{"../sema/testdata/valid/constants.tatu", "", 5, true},
		{"../sema/testdata/valid/scopes.tatu", "0\n", 23, true},
		{"../sema/testdata/valid/returns.tatu", "-1 0 1 10 7\n", 0, false},
	}
	for _, c := range cases {
		src, err := os.ReadFile(c.file)
		if err != nil {
			t.Fatal(err)
		}
		out, res, err := run(t, string(src), Options{})
		if err != nil || out != c.out || res.Value != c.value || res.HasInt != c.hasInt {
			t.Errorf("%s: printed %q, returned %d (%v), error %v", c.file, out, res.Value, res.HasInt, err)
		}
	}
}

// Recursion, && and || that skip their right operand, and locals that start at 0.
func TestSemantics(t *testing.T) {
	src := `
int calls = 0;
int fact(int n) { calls = calls + 1; if (n <= 1) { return 1; } return n * fact(n - 1); }
bool noisy() { print(99); return true; }
int main() {
    int fresh;
    print(fresh, fact(10), calls);
    if (false && noisy()) { print(1); }
    if (true || noisy()) { print(2); }
    return fact(13);
}`
	out, res, err := run(t, src, Options{})
	// 13! does not fit in 32 bits: the run wraps around, as an int32 of Go does.
	want, full := int32(1), int64(1)
	for i := 2; i <= 13; i++ {
		want *= int32(i)
		full *= int64(i)
	}
	if int64(want) == full {
		t.Fatal("13! fits in 32 bits")
	}
	if err != nil || out != "0 3628800 10\n2\n" || res.Value != want {
		t.Errorf("printed %q, returned %d, error %v", out, res.Value, err)
	}
}

// A division by zero that only the run finds, an endless loop and a recursion without end stop with a
// runtime error at the place where they happen.
func TestRuntimeErrors(t *testing.T) {
	cases := []struct {
		src  string
		opt  Options
		want string
	}{
		{"int main() { int zero = 0; return 7 / zero; }", Options{}, "1:37: runtime error: division by zero"},
		{"void main() { while (true) { } }", Options{MaxSteps: 1000}, "runtime error: stopped after 1000 steps"},
		{"int down(int n) { return down(n + 1); }\nvoid main() { down(0); }", Options{MaxDepth: 50}, "1:26: runtime error: more than 50 nested calls"},
	}
	for _, c := range cases {
		_, _, err := run(t, c.src, c.opt)
		var re *RuntimeError
		if !errors.As(err, &re) || !strings.Contains(err.Error(), c.want) {
			t.Errorf("%s: %v, want %q", c.src, err, c.want)
		}
	}
}

// For 300 random operations on locals, the value the program prints when it runs is the value the
// analysis folds when the same operation is on constants: the run goes through loads, stores and
// calls to get there, the folding does not.
func TestRunMatchesFolding(t *testing.T) {
	rng := rand.New(rand.NewPCG(1, 63))
	ops := []string{"+", "-", "*", "/", "%", "<", "==", "!="}
	for range 300 {
		a, b := rng.Int32N(2_000_000)-1_000_000, rng.Int32N(2000)-1000
		if b == 0 {
			b = 7
		}
		op := ops[rng.IntN(len(ops))]
		typ, show := "int", "print(a "+op+" b);"
		if op == "<" || op == "==" || op == "!=" {
			typ, show = "bool", "if (a "+op+" b) { print(1); } else { print(0); }"
		}
		src := fmt.Sprintf("int same(int x) { return x; }\nvoid main() {\n    int a = same(%d);\n    int b = same(%d);\n    %s\n}\n", a, b, show)
		out, _, err := run(t, src, Options{})
		if err != nil {
			t.Fatalf("%v\n%s", err, src)
		}
		constant := fmt.Sprintf("%s k = (%d) %s (%d);\nvoid main() { }\n", typ, a, op, b)
		r, err := sema.Analyse(constant, sema.Options{})
		if err != nil {
			t.Fatalf("%v\n%s", err, constant)
		}
		if k := r.Tree.Children[0]; strings.TrimSpace(out) != fmt.Sprint(k.Value) {
			t.Fatalf("%s\nprinted %s, but %s folds to %d", src, out, constant, k.Value)
		}
	}
}
