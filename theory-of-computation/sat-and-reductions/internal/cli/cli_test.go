package cli

import (
	"bytes"
	"os"
	"path/filepath"
	"regexp"
	"strings"
	"testing"
)

const (
	party   = "../../examples/party.cnf"
	noParty = "../../examples/no-party.cnf"
	small   = "../../examples/breakfast.cnf"
	awkward = "../../examples/awkward.cnf"
	tables  = "../../examples/tables.col"
)

// run runs sat with a standard input and returns what it wrote and its status.
func run(stdin string, args ...string) (string, int) {
	var out bytes.Buffer
	status := Main(args, Env{Stdin: strings.NewReader(stdin), Stdout: &out, Stderr: &out, Getenv: func(string) string { return "" }})
	return out.String(), status
}

// The tour plays from start to end, and each step prints what it describes.
func TestDemo(t *testing.T) {
	out, status := run("", "demo")
	if status != ExitOK {
		t.Fatalf("demo failed:\n%s", out)
	}
	if strings.Contains(out, "\x1b[") {
		t.Error("control codes in an output that is not a terminal")
	}
}

// Colours are on when they are wanted, and --no-color and NO_COLOR turn them off without another change.
func TestColours(t *testing.T) {
	for _, c := range []struct {
		args     []string
		noColor  string
		coloured bool
	}{
		{[]string{"solve", "--trace", party}, "", true},
		{[]string{"chain", small}, "", true},
		{[]string{"solve", "--trace", "--no-color", party}, "", false},
		{[]string{"solve", "--trace", party}, "1", false},
	} {
		var out bytes.Buffer
		Main(c.args, Env{Stdout: &out, Stderr: &out, Color: true, Getenv: func(string) string { return c.noColor }})
		if strings.Contains(out.String(), "\x1b[") != c.coloured {
			t.Errorf("%v with NO_COLOR=%q: %q", c.args, c.noColor, out.String())
		}
		if plain, _ := run("", c.args...); stripANSI(out.String()) != plain {
			t.Errorf("the colours changed the text:\n%s\n%s", out.String(), plain)
		}
	}
}

// What a command writes is what another one reads: each problem, solved from its own file, has the answer of the
// formula that it came from.
func TestInstancesGoFromOneCommandToTheNext(t *testing.T) {
	for file, want := range map[string]int{small: ExitOK, party: ExitOK, noParty: ExitNo, awkward: ExitOK} {
		three, _ := run("", "reduce", "3sat", file)
		clique, _ := run("", "reduce", "clique", file)
		cover, _ := run("", "reduce", "cover", file)
		// The graph of the clique, reduced again from its own file.
		path := filepath.Join(t.TempDir(), "clique.col")
		if err := os.WriteFile(path, []byte(clique), 0o644); err != nil {
			t.Fatal(err)
		}
		again, _ := run("", "reduce", "cover", path)
		for what, c := range map[string]struct{ command, text string }{
			"the 3-SAT formula":             {"solve", three},
			"the graph of the clique":       {"clique", clique},
			"the graph of the cover":        {"cover", cover},
			"the cover of the clique graph": {"cover", again},
		} {
			if out, status := run(c.text, c.command, "-"); status != want {
				t.Errorf("%s of %s: status %d, want %d\n%s", what, file, status, want, out)
			}
		}
	}
	// And from a graph to a formula.
	const graph = "c k %\np edge 4 4\ne 1 2\ne 2 3\ne 1 3\ne 3 4\n"
	for k, want := range map[string]int{"2": ExitOK, "3": ExitOK, "4": ExitNo} {
		formula, _ := run(strings.Replace(graph, "%", k, 1), "reduce", "sat", "-")
		if out, status := run(formula, "solve", "-"); status != want {
			t.Errorf("a clique of %s as a formula: status %d\n%s%s", k, status, formula, out)
		}
	}
}

// Every command with a solution exits with 0, and without one with 1, and says which.
func TestAnswers(t *testing.T) {
	for _, c := range []struct {
		stdin  string
		args   []string
		status int
		want   string
	}{
		{"", []string{"solve", "--branch", "first", party}, ExitOK, "✔ satisfiable: 5 variables, 6 clauses"},
		{"", []string{"solve", noParty}, ExitNo, "✘ unsatisfiable"},
		{"p cnf 2 4\n1 2 0 1 -2 0 -1 2 0 -1 -2 0", []string{"solve", "--no-unit", "--limit", "1", "-"}, ExitNo, "? no answer"},
		{"p cnf 0 0", []string{"solve", "-"}, ExitOK, "true   none"},
		{"p cnf 1 1\n0", []string{"solve", "--trace", "-"}, ExitNo, "✘ clause 1 is false"},
		{"p cnf 0 0", []string{"chain", "-"}, ExitOK, "0 joined two by two?"},
		{"p cnf 1 1\n0", []string{"chain", "-"}, ExitNo, "no model, no clique and no cover"},
		{"", []string{"chain", awkward}, ExitOK, "13 joined two by two?"},
		{"", []string{"compare", party}, ExitOK, "brute force: 5 models among 32 assignments"},
		{"", []string{"clique", tables, "3"}, ExitOK, "armadillo macaw parrot"},
		{"", []string{"clique", tables, "4"}, ExitNo, "no 4 vertices"},
		{"", []string{"cover", tables, "5"}, ExitOK, "macaw capybara sloth parrot tapir"},
		{"", []string{"cover", tables, "4"}, ExitNo, "no 4 vertices touch every edge"},
		{"", []string{"color", tables, "3"}, ExitOK, "colour 3"},
		{"", []string{"color", tables, "0"}, ExitNo, "0 colours are not enough"},
		{"12.. .... .... ....", []string{"sudoku", "-"}, ExitOK, "it is not the only solution"},
		{"11.. .... .... ....", []string{"sudoku", "-"}, ExitNo, "the puzzle has no solution"},
		{"", []string{"dot", small}, ExitOK, "graph clique {"},
		{"", []string{"help"}, ExitOK, "Usage: sat"},
	} {
		out, status := run(c.stdin, c.args...)
		if status != c.status || !strings.Contains(out, c.want) {
			t.Errorf("%v: status %d, output:\n%s\nwant %d and %q", c.args, status, out, c.status, c.want)
		}
	}
}

// The same seed writes the same instance, and the first line of the file is the command that makes it again.
func TestGenerateAgain(t *testing.T) {
	for _, kind := range []string{"random", "sat", "unsat", "sudoku"} {
		args := []string{"generate", kind, "--vars", "9", "--clauses", "40", "--side", "2", "--seed", "11"}
		text, status := run("", args...)
		first := regexp.MustCompile(`sat (generate .*)`).FindStringSubmatch(text)
		if status != ExitOK || first == nil {
			t.Fatalf("%s: status %d\n%s", kind, status, text)
		}
		if again, _ := run("", strings.Fields(first[1])...); again != text {
			t.Errorf("%q gave another instance:\n%s\n%s", first[1], text, again)
		}
	}
}

// Mistakes on the command line and in files say what to do next and exit with status 2.
func TestMistakes(t *testing.T) {
	for _, c := range []struct {
		stdin string
		args  []string
		want  string
	}{
		{"", nil, "Usage: sat"},
		{"", []string{"frobnicate"}, `unknown command "frobnicate"`},
		{"", []string{"solve"}, "solve needs more arguments, as in: sat solve examples/party.cnf"},
		{"", []string{"solve", party, party}, "solve needs fewer arguments"},
		{"", []string{"solve", "missing.cnf"}, "cannot read missing.cnf"},
		{"p cnf 1 1\n2 0", []string{"solve", "-"}, "standard input:2: error: literal 2 is beyond the 1 variables that the header announces\n  2 0\n"},
		{"", []string{"solve", tables}, `tables.col:10: error: this file is of the kind "edge"`},
		{"", []string{"solve", "--loud", party}, "unknown option --loud"},
		{"", []string{"solve", "--limit", "0", party}, `--limit takes a whole number from 1 up, not "0"`},
		{"", []string{"solve", "--branch", "oak", party}, `--branch takes weighted, frequent, first, not "oak"`},
		{"", []string{"solve", "--seed"}, "--seed needs a value"},
		{"", []string{"sweep", "--step", "0"}, `--step takes a number above 0 and up to 1000, not "0"`},
		{"", []string{"sweep", "--step", "0.001"}, "choose a larger --step"},
		{"", []string{"sweep", "--vars", "2"}, "2 variables are too few for clauses with 3 different ones"},
		{"", []string{"reduce", "knapsack", party}, `reduce writes a 3sat, clique, cover or sat instance, not "knapsack"`},
		{"", []string{"reduce", "clique", tables}, "a graph becomes a cover or a sat instance"},
		{"", []string{"reduce", "cover", tables}, `the size of the clique is missing`},
		{"c k 3\np edge 1 0", []string{"reduce", "sat", "-", "3"}, "reduce needs fewer arguments"},
		{"", []string{"clique", tables}, "how many vertices?"},
		{"", []string{"color", tables, "three"}, `the number of colours is a whole number from 0 up, not "three"`},
		{"", []string{"generate", "unsat", "--clauses", "7"}, "fewer than 8 clauses with 3 literals each always have a model"},
		{"", []string{"generate", "knots"}, "generate makes random, sat, unsat, pigeons or sudoku"},
		{"", []string{"generate", "sudoku", "--side", "4"}, "--side takes 2, for puzzles of 4×4, or 3, for 9×9"},
		{"1234", []string{"sudoku", "-"}, "the puzzle has 4 cells"},
	} {
		out, status := run(c.stdin, c.args...)
		if status != ExitError || !strings.Contains(out, c.want) {
			t.Errorf("%v: status %d, output:\n%s\nwant %q", c.args, status, out, c.want)
		}
	}
}
