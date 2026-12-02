package cli

import (
	"bytes"
	"os"
	"path/filepath"
	"strings"
	"testing"

	"github.com/ruanpato/computer-science-studies/compilers/tatu-language/internal/term"
	"github.com/ruanpato/computer-science-studies/compilers/tatu-language/measure"
	"github.com/ruanpato/computer-science-studies/compilers/tatu-language/samples"
)

type result struct {
	status         int
	stdout, stderr string
}

func tatu(stdin string, color bool, env map[string]string, args ...string) result {
	var out, errs bytes.Buffer
	status := Main(args, Env{Stdin: strings.NewReader(stdin), Stdout: &out, Stderr: &errs, Color: color,
		Getenv: func(k string) string { return env[k] }})
	return result{status, out.String(), errs.String()}
}

func needTools(t *testing.T) {
	t.Helper()
	if measure.Available() {
		return
	}
	if os.Getenv("TATU_REQUIRE_RARS") != "" {
		t.Fatal("rars, rars-trace or python3 is not on the PATH")
	}
	t.Skip("rars, rars-trace and python3 are not on the PATH")
}

// A program comes from a file, a sample, standard input or the command line, and runs the same compiled,
// compiled without the optimiser, and interpreted.
func TestRun(t *testing.T) {
	needTools(t)
	src := "int main() { print(6 * 7); return 3; }"
	file := filepath.Join(t.TempDir(), "answer.tatu")
	if err := os.WriteFile(file, []byte(src), 0o644); err != nil {
		t.Fatal(err)
	}
	for _, args := range [][]string{{file}, {"-"}, {"--text", src}, {"--no-opt", file}, {"--interpret", file}} {
		if got := tatu(src, false, nil, append([]string{"run"}, args...)...); got != (result{3, "42\n", ""}) {
			t.Errorf("%v: %+v", args, got)
		}
	}
	gcd, _ := samples.Find("gcd")
	for _, name := range []string{"gcd", "samples/gcd.tatu"} {
		if got := tatu("", false, nil, "run", name); got != (result{0, gcd.Expected, ""}) {
			t.Errorf("%s: %+v", name, got)
		}
	}
	got := tatu("", false, nil, "run", "--stats", "--text", "void main() { }")
	if got.status != 0 || got.stdout != "" || !strings.Contains(got.stderr, "instructions of assembly") {
		t.Errorf("--stats: %+v", got)
	}
}

// A program that stops, or is rejected, says where, and the status is 1.
func TestRunErrors(t *testing.T) {
	needTools(t)
	crumbs := "void main() { int x = 0; print(1); print(1 / x); }"
	compiled := tatu("", false, nil, "run", "--text", crumbs)
	interpreted := tatu("", false, nil, "run", "--interpret", "--text", crumbs)
	if compiled != interpreted || compiled.status != ExitRejected || compiled.stdout != "1\n" ||
		!strings.Contains(compiled.stderr, "text:1:44: runtime error: division by zero") {
		t.Errorf("compiled %+v, interpreted %+v", compiled, interpreted)
	}
	got := tatu("", false, nil, "run", "--text", "void main() { a = 1; b = 2; }")
	if got.status != ExitRejected || got.stdout != "" || !strings.Contains(got.stderr, "text: 2 errors; the program did not run") {
		t.Errorf("%+v", got)
	}
	got = tatu("", false, nil, "run", "--text", "int dig() { return 1 + dig(); } void main() { print(dig()); }")
	if got.status != ExitError || !strings.Contains(got.stderr, "the stack ran out") {
		t.Errorf("%+v", got)
	}
}

// Mistakes on the command line say what to do, on standard error, with status 2.
func TestMistakes(t *testing.T) {
	for _, c := range []struct{ args, message string }{
		{"", "Usage: tatu <command>"},
		{"dance", `there is no command "dance"; run tatu help`},
		{"run", "run needs a program"},
		{"run a b", "run takes one program"},
		{"run no-such-file.tatu", "cannot read no-such-file.tatu"},
		{"run --size 3 gcd", "run has no option --size"},
		{"run --text", "--text needs a value"},
		{"run --interpret --stats gcd", "--interpret does not compile"},
		{"show", "show needs a program"},
		{"samples dance", "no sample is called dance; the samples are factorial, fibonacci"},
		{"compare gcd", "gcd has no version written by hand"},
		{"compare --size zero factorial", "--size takes a number from 1"},
		{"compare --size 13 factorial", "the size of factorial goes from 1 to 12, not 13"},
		{"beside", "beside takes one name"},
	} {
		got := tatu("", false, nil, strings.Fields(c.args)...)
		if got.status != ExitError || got.stdout != "" || !strings.Contains(got.stderr, c.message) {
			t.Errorf("tatu %s: %+v", c.args, got)
		}
	}
	if got := tatu("", false, nil, "help"); got.status != ExitOK || got.stdout != usage {
		t.Errorf("help: %+v", got)
	}
}

// Colours appear when the output is a terminal, and go with --no-color and NO_COLOR.
func TestColours(t *testing.T) {
	const bad = "void main() { x = 1; }"
	for _, args := range [][]string{{"show", "gcd"}, {"run", "--text", bad}} {
		on := tatu("", true, nil, args...)
		if !strings.Contains(on.stdout+on.stderr, "\x1b[") {
			t.Errorf("%v has no colours", args)
		}
		for _, off := range []result{
			tatu("", false, nil, args...),
			tatu("", true, map[string]string{"NO_COLOR": "1"}, args...),
			tatu("", true, nil, append(args, "--no-color")...),
		} {
			if strings.Contains(off.stdout+off.stderr, "\x1b[") {
				t.Errorf("%v has colours that were turned off", args)
			}
			if off.stdout != term.Strip(on.stdout) || off.stderr != term.Strip(on.stderr) {
				t.Errorf("%v: more than the colours changed", args)
			}
		}
	}
}

// Every sample compiles with and without the optimiser and prints its expected text, which is the script of
// this work that checks them all; a sample that prints something else is reported with the first line that
// differs.
func TestSamples(t *testing.T) {
	needTools(t)
	got := tatu("", false, nil, "samples")
	if got.status != ExitOK || strings.Count(got.stdout, "✔") != len(samples.All())+1 {
		t.Errorf("%+v", got)
	}
	r := &runner{}
	factorial, _ := samples.Find("factorial")
	for _, c := range []struct{ change, to, problem string }{
		{"n <= 1", "n <= 2", `line 3 is "1", and should be "2"`},
		{"n <= last", "n < last", `line 13 is the end, and should be "479001600"`},
		{"print(factorial(n));", "print(factorial(n) / (n - 5));", "runtime error: division by zero"},
		{"int last = 12;", "int last = true;", "semantic error"},
	} {
		s := factorial
		s.Source = strings.Replace(s.Source, c.change, c.to, 1)
		problem, _ := r.checkSample(s)
		if !strings.Contains(problem, c.problem) {
			t.Errorf("%s: %q has no %q", c.to, problem, c.problem)
		}
	}
}

// The scripted session is the end-to-end run: every step must show what it describes.
func TestDemo(t *testing.T) {
	needTools(t)
	got := tatu("", false, nil, "demo")
	if got.status != ExitOK || !strings.Contains(got.stdout, "✔ all 9 steps showed what they describe.") {
		t.Errorf("status %d\n%s%s", got.status, got.stdout, got.stderr)
	}
}

// The traces stay where --traces says, for the cache simulator to replay.
func TestTraces(t *testing.T) {
	needTools(t)
	dir := t.TempDir()
	got := tatu("", false, nil, "compare", "--size", "2", "--traces", dir, "stirling-first")
	if got.status != ExitOK {
		t.Fatalf("%+v", got)
	}
	files, _ := filepath.Glob(filepath.Join(dir, "stirling-first-2-*.trace"))
	if len(files) != 3 {
		t.Errorf("the folder has %v", files)
	}
	for _, f := range files {
		if !strings.Contains(got.stdout, filepath.ToSlash(f)) {
			t.Errorf("the output does not name %s", f)
		}
	}
}
