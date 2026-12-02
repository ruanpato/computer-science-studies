// Package cli is the command-line interface of the SAT solver and of the reductions, sat.
package cli

import (
	"errors"
	"fmt"
	"io"
	"os"
	"slices"
	"strconv"
	"strings"
	"time"

	sat "github.com/ruanpato/computer-science-studies/theory-of-computation/sat-and-reductions"
)

// Env is what a run of sat reads from and writes to.
type Env struct {
	Stdin    io.Reader
	Stdout   io.Writer
	Stderr   io.Writer
	ReadFile func(name string) ([]byte, error)
	Color    bool // colours are wanted; --no-color and NO_COLOR still turn them off
	Getenv   func(string) string
}

// Exit statuses.
const (
	ExitOK    = 0
	ExitNo    = 1 // the instance has no solution, or the limit ended the search
	ExitError = 2
)

const usage = `sat, a SAT solver and reductions between NP-complete problems

Usage: sat <command> [options] FILE

FILE is a formula in the DIMACS format (examples/party.cnf), a graph (examples/tables.col) or - for the standard input.

Solve
  solve FILE.cnf          a model of the formula, or that there is none, by the DPLL procedure
    --trace               every step of the search
    --branch RULE         how a literal is picked: weighted (the default), frequent or first
    --no-unit, --no-pure  without unit propagation, without the elimination of pure literals
    --limit N             give up after N decisions
  compare FILE.cnf        the same formula by every variant of the search, and by brute force when it is small

Reduce
  reduce TO FILE          write the instance of another problem, where TO is 3sat, clique or cover for a formula,
                          and cover or sat for a graph with the size of its clique
  chain FILE.cnf          SAT to 3-SAT to clique to vertex cover: solve each one, and bring each solution back
  dot FILE.cnf            the graph of the clique, for Graphviz

Graphs and puzzles
  clique FILE.col K       K vertices joined two by two
  cover FILE.col K        K vertices at most with an end of every edge
  color FILE.col K        K colours with two different ones at the ends of every edge, as a formula
  sudoku FILE             the solution of a puzzle of 4×4 or 9×9, as a formula
  K may come from the file, in a line "c k 3".

Generate and measure; the same --seed gives the same instances (1 when there is none)
  generate random|sat|unsat   a random formula: without a promise, satisfiable, or unsatisfiable
    --vars N --clauses M --width W      20 variables, 4.3 clauses per variable and 3 literals when not given
  generate pigeons        one pigeon more than holes; --vars gives the holes (4)
  generate sudoku         a puzzle with one solution; --side 2 or 3
  sweep                   random formulas with more and more clauses per variable
    --vars N --runs R --from A --to B --step S      40 variables, 100 formulas per line, from 2 to 8 by 0.5

  demo                    a scripted tour of every command, without input
  help                    this text

Options
  --no-color              no colours (the NO_COLOR variable does the same)

Commands that look for a solution exit with status 1 when there is none or when they give up. Mistakes in the
command line or in a file exit with status 2.
`

type options struct {
	search                           sat.Options
	trace, plain                     bool
	seed                             uint64
	vars, clauses, width, side, runs int
	from, to, step                   float64
	args                             []string
}

func parseOptions(args []string) (options, error) {
	o := options{seed: 1, vars: -1, clauses: -1, width: 3, side: 3, runs: 100, from: 2, to: 8, step: 0.5}
	for i := 0; i < len(args); i++ {
		a := args[i]
		value := func() (string, error) {
			if i+1 >= len(args) {
				return "", fmt.Errorf("%s needs a value", a)
			}
			i++
			return args[i], nil
		}
		whole := func(to *int, least int) error {
			text, err := value()
			if err != nil {
				return err
			}
			if *to, err = strconv.Atoi(text); err != nil || *to < least {
				return fmt.Errorf("%s takes a whole number from %d up, not %q", a, least, text)
			}
			return nil
		}
		ratio := func(to *float64) error {
			text, err := value()
			if err != nil {
				return err
			}
			if *to, err = strconv.ParseFloat(text, 64); err != nil || !(*to > 0 && *to <= 1000) {
				return fmt.Errorf("%s takes a number above 0 and up to 1000, not %q", a, text)
			}
			return nil
		}
		var err error
		switch a {
		case "--":
			o.args = append(o.args, args[i+1:]...)
			return o, nil
		case "--trace":
			o.trace = true
		case "--no-unit":
			o.search.NoUnit = true
		case "--no-pure":
			o.search.NoPure = true
		case "--no-color":
			o.plain = true
		case "--limit":
			err = whole(&o.search.Limit, 1)
		case "--vars":
			err = whole(&o.vars, 0)
		case "--clauses":
			err = whole(&o.clauses, 0)
		case "--width":
			err = whole(&o.width, 1)
		case "--side":
			if err = whole(&o.side, 2); err == nil && o.side > 3 {
				err = errors.New("--side takes 2, for puzzles of 4×4, or 3, for 9×9")
			}
		case "--runs":
			err = whole(&o.runs, 1)
		case "--from":
			err = ratio(&o.from)
		case "--to":
			err = ratio(&o.to)
		case "--step":
			err = ratio(&o.step)
		case "--seed":
			var text string
			if text, err = value(); err == nil {
				if o.seed, err = strconv.ParseUint(text, 10, 32); err != nil {
					err = fmt.Errorf("--seed takes a whole number from 0 to 4294967295, not %q", text)
				}
			}
		case "--branch":
			var text string
			if text, err = value(); err == nil {
				b := slices.Index(sat.Branches, text)
				if b < 0 {
					err = fmt.Errorf("--branch takes %s, not %q", strings.Join(sat.Branches, ", "), text)
				}
				o.search.Branch = sat.Branch(b)
			}
		default:
			if strings.HasPrefix(a, "--") {
				return o, fmt.Errorf("unknown option %s", a)
			}
			o.args = append(o.args, a)
		}
		if err != nil {
			return o, err
		}
	}
	return o, nil
}

// Main runs sat with the arguments after the program name and returns the exit status.
func Main(args []string, env Env) int {
	if env.Getenv == nil {
		env.Getenv = os.Getenv
	}
	if env.ReadFile == nil {
		env.ReadFile = os.ReadFile
	}
	if env.Stdin == nil {
		env.Stdin = strings.NewReader("")
	}
	if len(args) == 0 {
		fmt.Fprint(env.Stderr, usage)
		return ExitError
	}
	o, err := parseOptions(args[1:])
	if err != nil {
		fmt.Fprintf(env.Stderr, "sat: %v. Run sat help for the options.\n", err)
		return ExitError
	}
	r := &runner{env: env, o: o, p: paint(env.Color && !o.plain && env.Getenv("NO_COLOR") == "")}
	status, err := r.dispatch(args[0])
	if err != nil && !errors.Is(err, errShown) {
		fmt.Fprintf(env.Stderr, "%s %v\n", r.p.red("sat:"), err)
	}
	if err != nil {
		return ExitError
	}
	return status
}

// errShown is the error of a mistake that was already printed.
var errShown = errors.New("shown")

type runner struct {
	env Env
	o   options
	p   paint
}

func (r *runner) out(format string, a ...any) { fmt.Fprintf(r.env.Stdout, format, a...) }

func (r *runner) dispatch(command string) (int, error) {
	commands := map[string]struct {
		least, most int // arguments
		example     string
		run         func() (int, error)
	}{
		"solve":    {1, 1, "examples/party.cnf", r.solve},
		"compare":  {1, 1, "examples/party.cnf", r.compare},
		"reduce":   {2, 2, "clique examples/breakfast.cnf", r.reduce},
		"chain":    {1, 1, "examples/party.cnf", r.chain},
		"dot":      {1, 1, "examples/breakfast.cnf", r.dot},
		"clique":   {1, 2, "examples/tables.col 3", r.clique},
		"cover":    {1, 2, "examples/tables.col 5", r.cover},
		"color":    {1, 2, "examples/tables.col 3", r.colour},
		"sudoku":   {1, 1, "examples/puzzle.sudoku", r.sudoku},
		"generate": {1, 1, "unsat --vars 10 --clauses 60", r.generate},
		"sweep":    {0, 0, "--vars 30 --runs 50", r.sweep},
		"demo":     {0, 0, "", func() (int, error) { return Demo(r.env, bool(r.p)), nil }},
		"help": {0, 99, "", func() (int, error) {
			r.out("%s", usage)
			return ExitOK, nil
		}},
	}
	if command == "-h" || command == "--help" {
		command = "help"
	}
	c, ok := commands[command]
	if !ok {
		return 0, fmt.Errorf("unknown command %q; run sat help for the commands", command)
	}
	if n := len(r.o.args); n < c.least || n > c.most {
		few := map[bool]string{true: "more", false: "fewer"}[n < c.least]
		return 0, fmt.Errorf("%s needs %s arguments, as in: sat %s %s", command, few, command, c.example)
	}
	return c.run()
}

// read reads a file and gives it to a parser; it prints a mistake inside the file with its line.
func read[T any](r *runner, name string, parse func(string) (T, error)) (T, error) {
	var none T
	var data []byte
	var err error
	if name == "-" {
		data, err = io.ReadAll(r.env.Stdin)
		name = "standard input"
	} else {
		data, err = r.env.ReadFile(name)
	}
	if err != nil {
		for next := errors.Unwrap(err); next != nil; next = errors.Unwrap(err) {
			err = next
		}
		return none, fmt.Errorf("cannot read %s: %v", name, err)
	}
	out, err := parse(string(data))
	var at *sat.ParseError
	if errors.As(err, &at) {
		fmt.Fprintf(r.env.Stderr, "%s:%d: %s %s\n", name, at.Line, r.p.red("error:"), at.Msg)
		if line := strings.TrimRight(strings.Split(string(data), "\n")[at.Line-1], "\r"); line != "" {
			fmt.Fprintf(r.env.Stderr, "  %s\n", line)
		}
		return none, errShown
	}
	return out, err
}

// graph reads the graph of the first argument and the size of the second or of the file.
func (r *runner) graph(what string) (*sat.Graph, int, error) {
	g, err := read(r, r.o.args[0], sat.ParseGraph)
	if err != nil {
		return nil, 0, err
	}
	if len(r.o.args) < 2 {
		if g.K < 0 {
			return nil, 0, fmt.Errorf("how many %s? Write the number after the file, or in the file as \"c k 3\"", what)
		}
		return g, g.K, nil
	}
	k, err := strconv.Atoi(r.o.args[1])
	if err != nil || k < 0 {
		return nil, 0, fmt.Errorf("the number of %s is a whole number from 0 up, not %q", what, r.o.args[1])
	}
	return g, k, nil
}

// thousands writes a number with commas, as in 47,176,870.
func thousands(n int) string {
	s := strconv.Itoa(n)
	for i := len(s) - 3; i > 0; i -= 3 {
		s = s[:i] + "," + s[i:]
	}
	return s
}

// count writes a number and a noun, in the plural when the number is not 1.
func count(n int, noun string) string {
	if n == 1 {
		return "1 " + noun
	}
	if strings.HasSuffix(noun, "x") {
		return thousands(n) + " " + strings.TrimSuffix(noun, "ex") + "ices"
	}
	return thousands(n) + " " + noun + "s"
}

func size(f *sat.Formula) string {
	return count(f.Vars, "variable") + ", " + count(len(f.Clauses), "clause")
}

func graphSize(g *sat.Graph) string {
	return count(g.N, "vertex") + ", " + count(len(g.Edges()), "edge")
}

func (r *runner) status(s sat.Status) string {
	switch s {
	case sat.Satisfiable:
		return r.p.green("✔ satisfiable")
	case sat.Unsatisfiable:
		return r.p.red("✘ unsatisfiable")
	}
	return r.p.yellow("? no answer")
}

func exit(found bool) int {
	if found {
		return ExitOK
	}
	return ExitNo
}

// list writes the first items of a long list.
func list(items []string, most int) string {
	if len(items) == 0 {
		return "none"
	}
	if len(items) > most {
		return fmt.Sprintf("%s … and %d more", strings.Join(items[:most], " "), len(items)-most)
	}
	return strings.Join(items, " ")
}

// model writes the variables that a model makes true and false.
func (r *runner) model(f *sat.Formula, m sat.Model) {
	var yes, no []string
	for v := 1; v < len(m); v++ {
		if m[v] {
			yes = append(yes, f.LiteralString(v))
		} else {
			no = append(no, f.LiteralString(v))
		}
	}
	r.out("  %s  %s\n  %s  %s\n", r.p.green("true "), list(yes, 30), r.p.dim("false"), list(no, 30))
}

func search(s sat.Stats) string {
	return fmt.Sprintf("%s, %s, %s, %s", count(s.Decisions, "decision"), count(s.Units, "unit"), count(s.Pures, "pure literal"), count(s.Conflicts, "conflict"))
}

func (r *runner) solve() (int, error) {
	f, err := read(r, r.o.args[0], sat.ParseCNF)
	if err != nil {
		return 0, err
	}
	o := r.o.search
	if r.o.trace {
		for i, c := range f.Clauses {
			r.out("  %s %s\n", r.p.dim(fmt.Sprintf("%3d", i+1)), f.ClauseString(c))
		}
		r.out("\n")
		o.Trace = func(e sat.Event) { r.event(f, e) }
	}
	res := sat.Solve(f, o)
	if r.o.trace {
		r.out("\n")
	}
	r.out("  %s: %s\n  %s\n", r.status(res.Status), size(f), search(res.Stats))
	switch res.Status {
	case sat.Satisfiable:
		r.model(f, res.Model)
	case sat.Unknown:
		r.out("  the limit of %s ran out; --limit sets another\n", count(o.Limit, "decision"))
	}
	return exit(res.Status == sat.Satisfiable), nil
}

func (r *runner) event(f *sat.Formula, e sat.Event) {
	literal := ""
	if e.Literal != 0 {
		literal = r.p.bold(f.LiteralString(e.Literal))
	}
	text := ""
	switch e.Kind {
	case sat.Decide:
		text = r.p.yellow("try ") + literal
	case sat.Flip:
		text = r.p.yellow("then ") + literal
	case sat.Unit:
		text = literal + r.p.dim(fmt.Sprintf(" is forced by clause %d", e.Clause+1))
	case sat.Pure:
		text = literal + r.p.dim(" is pure")
	case sat.Conflict:
		text = r.p.red(fmt.Sprintf("✘ clause %d is false", e.Clause+1))
	case sat.Done:
		text = r.p.green("✔ every clause is true")
	}
	depth := e.Depth
	if e.Kind == sat.Decide || e.Kind == sat.Flip {
		depth--
	}
	r.out("  %s%s\n", strings.Repeat(r.p.dim("│ "), depth), text)
}

func (r *runner) compare() (int, error) {
	f, err := read(r, r.o.args[0], sat.ParseCNF)
	if err != nil {
		return 0, err
	}
	limit := r.o.search.Limit
	if limit == 0 {
		limit = 1_000_000
	}
	r.out("  %s\n\n", size(f))
	gr := grid{header: []string{"search", "branch", "answer", "decisions", "units", "pure", "conflicts"}}
	answers := map[string]bool{}
	found := false
	for _, rules := range []struct {
		name string
		o    sat.Options
	}{
		{"units and pure literals", sat.Options{}},
		{"units", sat.Options{NoPure: true}},
		{"pure literals", sat.Options{NoUnit: true}},
		{"decisions only", sat.Options{NoUnit: true, NoPure: true}},
	} {
		for b, name := range sat.Branches {
			o := rules.o
			o.Branch, o.Limit = sat.Branch(b), limit
			res := sat.Solve(f, o)
			answer := res.Status.String()
			if res.Status == sat.Unknown {
				answer = "gave up"
			} else {
				answers[answer] = true
			}
			found = found || res.Status == sat.Satisfiable
			gr.rows = append(gr.rows, []string{rules.name, name, answer, thousands(res.Decisions), thousands(res.Units), thousands(res.Pures), thousands(res.Conflicts)})
		}
	}
	if f.Vars <= sat.MaxBruteVars {
		_, models, err := sat.BruteForce(f)
		if err != nil {
			return 0, err
		}
		answer := map[bool]string{true: sat.Satisfiable.String(), false: sat.Unsatisfiable.String()}[models > 0]
		answers[answer] = true
		found = found || models > 0
		gr.rows = append(gr.rows, []string{"brute force", "", answer, "", "", "", ""})
		defer r.out("\n  brute force: %s among %s assignments\n", count(models, "model"), thousands(1<<f.Vars))
	}
	gr.colour = r.header
	r.out("%s", gr)
	if len(answers) > 1 {
		return 0, errors.New("the searches do not agree")
	}
	return exit(found), nil
}

func (r *runner) header(row, _ int, text string) string {
	if row < 0 {
		return r.p.bold(text)
	}
	return text
}

func (r *runner) reduce() (int, error) {
	to, name := r.o.args[0], r.o.args[1]
	if to != "3sat" && to != "clique" && to != "cover" && to != "sat" {
		return 0, fmt.Errorf("reduce writes a 3sat, clique, cover or sat instance, not %q", to)
	}
	if strings.HasSuffix(name, ".col") || to == "sat" {
		if to != "cover" && to != "sat" {
			return 0, fmt.Errorf("a graph becomes a cover or a sat instance, not %q", to)
		}
		g, err := read(r, name, sat.ParseGraph)
		if err != nil {
			return 0, err
		}
		if g.K < 0 {
			return 0, errors.New("the size of the clique is missing: write it in the file as \"c k 3\"")
		}
		if to == "sat" {
			r.out("%s", sat.CliqueToSAT(g, g.K).Formula.CNF(fmt.Sprintf("A clique of %d among %d vertices: variable (i-1)*%d + v says that vertex v is the i-th.", g.K, g.N, g.N)))
			return ExitOK, nil
		}
		return ExitOK, r.writeCover(g, g.K)
	}
	f, err := read(r, name, sat.ParseCNF)
	if err != nil {
		return 0, err
	}
	three := sat.ToThreeSAT(f).Formula
	if to == "3sat" {
		r.out("%s", three.CNF(fmt.Sprintf("A model of this formula is a model of the first one in the variables from 1 to %d.", f.Vars)))
		return ExitOK, nil
	}
	c := sat.ToClique(three)
	if to == "clique" {
		r.out("%s", c.Graph.DIMACS(fmt.Sprintf("A clique of %d vertices gives a model: make its literals true.", c.K)))
		return ExitOK, nil
	}
	return ExitOK, r.writeCover(c.Graph, c.K)
}

func (r *runner) writeCover(g *sat.Graph, k int) error {
	c := sat.ToCover(g, k)
	if c.K < 0 {
		return fmt.Errorf("a clique of %d among %d vertices: there is none, and no cover has a negative size", k, g.N)
	}
	r.out("%s", c.Graph.DIMACS(fmt.Sprintf("The vertices outside a cover of %d are a clique of %d in the first graph.", c.K, k)))
	return nil
}

// findClique looks for a clique by trying every set, or by the search that grows one when there are too many sets,
// and says which.
func findClique(g *sat.Graph, k int) ([]int, bool, string) {
	if set, found, err := g.FindClique(k); err == nil {
		return set, found, fmt.Sprintf("%s of %d", count(sat.Subsets(g.N, k), "set"), k)
	}
	set, found := g.SearchClique(k)
	return set, found, "by growing cliques"
}

// findCover does the same for a vertex cover, which is what a clique of the complement leaves outside.
func findCover(g *sat.Graph, k int) ([]int, bool, string) {
	if set, found, err := g.FindCover(k); err == nil {
		return set, found, fmt.Sprintf("%s of %d", count(sat.Subsets(g.N, min(k, g.N)), "set"), min(k, g.N))
	}
	h := g.Complement()
	set, found := h.SearchClique(g.N - k)
	if !found {
		return nil, false, "by growing cliques outside it"
	}
	return sat.ToCover(h, g.N-k).Extend(set), true, "by growing cliques outside it"
}

func (r *runner) chain() (int, error) {
	f, err := read(r, r.o.args[0], sat.ParseCNF)
	if err != nil {
		return 0, err
	}
	three := sat.ToThreeSAT(f)
	if len(three.Formula.Clauses)*3 > 300 {
		return 0, fmt.Errorf("the graph would have %s; chain takes formulas that give 300 at most", count(len(three.Formula.Clauses)*3, "vertex"))
	}
	clique := sat.ToClique(three.Formula)
	cover := sat.ToCover(clique.Graph, clique.K)

	first := sat.Solve(f, r.o.search)
	second := sat.Solve(three.Formula, r.o.search)
	if first.Status == sat.Unknown || second.Status == sat.Unknown {
		return 0, fmt.Errorf("the limit of %s ran out", count(r.o.search.Limit, "decision"))
	}
	inClique, hasClique, howClique := findClique(clique.Graph, clique.K)
	inCover, hasCover, howCover := findCover(cover.Graph, cover.K)
	yes := func(b bool) string { return map[bool]string{true: "✔ yes", false: "✘ no"}[b] }
	gr := grid{header: []string{"problem", "instance", "question", "answer", "how"}, rows: [][]string{
		{"SAT", size(f), "a model?", yes(first.Status == sat.Satisfiable), count(first.Decisions, "decision")},
		{"3-SAT", size(three.Formula), "a model?", yes(second.Status == sat.Satisfiable), count(second.Decisions, "decision")},
		{"clique", graphSize(clique.Graph), fmt.Sprintf("%s joined two by two?", thousands(clique.K)), yes(hasClique), howClique},
		{"vertex cover", graphSize(cover.Graph), fmt.Sprintf("%s that touch every edge?", thousands(cover.K)), yes(hasCover), howCover},
	}}
	gr.colour = func(row, col int, text string) string {
		switch {
		case row < 0:
			return r.p.bold(text)
		case col == 3 && strings.HasPrefix(text, "✔"):
			return r.p.green(text)
		case col == 3:
			return r.p.red(text)
		}
		return text
	}
	r.out("%s\n", gr)
	found := first.Status == sat.Satisfiable
	if (second.Status == sat.Satisfiable) != found || hasClique != found || hasCover != found {
		return 0, errors.New("the four answers are not the same")
	}
	if !found {
		r.out("  the same answer four times: no model, no clique and no cover\n")
		return ExitNo, nil
	}
	// The cover goes all the way back, and the model all the way forth.
	outside := cover.Back(inCover)
	names := make([]string, len(outside))
	for i, v := range outside {
		names[i] = clique.Graph.Name(v)
	}
	model := three.Back(clique.Back(outside))
	forth := clique.Extend(three.Extend(first.Model))
	for _, err := range []error{
		cover.Graph.CheckCover(inCover, cover.K),
		clique.Graph.CheckClique(inClique, clique.K),
		clique.Graph.CheckClique(outside, clique.K),
		three.Formula.Check(clique.Back(outside)),
		f.Check(three.Back(second.Model)),
		f.Check(model),
		three.Formula.Check(three.Extend(first.Model)),
		clique.Graph.CheckClique(forth, clique.K),
		cover.Graph.CheckCover(cover.Extend(forth), cover.K),
	} {
		if err != nil {
			return 0, fmt.Errorf("a solution did not survive a reduction: %v", err)
		}
	}
	r.out("  from the cover back to a model of the first formula\n")
	r.out("  %s  %s of the %s, as literal.clause\n", r.p.cyan("outside the cover"), list(names, 8), count(len(names), "vertex"))
	r.model(f, model)
	r.out("  %s the solution of each problem was turned into one of every other, and checked\n", r.p.green("✔"))
	return ExitOK, nil
}

func (r *runner) dot() (int, error) {
	f, err := read(r, r.o.args[0], sat.ParseCNF)
	if err != nil {
		return 0, err
	}
	c := sat.ToClique(f)
	in := map[int]bool{}
	if res := sat.Solve(f, r.o.search); res.Status == sat.Satisfiable {
		for _, v := range c.Extend(res.Model) {
			in[v] = true
		}
	}
	r.out("graph clique {\n  label=\"a clique of %d, if there is one, is filled\";\n  node [shape=circle];\n", c.K)
	for i, clause := range f.Clauses {
		r.out("  subgraph cluster_%d {\n    label=%q;\n", i+1, f.ClauseString(clause))
		for v := 1; v <= c.Graph.N; v++ {
			if c.Clause[v] == i {
				style := ""
				if in[v] {
					style = ", style=filled, fillcolor=gold"
				}
				r.out("    %d [label=%q%s];\n", v, f.LiteralString(c.Literal[v]), style)
			}
		}
		r.out("  }\n")
	}
	for _, e := range c.Graph.Edges() {
		style := ""
		if in[e[0]] && in[e[1]] {
			style = " [penwidth=3]"
		}
		r.out("  %d -- %d%s;\n", e[0], e[1], style)
	}
	r.out("}\n")
	return ExitOK, nil
}

func (r *runner) names(g *sat.Graph, set []int) string {
	names := make([]string, len(set))
	for i, v := range set {
		names[i] = g.Name(v)
	}
	return r.p.bold(list(names, 30))
}

func (r *runner) clique() (int, error) {
	g, k, err := r.graph("vertices")
	if err != nil {
		return 0, err
	}
	set, found, how := findClique(g, k)
	if !found {
		r.out("  %s: no %s of the graph are joined two by two (%s; %s)\n", r.p.red("✘ no"), count(k, "vertex"), graphSize(g), how)
		return ExitNo, nil
	}
	if err := g.CheckClique(set, k); err != nil {
		return 0, err
	}
	r.out("  %s: %s (%s; %s)\n", r.p.green("✔ yes"), r.names(g, set), graphSize(g), how)
	return ExitOK, nil
}

func (r *runner) cover() (int, error) {
	g, k, err := r.graph("vertices")
	if err != nil {
		return 0, err
	}
	set, found, how := findCover(g, k)
	if !found {
		r.out("  %s: no %s touch every edge (%s; %s)\n", r.p.red("✘ no"), count(k, "vertex"), graphSize(g), how)
		return ExitNo, nil
	}
	if err := g.CheckCover(set, k); err != nil {
		return 0, err
	}
	r.out("  %s: %s (%s; %s)\n", r.p.green("✔ yes"), r.names(g, set), graphSize(g), how)
	return ExitOK, nil
}

func (r *runner) colour() (int, error) {
	g, k, err := r.graph("colours")
	if err != nil {
		return 0, err
	}
	if g.N*k > sat.MaxVars/10 {
		return 0, fmt.Errorf("%d colours for %d vertices are too much for this program", k, g.N)
	}
	c := sat.ColouringToSAT(g, k)
	res := sat.Solve(c.Formula, r.o.search)
	about := fmt.Sprintf("%s; a formula with %s; %s", graphSize(g), size(c.Formula), count(res.Decisions, "decision"))
	switch res.Status {
	case sat.Unknown:
		return 0, fmt.Errorf("no answer after %s", count(res.Decisions, "decision"))
	case sat.Unsatisfiable:
		r.out("  %s: %s are not enough (%s)\n", r.p.red("✘ no"), count(k, "colour"), about)
		return ExitNo, nil
	}
	colours := c.Back(res.Model)
	if err := g.CheckColouring(colours, k); err != nil {
		return 0, err
	}
	r.out("  %s: %s\n", r.p.green("✔ yes"), about)
	for i := 1; i <= k; i++ {
		var set []int
		for v := 1; v <= g.N; v++ {
			if colours[v] == i {
				set = append(set, v)
			}
		}
		r.out("  %s  %s\n", r.p.cyan(fmt.Sprintf("colour %d", i)), r.names(g, set))
	}
	return ExitOK, nil
}

func (r *runner) sudoku() (int, error) {
	s, err := read(r, r.o.args[0], sat.ParseSudoku)
	if err != nil {
		return 0, err
	}
	f := s.ToSAT()
	solution, only, res := s.Solve(r.o.search)
	if res.Status == sat.Unknown {
		return 0, fmt.Errorf("no answer after %s", count(res.Decisions, "decision"))
	}
	r.out("  %s: %s\n  %s\n", r.status(res.Status), size(f), search(res.Stats))
	if solution == nil {
		r.out("  the puzzle has no solution\n")
		return ExitNo, nil
	}
	if err := s.Check(solution); err != nil {
		return 0, err
	}
	before, after := strings.Split(s.String(), "\n"), strings.Split(solution.String(), "\n")
	for i := range before[:len(before)-1] {
		middle := "   "
		if i == len(before)/2 {
			middle = " → "
		}
		r.out("\n  %s%s  %s  %s", r.p.dim(before[i]), strings.Repeat(" ", max(0, len(before[0])-len(before[i]))), middle, after[i])
	}
	r.out("\n\n")
	if only {
		r.out("  it is the only solution: the formula that asks for another one is unsatisfiable\n")
	} else {
		r.out("  it is not the only solution\n")
	}
	return ExitOK, nil
}

func (r *runner) generate() (int, error) {
	kind := r.o.args[0]
	vars, clauses, width := r.o.vars, r.o.clauses, r.o.width
	random := sat.NewRand(r.o.seed)
	switch kind {
	case "sudoku":
		n := r.o.side * r.o.side
		s := sat.RandomSudoku(random, r.o.side)
		r.out("# A puzzle of %d×%d with one solution: sat generate sudoku --side %d --seed %d\n%s", n, n, r.o.side, r.o.seed, s)
		return ExitOK, nil
	case "pigeons":
		if vars < 0 {
			vars = 4
		}
		if vars > 100 {
			return 0, fmt.Errorf("%d holes are too many: the most is 100", vars)
		}
		r.out("%s", sat.Pigeonhole(vars).CNF(fmt.Sprintf("%s in %s, one per hole: unsatisfiable", count(vars+1, "pigeon"), count(vars, "hole"))))
		return ExitOK, nil
	}
	if vars < 0 {
		vars = 20
	}
	if clauses < 0 {
		clauses = int(4.3*float64(vars) + 0.5)
	}
	var f *sat.Formula
	var err error
	what := ""
	switch kind {
	case "random":
		f, err = sat.Random(random, vars, clauses, width)
		what = "random"
	case "sat":
		f, _, err = sat.RandomSatisfiable(random, vars, clauses, width)
		what = "satisfiable"
	case "unsat":
		f, err = sat.RandomUnsatisfiable(random, vars, clauses, width)
		what = "unsatisfiable"
	default:
		return 0, fmt.Errorf("generate makes random, sat, unsat, pigeons or sudoku, not %q", kind)
	}
	if err != nil {
		return 0, err
	}
	r.out("%s", f.CNF(fmt.Sprintf("%s: sat generate %s --vars %d --clauses %d --width %d --seed %d", what, kind, vars, clauses, width, r.o.seed)))
	return ExitOK, nil
}

func (r *runner) sweep() (int, error) {
	vars := r.o.vars
	if vars < 0 {
		vars = 40
	}
	var ratios []float64
	for i := 0; ; i++ {
		ratio := r.o.from + float64(i)*r.o.step
		if ratio > r.o.to+1e-9 {
			break
		}
		if i == 1000 {
			return 0, errors.New("more than 1000 lines; choose a larger --step")
		}
		ratios = append(ratios, ratio)
	}
	points, err := sat.Sweep(r.o.seed, vars, r.o.runs, ratios, r.o.search)
	if err != nil {
		return 0, err
	}
	most := 1
	for _, p := range points {
		most = max(most, p.Median)
	}
	gr := grid{header: []string{"clauses/vars", "clauses", "satisfiable", "decisions", "most", "ms", "median of the decisions"}}
	for _, p := range points {
		gr.rows = append(gr.rows, []string{
			strconv.FormatFloat(p.Ratio, 'f', 2, 64), thousands(p.Clauses), fmt.Sprintf("%3d%%", (100*p.Satisfiable+p.Runs/2)/p.Runs),
			thousands(p.Median), thousands(p.Most), fmt.Sprintf("%.2f", float64(p.Time)/float64(time.Millisecond)),
			strings.Repeat("█", (40*p.Median+most/2)/most),
		})
	}
	gr.colour = func(row, col int, text string) string {
		switch {
		case row < 0:
			return r.p.bold(text)
		case col == 6:
			return r.p.yellow(text)
		}
		return text
	}
	r.out("  %d random formulas per line, with %d variables and 3 literals per clause, seed %d\n\n%s", r.o.runs, vars, r.o.seed, gr)
	return ExitOK, nil
}
