package cli

import (
	"bytes"
	"flag"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

var update = flag.Bool("update", false, "write the expected outputs again from the current ones")

type result struct {
	out, err string
	status   int
	written  map[string]string
}

// run runs the command line as if from the folder of the work, where examples/ is.
func run(t *testing.T, env map[string]string, color bool, args ...string) result {
	t.Helper()
	var out, errOut bytes.Buffer
	written := map[string]string{}
	status := Main(args, Env{
		Stdout:    &out,
		Stderr:    &errOut,
		Color:     color,
		ReadFile:  func(name string) ([]byte, error) { return os.ReadFile(filepath.Join("..", "..", name)) },
		WriteFile: func(name string, data []byte) error { written[name] = string(data); return nil },
		Getenv:    func(k string) string { return env[k] },
	})
	return result{out.String(), errOut.String(), status, written}
}

// expect compares an output with testdata/NAME.golden.
func expect(t *testing.T, name, got string) {
	t.Helper()
	path := filepath.Join("testdata", name+".golden")
	if *update {
		if err := os.WriteFile(path, []byte(got), 0o644); err != nil {
			t.Fatal(err)
		}
		return
	}
	want, err := os.ReadFile(path)
	if err != nil {
		t.Fatalf("%v (run go test ./internal/cli -update to write it)", err)
	}
	if got != string(want) {
		t.Errorf("the output differs from %s; if the change is meant, run go test ./internal/cli -update and read the diff:\n%s", path, got)
	}
}

// Each case runs a command of the README on the sample files and compares what it prints with a file.
func TestCommandsPrintWhatTheReadmeShows(t *testing.T) {
	cases := []struct {
		name   string
		args   []string
		status int
	}{
		{"rules-tatu", []string{"rules", "examples/tatu.lex"}, ExitOK},
		{"stats-tatu", []string{"stats", "examples/tatu.lex"}, ExitOK},
		{"check-tatu", []string{"check", "examples/tatu.lex"}, ExitOK},
		{"tokens-fibonacci", []string{"tokens", "examples/tatu.lex", "examples/fibonacci.tatu"}, ExitOK},
		{"tokens-broken", []string{"tokens", "examples/tatu.lex", "examples/broken.tatu"}, ExitLexical},
		{"tokens-all-trace", []string{"tokens", "--all", "--trace", "examples/tatu.lex", "--text", "x<=1 /*?"}, ExitLexical},
		{"tokens-two-files", []string{"tokens", "examples/zorg.lex", "examples/sum.zorg", "examples/sum.zorg"}, ExitOK},
		{"tokens-order", []string{"tokens", "examples/cafe.lex", "examples/order.txt"}, ExitOK},
		{"table-zorg", []string{"table", "examples/zorg.lex"}, ExitOK},
		{"stats-cafe", []string{"stats", "examples/cafe.lex"}, ExitOK},
		{"go-zorg", []string{"go", "examples/zorg.lex"}, ExitOK},
		{"json-zorg", []string{"json", "examples/zorg.lex"}, ExitOK},
		{"dot-zorg", []string{"dot", "examples/zorg.lex"}, ExitOK},
		{"help", []string{"help"}, ExitOK},
	}
	for _, c := range cases {
		t.Run(c.name, func(t *testing.T) {
			r := run(t, nil, false, c.args...)
			if r.status != c.status || r.err != "" {
				t.Fatalf("lexgen %v: status %d (want %d), standard error %q", c.args, r.status, c.status, r.err)
			}
			expect(t, c.name, r.out)
		})
	}
}

// The specification with rules in the wrong order builds, and each warning shows its line.
func TestCheckPrintsWarningsWithTheirLines(t *testing.T) {
	r := run(t, nil, false, "check", "examples/shadowed.lex")
	if r.status != ExitOK {
		t.Fatalf("status %d", r.status)
	}
	expect(t, "check-shadowed", r.err+r.out)
}

// A broken specification stops with status 2, and every error points at its line and column.
func TestSpecificationErrorsPointAtTheirColumn(t *testing.T) {
	r := run(t, nil, false, "check", "internal/cli/testdata/broken.lex")
	if r.status != ExitError || r.out != "" {
		t.Fatalf("status %d, output %q", r.status, r.out)
	}
	expect(t, "check-broken", r.err)
}

// lexgen go -o writes the file and says so.
func TestGoWritesAFile(t *testing.T) {
	r := run(t, nil, false, "go", "--package", "calc", "-o", "calc/lexer.go", "examples/zorg.lex")
	if r.status != ExitOK || !strings.Contains(r.written["calc/lexer.go"], "package calc") || r.err != "✔ wrote calc/lexer.go\n" {
		t.Errorf("status %d, stderr %q, files %v", r.status, r.err, len(r.written))
	}
}

// Mistakes on the command line say what to do next and exit with status 2.
func TestUsageErrors(t *testing.T) {
	cases := []struct {
		args []string
		msg  string
	}{
		{[]string{"tokenise", "x.lex"}, `unknown command "tokenise"; run lexgen help for the commands`},
		{[]string{"rules"}, "rules needs a specification, as in lexgen rules examples/tatu.lex"},
		{[]string{"tokens", "examples/tatu.lex"}, "tokens needs an input: one or more files, or --text TEXT"},
		{[]string{"rules", "examples/tatu.lex", "extra"}, "rules takes one specification"},
		{[]string{"rules", "--colour", "examples/tatu.lex"}, "unknown option --colour"},
		{[]string{"rules", "examples/missing.lex"}, "cannot read examples/missing.lex"},
		{[]string{"tokens", "examples/tatu.lex", "examples/missing.tatu"}, "cannot read examples/missing.tatu"},
		{[]string{"go", "--package", "1x", "examples/tatu.lex"}, `"1x" is not a Go package name`},
		{[]string{"tokens", "examples/tatu.lex", "--text"}, "--text needs a value"},
	}
	for _, c := range cases {
		r := run(t, nil, false, c.args...)
		if r.status != ExitError || !strings.Contains(r.err, c.msg) {
			t.Errorf("lexgen %v: status %d, stderr %q; want status 2 and %q", c.args, r.status, r.err, c.msg)
		}
	}
	if r := run(t, nil, false); r.status != ExitError || !strings.Contains(r.err, "Usage: lexgen") {
		t.Error("without arguments, lexgen prints its usage")
	}
}

// Colours help reading in a terminal, and --no-color or NO_COLOR turn them off.
func TestColoursCanBeTurnedOff(t *testing.T) {
	args := []string{"tokens", "examples/zorg.lex", "--text", "1 + z"}
	if r := run(t, nil, true, args...); !strings.Contains(r.out, "\x1b[") {
		t.Error("colours are on in a terminal")
	}
	if r := run(t, nil, true, append(args, "--no-color")...); strings.Contains(r.out, "\x1b[") {
		t.Error("--no-color turns colours off")
	}
	if r := run(t, map[string]string{"NO_COLOR": "1"}, true, args...); strings.Contains(r.out, "\x1b[") {
		t.Error("NO_COLOR turns colours off")
	}
	plain := run(t, nil, false, args...)
	if coloured := run(t, nil, true, args...); stripANSI(coloured.out) != plain.out {
		t.Error("colours change nothing but the colour")
	}
}

// The scripted tour plays from start to finish without input, from the sample files built into the
// program: this is the end-to-end test of the command.
func TestDemoPlaysEveryStep(t *testing.T) {
	var out bytes.Buffer
	status := Demo(Env{Stdout: &out, Stderr: &out, ReadFile: os.ReadFile, Getenv: func(string) string { return "" }}, false)
	if status != ExitOK {
		t.Fatalf("the demonstration stopped:\n%s", out.String())
	}
	expect(t, "demo", out.String())
}
