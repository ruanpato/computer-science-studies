package cli

import (
	"bytes"
	"os"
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

// The tour plays from start to end, and each step prints what it describes.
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
	Main([]string{"check", "../../examples/expr.grammar"}, env)
	if !strings.Contains(out.String(), "\x1b[32m✔") {
		t.Errorf("no colour: %q", out.String())
	}
	out.Reset()
	env.Getenv = func(k string) string { return map[string]string{"NO_COLOR": "1"}[k] }
	Main([]string{"check", "../../examples/expr.grammar"}, env)
	if strings.Contains(out.String(), "\x1b[") {
		t.Errorf("NO_COLOR left colours: %q", out.String())
	}
}

// Mistakes on the command line and in grammar files say what to do next and exit with status 2.
func TestUsageErrors(t *testing.T) {
	dir := t.TempDir()
	bad := dir + "/bad.grammar"
	if err := os.WriteFile(bad, []byte("E -> E \"+\" T |\nT -> id\n"), 0o644); err != nil {
		t.Fatal(err)
	}
	wrongLexer := dir + "/lexer.grammar"
	if err := os.WriteFile(wrongLexer, []byte("%lexer zorg\nE -> id\n"), 0o644); err != nil {
		t.Fatal(err)
	}
	notTatu := dir + "/nottatu.grammar"
	if err := os.WriteFile(notTatu, []byte("%lexer tatu\ns -> IDNET\n"), 0o644); err != nil {
		t.Fatal(err)
	}
	cases := []struct {
		args []string
		want string
	}{
		{[]string{"frobnicate"}, `unknown command "frobnicate"`},
		{[]string{"table"}, "table needs a grammar, as in slr table examples/expr.grammar"},
		{[]string{"parse", "../../examples/expr.grammar"}, "parse needs an input"},
		{[]string{"table", "--method", "lr2", "../../examples/expr.grammar"}, `unknown method "lr2"`},
		{[]string{"table", "--bogus"}, "unknown option --bogus"},
		{[]string{"table", "a", "b"}, "table takes one grammar"},
		{[]string{"check", "missing.grammar"}, "cannot read missing.grammar"},
		{[]string{"check", bad}, "bad.grammar:1:15: error: an empty alternative"},
		{[]string{"check", wrongLexer}, `unknown lexer "zorg"`},
		{[]string{"check", notTatu}, "IDNET is not a token of Tatu"},
	}
	for _, c := range cases {
		out, status := run(t, c.args...)
		if status != ExitError || !strings.Contains(out, c.want) {
			t.Errorf("%v: status %d, output:\n%s\nwant %q", c.args, status, out, c.want)
		}
	}
	if out, status := run(t); status != ExitError || !strings.Contains(out, "Usage: slr") {
		t.Errorf("no arguments: %d %s", status, out)
	}
	if out, status := run(t, "help"); status != ExitOK || !strings.Contains(out, "Usage: slr") {
		t.Errorf("help: %d %s", status, out)
	}
}

// The error of a grammar file shows its line with a caret under the column.
func TestCaret(t *testing.T) {
	dir := t.TempDir()
	bad := dir + "/bad.grammar"
	os.WriteFile(bad, []byte("E -> E \"+\" T |\nT -> id\n"), 0o644)
	out, _ := run(t, "check", "--no-color", bad)
	if !strings.Contains(out, "  E -> E \"+\" T |\n                ^\n") {
		t.Errorf("no caret:\n%s", out)
	}
}

// Every Tatu sample parses from the command line, several files at once, each under its name.
func TestParseSeveralFiles(t *testing.T) {
	out, status := run(t, "parse", "--no-color", "../../examples/tatu.grammar", "../../examples/first-burrow.tatu", "../../examples/oops.tatu")
	if status != ExitRejected {
		t.Fatalf("status %d", status)
	}
	for _, want := range []string{"── ../../examples/first-burrow.tatu", "Program", "── ../../examples/oops.tatu", "3:10: syntax error", "      ants + 1;\n           ^"} {
		if !strings.Contains(out, want) {
			t.Errorf("missing %q in:\n%s", want, out)
		}
	}
}

// The words lexer reports a character that no terminal starts with.
func TestWordsLexicalError(t *testing.T) {
	out, status := run(t, "parse", "--no-color", "../../examples/expr.grammar", "--text", "id + 7")
	if status != ExitRejected || !strings.Contains(out, `text:1:6: lexical error: unexpected "7"`) {
		t.Errorf("status %d:\n%s", status, out)
	}
}

// The other methods build tables that parse the same input.
func TestMethods(t *testing.T) {
	for _, m := range []string{"slr", "lalr", "lr1"} {
		out, status := run(t, "parse", "--no-color", "--method", m, "../../examples/tatu.grammar", "../../examples/burrows.tatu")
		if status != ExitOK || !strings.Contains(out, "Program") {
			t.Errorf("%s: %d\n%s", m, status, out)
		}
	}
	out, status := run(t, "table", "--no-color", "--method", "lalr", "../../examples/pointers.grammar")
	if status != ExitOK || !strings.Contains(out, "LALR(1) table") || !strings.Contains(out, "0 conflicts") {
		t.Errorf("%d\n%s", status, out)
	}
}
