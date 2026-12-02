package cli

import (
	"bytes"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func run(t *testing.T, args ...string) (string, int) {
	t.Helper()
	var out bytes.Buffer
	status := Main(args, Env{Stdout: &out, Stderr: &out, Getenv: func(string) string { return "" }})
	return out.String(), status
}

func write(t *testing.T, name, text string) string {
	t.Helper()
	path := filepath.Join(t.TempDir(), name)
	if err := os.WriteFile(path, []byte(text), 0o644); err != nil {
		t.Fatal(err)
	}
	return path
}

// The tour plays from start to end, and each step prints what it describes.
func TestDemo(t *testing.T) {
	out, status := run(t, "demo")
	if status != ExitOK {
		t.Fatalf("demo failed:\n%s", out)
	}
	if strings.Contains(out, "\x1b[") {
		t.Error("colours in an output that is not a terminal")
	}
}

// Colours are on when they are wanted, and --no-color and NO_COLOR turn them off.
func TestColours(t *testing.T) {
	for _, c := range []struct {
		args     []string
		noColor  string
		coloured bool
	}{
		{[]string{"run", "../../examples/balanced.pda", "()"}, "", true},
		{[]string{"run", "--no-color", "../../examples/balanced.pda", "()"}, "", false},
		{[]string{"run", "../../examples/balanced.pda", "()"}, "1", false},
		{[]string{"demo", "--no-color"}, "", false},
	} {
		var out bytes.Buffer
		Main(c.args, Env{Stdout: &out, Stderr: &out, Color: true, Getenv: func(string) string { return c.noColor }})
		if strings.Contains(out.String(), "\x1b[") != c.coloured {
			t.Errorf("%v with NO_COLOR=%q: %q", c.args, c.noColor, out.String())
		}
	}
}

// Mistakes on the command line and in files say what to do next and exit with status 2.
func TestMistakes(t *testing.T) {
	const expr, balanced = "../../examples/arithmetic.grammar", "../../examples/balanced.pda"
	badGrammar := write(t, "bad.grammar", "E -> E \"+\" T |\nT -> x\n")
	badPDA := write(t, "bad.pda", "start q\nbottom Z\nq ( -> q\n")
	for _, c := range []struct {
		args []string
		want string
	}{
		{[]string{"frobnicate"}, `unknown command "frobnicate"`},
		{[]string{"cnf"}, "cnf needs a file, as in: cfg cnf examples/arithmetic.grammar"},
		{[]string{"equiv", expr}, "equiv needs two files"},
		{[]string{"cnf", expr, "x"}, `cnf does not take "x"`},
		{[]string{"cyk", expr}, "cyk needs a word"},
		{[]string{"cyk", expr, "x?"}, `no terminal starts at '?' in "x?"; the terminals are + * ( ) x`},
		{[]string{"cnf", balanced}, "cfg togrammar ../../examples/balanced.pda turns it into one"},
		{[]string{"run", expr, "x"}, "cfg topda ../../examples/arithmetic.grammar turns a grammar into one"},
		{[]string{"run", "--by", "luck", balanced, "()"}, `"luck" is not a way of accepting`},
		{[]string{"toempty", balanced}, "accepts by empty-stack already"},
		{[]string{"words", "--max", "many", expr}, `--max takes a whole number from 0 up, not "many"`},
		{[]string{"words", "--max"}, "--max needs a value"},
		{[]string{"words", "--loud", expr}, "unknown option --loud"},
		{[]string{"info", "missing.grammar"}, "cannot read missing.grammar"},
		{[]string{"info", badGrammar}, "bad.grammar:1:15: error: an empty alternative; write ε"},
		{[]string{"info", badGrammar}, "  E -> E \"+\" T |\n                ^\n"},
		{[]string{"info", badPDA}, "bad.pda:3: error: a move is: state input top -> state push"},
		{nil, "Usage: cfg"},
	} {
		out, status := run(t, c.args...)
		if status != ExitError || !strings.Contains(out, c.want) {
			t.Errorf("%v: status %d, output:\n%s\nwant %q", c.args, status, out, c.want)
		}
	}
	if out, status := run(t, "help"); status != ExitOK || !strings.Contains(out, "Usage: cfg") {
		t.Errorf("help: %d %s", status, out)
	}
}

// The output of a transformation, even with a trace, is a grammar file that the next command reads.
func TestOutputIsAnInput(t *testing.T) {
	const expr = "../../examples/arithmetic.grammar"
	for _, command := range []string{"unleft", "cnf"} {
		out, status := run(t, command, "--trace", expr)
		if status != ExitOK {
			t.Fatal(out)
		}
		file := write(t, "out.grammar", out)
		if out, status := run(t, "equiv", expr, file); status != ExitOK {
			t.Errorf("%s: %s", command, out)
		}
	}
	out, _ := run(t, "topda", expr)
	file := write(t, "out.pda", out)
	if out, status := run(t, "equiv", expr, file); status != ExitOK {
		t.Errorf("topda: %s", out)
	}
	// Left recursion grows the stack for ever, so the grammar decides this one.
	if out, status := run(t, "run", "--limit", "500", file, "x+"); status != ExitNo || !strings.Contains(out, "by its grammar: the search passed 500 configurations") {
		t.Errorf("run: %d %s", status, out)
	}
}

// A Tatu program is a word of the grammar of Tatu: its lexer reads the file, and CYK judges it.
func TestTatu(t *testing.T) {
	const frontEnd = "../../../../compilers/front-end/examples/"
	out, status := run(t, "cyk", "--brief", frontEnd+"tatu.grammar", "--file", frontEnd+"first-burrow.tatu", "--file", frontEnd+"burrows.tatu")
	if status != ExitOK || strings.Count(out, "✔ accepted") != 2 {
		t.Errorf("%d\n%s", status, out)
	}
	if out, status := run(t, "cyk", "--brief", frontEnd+"tatu.grammar", "--file", frontEnd+"oops.tatu"); status != ExitNo {
		t.Errorf("%d\n%s", status, out)
	}
}
