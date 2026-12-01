package cli

import (
	"bytes"
	"os"
	"path/filepath"
	"strings"
	"testing"

	"github.com/ruanpato/computer-science-studies/compilers/back-end/sim"
)

type result struct {
	status         int
	stdout, stderr string
	written        map[string]string
}

func run(t *testing.T, env map[string]string, args ...string) result {
	t.Helper()
	var out, errs bytes.Buffer
	r := result{written: map[string]string{}}
	e := Env{
		Stdout: &out, Stderr: &errs,
		ReadFile: func(name string) ([]byte, error) {
			return nil, &os.PathError{Op: "open", Path: name, Err: os.ErrNotExist}
		},
		WriteFile: func(name string, data []byte) error {
			r.written[name] = string(data)
			return nil
		},
		Getenv: func(k string) string { return env[k] },
	}
	r.status = Main(args, e)
	r.stdout, r.stderr = out.String(), errs.String()
	return r
}

// Each command that needs no simulator, on the samples, with the text it must print.
func TestCommands(t *testing.T) {
	cases := []struct {
		args   []string
		expect []string
	}{
		{[]string{"tac", "examples/first-burrow.tatu"}, []string{"function main(): int\n    return 14\n"}},
		{[]string{"tac", "--no-opt", "--text", "int main() { return 2 + 3 * 4; }"}, []string{"t2 = 3 * 4", "t1 = 2 + t2", "return t1"}},
		{[]string{"tac", "--passes", "fold", "examples/leftovers.tatu"}, []string{"per_night = 3", "t3 = beetles * 3"}},
		{[]string{"opt", "examples/leftovers.tatu"}, []string{"generated", "optimised", "│", "changes by pass: fold"}},
		{[]string{"cfg", "examples/pantry.tatu"}, []string{"L1  from B0, L3  to L2, B2", "live out: night greedy bites"}},
		{[]string{"cfg", "--dot", "examples/pantry.tatu"}, []string{`digraph "main"`, "b1 -> b2"}},
		{[]string{"alloc", "--registers", "0", "examples/first-burrow.tatu"}, []string{"function main(): int", "frame: 16 bytes"}},
		{[]string{"alloc", "--registers", "2", "--steps", "examples/pantry.tatu"}, []string{"night is spilled", "-12(s0)"}},
		{[]string{"asm", "examples/first-burrow.tatu"}, []string{"fn_main:", "li a0, 14", "li a7, 93"}},
		{[]string{"asm", "--no-comments", "examples/first-burrow.tatu"}, []string{"li a0, 14"}},
		{[]string{"path", "examples/first-burrow.tatu"}, []string{"━━ 1 The source", "Number 3", "t1 = 3 * 4", "fold", "return 14", "fn_main:"}},
		{[]string{"stats", "examples/leftovers.tatu", "examples/pantry.tatu"}, []string{"examples/leftovers.tatu", "examples/pantry.tatu", "saved"}},
		{[]string{"help"}, []string{"Usage: tatuc <command>", "--registers N"}},
	}
	for _, c := range cases {
		t.Run(strings.Join(c.args, " "), func(t *testing.T) {
			r := run(t, nil, append([]string{c.args[0], "--no-color"}, c.args[1:]...)...)
			if r.status != ExitOK {
				t.Fatalf("status %d\n%s%s", r.status, r.stdout, r.stderr)
			}
			for _, want := range c.expect {
				if !strings.Contains(r.stdout, want) {
					t.Errorf("no %q in\n%s", want, r.stdout)
				}
			}
		})
	}
	if r := run(t, nil, "asm", "--no-comments", "--no-color", "examples/first-burrow.tatu"); strings.Contains(r.stdout, "# return 14") {
		t.Error("--no-comments left the code of the comments")
	}
}

// Mistakes on the command line and in programs: the status and a message that says what to do.
func TestMistakes(t *testing.T) {
	cases := []struct {
		args   []string
		status int
		expect string
	}{
		{nil, ExitError, "Usage: tatuc"},
		{[]string{"compile"}, ExitError, `unknown command "compile"; run tatuc help`},
		{[]string{"tac"}, ExitError, "tac needs a program: a file, as in tatuc tac examples/pantry.tatu"},
		{[]string{"tac", "--text", "void main() { }", "examples/pantry.tatu"}, ExitError, "tac takes one program"},
		{[]string{"tac", "nowhere.tatu"}, ExitError, "cannot read nowhere.tatu: file does not exist"},
		{[]string{"asm", "--registers", "15", "examples/pantry.tatu"}, ExitError, "--registers takes a number from 0 to 14"},
		{[]string{"tac", "--passes", "inline", "examples/pantry.tatu"}, ExitError, `there is no pass "inline"`},
		{[]string{"tac", "--sparkle"}, ExitError, "unknown option --sparkle"},
		{[]string{"tac", "--text"}, ExitError, "--text needs a value"},
		{[]string{"asm", "examples/mistakes.tatu"}, ExitRejected, "the back end needs a program without errors"},
		{[]string{"asm", "examples/oops.tatu"}, ExitRejected, "syntax error"},
		{[]string{"tac", "--text", "int main() { return @; }"}, ExitRejected, "lexical error"},
	}
	for _, c := range cases {
		r := run(t, nil, c.args...)
		if r.status != c.status || !strings.Contains(r.stdout+r.stderr, c.expect) {
			t.Errorf("tatuc %s: status %d, want %d, and no %q in\n%s%s", strings.Join(c.args, " "), r.status,
				c.status, c.expect, r.stdout, r.stderr)
		}
	}
}

// Colours come on when wanted, and --no-color and NO_COLOR turn them off.
func TestColours(t *testing.T) {
	colour := func(env map[string]string, args ...string) bool {
		var out bytes.Buffer
		e := Env{Stdout: &out, Stderr: &out, Color: true, Getenv: func(k string) string { return env[k] }}
		Main(args, e)
		return strings.Contains(out.String(), "\x1b[")
	}
	if !colour(nil, "tac", "examples/pantry.tatu") {
		t.Error("no colours on a terminal")
	}
	if colour(nil, "tac", "--no-color", "examples/pantry.tatu") {
		t.Error("colours with --no-color")
	}
	if colour(map[string]string{"NO_COLOR": "1"}, "asm", "examples/pantry.tatu") {
		t.Error("colours with NO_COLOR")
	}
}

// asm -o writes the assembly to the file and says how many instructions it has.
func TestWriteAssembly(t *testing.T) {
	r := run(t, nil, "asm", "--no-color", "-o", "build/pantry.s", "examples/pantry.tatu")
	if r.status != ExitOK || !strings.Contains(r.stdout, "instructions written to build/pantry.s") {
		t.Fatalf("%d %s%s", r.status, r.stdout, r.stderr)
	}
	if !strings.Contains(r.written["build/pantry.s"], "fn_appetite:") {
		t.Errorf("wrote %q", r.written)
	}
}

// The commands that run RARS say what to do where RARS is missing.
func TestWithoutRARS(t *testing.T) {
	if sim.Available() {
		t.Skip("rars is on the PATH")
	}
	r := run(t, nil, "run", "examples/pantry.tatu")
	if r.status != ExitError || !strings.Contains(r.stderr, "rars is not on the PATH: run this in the riscv image") {
		t.Errorf("%d %s", r.status, r.stderr)
	}
}

// The demonstration is the end-to-end run of the command: every step prints what it describes. In the
// riscv image every step runs; elsewhere the steps that need RARS are skipped.
func TestDemo(t *testing.T) {
	cachesim, err := filepath.Abs("../../../../computer-organization/cache-simulator")
	if err != nil {
		t.Fatal(err)
	}
	t.Chdir(t.TempDir())
	if os.Getenv("TATUC_REQUIRE_RARS") != "" && !(sim.Available() && sim.TraceAvailable()) {
		t.Fatal("rars and rars-trace are not on the PATH, and TATUC_REQUIRE_RARS is set")
	}
	var out bytes.Buffer
	env := Env{Stdout: &out, Stderr: &out, Getenv: func(k string) string {
		if k == "CACHESIM" {
			return cachesim
		}
		return ""
	}}
	if status := Main([]string{"demo", "--no-color"}, env); status != ExitOK {
		t.Fatalf("the demonstration failed:\n%s", out.String())
	}
	if !strings.Contains(out.String(), "steps showed what they describe") {
		t.Errorf("no closing line in\n%s", out.String())
	}
}
