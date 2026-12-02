// Package cli is the command-line interface of the language: tatu.
package cli

import (
	"errors"
	"fmt"
	"io"
	"os"
	"path/filepath"
	"strconv"
	"strings"

	"github.com/ruanpato/computer-science-studies/compilers/back-end/compiler"
	"github.com/ruanpato/computer-science-studies/compilers/back-end/sim"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/interp"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/sema"
	"github.com/ruanpato/computer-science-studies/compilers/tatu-language/diagnose"
	"github.com/ruanpato/computer-science-studies/compilers/tatu-language/internal/term"
	"github.com/ruanpato/computer-science-studies/compilers/tatu-language/measure"
	"github.com/ruanpato/computer-science-studies/compilers/tatu-language/samples"
)

// Env is what a run of tatu reads from and writes to.
type Env struct {
	Stdin  io.Reader
	Stdout io.Writer
	Stderr io.Writer
	Color  bool // colours are wanted; --no-color and NO_COLOR still turn them off
	Getenv func(string) string
}

// Exit statuses of tatu itself; run passes on the status of the program instead.
const (
	ExitOK       = 0
	ExitRejected = 1 // a program has errors, or a sample printed something else
	ExitError    = 2 // a mistake on the command line, or a tool that is missing
)

const usage = `tatu, the playground of the Tatu language

Usage: tatu <command> [options] [FILE]

  run FILE           compile a program and run it in RARS; its exit status is the one of the command
    --interpret      run it with the interpreter of the semantic analysis, which needs no RARS
    --no-opt         compile without the optimiser
    --stats          then say what the run cost: instructions, loads, stores and stack
  show FILE          print a program in colours
  samples [NAME...]  compile and run the sample programs and check what each prints
  compare [NAME]     a compiled sample next to the same routine written by hand in RISC-V: instructions,
                     stack and hit rates in the cache simulator; NAME is factorial, stirling-first or
                     stirling-second, and all three without it
    --size N         up to N! or N rows, instead of the size in the sample
    --traces DIR     keep the memory traces in DIR
  beside NAME        the two routines of a comparison, side by side
  demo               a scripted tour of every command, without input
  help               this text

FILE is a Tatu program, a sample such as samples/gcd.tatu, or - for standard input; --text TEXT gives the
program on the command line. --no-color turns colours off, and the NO_COLOR variable does the same.

Exit status: 0 when all is well, 1 when a program has errors or a sample prints something else, 2 for a
mistake on the command line; run gives the exit status of the program.
`

var errNoRARS = errors.New("rars is not on the PATH: run this in the riscv image, with ./run compilers/tatu-language run")

type options struct {
	text       string
	hasText    bool
	interpret  bool
	noOpt      bool
	stats      bool
	size       int
	traces     string
	plainColor bool
	args       []string
}

// The options of each command, besides --no-color.
var accepts = map[string]string{
	"run": "--text --interpret --no-opt --stats", "show": "--text", "samples": "", "compare": "--size --traces",
	"beside": "", "demo": "", "help": "",
}

func parseOptions(command string, args []string) (options, error) {
	var o options
	for i := 0; i < len(args); i++ {
		a := args[i]
		if a == "--no-color" {
			o.plainColor = true
			continue
		}
		if a == "-" || !strings.HasPrefix(a, "-") {
			o.args = append(o.args, a)
			continue
		}
		if !strings.Contains(" "+accepts[command]+" ", " "+a+" ") {
			return o, fmt.Errorf("%s has no option %s", command, a)
		}
		value := ""
		if a == "--text" || a == "--size" || a == "--traces" {
			if i+1 >= len(args) {
				return o, fmt.Errorf("%s needs a value", a)
			}
			i++
			value = args[i]
		}
		switch a {
		case "--text":
			o.text, o.hasText = value, true
		case "--interpret":
			o.interpret = true
		case "--no-opt":
			o.noOpt = true
		case "--stats":
			o.stats = true
		case "--traces":
			o.traces = value
		case "--size":
			n, err := strconv.Atoi(value)
			if err != nil || n < 1 {
				return o, fmt.Errorf("--size takes a number from 1, not %q", value)
			}
			o.size = n
		}
	}
	return o, nil
}

// Main runs tatu with the arguments after the program name and returns the exit status.
func Main(args []string, env Env) int {
	if env.Getenv == nil {
		env.Getenv = os.Getenv
	}
	if len(args) == 0 {
		fmt.Fprint(env.Stderr, usage)
		return ExitError
	}
	command := args[0]
	if command == "-h" || command == "--help" {
		command = "help"
	}
	if _, known := accepts[command]; !known {
		fmt.Fprintf(env.Stderr, "tatu: there is no command %q; run tatu help for the commands.\n", command)
		return ExitError
	}
	o, err := parseOptions(command, args[1:])
	if err != nil {
		fmt.Fprintf(env.Stderr, "tatu: %v; run tatu help for the options.\n", err)
		return ExitError
	}
	r := &runner{env: env, o: o, p: term.Paint(env.Color && !o.plainColor && env.Getenv("NO_COLOR") == "")}
	var status int
	switch command {
	case "run":
		status, err = r.run()
	case "show":
		status, err = r.show()
	case "samples":
		status, err = r.samples()
	case "compare":
		status, err = r.compare()
	case "beside":
		status, err = r.beside()
	case "demo":
		status = Demo(env, r.p)
	case "help":
		r.out("%s", usage)
	}
	if err != nil {
		fmt.Fprintf(env.Stderr, "%s %v\n", r.p.Red("tatu:"), err)
		return ExitError
	}
	return status
}

type runner struct {
	env Env
	o   options
	p   term.Paint
}

func (r *runner) out(format string, a ...any) { fmt.Fprintf(r.env.Stdout, format, a...) }

// input reads the one program of the command line: a file, a sample, standard input or --text.
func (r *runner) input(command string) (name, src string, err error) {
	switch {
	case r.o.hasText && len(r.o.args) == 0:
		return "text", r.o.text, nil
	case r.o.hasText || len(r.o.args) > 1:
		return "", "", fmt.Errorf("%s takes one program", command)
	case len(r.o.args) == 0:
		return "", "", fmt.Errorf("%s needs a program: a file, as in tatu %s samples/gcd.tatu, - for standard input, or --text TEXT", command, command)
	}
	name = r.o.args[0]
	if name == "-" {
		data, err := io.ReadAll(r.env.Stdin)
		return "standard input", string(data), err
	}
	data, err := os.ReadFile(name)
	if err == nil {
		return name, string(data), nil
	}
	if s, ok := samples.Find(name); ok {
		return "samples/" + s.Name + ".tatu", s.Source, nil
	}
	var pe *os.PathError
	if errors.As(err, &pe) {
		err = pe.Err
	}
	return "", "", fmt.Errorf("cannot read %s: %v", name, err)
}

func (r *runner) show() (int, error) {
	_, src, err := r.input("show")
	if err != nil {
		return ExitError, err
	}
	r.out("%s", diagnose.Highlight(src, r.p))
	if !strings.HasSuffix(src, "\n") {
		r.out("\n")
	}
	return ExitOK, nil
}

// rejected writes the problems of a program on standard error.
func (r *runner) rejected(name, src string, err error) (int, error) {
	problems := diagnose.Problems(src, err)
	if len(problems) == 0 {
		return ExitError, err
	}
	for _, pr := range problems {
		fmt.Fprint(r.env.Stderr, diagnose.Format(name, src, pr, r.p))
	}
	what := "1 error"
	if len(problems) > 1 {
		what = fmt.Sprintf("%d errors", len(problems))
	}
	fmt.Fprintf(r.env.Stderr, "%s %s: %s; the program did not run\n", r.p.Red("✘"), name, what)
	return ExitRejected, nil
}

func (r *runner) run() (int, error) {
	name, src, err := r.input("run")
	if err != nil {
		return ExitError, err
	}
	if r.o.interpret {
		if r.o.stats || r.o.noOpt {
			return ExitError, errors.New("--interpret does not compile, so it goes without --no-opt and --stats")
		}
		return r.interpret(name, src)
	}
	o := compiler.Default()
	if r.o.noOpt {
		o.Passes = nil
	}
	res, err := compiler.Compile(src, o)
	if err != nil {
		return r.rejected(name, src, err)
	}
	if !sim.Available() {
		return ExitError, fmt.Errorf("%w, or add --interpret", errNoRARS)
	}
	asm := res.Asm.String()
	got, err := sim.Execute(asm, strings.NewReader(""))
	if err != nil {
		if strings.Contains(err.Error(), "address out of range") {
			return ExitError, errors.New("the stack ran out: the calls of the program are nested too deep, or never end")
		}
		return ExitError, err
	}
	r.out("%s", got.Stdout)
	if pr, ok := diagnose.Runtime(got.Stderr); ok {
		fmt.Fprint(r.env.Stderr, diagnose.Format(name, src, pr, r.p))
		return got.Status, nil
	}
	fmt.Fprint(r.env.Stderr, got.Stderr)
	if r.o.stats {
		if err := r.stats(asm, res.Asm.Instructions()); err != nil {
			return ExitError, err
		}
	}
	return got.Status, nil
}

func (r *runner) stats(asm string, written int) error {
	dir, err := os.MkdirTemp("", "tatu")
	if err != nil {
		return err
	}
	defer os.RemoveAll(dir)
	trace := filepath.Join(dir, "run.trace")
	if _, err := sim.Record(asm, trace, strings.NewReader("")); err != nil {
		return err
	}
	f, err := os.Open(trace)
	if err != nil {
		return err
	}
	defer f.Close()
	accesses, err := sim.ParseTrace(f)
	if err != nil {
		return err
	}
	c := sim.Count(accesses)
	fmt.Fprintln(r.env.Stderr, r.p.Dim(fmt.Sprintf("— %d instructions of assembly, %d run; %d loads, %d stores; %d bytes of stack",
		written, c.Fetches, c.Reads, c.Writes, (c.StackBytes+15)/16*16)))
	return nil
}

func (r *runner) interpret(name, src string) (int, error) {
	s, err := sema.Analyse(src, sema.Options{})
	if err != nil {
		return r.rejected(name, src, err)
	}
	res, err := interp.Run(s.Tree, r.env.Stdout, interp.Options{})
	var re *interp.RuntimeError
	switch {
	case errors.As(err, &re):
		pr := diagnose.Problem{Line: re.Pos.Line, Column: re.Pos.Column, Stage: "runtime error", Message: re.Message}
		fmt.Fprint(r.env.Stderr, diagnose.Format(name, src, pr, r.p))
		return ExitRejected, nil
	case err != nil:
		return ExitError, err
	case res.HasInt:
		return int(uint8(res.Value)), nil
	}
	return ExitOK, nil
}

// samples compiles each sample with and without the optimiser, runs both in RARS, and compares what they
// print with the expected text.
func (r *runner) samples() (int, error) {
	list := samples.All()
	if len(r.o.args) > 0 {
		list = nil
		for _, name := range r.o.args {
			s, ok := samples.Find(name)
			if !ok {
				return ExitError, fmt.Errorf("no sample is called %s; the samples are %s", name, sampleNames())
			}
			list = append(list, s)
		}
	}
	if !sim.Available() {
		return ExitError, errNoRARS
	}
	failed := 0
	width := 0
	for _, s := range list {
		width = max(width, len(s.Name))
	}
	for _, s := range list {
		problem, count := r.checkSample(s)
		mark := r.p.Green("✔")
		if problem != "" {
			mark = r.p.Red("✘")
			failed++
		}
		r.out("%s %s  %s\n", mark, r.p.Bold(fmt.Sprintf("%-*s", width, s.Name)), s.About)
		if problem != "" {
			r.out("%s", problem)
		} else {
			r.out("  %-*s  %s\n", width, "", r.p.Dim(fmt.Sprintf("%d lines as expected, with and without the optimiser", count)))
		}
	}
	if failed > 0 {
		r.out("%s %d of %d samples did not do what they should\n", r.p.Red("✘"), failed, len(list))
		return ExitRejected, nil
	}
	if len(list) == 1 {
		r.out("%s the sample compiled, ran in RARS and printed what it should\n", r.p.Green("✔"))
		return ExitOK, nil
	}
	r.out("%s %d samples compiled, ran in RARS and printed what they should\n", r.p.Green("✔"), len(list))
	return ExitOK, nil
}

func sampleNames() string {
	var names []string
	for _, s := range samples.All() {
		names = append(names, s.Name)
	}
	return strings.Join(names[:len(names)-1], ", ") + " and " + names[len(names)-1]
}

// checkSample returns what is wrong with a sample, or the number of lines it printed.
func (r *runner) checkSample(s samples.Sample) (problem string, count int) {
	plain := compiler.Default()
	plain.Passes = nil
	for _, o := range []compiler.Options{compiler.Default(), plain} {
		way := "compiled with the optimiser"
		if len(o.Passes) == 0 {
			way = "compiled without the optimiser"
		}
		res, err := compiler.Compile(s.Source, o)
		if err != nil {
			text := "    " + way + ": " + err.Error() + "\n"
			for _, pr := range diagnose.Problems(s.Source, err) {
				text += diagnose.Format("samples/"+s.Name+".tatu", s.Source, pr, r.p)
			}
			return text, 0
		}
		got, err := sim.Execute(res.Asm.String(), strings.NewReader(""))
		switch {
		case err != nil:
			return fmt.Sprintf("    %s: %v\n", way, err), 0
		case got.Stderr != "" || got.Status != 0:
			return fmt.Sprintf("    %s: it ended with status %d %s\n", way, got.Status, strings.TrimSpace(got.Stderr)), 0
		case got.Stdout != s.Expected:
			return fmt.Sprintf("    %s: %s\n", way, firstDifference(s.Expected, got.Stdout)), 0
		}
	}
	return "", strings.Count(s.Expected, "\n")
}

// firstDifference names the first line where two texts differ.
func firstDifference(want, got string) string {
	a, b := strings.Split(want, "\n"), strings.Split(got, "\n")
	for i := range max(len(a), len(b)) {
		line := func(s []string) string {
			if i >= len(s) || i == len(s)-1 && s[i] == "" {
				return "the end"
			}
			return strconv.Quote(s[i])
		}
		if line(a) != line(b) {
			return fmt.Sprintf("line %d is %s, and should be %s", i+1, line(b), line(a))
		}
	}
	return "it printed the same"
}

func (r *runner) comparisons() ([]measure.Comparison, error) {
	if len(r.o.args) == 0 {
		return measure.Comparisons(), nil
	}
	var out []measure.Comparison
	for _, name := range r.o.args {
		c, ok := measure.Find(strings.TrimSuffix(strings.TrimPrefix(name, "samples/"), ".tatu"))
		if !ok {
			return nil, fmt.Errorf("%s has no version written by hand; factorial, stirling-first and stirling-second do", name)
		}
		out = append(out, c)
	}
	return out, nil
}

func (r *runner) compare() (int, error) {
	list, err := r.comparisons()
	if err != nil {
		return ExitError, err
	}
	root, err := measure.Root()
	if err != nil {
		return ExitError, err
	}
	folder := r.o.traces
	if folder == "" {
		if folder, err = os.MkdirTemp("", "tatu"); err != nil {
			return ExitError, err
		}
		defer os.RemoveAll(folder)
	}
	status := ExitOK
	for i, c := range list {
		results, err := c.Run(root, folder, r.o.size)
		if err != nil {
			return ExitError, err
		}
		if i > 0 {
			r.out("\n")
		}
		if !r.tables(c, results) {
			status = ExitRejected
		}
	}
	return status, nil
}

// tables prints one comparison and reports whether every version printed the same.
func (r *runner) tables(c measure.Comparison, results []measure.Result) bool {
	_, size, _ := c.Source(r.o.size)
	unit := fmt.Sprintf("%d %s", size, c.Unit)
	if strings.Contains(c.Unit, "N") {
		unit = strings.ReplaceAll(c.Unit, "N", strconv.Itoa(size))
	}
	same := true
	for _, res := range results {
		same = same && res.Output == results[0].Output
	}
	r.out("%s %s\n", r.p.Cyan("━━"), r.p.Bold(fmt.Sprintf("%s, %s", c.Title, unit)))
	if same {
		r.out("%s the %d versions print the same %d lines\n", r.p.Green("✔"), len(results), strings.Count(results[0].Output, "\n"))
	} else {
		for _, res := range results[1:] {
			if res.Output != results[0].Output {
				r.out("%s %s prints something else than %s: %s\n", r.p.Red("✘"), res.Version, results[0].Version,
					firstDifference(results[0].Output, res.Output))
			}
		}
	}
	bold := func(row, col int, text string) string {
		switch {
		case row < 0:
			return r.p.Bold(text)
		case col == 0 && strings.HasPrefix(text, "compiled"):
			return r.p.Yellow(text)
		case col == 0:
			return r.p.Green(text)
		}
		return text
	}
	n := strconv.Itoa

	routine := term.Table{Header: []string{"the routine", "instructions", "frame", "calls", "run", "run per call", "loads", "stores"}, Right: 1, Colour: bold}
	whole := term.Table{Header: []string{"the whole program", "run", "loads", "stores", "stack"}, Right: 1, Colour: bold}
	for _, res := range results {
		routine.Rows = append(routine.Rows, []string{res.Version, n(res.Routine.Written), n(res.Frame), n(res.Routine.Calls),
			n(res.Routine.Run), fmt.Sprintf("%.1f", res.PerCall()), n(res.Routine.Loads), n(res.Routine.Stores)})
		whole.Rows = append(whole.Rows, []string{res.Version, n(res.Whole.Fetches), n(res.Whole.Reads), n(res.Whole.Writes), n(res.Stack)})
	}
	r.out("\n%s\n%s", routine, whole)

	header := func(title string) []string {
		out := []string{title, "accesses"}
		for _, size := range measure.CacheSizes {
			out = append(out, n(size)+" B")
		}
		return out
	}
	rates := term.Table{Header: header("hit rate by cache size"), Right: 1, Colour: bold}
	misses := term.Table{Header: header("misses by cache size"), Right: 1, Colour: bold}
	for _, kind := range []string{"all accesses", "fetches", "data"} {
		for _, res := range results {
			rate, miss := []string{res.Version + ", " + kind}, []string{res.Version}
			for i, run := range res.Cache {
				h := run.Total
				switch kind {
				case "fetches":
					h = run.Fetches
				case "data":
					h = run.Data
				}
				if i == 0 {
					rate, miss = append(rate, n(h.Accesses)), append(miss, n(h.Accesses))
				}
				rate, miss = append(rate, h.Rate()), append(miss, n(h.Misses()))
			}
			rates.Rows = append(rates.Rows, rate)
			if kind == "all accesses" {
				misses.Rows = append(misses.Rows, miss)
			}
		}
	}
	r.out("\n%s\n%s", rates, misses)
	if r.o.traces != "" {
		for _, res := range results {
			r.out("%s\n", r.p.Dim("trace of "+res.Version+": "+filepath.ToSlash(res.Trace)))
		}
	}
	return same
}

// beside prints the routine written by hand and the compiled one in two columns.
func (r *runner) beside() (int, error) {
	list, err := r.comparisons()
	if err != nil {
		return ExitError, err
	}
	if len(r.o.args) != 1 {
		return ExitError, errors.New("beside takes one name: factorial, stirling-first or stirling-second")
	}
	root, err := measure.Root()
	if err != nil {
		return ExitError, err
	}
	c := list[0]
	src, _, err := c.Source(0)
	if err != nil {
		return ExitError, err
	}
	o := compiler.Default()
	o.Comments = false
	res, err := compiler.Compile(src, o)
	if err != nil {
		return ExitError, err
	}
	right := measure.Listing(res.Asm.String(), "fn_"+c.Function)
	hand := c.Hand[len(c.Hand)-1]
	var left []string
	var file string
	for _, f := range hand.Files {
		data, err := os.ReadFile(filepath.Join(root, filepath.FromSlash(f)))
		if err != nil {
			return ExitError, err
		}
		if l := measure.Listing(string(data), hand.Routines[0]); len(l) > 0 {
			left, file = l, f
		}
	}
	width := len(hand.Name)
	for _, l := range left {
		width = max(width, len(l))
	}
	r.out("%s │ %s\n", r.p.Green(fmt.Sprintf("%-*s", width, hand.Name)), r.p.Yellow("compiled"))
	r.out("%s─┼─%s\n", strings.Repeat("─", width), strings.Repeat("─", width))
	for i := range max(len(left), len(right)) {
		var a, b string
		if i < len(left) {
			a = left[i]
		}
		if i < len(right) {
			b = right[i]
		}
		r.out("%s\n", strings.TrimRight(fmt.Sprintf("%-*s │ %s", width, a, b), " "))
	}
	r.out("%s\n", r.p.Dim(fmt.Sprintf("by hand: %s, in %s; compiled: %s, from samples/%s.tatu", hand.Routines[0], file, c.Function, c.Name)))
	return ExitOK, nil
}
