// Package cli is the command-line interface of the back end of the Tatu compiler, tatuc.
package cli

import (
	"errors"
	"fmt"
	"io"
	"io/fs"
	"os"
	"os/exec"
	"path/filepath"
	"strconv"
	"strings"

	"github.com/ruanpato/computer-science-studies/compilers/back-end/check"
	"github.com/ruanpato/computer-science-studies/compilers/back-end/compiler"
	"github.com/ruanpato/computer-science-studies/compilers/back-end/examples"
	"github.com/ruanpato/computer-science-studies/compilers/back-end/opt"
	"github.com/ruanpato/computer-science-studies/compilers/back-end/riscv"
	"github.com/ruanpato/computer-science-studies/compilers/back-end/sim"
	"github.com/ruanpato/computer-science-studies/compilers/back-end/tac"
	frontexamples "github.com/ruanpato/computer-science-studies/compilers/front-end/examples"
	"github.com/ruanpato/computer-science-studies/compilers/front-end/parser"
	"github.com/ruanpato/computer-science-studies/compilers/front-end/tatu"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/annotated"
	semaexamples "github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/examples"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/sema"
)

// Env is what a run of tatuc reads from and writes to.
type Env struct {
	Stdout    io.Writer
	Stderr    io.Writer
	ReadFile  func(name string) ([]byte, error)
	WriteFile func(name string, data []byte) error
	Color     bool // colours are wanted; --no-color and NO_COLOR still turn them off
	Getenv    func(string) string
}

// Exit statuses of tatuc itself; run passes on the status of the program instead.
const (
	ExitOK       = 0
	ExitRejected = 1 // a program has errors, or a comparison found a difference
	ExitError    = 2
)

const usage = `tatuc, the back end of the Tatu compiler: three-address code, optimisation and RISC-V

Usage: tatuc <command> [options] [FILE...]

Compile (FILE is a Tatu program; --text TEXT reads one from the command line)
  tac FILE         the three-address code, optimised (--no-opt: as generated from the tree)
  opt FILE         the code before and after the optimiser, side by side, and every change it made
  cfg FILE         the basic blocks of each function, their edges and live variables (--dot: Graphviz)
  alloc FILE       the live interval of each variable and the register or stack slot it got
    --steps        what the linear scan did, step by step
  asm FILE         the RISC-V assembly (-o FILE: write it to a file)
  path FILE        every stage, from the source to the assembly
  stats FILE...    instructions of three-address code and of assembly, with and without the optimiser

Run in RARS (needs rars and rars-trace, as the riscv image has them)
  run FILE         compile, run, and print what the program prints; the exit status is the program's
  check FILE...    run in RARS compiled four ways, and the three-address code, and compare each with
                   the interpreter of the semantic analysis
  trace FILE       record the memory accesses of a run (-o FILE; build/traces/NAME.trace by default)
    --cache        then replay the trace in the cache simulator of computer-organization
  counts FILE...   instructions run, data reads and writes, with and without the optimiser

  demo             a scripted tour of every command, without input
  help             this text

Options
  --no-opt         no optimisation, the same as --passes none
  --passes LIST    the passes, separated by commas: fold, cse, dce, jumps; all (the default) or none
  --registers N    let the allocator use only N of its 14 registers, from 0 to 14
  --no-comments    no three-address code as comments in the assembly
  --no-color       no colours (the NO_COLOR variable does the same)

Exit status: 0 when all is well, 1 when a program has errors or a comparison differs, 2 for a mistake
on the command line; run gives the exit status of the program.
`

type options struct {
	text       string
	hasText    bool
	output     string
	passes     []opt.Pass
	registers  int
	noComments bool
	dot        bool
	steps      bool
	cache      bool
	plainColor bool
	args       []string
}

func parseOptions(args []string) (options, error) {
	o := options{passes: opt.All, registers: len(riscv.Allocatable)}
	value := func(i *int, name string) (string, error) {
		if *i+1 >= len(args) {
			return "", fmt.Errorf("%s needs a value", name)
		}
		*i++
		return args[*i], nil
	}
	for i := 0; i < len(args); i++ {
		a := args[i]
		var err error
		switch a {
		case "--":
			o.args = append(o.args, args[i+1:]...)
			return o, nil
		case "--text":
			o.text, err = value(&i, a)
			o.hasText = true
		case "-o":
			o.output, err = value(&i, a)
		case "--no-opt":
			o.passes = nil
		case "--passes":
			var list string
			if list, err = value(&i, a); err == nil {
				o.passes, err = opt.ParsePasses(list)
			}
		case "--registers":
			var n string
			if n, err = value(&i, a); err == nil {
				o.registers, err = strconv.Atoi(n)
				if err != nil || o.registers < 0 || o.registers > len(riscv.Allocatable) {
					err = fmt.Errorf("--registers takes a number from 0 to %d, not %q", len(riscv.Allocatable), n)
				}
			}
		case "--no-comments":
			o.noComments = true
		case "--dot":
			o.dot = true
		case "--steps":
			o.steps = true
		case "--cache":
			o.cache = true
		case "--no-color":
			o.plainColor = true
		default:
			if strings.HasPrefix(a, "-") && a != "-" {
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

// Main runs tatuc with the arguments after the program name and returns the exit status.
func Main(args []string, env Env) int {
	if env.Getenv == nil {
		env.Getenv = os.Getenv
	}
	if env.ReadFile == nil {
		env.ReadFile = os.ReadFile
	}
	if env.WriteFile == nil {
		env.WriteFile = func(name string, data []byte) error {
			if err := os.MkdirAll(filepath.Dir(name), 0o755); err != nil {
				return err
			}
			return os.WriteFile(name, data, 0o644)
		}
	}
	read := env.ReadFile
	env.ReadFile = func(name string) ([]byte, error) {
		data, err := read(name)
		if err != nil {
			if sample, ok := readSample(name); ok {
				return sample, nil
			}
		}
		return data, err
	}
	if len(args) == 0 {
		fmt.Fprint(env.Stderr, usage)
		return ExitError
	}
	o, err := parseOptions(args[1:])
	if err != nil {
		fmt.Fprintf(env.Stderr, "tatuc: %v. Run tatuc help for the options.\n", err)
		return ExitError
	}
	r := &runner{env: env, o: o, p: paint(env.Color && !o.plainColor && env.Getenv("NO_COLOR") == "")}
	status, err := r.dispatch(args[0])
	if err != nil {
		fmt.Fprintf(env.Stderr, "%s %v\n", r.p.red("tatuc:"), err)
		return ExitError
	}
	return status
}

// readSample finds a sample program: those of this work, then those of the semantic analysis and of
// the front end.
func readSample(name string) ([]byte, bool) {
	rest, ok := strings.CutPrefix(name, "examples/")
	if !ok {
		return nil, false
	}
	for _, files := range []fs.FS{examples.Files, semaexamples.Files, frontexamples.Files} {
		if data, err := fs.ReadFile(files, rest); err == nil {
			return data, true
		}
	}
	return nil, false
}

type runner struct {
	env Env
	o   options
	p   paint
}

func (r *runner) out(format string, a ...any) { fmt.Fprintf(r.env.Stdout, format, a...) }

func (r *runner) options() compiler.Options {
	return compiler.Options{Passes: r.o.passes, Registers: r.o.registers, Comments: !r.o.noComments}
}

type input struct{ name, src string }

// inputs reads the programs of the command line: the files, or the text of --text.
func (r *runner) inputs(command string, many bool) ([]input, error) {
	var in []input
	if r.o.hasText {
		in = append(in, input{"text", r.o.text})
	}
	for _, name := range r.o.args {
		data, err := r.env.ReadFile(name)
		if err != nil {
			var pe *os.PathError
			if errors.As(err, &pe) {
				err = pe.Err
			}
			return nil, fmt.Errorf("cannot read %s: %v", name, err)
		}
		in = append(in, input{name, string(data)})
	}
	switch {
	case len(in) == 0:
		return nil, fmt.Errorf("%s needs a program: a file, as in tatuc %s examples/pantry.tatu, or --text TEXT", command, command)
	case len(in) > 1 && !many:
		return nil, fmt.Errorf("%s takes one program", command)
	}
	return in, nil
}

func (r *runner) dispatch(command string) (int, error) {
	switch command {
	case "help", "-h", "--help":
		r.out("%s", usage)
		return ExitOK, nil
	case "demo":
		return Demo(r.env, bool(r.p)), nil
	case "tac", "opt", "cfg", "alloc", "asm", "path", "run", "trace":
	case "stats", "check", "counts":
	default:
		return ExitError, fmt.Errorf("unknown command %q; run tatuc help for the commands", command)
	}
	many := command == "stats" || command == "check" || command == "counts"
	in, err := r.inputs(command, many)
	if err != nil {
		return ExitError, err
	}
	switch command {
	case "stats":
		return r.stats(in)
	case "check":
		return r.check(in)
	case "counts":
		return r.counts(in)
	}
	i := in[0]
	res, err := compiler.Compile(i.src, r.options())
	if err != nil {
		return r.compileError(i, err)
	}
	switch command {
	case "tac":
		r.out("%s", r.colourCode(res.Optimised.String()))
	case "opt":
		r.optimiser(res)
	case "cfg":
		r.cfg(res.Optimised)
	case "alloc":
		r.alloc(res)
	case "asm":
		if r.o.output != "" {
			if err := r.env.WriteFile(r.o.output, []byte(res.Asm.String())); err != nil {
				return ExitError, err
			}
			r.out("%s %s: %d instructions written to %s\n", r.p.green("✔"), i.name, res.Asm.Instructions(), r.o.output)
		} else {
			r.out("%s", r.colourAsm(res.Asm.String()))
		}
	case "path":
		r.path(i, res)
	case "run":
		return r.run(res)
	case "trace":
		return r.trace(i, res)
	}
	return ExitOK, nil
}

// compileError reports an error of the front end, of the semantic analysis or of the back end, and
// says where the stage before has more to show.
func (r *runner) compileError(i input, err error) (int, error) {
	var lex tatu.LexicalErrors
	var syn *parser.SyntaxError
	var sem sema.Errors
	switch {
	case errors.As(err, &lex):
		for _, e := range lex {
			r.out("%s:%d:%d: %s %s\n", i.name, e.Pos.Line, e.Pos.Column, r.p.red("lexical error:"), e.Message())
		}
	case errors.As(err, &syn):
		r.out("%s:%s: %s %s\n", i.name, syn.Found.Pos, r.p.red("syntax error:"), syn.Message())
	case errors.As(err, &sem):
		for _, e := range sem {
			r.out("%s:%s: %s %s\n", i.name, e.Pos, r.p.red("semantic error:"), e.Message)
		}
		r.out("%s %s: the back end needs a program without errors; sema check shows each one with its line\n",
			r.p.red("✘"), i.name)
		return ExitRejected, nil
	default:
		return ExitError, err
	}
	r.out("%s %s: the back end needs a program that parses\n", r.p.red("✘"), i.name)
	return ExitRejected, nil
}

// colourCode colours the labels and the jumps of a listing of three-address code.
func (r *runner) colourCode(code string) string {
	if !r.p {
		return code
	}
	var b strings.Builder
	for line := range strings.Lines(code) {
		line = strings.TrimSuffix(line, "\n")
		t := strings.TrimSpace(line)
		switch {
		case strings.HasPrefix(line, "function "), strings.HasPrefix(line, "global "):
			line = r.p.bold(line)
		case strings.HasSuffix(t, ":"):
			line = r.p.yellow(line)
		case strings.HasPrefix(t, "goto "), strings.HasPrefix(t, "if "), strings.HasPrefix(t, "return"):
			line = r.p.cyan(line)
		case strings.Contains(t, "call "):
			line = r.p.magenta(line)
		}
		b.WriteString(line + "\n")
	}
	return b.String()
}

// colourAsm dims the comments of the assembly and colours its labels.
func (r *runner) colourAsm(asm string) string {
	if !r.p {
		return asm
	}
	var b strings.Builder
	for line := range strings.Lines(asm) {
		line = strings.TrimSuffix(line, "\n")
		code, comment, found := strings.Cut(line, "#")
		switch {
		case strings.TrimSpace(code) == "" && found:
			line = r.p.dim(line)
		case !strings.HasPrefix(code, " ") && strings.Contains(code, ":"):
			line = r.p.yellow(code)
			if found {
				line += r.p.dim("#" + comment)
			}
		case found:
			line = code + r.p.dim("#"+comment)
		}
		b.WriteString(line + "\n")
	}
	return b.String()
}

// optimiser shows each function before and after the passes, side by side, then the changes.
func (r *runner) optimiser(res *compiler.Result) {
	for i, f := range res.Generated.Funcs {
		g := res.Optimised.Funcs[i]
		left := strings.Split(strings.TrimSuffix(f.String(), "\n"), "\n")
		right := strings.Split(strings.TrimSuffix(g.String(), "\n"), "\n")
		width := 0
		for _, l := range left {
			width = max(width, len([]rune(l)))
		}
		r.out("%s\n", r.p.bold(fmt.Sprintf("%-*s   %s", width, "generated", "optimised")))
		for j := range max(len(left), len(right)) {
			var a, b string
			if j < len(left) {
				a = left[j]
			}
			if j < len(right) {
				b = right[j]
			}
			r.out("%-*s │ %s\n", width, a, b)
		}
		r.out("%s\n", r.p.dim(fmt.Sprintf("%d instructions → %d", f.Count(), g.Count())))
		var changes []opt.Change
		for _, c := range res.Report.Changes {
			if c.Func == f.Name {
				changes = append(changes, c)
			}
		}
		for _, c := range changes {
			r.out("  %s %s %s\n", r.p.dim(fmt.Sprintf("round %d", c.Round)), r.p.cyan(fmt.Sprintf("%-5s", c.Pass)), c.What)
		}
		r.out("\n")
	}
	var parts []string
	for _, p := range opt.All {
		parts = append(parts, fmt.Sprintf("%s %d", p, res.Report.Count(p)))
	}
	r.out("changes by pass: %s; %d instructions → %d\n", strings.Join(parts, ", "),
		res.Generated.Count(), res.Optimised.Count())
}

func (r *runner) cfg(p *tac.Program) {
	for i, f := range p.Funcs {
		g := tac.Flow(f)
		g.Liveness()
		if r.o.dot {
			r.out("%s", g.Dot())
			continue
		}
		if i > 0 {
			r.out("\n")
		}
		r.out("%s\n%s", r.p.bold(f.Header()), g)
	}
}

func (r *runner) alloc(res *compiler.Result) {
	for i, a := range res.Asm.Allocs {
		if i > 0 {
			r.out("\n")
		}
		fr := res.Asm.Frames[a.Func.Name]
		r.out("%s\n", r.p.bold(a.Func.Header()))
		for n, in := range a.Func.Code {
			r.out("%s  %s\n", r.p.dim(fmt.Sprintf("%4d", n)), in)
		}
		g := grid{header: []string{"variable", "kind", "live", "across a call", "lives in"}, rows: a.Table()}
		g.colour = func(row, col int, text string) string {
			switch {
			case row < 0:
				return r.p.bold(text)
			case col == 4 && strings.HasSuffix(text, "(s0)"):
				return r.p.yellow(text)
			case col == 4:
				return r.p.green(text)
			}
			return text
		}
		r.out("%s", g)
		saved := "none"
		if len(fr.Saved) > 0 {
			saved = strings.Join(fr.Saved, " ")
		}
		r.out("frame: %d bytes; saved registers: %s; spilled words: %d; words for arguments: %d\n",
			fr.Size, saved, fr.Spills, fr.OutArgs)
		if r.o.steps {
			for _, s := range a.Steps {
				r.out("  %s\n", s)
			}
		}
	}
}

func (r *runner) path(i input, res *compiler.Result) {
	section := func(n int, title string) { r.out("%s %s\n", r.p.cyan(fmt.Sprintf("━━ %d", n)), r.p.bold(title)) }
	section(1, "The source")
	for n, line := range strings.Split(strings.TrimRight(i.src, "\n"), "\n") {
		r.out("%s  %s\n", r.p.dim(fmt.Sprintf("%3d", n+1)), line)
	}
	section(2, "The annotated syntax tree, from the semantic analysis")
	r.out("%s", annotated.Draw(res.Sema.Tree, false))
	section(3, "Three-address code, as generated from the tree")
	r.out("%s", r.colourCode(res.Generated.String()))
	section(4, "The optimiser")
	for _, c := range res.Report.Changes {
		r.out("  %s %s\n", r.p.cyan(fmt.Sprintf("%-5s", c.Pass)), c.What)
	}
	if len(res.Report.Changes) == 0 {
		r.out("  nothing changed\n")
	}
	section(5, "Three-address code, optimised")
	r.out("%s", r.colourCode(res.Optimised.String()))
	section(6, "Registers and frames")
	r.alloc(res)
	section(7, "RISC-V assembly")
	r.out("%s", r.colourAsm(res.Asm.String()))
}

func (r *runner) stats(in []input) (int, error) {
	g := grid{header: []string{"program", "TAC", "TAC optimised", "assembly", "assembly optimised", "saved"},
		right: map[int]bool{1: true, 2: true, 3: true, 4: true, 5: true}}
	status := ExitOK
	for _, i := range in {
		plain := r.options()
		plain.Passes = nil
		a, err := compiler.Compile(i.src, plain)
		if err != nil {
			if s, err := r.compileError(i, err); err != nil || s != ExitOK {
				status = ExitRejected
			}
			continue
		}
		b, err := compiler.Compile(i.src, r.options())
		if err != nil {
			return ExitError, err
		}
		before, after := a.Asm.Instructions(), b.Asm.Instructions()
		g.rows = append(g.rows, []string{i.name, strconv.Itoa(a.Generated.Count()), strconv.Itoa(b.Optimised.Count()),
			strconv.Itoa(before), strconv.Itoa(after), percent(before, after)})
	}
	g.colour = func(row, col int, text string) string {
		if row < 0 {
			return r.p.bold(text)
		}
		return text
	}
	r.out("%s", g)
	r.out("%s\n", r.p.dim("instructions as written, a pseudo-instruction as one; tatuc counts runs them in RARS"))
	return status, nil
}

func percent(before, after int) string {
	if before == 0 {
		return "—"
	}
	return fmt.Sprintf("%.1f %%", 100*float64(before-after)/float64(before))
}

func (r *runner) run(res *compiler.Result) (int, error) {
	run, err := sim.Execute(res.Asm.String(), os.Stdin)
	if err != nil {
		return ExitError, err
	}
	r.out("%s", run.Stdout)
	fmt.Fprint(r.env.Stderr, run.Stderr)
	return run.Status, nil
}

func (r *runner) check(in []input) (int, error) {
	if !sim.Available() {
		return ExitError, sim.ErrNoRARS
	}
	status := ExitOK
	for k, i := range in {
		if k > 0 {
			r.out("\n")
		}
		want, err := check.Reference(i.src)
		if err != nil {
			if _, err := r.compileError(i, err); err != nil {
				return ExitError, err
			}
			status = ExitRejected
			continue
		}
		r.out("%s %s\n", r.p.bold(i.name), r.p.dim("— the interpreter of the semantic analysis: "+want.String()))
		g := grid{header: []string{"way", "what it shows", "same"}}
		add := func(way string, got check.Outcome, err error) {
			mark, what := r.p.green("✔"), got.String()
			switch d := check.Difference(want, got); {
			case err != nil:
				mark, what, status = r.p.red("✘"), err.Error(), ExitRejected
			case d != "":
				mark, what, status = r.p.red("✘"), d, ExitRejected
			}
			g.rows = append(g.rows, []string{way, what, mark})
		}
		got, err := check.Code(i.src, nil)
		add("three-address code, as generated", got, err)
		got, err = check.Code(i.src, opt.All)
		add("three-address code, optimised", got, err)
		for _, m := range check.Modes() {
			got, _, err := check.Simulate(i.src, m.Options)
			add("RARS, "+m.Name, got, err)
		}
		g.colour = func(row, col int, text string) string {
			if row < 0 {
				return r.p.bold(text)
			}
			return text
		}
		r.out("%s", g)
		if want.Stdout != "" {
			r.out("%s\n%s", r.p.dim("what each printed:"), want.Stdout)
		}
	}
	return status, nil
}

func (r *runner) trace(i input, res *compiler.Result) (int, error) {
	out := r.o.output
	if out == "" {
		name := strings.TrimSuffix(filepath.Base(i.name), ".tatu")
		out = filepath.Join("build", "traces", name+".trace")
	}
	if err := os.MkdirAll(filepath.Dir(out), 0o755); err != nil {
		return ExitError, err
	}
	run, err := sim.Record(res.Asm.String(), out, strings.NewReader(""))
	if err != nil {
		return ExitError, err
	}
	r.out("%s", run.Stdout)
	fmt.Fprint(r.env.Stderr, run.Stderr)
	f, err := os.Open(out)
	if err != nil {
		return ExitError, err
	}
	accesses, err := sim.ParseTrace(f)
	f.Close()
	if err != nil {
		return ExitError, fmt.Errorf("%s: %v", out, err)
	}
	c := sim.Count(accesses)
	r.out("%s %s: %d accesses: %d instruction fetches, %d data reads (%d on the stack), %d data writes (%d on the stack)\n",
		r.p.green("✔"), out, len(accesses), c.Fetches, c.Reads, c.StackReads, c.Writes, c.StackWrites)
	if !r.o.cache {
		r.out("Replay it in the cache simulator, from the root of the repository:\n  ./run computer-organization/cache-simulator run run ../../compilers/back-end/%s\n", filepath.ToSlash(out))
		return ExitOK, nil
	}
	return r.cache(out)
}

// cache replays a trace in the cache simulator of this repository, which is a Python package next to
// this work; CACHESIM names its folder when it is elsewhere.
func (r *runner) cache(trace string) (int, error) {
	dir := r.env.Getenv("CACHESIM")
	if dir == "" {
		dir = filepath.Join("..", "..", "computer-organization", "cache-simulator")
	}
	if _, err := os.Stat(filepath.Join(dir, "cachesim")); err != nil {
		return ExitError, fmt.Errorf("the cache simulator is not in %s; set CACHESIM to its folder", dir)
	}
	abs, err := filepath.Abs(trace)
	if err != nil {
		return ExitError, err
	}
	args := []string{"-m", "cachesim", "run", abs}
	if !bool(r.p) {
		args = append(args, "--no-color")
	}
	cmd := exec.Command("python3", args...)
	cmd.Dir = dir
	cmd.Stdout, cmd.Stderr = r.env.Stdout, r.env.Stderr
	r.out("%s python3 -m cachesim run %s\n", r.p.yellow("$"), filepath.ToSlash(trace))
	if err := cmd.Run(); err != nil {
		return ExitError, fmt.Errorf("the cache simulator failed: %v", err)
	}
	return ExitOK, nil
}

func (r *runner) counts(in []input) (int, error) {
	if !sim.TraceAvailable() {
		return ExitError, errors.New("rars-trace is not on the PATH: run this in the riscv image, with ./run compilers/back-end run counts")
	}
	dir, err := os.MkdirTemp("", "tatuc")
	if err != nil {
		return ExitError, err
	}
	defer os.RemoveAll(dir)
	g := grid{header: []string{"program", "optimiser", "instructions run", "data reads", "data writes", "stack accesses", "stack bytes"},
		right: map[int]bool{2: true, 3: true, 4: true, 5: true, 6: true}}
	status := ExitOK
	for _, i := range in {
		var fetches [2]int
		for k, passes := range [][]opt.Pass{nil, r.o.passes} {
			o := r.options()
			o.Passes = passes
			res, err := compiler.Compile(i.src, o)
			if err != nil {
				if s, err := r.compileError(i, err); err != nil || s != ExitOK {
					status = ExitRejected
				}
				break
			}
			file := filepath.Join(dir, "run.trace")
			if _, err := sim.Record(res.Asm.String(), file, strings.NewReader("")); err != nil {
				return ExitError, err
			}
			fh, err := os.Open(file)
			if err != nil {
				return ExitError, err
			}
			accesses, err := sim.ParseTrace(fh)
			fh.Close()
			if err != nil {
				return ExitError, err
			}
			c := sim.Count(accesses)
			fetches[k] = c.Fetches
			name, label := i.name, "off"
			if k == 1 {
				name, label = "", "on"
			}
			g.rows = append(g.rows, []string{name, label, strconv.Itoa(c.Fetches), strconv.Itoa(c.Reads),
				strconv.Itoa(c.Writes), strconv.Itoa(c.StackReads + c.StackWrites), strconv.Itoa(c.StackBytes)})
			if k == 1 {
				g.rows[len(g.rows)-1][2] += " (−" + percent(fetches[0], fetches[1]) + ")"
			}
		}
	}
	g.colour = func(row, col int, text string) string {
		if row < 0 {
			return r.p.bold(text)
		}
		return text
	}
	r.out("%s", g)
	r.out("%s\n", r.p.dim("from the traces of rars-trace; stack bytes is how far below its start sp went"))
	return status, nil
}
