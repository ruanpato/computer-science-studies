// Package cli is the command-line interface of the lexical analyser generator, lexgen.
package cli

import (
	"errors"
	"fmt"
	"io"
	"os"
	"path"
	"strconv"
	"strings"
	"unicode"

	lexgen "github.com/ruanpato/computer-science-studies/theory-of-computation/lexer-generator"
)

// Env is what a run of lexgen reads from and writes to.
type Env struct {
	Stdout    io.Writer
	Stderr    io.Writer
	ReadFile  func(name string) ([]byte, error)
	WriteFile func(name string, data []byte) error
	Color     bool // colours are wanted; --no-color and NO_COLOR still turn them off
	Getenv    func(string) string
}

// Exit statuses.
const (
	ExitOK      = 0
	ExitLexical = 1 // tokens: the input has lexical errors
	ExitError   = 2
)

const usage = `lexgen, a lexical analyser generator

Usage: lexgen <command> [options] SPEC [INPUT...]

SPEC is a token specification (see examples/tatu.lex): definitions written let name = expression,
then rules written token NAME expression or skip NAME expression, in priority order.

Look at a specification
  check SPEC               build the lexer and report errors and warnings
  rules SPEC               the rules, in priority order, with their expressions
  stats SPEC               states and table cells before and after minimisation
  table SPEC               the character classes and the transition table of the minimal DFA
  dot SPEC                 the minimal DFA for Graphviz; render with: dot -Tsvg

Scan an input
  tokens SPEC FILE...      the tokens of each file, with line and column (exit status 1 on errors)
  tokens SPEC --text TEXT  the tokens of TEXT
    --all                  show the tokens of skip rules too
    --trace                show the moves of the DFA for each token, and where it went back to

Generate
  go SPEC                  a Go file with the lexer, needing only the standard library
    --package NAME         its package name (default: the name of SPEC)
  json SPEC                the rules and the table as JSON, for a scanner in another language
    -o FILE                write to FILE instead of the standard output

  demo                     a scripted tour of every command, without input
  help                     this text

Options
  --no-color               no colours (the NO_COLOR variable does the same)
`

type options struct {
	text, pkg, output   string
	hasText             bool
	all, trace, noColor bool
	args                []string
}

func parseOptions(args []string) (options, error) {
	var o options
	for i := 0; i < len(args); i++ {
		a := args[i]
		value := func() (string, error) {
			if i+1 >= len(args) {
				return "", fmt.Errorf("%s needs a value", a)
			}
			i++
			return args[i], nil
		}
		var err error
		switch a {
		case "--":
			o.args = append(o.args, args[i+1:]...)
			return o, nil
		case "--text":
			o.text, err = value()
			o.hasText = true
		case "--package":
			o.pkg, err = value()
		case "-o", "--output":
			o.output, err = value()
		case "--all":
			o.all = true
		case "--trace":
			o.trace = true
		case "--no-color":
			o.noColor = true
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

// Main runs lexgen with the arguments after the program name and returns the exit status.
func Main(args []string, env Env) int {
	if env.Getenv == nil {
		env.Getenv = os.Getenv
	}
	if env.ReadFile == nil {
		env.ReadFile = os.ReadFile
	}
	if env.WriteFile == nil {
		env.WriteFile = func(name string, data []byte) error { return os.WriteFile(name, data, 0o644) }
	}
	if len(args) == 0 {
		fmt.Fprint(env.Stderr, usage)
		return ExitError
	}
	o, err := parseOptions(args[1:])
	if err != nil {
		fmt.Fprintf(env.Stderr, "lexgen: %v. Run lexgen help for the options.\n", err)
		return ExitError
	}
	r := &runner{env: env, o: o, p: paint(env.Color && !o.noColor && env.Getenv("NO_COLOR") == "")}
	status, err := r.dispatch(args[0])
	if err != nil {
		fmt.Fprintf(env.Stderr, "%s %v\n", r.p.red("lexgen:"), err)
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

func (r *runner) dispatch(command string) (int, error) {
	switch command {
	case "help", "-h", "--help":
		r.out("%s", usage)
		return ExitOK, nil
	case "demo":
		return Demo(r.env, bool(r.p)), nil
	case "check", "rules", "stats", "table", "dot", "go", "json", "tokens":
	default:
		return ExitError, fmt.Errorf("unknown command %q; run lexgen help for the commands", command)
	}
	if len(r.o.args) == 0 {
		return ExitError, fmt.Errorf("%s needs a specification, as in lexgen %s examples/tatu.lex", command, command)
	}
	specName := r.o.args[0]
	inputs := r.o.args[1:]
	if command != "tokens" && len(inputs) > 0 {
		return ExitError, fmt.Errorf("%s takes one specification; run lexgen help", command)
	}
	if command == "tokens" && len(inputs) == 0 && !r.o.hasText {
		return ExitError, errors.New("tokens needs an input: one or more files, or --text TEXT")
	}
	lexer, ok := r.load(specName)
	if !ok {
		return ExitError, nil
	}
	switch command {
	case "check":
		r.check(specName, lexer)
	case "rules":
		r.rules(lexer)
	case "stats":
		r.stats(lexer)
	case "table":
		r.table(lexer)
	case "dot":
		r.out("%s", lexer.Dot(baseName(specName)))
	case "go":
		pkg := r.o.pkg
		if pkg == "" {
			pkg = packageName(specName)
		}
		src, err := lexer.GoSource(pkg, path.Base(strings.ReplaceAll(specName, `\`, "/")))
		if err != nil {
			return ExitError, err
		}
		return r.emit(src)
	case "json":
		data, err := lexer.JSON()
		if err != nil {
			return ExitError, err
		}
		return r.emit(data)
	case "tokens":
		return r.tokens(lexer, inputs)
	}
	return ExitOK, nil
}

func (r *runner) emit(data []byte) (int, error) {
	if r.o.output == "" || r.o.output == "-" {
		r.env.Stdout.Write(data)
		return ExitOK, nil
	}
	if err := r.env.WriteFile(r.o.output, data); err != nil {
		return ExitError, err
	}
	fmt.Fprintf(r.env.Stderr, "%s wrote %s\n", r.p.green("✔"), r.o.output)
	return ExitOK, nil
}

// load reads, parses and compiles a specification, printing each error and warning with its line.
func (r *runner) load(name string) (*lexgen.Lexer, bool) {
	data, err := r.env.ReadFile(name)
	if err != nil {
		fmt.Fprintf(r.env.Stderr, "%s cannot read %s: %v\n", r.p.red("lexgen:"), name, rootCause(err))
		return nil, false
	}
	text := string(data)
	spec, err := lexgen.ParseSpec(text)
	if err == nil {
		var l *lexgen.Lexer
		if l, err = lexgen.Compile(spec); err == nil {
			for _, w := range l.Warnings {
				r.report(r.env.Stderr, name, text, w, r.p.yellow("warning:"))
			}
			return l, true
		}
	}
	var errs lexgen.SpecErrors
	if errors.As(err, &errs) {
		for _, e := range errs {
			r.report(r.env.Stderr, name, text, e, r.p.red("error:"))
		}
		fmt.Fprintf(r.env.Stderr, "%s %s has %s; fix %s and run the command again\n",
			r.p.red("✘"), name, plural(len(errs), "error"), them(len(errs)))
		return nil, false
	}
	fmt.Fprintf(r.env.Stderr, "%s %v\n", r.p.red("lexgen:"), err)
	return nil, false
}

func rootCause(err error) error {
	var pe *os.PathError
	if errors.As(err, &pe) {
		return pe.Err
	}
	return err
}

// report prints a problem of a specification with its line and, when it has one, a caret at its column.
func (r *runner) report(w io.Writer, name, text string, e *lexgen.SpecError, label string) {
	where := name + ":" + strconv.Itoa(e.Line)
	if e.Column > 0 {
		where += ":" + strconv.Itoa(e.Column)
	}
	fmt.Fprintf(w, "%s: %s %s\n", r.p.bold(where), label, e.Msg)
	fmt.Fprint(w, r.showLine(text, e.Line, e.Column))
}

// showLine prints a line of a text and, when column is positive, a caret under that column. Tabs are
// shown as one space so that the caret lines up.
func (r *runner) showLine(text string, line, column int) string {
	lines := strings.Split(text, "\n")
	if line < 1 || line > len(lines) {
		return ""
	}
	src := strings.ReplaceAll(strings.TrimRight(lines[line-1], "\r"), "\t", " ")
	out := r.p.dim(fmt.Sprintf("%5d │ ", line)) + src + "\n"
	if column > 0 {
		out += r.p.dim("      │ ") + strings.Repeat(" ", column-1) + r.p.red("^") + "\n"
	}
	return out
}

func (r *runner) check(name string, l *lexgen.Lexer) {
	st := l.Stats()
	skips := 0
	for _, rule := range l.Spec.Rules {
		if rule.Skip {
			skips++
		}
	}
	mark := r.p.green("✔")
	if len(l.Warnings) > 0 {
		mark = r.p.yellow("!")
	}
	r.out("%s %s: %s (%d skipped), %s; minimal DFA of %s over %s",
		mark, name, plural(st.Rules, "rule"), skips, plural(len(l.Spec.Defs), "definition"),
		plural(st.MinStates, "state"), plural(st.Classes, "character class"))
	if len(l.Warnings) > 0 {
		r.out(", %s", plural(len(l.Warnings), "warning"))
	}
	r.out("\n")
}

func (r *runner) rules(l *lexgen.Lexer) {
	g := grid{header: []string{"#", "rule", "kind", "line", "expression"}}
	for i, rule := range l.Spec.Rules {
		kind := "token"
		if rule.Skip {
			kind = "skip"
		}
		g.rows = append(g.rows, []string{strconv.Itoa(i), rule.Name, kind, strconv.Itoa(rule.Line), rule.Pattern})
	}
	g.colour = func(row, col int, text string) string {
		switch {
		case row < 0:
			return r.p.bold(text)
		case col == 1:
			return r.p.cyan(text)
		case col == 2 && text == "skip":
			return r.p.dim(text)
		}
		return text
	}
	r.out("%s", g)
	if len(l.Spec.Defs) > 0 {
		r.out("\n")
		d := grid{header: []string{"definition", "line", "expression"}}
		for _, def := range l.Spec.Defs {
			d.rows = append(d.rows, []string{"{" + def.Name + "}", strconv.Itoa(def.Line), def.Pattern})
		}
		d.colour = func(row, col int, text string) string {
			if row < 0 {
				return r.p.bold(text)
			}
			return text
		}
		r.out("%s", d)
	}
}

func (r *runner) stats(l *lexgen.Lexer) {
	st := l.Stats()
	cells := func(states, cols int) string {
		return fmt.Sprintf("%d × %d = %d", states, cols, states*cols)
	}
	g := grid{
		header: []string{"automaton", "states", "table cells"},
		rows: [][]string{
			{"ε-NFA: the union of Thompson's automata", strconv.Itoa(st.NFAStates), "·"},
			{"DFA: subset construction", strconv.Itoa(st.DFAStates), cells(st.DFAStates, st.Symbols)},
			{"minimal DFA", strconv.Itoa(st.MinStates), cells(st.MinStates, st.Symbols)},
			{"minimal DFA over character classes", strconv.Itoa(st.MinStates), cells(st.MinStates, st.Classes)},
		},
		colour: func(row, col int, text string) string {
			if row < 0 {
				return r.p.bold(text)
			}
			if row == 3 && col > 0 {
				return r.p.green(text)
			}
			return text
		},
	}
	r.out("%s rules, %d symbols (printable ASCII, tab, newline, carriage return, the symbols of the rules and other), %s\n\n",
		strconv.Itoa(st.Rules), st.Symbols, plural(st.Classes, "character class"))
	r.out("%s", g)
	full := st.DFAStates * st.Symbols
	if full > 0 {
		r.out("\nThe table the scanner runs on has %.1f%% of the cells of the DFA of the subset construction.\n",
			100*float64(st.MinStates*st.Classes)/float64(full))
	}
}

func (r *runner) table(l *lexgen.Lexer) {
	t := l.Table
	legend := grid{header: []string{"class", "characters"}}
	for c, set := range t.Classes {
		legend.rows = append(legend.rows, []string{"c" + strconv.Itoa(c), lexgen.FormatRunes(set)})
	}
	legend.colour = func(row, col int, text string) string {
		if row < 0 || col == 0 {
			return r.p.bold(text)
		}
		return text
	}
	r.out("%s\n", legend)
	header := []string{"state", "accepts"}
	for c := range t.Classes {
		header = append(header, "c"+strconv.Itoa(c))
	}
	g := grid{header: header}
	for q, row := range t.Next {
		name := "q" + strconv.Itoa(q)
		if q == t.Start {
			name = "→ " + name
		}
		acc := "·"
		if t.Accept[q] >= 0 {
			acc = l.Spec.Rules[t.Accept[q]].Name
		}
		cells := []string{name, acc}
		for _, to := range row {
			if to < 0 {
				cells = append(cells, "·")
			} else {
				cells = append(cells, "q"+strconv.Itoa(to))
			}
		}
		g.rows = append(g.rows, cells)
	}
	g.colour = func(row, col int, text string) string {
		switch {
		case row < 0:
			return r.p.bold(text)
		case col == 1 && text != "·":
			return r.p.cyan(text)
		case text == "·":
			return r.p.dim(text)
		}
		return text
	}
	r.out("%s", g)
	r.out("\n→ marks the start state and · a missing move: there the scanner stops and goes back to the last\naccepting state it passed.\n")
}

func (r *runner) tokens(l *lexgen.Lexer, inputs []string) (int, error) {
	type source struct{ name, text string }
	var sources []source
	if r.o.hasText {
		sources = append(sources, source{"--text", r.o.text})
	}
	for _, name := range inputs {
		data, err := r.env.ReadFile(name)
		if err != nil {
			return ExitError, fmt.Errorf("cannot read %s: %v", name, rootCause(err))
		}
		sources = append(sources, source{name, string(data)})
	}
	status := ExitOK
	for i, src := range sources {
		if len(sources) > 1 {
			if i > 0 {
				r.out("\n")
			}
			r.out("%s\n", r.p.bold("── "+src.name))
		}
		if r.scan(l, src.name, src.text) {
			status = ExitLexical
		}
	}
	return status, nil
}

// scan prints the tokens of one input and reports whether it had lexical errors.
func (r *runner) scan(l *lexgen.Lexer, name, text string) bool {
	s := l.Scanner(text)
	s.KeepSkipped = r.o.all || r.o.trace
	s.Trace = r.o.trace
	g := grid{header: []string{"at", "token", "text"}}
	var traces [][]string
	var errs []*lexgen.Error
	count := 0
	for {
		tok, err := s.Next()
		if err != nil {
			e := err.(*lexgen.Error)
			errs = append(errs, e)
			g.rows = append(g.rows, []string{e.Pos.String(), "error", e.Message()})
			traces = append(traces, r.traceLines(l, s.Steps, ""))
			continue
		}
		if tok.Rule != lexgen.EOF {
			count++
		}
		g.rows = append(g.rows, []string{tok.Pos.String(), tok.Name, display(tok.Text)})
		if tok.Rule == lexgen.EOF {
			traces = append(traces, nil)
			break
		}
		traces = append(traces, r.traceLines(l, s.Steps, tok.Text))
	}
	skipped := func(name string) bool {
		for _, rule := range l.Spec.Rules {
			if rule.Name == name {
				return rule.Skip
			}
		}
		return false
	}
	g.colour = func(row, col int, text string) string {
		switch {
		case row < 0:
			return r.p.bold(text)
		case g.rows[row][1] == "error" && col > 0:
			return r.p.red(text)
		case col == 1 && skipped(text):
			return r.p.dim(text)
		case col == 1:
			return r.p.cyan(text)
		case col == 0:
			return r.p.dim(text)
		}
		return text
	}
	lines := strings.Split(strings.TrimRight(g.String(), "\n"), "\n")
	r.out("%s\n%s\n", lines[0], lines[1])
	for i, line := range lines[2:] {
		r.out("%s\n", line)
		if r.o.trace {
			for _, t := range traces[i] {
				r.out("      %s\n", t)
			}
		}
	}
	r.out("\n%s", plural(count, "token"))
	if len(errs) == 0 {
		r.out(", %s\n", r.p.green("no errors"))
		return false
	}
	r.out(", %s\n", r.p.red(plural(len(errs), "lexical error")))
	for _, e := range errs {
		r.out("%s: %s %s\n", r.p.bold(name+":"+e.Pos.String()), r.p.red("error:"), e.Message())
		r.out("%s", r.showLine(text, e.Pos.Line, e.Pos.Column))
	}
	r.out("Each error skips one character, and the scanner goes on after it.\n")
	return true
}

// traceLines describes the moves of the DFA for one token: the states it went through, where it got
// stuck, and how far it went back.
func (r *runner) traceLines(l *lexgen.Lexer, steps []lexgen.Step, text string) []string {
	if len(steps) == 0 {
		return nil
	}
	var b strings.Builder
	b.WriteString(r.p.dim("q" + strconv.Itoa(steps[0].From)))
	read, last := 0, 0
	stuck := false
	for _, st := range steps {
		if st.To < 0 {
			b.WriteString(r.p.red(" ─" + lexgen.FormatRune(st.Rune) + "→ ✘"))
			stuck = true
			break
		}
		read++
		b.WriteString(" ─" + r.p.yellow(lexgen.FormatRune(st.Rune)) + "→ q" + strconv.Itoa(st.To))
		if st.Rule >= 0 {
			b.WriteString(" " + r.p.cyan(l.Spec.Rules[st.Rule].Name))
			last = read
		}
	}
	if !stuck {
		b.WriteString(r.p.dim(" end of input"))
	}
	out := []string{b.String()}
	switch {
	case last == 0:
		out = append(out, r.p.red("no accepting state on the way: an error, and one character is skipped"))
	case read > last:
		out = append(out, fmt.Sprintf("went %s past the last accepting state, and back to %s",
			plural(read-last, "character"), display(text)))
	}
	return out
}

// display shows a token text as is, or quoted when it has blanks that would not show.
func display(text string) string {
	if text == "" {
		return ""
	}
	for _, c := range text {
		if c == ' ' || !unicode.IsPrint(c) {
			return strconv.Quote(text)
		}
	}
	return text
}

func plural(n int, word string) string {
	if n == 1 {
		return "1 " + word
	}
	if strings.HasSuffix(word, "s") {
		return strconv.Itoa(n) + " " + word + "es"
	}
	return strconv.Itoa(n) + " " + word + "s"
}

func them(n int) string {
	if n == 1 {
		return "it"
	}
	return "them"
}

func baseName(name string) string {
	base := path.Base(strings.ReplaceAll(name, `\`, "/"))
	return strings.TrimSuffix(base, path.Ext(base))
}

// packageName makes a Go package name from the name of a specification: tatu.lex gives tatu.
func packageName(name string) string {
	var b strings.Builder
	for _, c := range strings.ToLower(baseName(name)) {
		if c >= 'a' && c <= 'z' || c == '_' || b.Len() > 0 && c >= '0' && c <= '9' {
			b.WriteRune(c)
		}
	}
	if b.Len() == 0 {
		return "lexer"
	}
	return b.String()
}
