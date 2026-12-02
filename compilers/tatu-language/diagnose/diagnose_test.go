package diagnose

import (
	"strings"
	"testing"

	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/sema"
	"github.com/ruanpato/computer-science-studies/compilers/tatu-language/internal/term"
	"github.com/ruanpato/computer-science-studies/compilers/tatu-language/samples"
)

// problems analyses a program, which must be rejected, and formats what is wrong without colours.
func problems(t *testing.T, src string) string {
	t.Helper()
	_, err := sema.Analyse(src, sema.Options{})
	if err == nil {
		t.Fatalf("the program has no error:\n%s", src)
	}
	var b strings.Builder
	for _, p := range Problems(src, err) {
		b.WriteString(Format("x.tatu", src, p, false))
	}
	return b.String()
}

// The place, the message, the line of the source and a mark as long as the token.
func TestFormat(t *testing.T) {
	got := problems(t, "void main() {\n    int naps = 2;\n    naps = burrow + 1;\n}\n")
	want := `x.tatu:3:12: semantic error: burrow is not declared
  3 │     naps = burrow + 1;
    │            ^^^^^^
`
	if got != want {
		t.Errorf("got\n%swant\n%s", got, want)
	}
}

// A tab before the place stays a tab under it, a letter of two bytes counts as one column, and an error at
// the end of the program has a mark of one column.
func TestPlaces(t *testing.T) {
	got := problems(t, "void main() {\n\tint x = 1; /* água */ x = y;\n}\n")
	if !strings.Contains(got, "  2 │ \tint x = 1; /* água */ x = y;\n    │ \t"+strings.Repeat(" ", 26)+"^\n") {
		t.Errorf("got\n%s", got)
	}
	got = problems(t, "void main() {")
	if !strings.Contains(got, "  1 │ void main() {\n    │              ^\n") {
		t.Errorf("got\n%s", got)
	}
	got = problems(t, strings.Repeat("\n", 11)+"void main() { x = 1; }")
	if !strings.Contains(got, "  12 │ void main() { x = 1; }\n     │               ^\n") {
		t.Errorf("a line of two digits gave\n%s", got)
	}
}

// Each hint appears for its mistake.
func TestHints(t *testing.T) {
	for _, c := range []struct{ name, src, hint string }{
		{"one &", "void main() { print(1 & 2); }", "Tatu has && and ||"},
		{"a string", `void main() { print("nap"); }`, "Tatu has no strings"},
		{"a fraction", "void main() { print(1.5); }", "Tatu has no fractions"},
		{"an array", "void main() { naps[0] = 1; }", "Tatu has no arrays"},
		{"an accent", "void main() { int água = 1; }", "other letters go only in comments"},
		{"a comment left open", "void main() { /* zzz", "this comment is never closed"},
		{"a body without braces", "void main() { if (true) print(1); }", "always a block, in braces"},
		{"a chain of comparisons", "void main() { bool b = 1 < 2 < 3; }", "write a < b && b < c"},
		{"a block left open", "void main() { int x = 1;", "a block is still open"},
		{"a global without a value", "int pantry; void main() { }", "a global needs its value"},
		{"an int as a condition", "void main() { while (1) { } }", "compare it, as in x != 0"},
		{"a bool printed", "void main() { print(true); }", "to print a bool"},
		{"a path without a return", "int f(int n) { if (n > 0) { return 1; } } void main() { }", "return a value after"},
		{"a global that is not a constant", "int a = 1; int b = a; void main() { }", "at the start of main"},
	} {
		got := problems(t, c.src)
		if !strings.Contains(got, "= hint: ") || !strings.Contains(got, c.hint) {
			t.Errorf("%s: no hint %q in\n%s", c.name, c.hint, got)
		}
	}
	for _, src := range []string{"void main() { x = 1; }", "void main() { print(1) }", "void main() { 12abc; }"} {
		if got := problems(t, src); strings.Contains(got, "hint") {
			t.Errorf("%s has a hint:\n%s", src, got)
		}
	}
}

func TestRuntime(t *testing.T) {
	p, ok := Runtime("3:19: runtime error: division by zero\n")
	if want := (Problem{Line: 3, Column: 19, Stage: "runtime error", Message: "division by zero"}); !ok || p != want {
		t.Errorf("got %+v, %v", p, ok)
	}
	if _, ok := Runtime("Error in program.s"); ok {
		t.Error("another message was taken for a runtime error")
	}
}

// Colours change nothing but colours, and a program with a lexical error is shown as it is.
func TestHighlight(t *testing.T) {
	for _, s := range samples.All() {
		painted := Highlight(s.Source, true)
		if term.Strip(painted) != s.Source {
			t.Errorf("%s: the text changed", s.Name)
		}
		for line := range strings.Lines(painted) {
			if strings.Count(line, "\x1b[")%2 != 0 {
				t.Errorf("%s: a colour runs past the end of a line: %q", s.Name, line)
			}
		}
		if Highlight(s.Source, false) != s.Source {
			t.Errorf("%s: colours were off", s.Name)
		}
	}
	if got := Highlight("int dig(int x) { return 2; } // zzz", true); got !=
		"\x1b[36mint\x1b[0m \x1b[34mdig\x1b[0m(\x1b[36mint\x1b[0m x) { \x1b[35mreturn\x1b[0m \x1b[33m2\x1b[0m; }\x1b[2m // zzz\x1b[0m" {
		t.Errorf("got %q", got)
	}
	if got := Highlight("int & x", true); got != "int & x" {
		t.Errorf("got %q", got)
	}
}
