package cli

import (
	"bytes"
	"strings"
	"testing"
)

func run(t *testing.T, args ...string) (string, int) {
	t.Helper()
	var out bytes.Buffer
	env := Env{Stdout: &out, Stderr: &out, Getenv: func(string) string { return "" }}
	status := Main(args, env)
	return out.String(), status
}

// The tour plays from start to end, and each step prints what it describes: the end-to-end run of the
// analysis, from the attributes of the grammar to running an annotated tree.
func TestDemo(t *testing.T) {
	out, status := run(t, "demo", "--no-color")
	if status != ExitOK {
		t.Fatalf("demo failed:\n%s", out)
	}
	if strings.Contains(out, "\x1b[") {
		t.Error("--no-color left colour codes")
	}
}

// A run in colour colours the output, and NO_COLOR turns it off.
func TestColours(t *testing.T) {
	var out bytes.Buffer
	env := Env{Stdout: &out, Stderr: &out, Color: true, Getenv: func(string) string { return "" }}
	Main([]string{"check", "../../examples/winter.tatu"}, env)
	if !strings.Contains(out.String(), "\x1b[32m✔") {
		t.Errorf("no colour: %q", out.String())
	}
	out.Reset()
	env.Getenv = func(k string) string { return map[string]string{"NO_COLOR": "1"}[k] }
	Main([]string{"tree", "../../examples/winter.tatu"}, env)
	if strings.Contains(out.String(), "\x1b[") {
		t.Errorf("NO_COLOR left colours: %q", out.String())
	}
}

// Mistakes on the command line say what to do next and exit with status 2.
func TestUsageErrors(t *testing.T) {
	cases := []struct {
		args []string
		want string
	}{
		{[]string{"frobnicate"}, `unknown command "frobnicate"`},
		{[]string{"tree"}, "tree needs a program: a file, as in sema tree examples/winter.tatu, or --text TEXT"},
		{[]string{"tree", "a.tatu", "b.tatu"}, "cannot read a.tatu"},
		{[]string{"tree", "--bogus"}, "unknown option --bogus"},
		{[]string{"tree", "--text"}, "--text needs a value"},
		{[]string{"symbols", "--text", "void main() { }", "../../examples/winter.tatu"}, "symbols takes one program; check takes several"},
		{[]string{"scheme", "99"}, "there is no production 99; they go from 0 to 59"},
		{[]string{"scheme", "IDENT"}, `"IDENT" is no non-terminal of Tatu`},
		{[]string{"deps"}, "deps takes one production number, as in sema deps 40"},
		{[]string{"deps", "sum"}, `"sum" is no production number`},
	}
	for _, c := range cases {
		out, status := run(t, c.args...)
		if status != ExitError || !strings.Contains(out, c.want) {
			t.Errorf("%v: status %d, output:\n%s\nwant %q", c.args, status, out, c.want)
		}
	}
}

// Programs that the front end rejects are reported as it reports them, with a caret, and exit with 1.
func TestFrontEndErrors(t *testing.T) {
	out, status := run(t, "check", "--no-color", "--text", "int main() { return 1 +; }")
	if status != ExitRejected || !strings.Contains(out, "text:1:24: syntax error: unexpected \";\"") || !strings.Contains(out, "^") {
		t.Errorf("status %d:\n%s", status, out)
	}
	out, status = run(t, "tree", "--no-color", "--text", "int preço = 1;")
	if status != ExitRejected || !strings.Contains(out, "text:1:8: lexical error") {
		t.Errorf("status %d:\n%s", status, out)
	}
}

// Each command on the sample programs prints what it is for.
func TestCommands(t *testing.T) {
	cases := []struct {
		args   []string
		status int
		want   []string
	}{
		{[]string{"check", "../../examples/winter.tatu", "../../examples/mistakes.tatu"}, ExitRejected,
			[]string{"✔ ../../examples/winter.tatu", "../../examples/mistakes.tatu:3:6: semantic error", "  bool deep = burrows > 2;\n       ^", "✘ ../../examples/mistakes.tatu: 7 semantic errors"}},
		{[]string{"tree", "--positions", "--text", "int main() { return 1; }"}, ExitOK,
			[]string{"Program  @1:1", "Return  returns=true  @1:14", "Number 1  type=int  value=1  @1:21"}},
		{[]string{"symbols", "../../examples/winter.tatu"}, ExitOK,
			[]string{"function snack", "eaten", "parameters+locals of each function: is_even 1+0, is_odd 1+0, snack 1+1, main 0+2"}},
		{[]string{"trace", "--copies", "--text", "int main() { return 1; }"}, ExitOK,
			[]string{"→ 29 expr → and", "← 50 primary → NUMBER  ↑ type=int val=1 node=Number 1"}},
		{[]string{"run", "--text", "int main() { print(6 * 7); return 3; }"}, ExitOK,
			[]string{"42\n", "main returned 3 after"}},
		{[]string{"run", "--text", "int main() { int z = 0; return 1 / z; }"}, ExitRejected,
			[]string{"1:34: runtime error: division by zero"}},
		{[]string{"run", "--text", "int main() { }"}, ExitRejected,
			[]string{"main returns int, but the end of its body can be reached without a return"}},
		{[]string{"scheme", "--inline", "40"}, ExitOK,
			[]string{` 40  sum → { sum₁.env = sum.env } sum₁ "+" { product.env = sum.env } product { check`}},
		{[]string{"deps", "--dot", "16"}, ExitOK,
			[]string{`digraph "stmt → type IDENT \"=\" expr \";\""`, `label="expr"`, "shape=box, style=dashed", `label="action 1", shape=ellipse`}},
		{[]string{"dot", "--text", "int main() { return 1; }"}, ExitOK,
			[]string{`n0 [label="Program\l@1:1\l"]`, "n2 -> n3"}},
	}
	for _, c := range cases {
		out, status := run(t, append(c.args, "--no-color")...)
		if status != c.status {
			t.Errorf("%v: status %d\n%s", c.args, status, out)
		}
		for _, w := range c.want {
			if !strings.Contains(out, w) {
				t.Errorf("%v: no %q in\n%s", c.args, w, out)
			}
		}
	}
}
