// Package cli is the command-line interface of the Turing machine simulator, tm.
package cli

import (
	"errors"
	"fmt"
	"io"
	"os"
	"path"
	"slices"
	"strconv"
	"strings"
	"time"
	"unicode/utf8"

	turing "github.com/ruanpato/computer-science-studies/theory-of-computation/turing-machines"
	"github.com/ruanpato/computer-science-studies/theory-of-computation/turing-machines/examples"
)

// Env is what a run of tm reads from and writes to.
type Env struct {
	Stdout   io.Writer
	Stderr   io.Writer
	ReadFile func(name string) ([]byte, error)
	Color    bool // colours are wanted; --no-color and NO_COLOR still turn them off
	Terminal bool // the cursor can move, so that play draws over itself
	Getenv   func(string) string
	Sleep    func(time.Duration)
}

// Exit statuses.
const (
	ExitOK    = 0
	ExitNo    = 1 // a word was not accepted
	ExitError = 2
)

const usage = `tm, a simulator of Turing machines

Usage: tm <command> [options] MACHINE... [WORD...]

A MACHINE is a file whose name ends in .tm (see examples/unary-addition.tm). A WORD is written without blanks;
'' is the empty word.

Run
  run MACHINE WORD...     the verdict, the steps and what is left on the tape
    --trace               each configuration: the state and the tapes, with the head in brackets
  play MACHINE WORD       the same as an animation in the terminal; --delay MS between steps (150)
  steps MACHINE... WORD...  the steps that each machine takes on each word, side by side
  --limit N               the steps after which a run stops without a verdict (1000000, and 200 with --trace)

Look at a machine
  info MACHINE            tapes, alphabet, states and rules
  dot MACHINE             a drawing for Graphviz; render with: dot -Tsvg

Machines that read machines
  encode MACHINE [WORD]   the code of a machine, and of a word after it, over 0 and 1
    --table               the numbers of the states and symbols, and one rule per line
  universal MACHINE WORD  run the universal machine on the code, and compare it with a direct run
  diagonal MACHINE...     what each machine says about the code of each, and the machine that disagrees with all

  demo                    a scripted tour of every command, without input
  help                    this text

Options
  --no-color              no colours (the NO_COLOR variable does the same)

run, play and universal exit with status 1 when a word is not accepted: it is rejected, or the machine loops, or
the run stops at its limit. Mistakes in the command line or in a file exit with status 2.
`

type options struct {
	limit, delay        int
	trace, table, plain bool
	args                []string
}

func parseOptions(args []string) (options, error) {
	o := options{limit: -1, delay: 150}
	for i := 0; i < len(args); i++ {
		a := args[i]
		number := func() (int, error) {
			if i+1 >= len(args) {
				return 0, fmt.Errorf("%s needs a value", a)
			}
			i++
			n, err := strconv.Atoi(args[i])
			if err != nil || n < 0 {
				return 0, fmt.Errorf("%s takes a whole number from 0 up, not %q", a, args[i])
			}
			return n, nil
		}
		var err error
		switch a {
		case "--":
			o.args = append(o.args, args[i+1:]...)
			return o, nil
		case "--limit":
			o.limit, err = number()
		case "--delay":
			o.delay, err = number()
		case "--trace":
			o.trace = true
		case "--table":
			o.table = true
		case "--no-color":
			o.plain = true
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

// Main runs tm with the arguments after the program name and returns the exit status.
func Main(args []string, env Env) int {
	if env.Getenv == nil {
		env.Getenv = os.Getenv
	}
	if env.ReadFile == nil {
		env.ReadFile = os.ReadFile
	}
	if env.Sleep == nil {
		env.Sleep = time.Sleep
	}
	if len(args) == 0 {
		fmt.Fprint(env.Stderr, usage)
		return ExitError
	}
	o, err := parseOptions(args[1:])
	if err != nil {
		fmt.Fprintf(env.Stderr, "tm: %v. Run tm help for the options.\n", err)
		return ExitError
	}
	r := &runner{env: env, o: o, p: paint(env.Color && !o.plain && env.Getenv("NO_COLOR") == "")}
	status, err := r.dispatch(args[0])
	if err != nil {
		fmt.Fprintf(env.Stderr, "%s %v\n", r.p.red("tm:"), err)
		return ExitError
	}
	return status
}

type runner struct {
	env Env
	o   options
	p   paint
}

func (r *runner) out(format string, a ...any) { fmt.Fprintf(r.env.Stdout, format, a...) }

// file is a machine with the name of its file.
type file struct {
	*turing.Machine
	name string
}

// short is the name of a file without its folder and its ending.
func (f file) short() string {
	return strings.TrimSuffix(path.Base(strings.ReplaceAll(f.name, `\`, "/")), ".tm")
}

func (r *runner) dispatch(command string) (int, error) {
	needs := map[string]struct {
		machines, words [2]int // at least and at most; -1 is any number
		example         string
	}{
		"run":       {[2]int{1, 1}, [2]int{1, -1}, "examples/unary-addition.tm 11+1"},
		"play":      {[2]int{1, 1}, [2]int{1, 1}, "examples/copy.tm abb"},
		"steps":     {[2]int{1, -1}, [2]int{1, -1}, "examples/copy.tm examples/copy-two-tapes.tm ab abab"},
		"info":      {[2]int{1, 1}, [2]int{0, 0}, "examples/copy.tm"},
		"dot":       {[2]int{1, 1}, [2]int{0, 0}, "examples/copy.tm"},
		"encode":    {[2]int{1, 1}, [2]int{0, 1}, "examples/unary-addition.tm 1+1"},
		"universal": {[2]int{1, 1}, [2]int{1, 1}, "examples/unary-addition.tm 1+1"},
		"diagonal":  {[2]int{1, -1}, [2]int{0, 0}, "examples/diagonal/even.tm examples/diagonal/seeker.tm"},
	}
	switch command {
	case "help", "-h", "--help":
		r.out("%s", usage)
		return ExitOK, nil
	case "demo":
		return Demo(r.env, bool(r.p)), nil
	}
	need, ok := needs[command]
	if !ok {
		return 0, fmt.Errorf("unknown command %q; run tm help for the commands", command)
	}
	var names, words []string
	for _, a := range r.o.args {
		if strings.HasSuffix(a, ".tm") {
			names = append(names, a)
		} else {
			words = append(words, a)
		}
	}
	check := func(have int, want [2]int, one, what string) error {
		switch {
		case have < want[0]:
			return fmt.Errorf("%s needs %s%s, as in: tm %s %s", command, one, what, command, need.example)
		case want[1] >= 0 && have > want[1]:
			return fmt.Errorf("%s takes fewer arguments, as in: tm %s %s", command, command, need.example)
		}
		return nil
	}
	if err := check(len(names), need.machines, "a machine", ", a file whose name ends in .tm"); err != nil {
		return 0, err
	}
	if err := check(len(words), need.words, "a word", " ('' is the empty one)"); err != nil {
		return 0, err
	}
	var machines []file
	for _, name := range names {
		m, err := r.load(name)
		if err != nil || m == nil {
			return ExitError, err
		}
		machines = append(machines, file{m, name})
	}
	m := machines[0]
	switch command {
	case "run":
		return r.run(m, words)
	case "play":
		return r.play(m, words[0])
	case "steps":
		return ExitOK, r.steps(machines, words)
	case "info":
		r.info(m)
	case "dot":
		r.out("%s", m.Dot())
	case "encode":
		return ExitOK, r.encode(m, words)
	case "universal":
		return r.universal(m, words[0])
	case "diagonal":
		return ExitOK, r.diagonal(machines)
	}
	return ExitOK, nil
}

// load reads a machine; on a mistake inside the file, it prints the line and returns nil.
func (r *runner) load(name string) (*turing.Machine, error) {
	data, err := r.env.ReadFile(name)
	if err != nil {
		for next := errors.Unwrap(err); next != nil; next = errors.Unwrap(err) {
			err = next
		}
		return nil, fmt.Errorf("cannot read %s: %v", name, err)
	}
	m, err := turing.Parse(string(data))
	var at *turing.ParseError
	if errors.As(err, &at) {
		fmt.Fprintf(r.env.Stderr, "%s:%d: %s %s\n", name, at.Line, r.p.red("error:"), at.Msg)
		lines := strings.Split(string(data), "\n")
		fmt.Fprintf(r.env.Stderr, "  %s\n", strings.TrimRight(lines[at.Line-1], "\r"))
		return nil, nil
	}
	return m, err
}

func (r *runner) limit(usual int) int {
	if r.o.limit >= 0 {
		return r.o.limit
	}
	return usual
}

// thousands writes a number with commas, as in 47,176,870.
func thousands(n int) string {
	s := strconv.Itoa(n)
	for i := len(s) - 3; i > 0; i -= 3 {
		s = s[:i] + "," + s[i:]
	}
	return s
}

func steps(n int) string {
	if n == 1 {
		return "1 step"
	}
	return thousands(n) + " steps"
}

// shown writes a word or the content of a tape, cut when it is long.
func shown(text string) string {
	if text == "" {
		return "ε"
	}
	if n := utf8.RuneCountInString(text); n > 40 {
		return fmt.Sprintf("%s… (%s symbols)", string([]rune(text)[:30]), thousands(n))
	}
	return text
}

// outcome says how a run ended, in the order verdict, steps, reason.
func (r *runner) outcome(m *turing.Machine, res turing.Result) string {
	switch res.Verdict {
	case turing.Accepted:
		return fmt.Sprintf("%s after %s, with %s on the tape", r.p.green("✔ accepted"), steps(res.Steps), r.p.bold(shown(res.Output(m))))
	case turing.Rejected:
		why := "in state " + m.States[res.State]
		if !m.Reject[res.State] {
			read := make([]string, m.Tapes)
			for i, t := range res.Tapes {
				read[i] = string(t.At(t.Head, m.Blank))
			}
			why += ", which has no rule for " + strings.Join(read, " ")
		}
		return fmt.Sprintf("%s after %s, %s", r.p.red("✘ rejected"), steps(res.Steps), why)
	case turing.Loops:
		return fmt.Sprintf("%s: the configuration of step %s comes back at step %s", r.p.magenta("↻ never halts"), thousands(res.Loop[0]), thousands(res.Loop[1]))
	}
	return fmt.Sprintf("%s after %s: it may halt later, or never", r.p.yellow("? no verdict"), steps(res.Steps))
}

func (r *runner) run(m file, texts []string) (int, error) {
	var words [][]rune
	width := 0
	for _, text := range texts {
		word, err := m.Word(text)
		if err != nil {
			return 0, err
		}
		words = append(words, word)
		width = max(width, utf8.RuneCountInString(shown(text)))
	}
	status := ExitOK
	limit := r.limit(turing.DefaultLimit)
	if r.o.trace {
		limit = r.limit(200)
	}
	for i, word := range words {
		name := shown(string(word))
		if r.o.trace {
			if i > 0 {
				r.out("\n")
			}
			r.trace(m.Machine, word, limit)
		}
		res := m.Run(word, limit, nil)
		r.out("  %s%s  %s\n", name, strings.Repeat(" ", width-utf8.RuneCountInString(name)), r.outcome(m.Machine, res))
		if res.Verdict != turing.Accepted {
			status = ExitNo
		}
	}
	return status, nil
}

// bounds returns, for each tape, the first and the last position of a run that a head was on or that holds a
// symbol.
func bounds(m *turing.Machine, word []rune, limit int) [][2]int {
	res := m.Run(word, limit, nil)
	out := make([][2]int, m.Tapes)
	for i, t := range res.Tapes {
		out[i] = [2]int{t.First, t.First + len(t.Cells) - 1}
	}
	out[0][0], out[0][1] = min(out[0][0], 0), max(out[0][1], len(word)-1)
	return out
}

// drawTape writes a tape with the cell under the head in colour.
func (r *runner) drawTape(t turing.Tape, blank rune, from, to int) string {
	text := turing.FormatTape(t, blank, from, to)
	if !r.p {
		return text
	}
	// Before each symbol there is a blank or a bracket.
	runes, i := []rune(text), 2*(t.Head-from)
	if i < 0 || i+2 >= len(runes) {
		return text
	}
	return r.p.dim(string(runes[:i])) + r.p.bold(r.p.yellow(string(runes[i:i+3]))) + r.p.dim(string(runes[i+3:]))
}

func (r *runner) trace(m *turing.Machine, word []rune, limit int) {
	ranges := bounds(m, word, limit)
	width := 0
	for _, name := range m.States {
		width = max(width, utf8.RuneCountInString(name))
	}
	width = max(width, len("state"))
	r.out("  %s\n", r.p.bold(fmt.Sprintf("%5s  %-*s  %s", "step", width, "state", map[bool]string{true: "tape", false: "tapes"}[m.Tapes == 1])))
	m.Run(word, limit, func(c turing.Config) {
		for i, t := range c.Tapes {
			step, state := "", ""
			if i == 0 {
				step, state = strconv.Itoa(c.Step), m.States[c.State]
			}
			pad := strings.Repeat(" ", width-utf8.RuneCountInString(state))
			r.out("  %5s  %s%s  %s\n", step, r.p.cyan(state), pad, r.drawTape(t, m.Blank, ranges[i][0], ranges[i][1]))
		}
	})
}

// window is how many cells an animation shows at most.
const window = 32

func (r *runner) play(m file, text string) (int, error) {
	word, err := m.Word(text)
	if err != nil {
		return 0, err
	}
	limit := r.limit(turing.DefaultLimit)
	ranges := bounds(m.Machine, word, limit)
	drawn := false
	res := m.Run(word, limit, func(c turing.Config) {
		if drawn {
			r.env.Sleep(time.Duration(r.o.delay) * time.Millisecond)
			if r.env.Terminal {
				r.out("\x1b[%dA", m.Tapes+1)
			}
		}
		drawn = true
		clear := ""
		if r.env.Terminal {
			clear = "\x1b[K"
		}
		r.out("  step %s  state %s%s\n", thousands(c.Step), r.p.cyan(m.States[c.State]), clear)
		for i, t := range c.Tapes {
			from, to := ranges[i][0], ranges[i][1]
			if to-from >= window {
				from = t.Head - window/2
				to = from + window - 1
			}
			r.out("  %s%s\n", r.drawTape(t, m.Blank, from, to), clear)
		}
	})
	r.out("  %s  %s\n", shown(text), r.outcome(m.Machine, res))
	if res.Verdict != turing.Accepted {
		return ExitNo, nil
	}
	return ExitOK, nil
}

func (r *runner) steps(machines []file, texts []string) error {
	gr := grid{header: []string{"word", "length"}}
	for _, m := range machines {
		gr.header = append(gr.header, m.short())
	}
	for _, text := range texts {
		row := []string{shown(text), strconv.Itoa(utf8.RuneCountInString(text))}
		for _, m := range machines {
			word, err := m.Word(text)
			if err != nil {
				return fmt.Errorf("%s: %v", m.name, err)
			}
			res := m.Run(word, r.limit(turing.DefaultLimit), nil)
			cell := thousands(res.Steps)
			switch res.Verdict {
			case turing.Rejected:
				cell += " ✘"
			case turing.Loops:
				cell = "never halts"
			case turing.Unsettled:
				cell = "more than " + cell
			}
			row = append(row, cell)
		}
		gr.rows = append(gr.rows, row)
	}
	gr.colour = func(row, _ int, text string) string {
		if row < 0 {
			return r.p.bold(text)
		}
		return text
	}
	r.out("%s", gr)
	return nil
}

func (r *runner) info(m file) {
	list := func(in []bool) string {
		var out []string
		for q, yes := range in {
			if yes {
				out = append(out, m.States[q])
			}
		}
		if len(out) == 0 {
			return "none; a missing rule rejects"
		}
		return strings.Join(out, " ")
	}
	spaced := func(symbols []rune) string {
		out := make([]string, len(symbols))
		for i, a := range symbols {
			out[i] = string(a)
		}
		return strings.Join(out, " ")
	}
	r.out("%s: %d states, %d rules, %d tape%s\n", r.p.bold(m.name), len(m.States), len(m.Rules), m.Tapes, map[bool]string{false: "s"}[m.Tapes == 1])
	for _, row := range [][2]string{
		{"states ", strings.Join(m.States, " ")},
		{"start  ", m.States[m.Start]},
		{"accept ", list(m.Accept)},
		{"reject ", list(m.Reject)},
		{"words  ", spaced(m.Input)},
		{"tape   ", spaced(m.Alphabet())},
		{"blank  ", string(m.Blank)},
	} {
		r.out("  %s  %s\n", r.p.cyan(row[0]), row[1])
	}
	for _, rule := range m.Rules {
		r.out("  %s\n", m.FormatRule(rule))
	}
}

func (r *runner) encode(m file, texts []string) error {
	code, e, err := turing.Encode(m.Machine)
	if err != nil {
		return err
	}
	if len(texts) > 0 {
		word, err := m.Word(texts[0])
		if err != nil {
			return err
		}
		if r.o.table {
			defer r.out("  word   %s\n", e.Word(word))
		} else {
			code += e.Word(word)
		}
	}
	if !r.o.table {
		r.out("%s\n", code)
		return nil
	}
	states := make([]string, len(m.States))
	order := make([]int, len(m.States))
	for q := range order {
		order[q] = q
	}
	slices.SortStableFunc(order, func(a, b int) int { return e.States[a] - e.States[b] })
	for i, q := range order {
		states[i] = fmt.Sprintf("%s=%d", m.States[q], e.States[q])
	}
	symbols := make([]string, len(e.Symbols))
	for i, a := range e.Symbols {
		symbols[i] = fmt.Sprintf("%c=%d", a, i+1)
	}
	r.out("  states   %s\n  symbols  %s\n  moves    L=1 R=2 S=3\n  rules\n", strings.Join(states, " "), strings.Join(symbols, " "))
	if e.Rules > 0 {
		for _, rule := range strings.Split(strings.TrimSuffix(code, "111"), "11") {
			r.out("    %s\n", rule)
		}
	}
	r.out("  %s symbols, the 111 at the end included\n", thousands(len(code)))
	return nil
}

func (r *runner) universal(m file, text string) (int, error) {
	code, e, err := turing.Encode(m.Machine)
	if err != nil {
		return 0, err
	}
	word, err := m.Word(text)
	if err != nil {
		return 0, err
	}
	u, err := turing.Parse(examples.Universal)
	if err != nil {
		return 0, err
	}
	limit := r.limit(turing.DefaultLimit)
	direct := m.Run(word, limit, nil)
	input := code + e.Word(word)
	r.out("  %s on %s is %s symbols of 0 and 1, with %d rules\n", r.p.bold(m.short()), shown(text), thousands(len(input)), e.Rules)
	r.out("  %s %s\n", r.p.cyan("directly  "), r.outcome(m.Machine, direct))
	if direct.Verdict == turing.Loops || direct.Verdict == turing.Unsettled {
		res := u.Run([]rune(input), limit, nil)
		r.out("  %s %s\n", r.p.cyan("universal "), r.outcome(u, res))
		return ExitNo, nil
	}
	// A simulated step reads the code once, and copies at most a state and a symbol.
	res := u.Run([]rune(input), (direct.Steps+2)*8*(len(input)+len(e.States)+len(e.Symbols)+8), nil)
	state, tape, err := e.DecodeUniversal(res.Tapes)
	if err != nil {
		return 0, err
	}
	final := turing.Result{Tapes: []turing.Tape{tape}}
	q := m.States[slices.Index(e.States, state)]
	verdict := r.p.green("✔ accepted")
	if res.Verdict != turing.Accepted {
		verdict = r.p.red("✘ rejected")
	}
	r.out("  %s %s after %s, in state %s with %s on its tapes\n", r.p.cyan("universal "), verdict, steps(res.Steps), q, r.p.bold(shown(final.Output(m.Machine))))
	if res.Verdict != direct.Verdict || final.Output(m.Machine) != direct.Output(m.Machine) || state != e.States[direct.State] {
		return 0, errors.New("the two runs do not agree")
	}
	if direct.Steps > 0 {
		r.out("  the same end; about %s steps of the universal machine for each step of %s\n", thousands(res.Steps/direct.Steps), m.short())
	}
	if res.Verdict != turing.Accepted {
		return ExitNo, nil
	}
	return ExitOK, nil
}

// diagonal prints what each machine says about the code of each, and the line of a machine D that says the
// opposite of the diagonal.
func (r *runner) diagonal(machines []file) error {
	var codes [][]rune
	gr := grid{header: []string{""}}
	for _, m := range machines {
		if !slices.Contains(m.Input, '0') || !slices.Contains(m.Input, '1') {
			return fmt.Errorf("%s does not read words over 0 and 1, and a code is one", m.name)
		}
		code, _, err := turing.Encode(m.Machine)
		if err != nil {
			return fmt.Errorf("%s: %v", m.name, err)
		}
		codes = append(codes, []rune(code))
		gr.header = append(gr.header, "⟨"+m.short()+"⟩")
	}
	opposite := []string{"D"}
	for i, m := range machines {
		row := []string{m.short()}
		for j, code := range codes {
			res := m.Run(code, r.limit(turing.DefaultLimit), nil)
			cell := map[turing.Verdict]string{turing.Accepted: "yes", turing.Rejected: "no", turing.Loops: "loops", turing.Unsettled: "?"}[res.Verdict]
			row = append(row, cell)
			if i == j {
				opposite = append(opposite, map[bool]string{true: "no", false: "yes"}[res.Verdict == turing.Accepted])
			}
		}
		gr.rows = append(gr.rows, row)
	}
	gr.rows = append(gr.rows, opposite)
	gr.colour = func(row, col int, text string) string {
		switch {
		case row < 0 || col == 0:
			return r.p.bold(text)
		case row == len(machines):
			return r.p.magenta(text)
		case row == col-1:
			return r.p.yellow(text)
		}
		return text
	}
	r.out("%s\n", gr)
	r.out("  D says yes to the code of a machine exactly when that machine does not say yes to its own code. Each line\n  differs from D in the diagonal, so D is none of these machines, nor any other.\n")
	if slices.ContainsFunc(gr.rows, func(row []string) bool { return slices.Contains(row, "?") }) {
		r.out("  ? is a run without a verdict after %s. D takes it for a run that never ends, which no program\n  can tell in general.\n", steps(r.limit(turing.DefaultLimit)))
	}
	return nil
}
