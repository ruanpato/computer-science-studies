package check_test

import (
	"io/fs"
	"os"
	"os/exec"
	"path/filepath"
	"regexp"
	"strconv"
	"strings"
	"testing"

	"github.com/ruanpato/computer-science-studies/compilers/back-end/check"
	"github.com/ruanpato/computer-science-studies/compilers/back-end/compiler"
	"github.com/ruanpato/computer-science-studies/compilers/back-end/examples"
	"github.com/ruanpato/computer-science-studies/compilers/back-end/internal/randprog"
	"github.com/ruanpato/computer-science-studies/compilers/back-end/sim"
	frontexamples "github.com/ruanpato/computer-science-studies/compilers/front-end/examples"
	semaexamples "github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/examples"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/sema"
)

// needRARS skips a test where RARS is not installed, unless TATUC_REQUIRE_RARS is set, as test.sh sets
// it in the riscv image: there a missing RARS is a failure.
func needRARS(t *testing.T) {
	t.Helper()
	if sim.Available() && sim.TraceAvailable() {
		return
	}
	if os.Getenv("TATUC_REQUIRE_RARS") != "" {
		t.Fatal("rars and rars-trace are not on the PATH, and TATUC_REQUIRE_RARS is set")
	}
	t.Skip("rars and rars-trace are not on the PATH; the riscv image has them")
}

// samples are every valid sample program of the compiler: those of this work, of the semantic analysis,
// of the front end, and the program of the lexer generator.
func samples(t *testing.T) map[string]string {
	t.Helper()
	out := map[string]string{}
	for prefix, files := range map[string]fs.FS{"back-end": examples.Files, "semantic-analysis": semaexamples.Files,
		"front-end": frontexamples.Files} {
		names, _ := fs.Glob(files, "*.tatu")
		for _, n := range names {
			data, _ := fs.ReadFile(files, n)
			if _, err := sema.Analyse(string(data), sema.Options{}); err == nil {
				out[prefix+"/"+n] = string(data)
			}
		}
	}
	data, err := os.ReadFile("../../../theory-of-computation/lexer-generator/examples/fibonacci.tatu")
	if err != nil {
		t.Fatal(err)
	}
	out["lexer-generator/fibonacci.tatu"] = string(data)
	return out
}

// End to end: every sample program, compiled with and without the optimiser, with all registers, with
// two and with none, runs in RARS and prints what the interpreter of the semantic analysis prints, with
// the same runtime error and the same exit status.
func TestSamplesInRARS(t *testing.T) {
	needRARS(t)
	for name, src := range samples(t) {
		want, err := check.Reference(src)
		if err != nil {
			t.Fatal(err)
		}
		for _, m := range check.Modes() {
			t.Run(name+"/"+m.Name, func(t *testing.T) {
				t.Parallel()
				got, _, err := check.Simulate(src, m.Options)
				if err != nil {
					t.Fatal(err)
				}
				if d := check.Difference(want, got); d != "" {
					t.Error(d)
				}
			})
		}
	}
}

// agree runs a program in RARS compiled in every mode and compares each run with the interpreter.
func agree(t *testing.T, src string) {
	t.Helper()
	needRARS(t)
	want, err := check.Reference(src)
	if err != nil {
		t.Fatal(err)
	}
	for _, m := range check.Modes() {
		t.Run(m.Name, func(t *testing.T) {
			t.Parallel()
			got, _, err := check.Simulate(src, m.Options)
			if err != nil {
				t.Fatal(err)
			}
			if d := check.Difference(want, got); d != "" {
				t.Error(d)
			}
		})
	}
}

// A parameter that gets a value before it is read may share the register of another, and its argument must
// not be copied there: total starts after hours has ended, and both get t0.
func TestParameterAssignedBeforeRead(t *testing.T) {
	agree(t, `int nap(int hours, int total) {
    print(hours);
    total = 0;
    int i = 1;
    while (i < 5) {
        total = total + i;
        i = i + 1;
    }
    return total;
}
void main() {
    print(nap(8, 500));
}
`)
}

// Each parameter past the eighth has a place of its own on the stack. Here there are thirteen, read in
// another order than they were given, and two of them live across a call.
func TestManyParameters(t *testing.T) {
	agree(t, `int rest(int n) {
    return n * 2;
}
int parade(int a, int b, int c, int d, int e, int f, int g, int h, int i, int j, bool k, int l, int m) {
    print(m, l, j, i);
    if (k) {
        print(a, h);
    }
    return rest(i) + l * 10 + m * 100;
}
void main() {
    print(parade(1, 2, 3, 4, 5, 6, 7, 8, 9, 10, true, 12, 13));
}
`)
}

// End to end on random programs, with the optimiser on and off and with two registers: what RARS runs
// prints what the interpreter prints.
func TestRandomProgramsInRARS(t *testing.T) {
	needRARS(t)
	for seed := range uint64(16) {
		src := randprog.Program(1000+seed, randprog.Options{Functions: 3, Traps: seed%4 == 0})
		want, err := check.Reference(src)
		if err != nil {
			t.Fatal(err)
		}
		for _, m := range check.Modes()[1:3] {
			t.Run(strconv.Itoa(int(1000+seed))+"/"+m.Name, func(t *testing.T) {
				t.Parallel()
				got, _, err := check.Simulate(src, m.Options)
				if err != nil {
					t.Fatal(err)
				}
				if d := check.Difference(want, got); d != "" {
					t.Errorf("%s\n%s", d, src)
				}
			})
		}
	}
}

var traceLine = regexp.MustCompile(`^[IRW] 0x[0-9a-f]{8} [124]$`)

// The memory trace of a run is in the format of the cache simulator, and the simulator replays it: the
// number of accesses it reports is the number of lines of the trace.
func TestTraceInTheCacheSimulator(t *testing.T) {
	needRARS(t)
	src, _ := fs.ReadFile(examples.Files, "pantry.tatu")
	r, err := compiler.Compile(string(src), compiler.Default())
	if err != nil {
		t.Fatal(err)
	}
	trace := filepath.Join(t.TempDir(), "pantry.trace")
	run, err := sim.Record(r.Asm.String(), trace, strings.NewReader(""))
	if err != nil || run.Stdout != "12 0\n" {
		t.Fatalf("%v, printed %q", err, run.Stdout)
	}
	data, err := os.ReadFile(trace)
	if err != nil {
		t.Fatal(err)
	}
	lines := strings.Split(strings.TrimSuffix(string(data), "\n"), "\n")
	for i, l := range lines {
		if !traceLine.MatchString(l) {
			t.Fatalf("line %d is %q", i+1, l)
		}
	}
	accesses, err := sim.ParseTrace(strings.NewReader(string(data)))
	if err != nil || len(accesses) != len(lines) {
		t.Fatalf("%v; %d accesses for %d lines", err, len(accesses), len(lines))
	}
	c := sim.Count(accesses)
	if c.Fetches == 0 || c.StackWrites == 0 || c.Writes-c.StackWrites == 0 {
		t.Errorf("no fetches, stack writes or writes to the global pantry: %+v", c)
	}

	dir := "../../../computer-organization/cache-simulator"
	if _, err := os.Stat(filepath.Join(dir, "cachesim")); err != nil {
		t.Fatalf("the cache simulator is not in %s", dir)
	}
	python, err := exec.LookPath("python3")
	if err != nil {
		if os.Getenv("TATUC_REQUIRE_RARS") != "" {
			t.Fatal("python3 is not on the PATH")
		}
		t.Skip("python3 is not on the PATH")
	}
	cmd := exec.Command(python, "-m", "cachesim", "run", trace, "--no-color", "--sets", "none")
	cmd.Dir = dir
	out, err := cmd.CombinedOutput()
	if err != nil {
		t.Fatalf("%v\n%s", err, out)
	}
	total := regexp.MustCompile(`(?m)^\s+total\s+(\d+)\s`).FindSubmatch(out)
	if total == nil || string(total[1]) != strconv.Itoa(len(accesses)) {
		t.Errorf("the simulator counted %q accesses, the trace has %d:\n%s", total, len(accesses), out)
	}
	fetches := regexp.MustCompile(`(?m)^\s+fetches \(I\)\s+(\d+)\s`).FindSubmatch(out)
	if fetches == nil || string(fetches[1]) != strconv.Itoa(c.Fetches) {
		t.Errorf("the simulator counted %q fetches, the trace has %d", fetches, c.Fetches)
	}
}

// The optimiser runs fewer instructions in RARS on the sample written for it.
func TestOptimiserRunsFewerInstructions(t *testing.T) {
	needRARS(t)
	src, _ := fs.ReadFile(examples.Files, "leftovers.tatu")
	var fetches []int
	for _, m := range check.Modes()[:2] {
		r, err := compiler.Compile(string(src), m.Options)
		if err != nil {
			t.Fatal(err)
		}
		trace := filepath.Join(t.TempDir(), "run.trace")
		if _, err := sim.Record(r.Asm.String(), trace, strings.NewReader("")); err != nil {
			t.Fatal(err)
		}
		f, _ := os.Open(trace)
		accesses, err := sim.ParseTrace(f)
		f.Close()
		if err != nil {
			t.Fatal(err)
		}
		fetches = append(fetches, sim.Count(accesses).Fetches)
	}
	if fetches[0] >= fetches[1] {
		t.Errorf("optimised: %d instructions run; not optimised: %d", fetches[0], fetches[1])
	}
}

// The comparison itself: a difference in the output, the error or the status is reported.
func TestDifference(t *testing.T) {
	want := check.Outcome{Stdout: "1\n", Status: 0}
	if d := check.Difference(want, want); d != "" {
		t.Errorf("same outcomes differ: %s", d)
	}
	got := check.Outcome{Stdout: "2\n", Stderr: "1:1: runtime error: division by zero\n", Status: 1}
	d := check.Difference(want, got)
	for _, part := range []string{"it printed", "its error was", "its exit status was 1 instead of 0"} {
		if !strings.Contains(d, part) {
			t.Errorf("no %q in %s", part, d)
		}
	}
}
