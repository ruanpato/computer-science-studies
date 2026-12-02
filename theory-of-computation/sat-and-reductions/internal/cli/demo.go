package cli

import (
	"bytes"
	"fmt"
	"io/fs"
	"strings"

	"github.com/ruanpato/computer-science-studies/theory-of-computation/sat-and-reductions/examples"
)

type demoStep struct {
	title    string
	explain  string
	args     []string
	stdin    int // the number of an earlier step whose output is the standard input, or 0
	status   int
	expect   []string // text the output must contain, whatever its blanks
	maxLines int      // show only the first lines of a long output; 0 shows all
	tail     int      // and this many lines of its end
}

var demoSteps = []demoStep{
	{
		title:   "A question with two to the n answers",
		explain: "Who comes to the party of Café Quântico? Each clause is a demand that one of its literals has to meet. The search sets a literal that a clause forces, or whose opposite nobody asks for, and tries one both ways only when there is none of these.",
		args:    []string{"solve", "--trace", "examples/party.cnf"},
		expect:  []string{"parrot is pure", "try ¬macaw", "✔ satisfiable: 5 variables, 6 clauses", "1 decision, 0 units, 3 pure literals, 0 conflicts", "true armadillo parrot"},
	},
	{
		title:   "No party without the sloth",
		explain: "One clause with one literal sets off the others, and the last one is false. No guess was made, so there is no model. The exit status is 1.",
		args:    []string{"solve", "--trace", "examples/no-party.cnf"},
		status:  ExitNo,
		expect:  []string{"¬sloth is forced by clause 6", "✘ clause 1 is false", "✘ unsatisfiable", "0 decisions, 4 units"},
	},
	{
		title:    "What the rules are worth",
		explain:  "The same random formula by every variant of the search. The variants must agree with each other, and with trying the assignments one by one.",
		args:     []string{"generate", "unsat", "--vars", "16", "--clauses", "69", "--seed", "7"},
		expect:   []string{"c unsatisfiable: sat generate unsat --vars 16", "p cnf 16 69"},
		maxLines: 4,
	},
	{
		title:   "The same formula, read from the standard input",
		explain: "Unit propagation saves the most. Without any rule the search still ends, after more guesses.",
		args:    []string{"compare", "-"},
		stdin:   3,
		status:  ExitNo,
		expect:  []string{"units and pure literals weighted unsatisfiable", "decisions only first unsatisfiable", "brute force: 0 models among 65,536 assignments"},
	},
	{
		title:   "From any formula to three literals per clause",
		explain: "A long clause becomes a chain linked by new variables. A short one is filled up, with every combination of signs. The first five variables are those of the party.",
		args:    []string{"reduce", "3sat", "examples/party.cnf"},
		expect:  []string{"p cnf 10 11", "1 2 6 0 -6 3 4 0", "-1 -2 7 0 -1 -2 -7 0"},
	},
	{
		title:    "From a formula to a graph",
		explain:  "Each literal of each clause is a vertex, joined to those of the other clauses that it does not contradict. Vertices that are joined two by two are literals that can be true together.",
		args:     []string{"reduce", "clique", "examples/breakfast.cnf"},
		expect:   []string{"c k 6", "p edge 18 120"},
		maxLines: 8,
	},
	{
		title:    "And to its complement",
		explain:  "The vertices outside a clique touch every edge that is missing in the graph. So the last problem is the first one, seen from outside.",
		args:     []string{"reduce", "cover", "examples/breakfast.cnf"},
		expect:   []string{"c k 12", "p edge 18 33"},
		maxLines: 8,
	},
	{
		title:   "The whole way, there and back",
		explain: "Each problem is solved by its own program. The four answers have to be the same, and the solution of the last one has to become a solution of the first.",
		args:    []string{"chain", "examples/breakfast.cnf"},
		expect:  []string{"SAT 3 variables, 3 clauses a model? ✔ yes", "clique 18 vertices, 120 edges 6 joined two by two? ✔ yes 18,564 sets of 6", "vertex cover 18 vertices, 33 edges 12 that touch every edge? ✔ yes 18,564 sets of 12", "true coffee cake", "✔ the solution of each problem was turned into one of every other, and checked"},
	},
	{
		title:   "The same four times when the answer is no",
		explain: "Fifty billion sets of 14 vertices are too many to try, and cliques are grown one vertex at a time instead.",
		args:    []string{"chain", "examples/no-party.cnf"},
		status:  ExitNo,
		expect:  []string{"3-SAT 11 variables, 14 clauses a model? ✘ no", "14 joined two by two? ✘ no", "28 that touch every edge? ✘ no", "no model, no clique and no cover"},
	},
	{
		title:   "Tables for guests who do not get along",
		explain: "A colouring is a formula too: one variable for each guest and table. Two tables are not enough for three enemies.",
		args:    []string{"color", "examples/tables.col", "2"},
		status:  ExitNo,
		expect:  []string{"✘ no: 2 colours are not enough", "16 variables, 40 clauses"},
	},
	{
		title:   "With one more table",
		explain: "Three are enough, and the colouring is checked on the graph.",
		args:    []string{"color", "examples/tables.col", "3"},
		expect:  []string{"✔ yes", "colour 1", "colour 3"},
	},
	{
		title:   "A sudoku is 12,000 clauses",
		explain: "729 variables, one for each number in each cell. The solver knows nothing of puzzles, and a second formula, which asks for another solution, proves that there is only one.",
		args:    []string{"sudoku", "examples/puzzle.sudoku"},
		expect:  []string{"✔ satisfiable: 729 variables", "it is the only solution"},
	},
	{
		title:   "Where the hard formulas are",
		explain: "With few clauses almost every formula has a model that is easy to find. With many, a contradiction is soon found. Between them, around 4.3 clauses per variable, half of the formulas have a model, and the search takes the longest.",
		args:    []string{"sweep", "--vars", "50", "--runs", "60", "--from", "2", "--to", "8", "--step", "1"},
		expect:  []string{"60 random formulas per line, with 50 variables", "2.00 100 100%", "8.00 400 0%"},
	},
	{
		title:    "Where this search is hopeless",
		explain:  "Eight pigeons do not fit in seven holes. Anybody can see it, and the search goes through 7! arrangements to find out: 5,040 conflicts. With one pigeon and one hole more, eight times as many.",
		args:     []string{"generate", "pigeons", "--vars", "7"},
		expect:   []string{"c 8 pigeons in 7 holes", "p cnf 56 204"},
		maxLines: 1,
	},
	{
		title:   "The pigeons, counted",
		explain: "A search that learns nothing from its conflicts repeats them.",
		args:    []string{"solve", "-"},
		stdin:   14,
		status:  ExitNo,
		expect:  []string{"✘ unsatisfiable", "5,039 decisions", "5,040 conflicts"},
	},
}

// Demo plays every step of the tour and returns ExitOK, or ExitError at the first step whose output is not
// what the step describes. The sample files come from the program itself, so it runs anywhere.
func Demo(env Env, color bool) int {
	p := paint(color)
	inner := env
	inner.ReadFile = func(name string) ([]byte, error) {
		if rest, ok := strings.CutPrefix(name, "examples/"); ok {
			return fs.ReadFile(examples.Files, rest)
		}
		return env.ReadFile(name)
	}
	inner.Color = color
	outputs := []string{""}
	for i, step := range demoSteps {
		fmt.Fprintf(env.Stdout, "%s %s\n", p.cyan(fmt.Sprintf("━━ %d/%d", i+1, len(demoSteps))), p.bold(step.title))
		fmt.Fprintf(env.Stdout, "%s\n", p.dim(wrap(step.explain, 100, "   ")))
		before := ""
		if step.stdin > 0 {
			before = "sat " + quoteArgs(demoSteps[step.stdin-1].args) + " | "
		}
		fmt.Fprintf(env.Stdout, "%s %ssat %s\n", p.yellow("$"), before, quoteArgs(step.args))
		var out bytes.Buffer
		inner.Stdin = strings.NewReader(outputs[step.stdin])
		inner.Stdout, inner.Stderr = &out, &out
		status := Main(step.args, inner)
		outputs = append(outputs, stripANSI(out.String()))
		fmt.Fprint(env.Stdout, clip(out.String(), step.maxLines, step.tail))
		plain := squeeze(outputs[i+1])
		var missing []string
		for _, want := range step.expect {
			if !strings.Contains(plain, squeeze(want)) {
				missing = append(missing, want)
			}
		}
		if status != step.status || len(missing) > 0 {
			fmt.Fprintf(env.Stdout, "%s step %d exited with %d (expected %d)", p.red("✘"), i+1, status, step.status)
			if len(missing) > 0 {
				fmt.Fprintf(env.Stdout, " and did not print %q", missing)
			}
			fmt.Fprintln(env.Stdout)
			return ExitError
		}
		fmt.Fprintln(env.Stdout)
	}
	fmt.Fprintf(env.Stdout, "%s all %d steps showed what they describe.\n", p.green("✔"), len(demoSteps))
	return ExitOK
}

// clip keeps the first lines and the last tail lines of a text, and says how many are between them.
func clip(text string, lines, tail int) string {
	all := strings.SplitAfter(strings.TrimSuffix(text, "\n"), "\n")
	if lines == 0 || len(all) <= lines+tail {
		return text
	}
	between := len(all) - lines - tail
	end := strings.Join(all[len(all)-tail:], "")
	if tail > 0 {
		end += "\n"
	}
	return strings.Join(all[:lines], "") + fmt.Sprintf("   … %d more lines\n", between) + end
}

func wrap(text string, width int, indent string) string {
	var lines []string
	line := indent
	for _, word := range strings.Fields(text) {
		if len([]rune(line))+len([]rune(word))+1 > width && line != indent {
			lines = append(lines, strings.TrimRight(line, " "))
			line = indent
		}
		line += word + " "
	}
	return strings.Join(append(lines, strings.TrimRight(line, " ")), "\n")
}

func quoteArgs(args []string) string {
	out := make([]string, len(args))
	for i, a := range args {
		if a == "" || strings.ContainsAny(a, " |*()?+[]'\"$\\<>&;#") {
			a = "'" + a + "'"
		}
		out[i] = a
	}
	return strings.Join(out, " ")
}

// squeeze turns every run of blanks into one space, so that the expected text of a step does not depend on
// the width of a column.
func squeeze(s string) string { return strings.Join(strings.Fields(s), " ") }
