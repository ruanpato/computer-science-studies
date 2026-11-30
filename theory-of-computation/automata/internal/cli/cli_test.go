package cli

import (
	"bytes"
	"flag"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

var update = flag.Bool("update", false, "write the golden files from the current output")

// fa runs the command line in the folder of the work, where examples/ is, and returns what it printed.
func fa(t *testing.T, env map[string]string, color bool, args ...string) (string, string, int) {
	t.Helper()
	var out, errOut bytes.Buffer
	status := Main(args, Env{
		Stdout:   &out,
		Stderr:   &errOut,
		Color:    color,
		ReadFile: func(name string) ([]byte, error) { return os.ReadFile(filepath.Join("..", "..", name)) },
		Getenv:   func(k string) string { return env[k] },
	})
	return out.String(), errOut.String(), status
}

func golden(t *testing.T, name, got string) {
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
		t.Errorf("output differs from %s (run go test ./internal/cli -update after checking it):\n%s", path, got)
	}
}

// Each case shows one command of the README on a sample file and compares the output with a golden file.
func TestCommandsPrintWhatTheReadmeShows(t *testing.T) {
	cases := []struct {
		name string
		args []string
	}{
		{"info-coffee", []string{"info", "examples/coffee-machine.fa"}},
		{"run-coffee", []string{"run", "examples/coffee-machine.fa", "qqqq", "hh", "qhh", ""}},
		{"run-trace-zorg", []string{"run", "--trace", "examples/zorg-numbers.fa", "-10.1", "1."}},
		{"determinize-trace-cat", []string{"determinize", "--trace", "examples/cat-on-keyboard.fa"}},
		{"determinize-zorg", []string{"determinize", "examples/zorg-numbers.fa"}},
		{"minimize-trace-turnstile", []string{"minimize", "--trace", "examples/turnstile.fa"}},
		{"minimize-complete-coffee", []string{"minimize", "--complete", "--table", "examples/coffee-machine.fa"}},
		{"regex-enfa", []string{"regex", "--table", "a|b*"}},
		{"regex-min", []string{"regex", "--to", "min", "--rename", "(a|b)*abb"}},
		{"toregex-third", []string{"toregex", "examples/third-from-last.fa"}},
		{"union", []string{"union", "--table", "re:ab", "re:c"}},
		{"concat", []string{"concat", "re:a", "re:b"}},
		{"star", []string{"star", "--table", "re:ab"}},
		{"complement-alphabet", []string{"complement", "--table", "--alphabet", "ab", "re:a*"}},
		{"intersect", []string{"intersect", "--table", "--rename", "examples/coffee-machine.fa", "examples/even-quarters.fa"}},
		{"dot-zorg", []string{"dot", "examples/zorg-numbers.fa"}},
		{"help", []string{"help"}},
	}
	for _, c := range cases {
		t.Run(c.name, func(t *testing.T) {
			out, errOut, status := fa(t, nil, false, c.args...)
			if status != ExitOK || errOut != "" {
				t.Fatalf("fa %v: status %d, stderr %q", c.args, status, errOut)
			}
			golden(t, c.name, out)
		})
	}
}

// The scripted tour plays from start to finish without input: this is the end-to-end test.
func TestDemoPlaysEveryStep(t *testing.T) {
	var out bytes.Buffer
	status := Demo(Env{Stdout: &out, Stderr: &out, ReadFile: os.ReadFile, Getenv: func(string) string { return "" }}, false)
	if status != ExitOK {
		t.Fatalf("the demonstration stopped:\n%s", out.String())
	}
	golden(t, "demo", out.String())
}

// A step whose output is not what it describes makes the demonstration fail.
func TestDemoFailsWhenAStepFails(t *testing.T) {
	saved := demoSteps
	defer func() { demoSteps = saved }()
	demoSteps = []demoStep{{title: "wrong", args: []string{"run", "examples/coffee-machine.fa", "qhh"}, expect: []string{"✔ accepted"}}}
	var out bytes.Buffer
	if status := Demo(Env{Stdout: &out, Stderr: &out, ReadFile: os.ReadFile}, false); status != ExitError {
		t.Errorf("Demo returned %d for a failing step", status)
	}
	if !strings.Contains(out.String(), "✘ step 1") {
		t.Errorf("the failure is not reported:\n%s", out.String())
	}
}

// equiv answers with its exit status as well, so that scripts can use it.
func TestEquivExitStatus(t *testing.T) {
	if _, _, status := fa(t, nil, false, "equiv", "re:a+", "re:aa*"); status != ExitOK {
		t.Errorf("equivalent automata: status %d", status)
	}
	out, _, status := fa(t, nil, false, "equiv", "examples/coffee-machine.fa", "examples/even-quarters.fa")
	if status != ExitDifferent || !strings.Contains(out, "ε is accepted by examples/even-quarters.fa only") {
		t.Errorf("different automata: status %d, output %q", status, out)
	}
}

// Errors go to standard error with exit status 2 and say what to do next.
func TestErrorsSayWhatToDo(t *testing.T) {
	cases := []struct {
		args []string
		want string
	}{
		{[]string{"frobnicate"}, `unknown command "frobnicate"; run fa help`},
		{[]string{"run", "nowhere.fa", "a"}, "nowhere.fa does not exist: give a path to an automaton file, or re:EXPR"},
		{[]string{"regex", "(ab"}, `in the expression "(ab", column 1: this ( is never closed`},
		{[]string{"info", "--frob", "x"}, "unknown option --frob. Run fa help"},
		{[]string{"concat", "re:a"}, "this command takes two automata"},
		{[]string{"regex", "--to", "nfa", "a"}, "--to takes enfa, dfa or min"},
		{[]string{"info", "internal/cli/testdata/broken.fa"}, "internal/cli/testdata/broken.fa, line 4: symbol z is not in the alphabet"},
	}
	for _, c := range cases {
		out, errOut, status := fa(t, nil, false, c.args...)
		if status != ExitError || out != "" || !strings.Contains(errOut, c.want) {
			t.Errorf("fa %v: status %d, stdout %q, stderr %q; want status 2 and %q", c.args, status, out, errOut, c.want)
		}
	}
	if _, errOut, status := fa(t, nil, false); status != ExitError || !strings.Contains(errOut, "Usage:") {
		t.Errorf("fa with no command should print the usage to standard error")
	}
}

// Colours appear only when asked for, and --no-color or NO_COLOR turns them off.
func TestColoursCanBeTurnedOff(t *testing.T) {
	args := []string{"run", "examples/coffee-machine.fa", "hh"}
	if out, _, _ := fa(t, nil, true, args...); !strings.Contains(out, "\x1b[32m") {
		t.Errorf("no colour on a terminal: %q", out)
	}
	if out, _, _ := fa(t, map[string]string{"NO_COLOR": "1"}, true, args...); strings.Contains(out, "\x1b[") {
		t.Errorf("NO_COLOR is ignored: %q", out)
	}
	if out, _, _ := fa(t, nil, true, append(args, "--no-color")...); strings.Contains(out, "\x1b[") {
		t.Errorf("--no-color is ignored: %q", out)
	}
}
