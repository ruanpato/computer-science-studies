// Package cli is the command-line interface of the compiler's front end, slr.
package cli

import (
	"errors"
	"fmt"
	"io"
	"os"
	"strconv"
	"strings"

	"github.com/ruanpato/computer-science-studies/compilers/front-end/grammar"
	"github.com/ruanpato/computer-science-studies/compilers/front-end/lr"
	"github.com/ruanpato/computer-science-studies/compilers/front-end/parser"
	"github.com/ruanpato/computer-science-studies/compilers/front-end/tatu"
)

// Env is what a run of slr reads from and writes to.
type Env struct {
	Stdout   io.Writer
	Stderr   io.Writer
	ReadFile func(name string) ([]byte, error)
	Color    bool // colours are wanted; --no-color and NO_COLOR still turn them off
	Getenv   func(string) string
}

// Exit statuses.
const (
	ExitOK       = 0
	ExitRejected = 1 // parse: an input has errors; check: the table has conflicts
	ExitError    = 2
)

const usage = `slr, the front end of the compiler: LR(0) items, SLR(1) tables and syntax trees

Usage: slr <command> [options] GRAMMAR [INPUT...]

GRAMMAR is a grammar file (see examples/expr.grammar): rules written expr -> expr "+" term | term, where
quoted symbols are literals, symbols with no rule are terminals, ε is the empty string and @Name names
the node of a production in the abstract syntax tree. examples/tatu.grammar is the grammar of Tatu.

Look at a grammar
  check GRAMMAR          build the SLR(1) table and explain its conflicts (exit status 1 if any)
  grammar GRAMMAR        the numbered productions, the terminals and the non-terminals
  sets GRAMMAR           which non-terminals derive ε, and FIRST and FOLLOW of each
  items GRAMMAR          the canonical collection of LR(0) item sets, with goto
    --lr1                the canonical LR(1) item sets instead, each item with its lookaheads
  table GRAMMAR          the action and goto table; conflicts in red
  compare GRAMMAR        states, conflicts and cells of the LR(0), SLR(1), LALR(1) and LR(1) tables
  dot GRAMMAR            the LR(0) automaton for Graphviz; render with: dot -Tsvg

Parse an input
  parse GRAMMAR FILE...      the abstract syntax tree of each file (exit status 1 on errors)
  parse GRAMMAR --text TEXT  the abstract syntax tree of TEXT
    --cst                    the parse tree instead: one node per production, with its number
    --positions              the line and column of each node
    --trace                  the stack, the input and the action of each move

  --method M             for check, table and parse: slr (the default), lalr, lr1 or lr0

  demo                   a scripted tour of every command, without input
  help                   this text

Options
  --no-color             no colours (the NO_COLOR variable does the same)

A grammar with %lexer tatu reads its input with the lexer that lexgen generated for Tatu; any other
grammar reads the terminals it names, separated by spaces where they would run together.
`

type options struct {
	text, method                      string
	hasText                           bool
	lr1, cst, positions, trace, plain bool
	args                              []string
}

func parseOptions(args []string) (options, error) {
	o := options{method: "slr"}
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
		case "--method":
			o.method, err = value()
		case "--lr1":
			o.lr1 = true
		case "--cst":
			o.cst = true
		case "--positions":
			o.positions = true
		case "--trace":
			o.trace = true
		case "--no-color":
			o.plain = true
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

// Main runs slr with the arguments after the program name and returns the exit status.
func Main(args []string, env Env) int {
	if env.Getenv == nil {
		env.Getenv = os.Getenv
	}
	if env.ReadFile == nil {
		env.ReadFile = os.ReadFile
	}
	if len(args) == 0 {
		fmt.Fprint(env.Stderr, usage)
		return ExitError
	}
	o, err := parseOptions(args[1:])
	if err != nil {
		fmt.Fprintf(env.Stderr, "slr: %v. Run slr help for the options.\n", err)
		return ExitError
	}
	r := &runner{env: env, o: o, p: paint(env.Color && !o.plain && env.Getenv("NO_COLOR") == "")}
	status, err := r.dispatch(args[0])
	if err != nil {
		fmt.Fprintf(env.Stderr, "%s %v\n", r.p.red("slr:"), err)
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
	case "check", "grammar", "sets", "items", "table", "compare", "dot", "parse":
	default:
		return ExitError, fmt.Errorf("unknown command %q; run slr help for the commands", command)
	}
	if len(r.o.args) == 0 {
		return ExitError, fmt.Errorf("%s needs a grammar, as in slr %s examples/expr.grammar", command, command)
	}
	name, inputs := r.o.args[0], r.o.args[1:]
	if command != "parse" && len(inputs) > 0 {
		return ExitError, fmt.Errorf("%s takes one grammar; run slr help", command)
	}
	if command == "parse" && len(inputs) == 0 && !r.o.hasText {
		return ExitError, errors.New("parse needs an input: one or more files, or --text TEXT")
	}
	method, ok := map[string]lr.Method{"slr": lr.SLR1, "lalr": lr.LALR1, "lr1": lr.Canonical1, "lr0": lr.LR0Method}[strings.ToLower(r.o.method)]
	if !ok {
		return ExitError, fmt.Errorf("unknown method %q; the methods are slr, lalr, lr1 and lr0", r.o.method)
	}
	g, ok := r.load(name)
	if !ok {
		return ExitError, nil
	}
	switch command {
	case "check":
		return r.check(name, g, method), nil
	case "grammar":
		r.grammar(name, g)
	case "sets":
		r.sets(g)
	case "items":
		if r.o.lr1 {
			r.items1(g)
		} else {
			r.items(g)
		}
	case "table":
		r.table(buildTable(g, method))
	case "compare":
		r.compare(g)
	case "dot":
		r.out("%s", lr.LR0(g).Dot())
	case "parse":
		return r.parse(g, buildTable(g, method), inputs)
	}
	return ExitOK, nil
}

func buildTable(g *grammar.Grammar, method lr.Method) *lr.Table {
	a := lr.LR0(g)
	switch method {
	case lr.LALR1:
		return lr.LALR(a, lr.LR1(g))
	case lr.Canonical1:
		return lr.Canonical(lr.LR1(g))
	case lr.LR0Method:
		return lr.LR0Table(a)
	}
	return lr.SLR(a)
}

// load reads and checks a grammar; on an error it prints the line with a caret and returns false.
func (r *runner) load(name string) (*grammar.Grammar, bool) {
	data, err := r.env.ReadFile(name)
	if err != nil {
		fmt.Fprintf(r.env.Stderr, "%s cannot read %s: %v\n", r.p.red("slr:"), name, rootCause(err))
		return nil, false
	}
	src := string(data)
	g, err := grammar.Parse(name, src)
	if err == nil && g.Lexer == "tatu" {
		_, err = tatu.Bind(g)
	} else if err == nil && g.Lexer != "" && g.Lexer != "words" {
		err = &grammar.Issue{File: name, Message: fmt.Sprintf("unknown lexer %q; the lexers are tatu and words (the default)", g.Lexer)}
	}
	if err != nil {
		var issue *grammar.Issue
		if errors.As(err, &issue) {
			r.report(r.env.Stderr, issue.File, src, issue.Line, issue.Column, r.p.red("error:"), issue.Message)
		} else {
			fmt.Fprintf(r.env.Stderr, "%s %v\n", r.p.red("slr:"), err)
		}
		return nil, false
	}
	return g, true
}

func rootCause(err error) error {
	for {
		next := errors.Unwrap(err)
		if next == nil {
			return err
		}
		err = next
	}
}

// report prints file:line:column: label message, then the line of the text with a caret under the column.
func (r *runner) report(w io.Writer, name, text string, line, column int, label, message string) {
	if line == 0 {
		fmt.Fprintf(w, "%s: %s %s\n", name, label, message)
		return
	}
	fmt.Fprintf(w, "%s:%d:%d: %s %s\n", name, line, column, label, message)
	lines := strings.Split(text, "\n")
	if line-1 >= len(lines) {
		return
	}
	src := strings.ReplaceAll(strings.TrimRight(lines[line-1], "\r"), "\t", " ")
	fmt.Fprintf(w, "  %s\n  %s%s\n", src, strings.Repeat(" ", max(column-1, 0)), r.p.red("^"))
}

func plural(n int, one, many string) string {
	if n == 1 {
		return "1 " + one
	}
	return strconv.Itoa(n) + " " + many
}

// describe sums a grammar up in one line.
func describe(g *grammar.Grammar) string {
	return fmt.Sprintf("%s, %s, %s",
		plural(len(g.Productions), "production", "productions"),
		plural(g.NumTerminals(), "terminal", "terminals"),
		plural(g.NumNonterminals(), "non-terminal", "non-terminals"))
}

func (r *runner) warnings(g *grammar.Grammar) {
	for _, w := range g.Warnings {
		fmt.Fprintf(r.env.Stdout, "%s %s\n", r.p.yellow("warning:"), w.Error())
	}
}

func (r *runner) check(name string, g *grammar.Grammar, method lr.Method) int {
	t := buildTable(g, method)
	a := lr.LR0(g)
	summary := fmt.Sprintf("%s: %s; LR(0) automaton of %s; %s table", name, describe(g), plural(len(a.States), "state", "states"), method)
	if t.NumStates() != len(a.States) {
		summary = fmt.Sprintf("%s: %s; %s table of %s", name, describe(g), method, plural(t.NumStates(), "state", "states"))
	}
	r.warnings(g)
	if len(t.Conflicts) == 0 {
		r.out("%s %s with no conflicts\n", r.p.green("✔"), summary)
		return ExitOK
	}
	r.out("%s %s with %s\n", r.p.red("✘"), summary, plural(len(t.Conflicts), "conflict", "conflicts"))
	for _, c := range t.Conflicts {
		r.conflict(g, t, c)
	}
	return ExitRejected
}

func (r *runner) conflict(g *grammar.Grammar, t *lr.Table, c lr.Conflict) {
	r.out("\n  %s on %s: %s\n", r.p.bold(fmt.Sprintf("I%d", c.State)), g.Name(c.Terminal), r.p.red(c.Kind()))
	width := 0
	for _, items := range c.Items {
		for _, it := range items {
			width = max(width, len([]rune(g.FormatItem(it.Prod, it.Dot))))
		}
	}
	for i, a := range c.Actions {
		for _, it := range c.Items[i] {
			why := ""
			switch a.Kind {
			case lr.Shift:
				why = fmt.Sprintf("shift %s and go to I%d", g.Name(c.Terminal), a.N)
			case lr.Accept:
				why = "accept"
			case lr.Reduce:
				left := g.Productions[a.N].Left
				switch t.Method {
				case lr.SLR1:
					why = fmt.Sprintf("reduce by %d, since %s is in FOLLOW(%s)", a.N, g.Name(c.Terminal), g.Name(left))
				case lr.LR0Method:
					why = fmt.Sprintf("reduce by %d, on every terminal", a.N)
				default:
					why = fmt.Sprintf("reduce by %d, since %s is a lookahead of the item", a.N, g.Name(c.Terminal))
				}
			}
			item := g.FormatItem(it.Prod, it.Dot)
			pad := strings.Repeat(" ", width-len([]rune(item)))
			r.out("    %-5s %s%s   %s\n", a.String(), item, pad, r.p.dim(why))
		}
	}
	chosen := c.Actions[0]
	rule := "shift before reduce"
	if chosen.Kind == lr.Reduce {
		rule = "the production written first"
	}
	r.out("    %s\n", r.p.dim(fmt.Sprintf("the parser takes %s: %s, as yacc does", chosen, rule)))
}

func (r *runner) grammar(name string, g *grammar.Grammar) {
	r.out("%s: %s\n\n", r.p.bold(name), describe(g))
	width := 0
	for i := range g.Productions {
		width = max(width, len([]rune(g.FormatProduction(i))))
	}
	for i, p := range g.Productions {
		text := g.FormatProduction(i)
		label := ""
		if p.Label != "" {
			label = strings.Repeat(" ", width-len([]rune(text))+2) + r.p.magenta("@"+p.Label)
		}
		r.out("  %s  %s%s\n", r.p.dim(fmt.Sprintf("%3d", i)), text, label)
	}
	var terms, nts []string
	for _, t := range g.Terminals() {
		terms = append(terms, g.Name(t))
	}
	for _, nt := range g.Nonterminals() {
		name := g.Name(nt)
		if g.Lists[nt] {
			name += " (list)"
		}
		nts = append(nts, name)
	}
	r.out("\n  terminals      %s\n  non-terminals  %s\n", strings.Join(terms, " "), strings.Join(nts, " "))
	if g.Lexer != "" {
		r.out("  lexer          %s\n", g.Lexer)
	}
	r.warnings(g)
}

func (r *runner) sets(g *grammar.Grammar) {
	gr := grid{header: []string{"non-terminal", "nullable", "FIRST", "FOLLOW"}}
	for _, nt := range g.Nonterminals()[1:] {
		nullable := "no"
		if g.Nullable(nt) {
			nullable = "yes"
		}
		gr.rows = append(gr.rows, []string{g.Name(nt), nullable, g.FormatSet(g.First(nt), g.Nullable(nt)), g.FormatSet(g.Follow(nt), false)})
	}
	gr.colour = func(row, col int, text string) string {
		if row < 0 {
			return r.p.bold(text)
		}
		if col == 1 && text == "yes" {
			return r.p.yellow(text)
		}
		return text
	}
	r.out("%s", gr)
}

func (r *runner) transitions(g *grammar.Grammar, trans []lr.Transition) string {
	var parts []string
	for _, tr := range trans {
		parts = append(parts, fmt.Sprintf("%s → I%d", g.Name(tr.Symbol), tr.To))
	}
	return strings.Join(parts, ", ")
}

func (r *runner) items(g *grammar.Grammar) {
	a := lr.LR0(g)
	for _, st := range a.States {
		r.out("%s\n", r.p.bold(fmt.Sprintf("I%d", st.Index)))
		for i, it := range st.Items {
			text := g.FormatItem(it.Prod, it.Dot)
			if i >= st.Kernel {
				text = r.p.dim(text)
			}
			if lr.Complete(g, it) {
				text = r.p.green(text)
			}
			r.out("  %s\n", text)
		}
		if len(st.Trans) > 0 {
			r.out("  %s %s\n", r.p.cyan("goto:"), r.transitions(g, st.Trans))
		}
		r.out("\n")
	}
	kernels := 0
	for _, st := range a.States {
		kernels += st.Kernel
	}
	hint := ""
	if r.p {
		hint = "; dimmed items come from closure, green ones are complete"
	}
	r.out("%s, %s, %d of them in kernels%s\n",
		plural(len(a.States), "state", "states"), plural(countItems(a), "item", "items"), kernels, hint)
}

func countItems(a *lr.Automaton) int {
	n := 0
	for _, st := range a.States {
		n += len(st.Items)
	}
	return n
}

func (r *runner) items1(g *grammar.Grammar) {
	a := lr.LR1(g)
	for _, st := range a.States {
		r.out("%s\n", r.p.bold(fmt.Sprintf("I%d", st.Index)))
		width := 0
		for _, it := range st.Items {
			width = max(width, len([]rune(g.FormatItem(it.Prod, it.Dot))))
		}
		for i, it := range st.Items {
			text := g.FormatItem(it.Prod, it.Dot)
			pad := strings.Repeat(" ", width-len([]rune(text)))
			if i >= st.Kernel {
				text = r.p.dim(text)
			}
			r.out("  %s%s  %s\n", text, pad, r.p.yellow(g.FormatSet(st.LA[i], false)))
		}
		if len(st.Trans) > 0 {
			r.out("  %s %s\n", r.p.cyan("goto:"), r.transitions(g, st.Trans))
		}
		r.out("\n")
	}
	r.out("%s of the canonical LR(1) collection; the LR(0) automaton has %d\n", plural(len(a.States), "state", "states"), len(lr.LR0(g).States))
}

func (r *runner) table(t *lr.Table) {
	g := t.G
	header := []string{"state"}
	for _, term := range g.Terminals() {
		header = append(header, g.Bare(term))
	}
	nts := g.Nonterminals()[1:]
	for _, nt := range nts {
		header = append(header, g.Bare(nt))
	}
	conflicted := map[[2]int]string{}
	for _, c := range t.Conflicts {
		var parts []string
		for _, a := range c.Actions {
			parts = append(parts, a.String())
		}
		conflicted[[2]int{c.State, int(c.Terminal)}] = strings.Join(parts, "/")
	}
	gr := grid{header: header}
	for s := range t.NumStates() {
		row := []string{strconv.Itoa(s)}
		for _, term := range g.Terminals() {
			cell := t.Action(s, term).String()
			if both, ok := conflicted[[2]int{s, int(term)}]; ok {
				cell = both
			}
			row = append(row, cell)
		}
		for _, nt := range nts {
			cell := ""
			if to := t.Goto(s, nt); to >= 0 {
				cell = strconv.Itoa(to)
			}
			row = append(row, cell)
		}
		gr.rows = append(gr.rows, row)
	}
	terms := g.NumTerminals()
	gr.colour = func(row, col int, text string) string {
		switch {
		case row < 0 || col == 0:
			return r.p.bold(text)
		case strings.Contains(text, "/"):
			return r.p.red(text)
		case col > terms:
			return r.p.cyan(text)
		case strings.HasPrefix(text, "s"):
			return r.p.blue(text)
		case strings.HasPrefix(text, "r"):
			return r.p.yellow(text)
		case text == "acc":
			return r.p.green(text)
		}
		return text
	}
	r.out("%s table: %s on the left, goto on the right; sN shifts and goes to state N, rN reduces by production N\n\n", t.Method, "action")
	r.out("%s", gr)
	actions, gotos := t.Cells()
	r.out("\n%s, %d action cells and %d goto cells filled, %s\n", plural(t.NumStates(), "state", "states"), actions, gotos, plural(len(t.Conflicts), "conflict", "conflicts"))
}

func (r *runner) compare(g *grammar.Grammar) {
	gr := grid{header: []string{"method", "states", "shift/reduce", "reduce/reduce", "action cells"}}
	for _, s := range lr.Compare(g) {
		gr.rows = append(gr.rows, []string{string(s.Method), strconv.Itoa(s.States), strconv.Itoa(s.ShiftReduce), strconv.Itoa(s.ReduceReduce), strconv.Itoa(s.Actions)})
	}
	gr.colour = func(row, col int, text string) string {
		switch {
		case row < 0:
			return r.p.bold(text)
		case (col == 2 || col == 3) && text != "0":
			return r.p.red(text)
		case col == 2 || col == 3:
			return r.p.green(text)
		}
		return text
	}
	r.out("%s", gr)
}

// tokens reads an input with the lexer the grammar names and reports the lexical errors.
func (r *runner) tokens(g *grammar.Grammar, name, text string) ([]parser.Token, bool) {
	if g.Lexer == "tatu" {
		b, _ := tatu.Bind(g)
		toks, err := tatu.Tokens(g, b, text)
		if err == nil {
			return toks, true
		}
		var lexErrs tatu.LexicalErrors
		if errors.As(err, &lexErrs) {
			for _, e := range lexErrs {
				r.report(r.env.Stdout, name, text, e.Pos.Line, e.Pos.Column, r.p.red("lexical error:"), e.Message())
			}
			r.out("%s\n", r.p.red(plural(len(lexErrs), "lexical error", "lexical errors")))
			return nil, false
		}
		var unused *tatu.UnusedToken
		if errors.As(err, &unused) {
			p := unused.Token.Pos
			r.report(r.env.Stdout, name, text, p.Line, p.Column, r.p.red("error:"), fmt.Sprintf("the grammar has no terminal for %s %s", unused.Token.Kind, strconv.Quote(unused.Token.Text)))
			return nil, false
		}
		r.out("%s %v\n", r.p.red("error:"), err)
		return nil, false
	}
	toks, errs := parser.Words(g, text)
	for _, e := range errs {
		r.report(r.env.Stdout, name, text, e.Pos.Line, e.Pos.Column, r.p.red("lexical error:"), e.Message()+": no terminal of the grammar is written here")
	}
	if len(errs) > 0 {
		r.out("%s\n", r.p.red(plural(len(errs), "lexical error", "lexical errors")))
		return nil, false
	}
	return toks, true
}

func (r *runner) parse(g *grammar.Grammar, t *lr.Table, files []string) (int, error) {
	type input struct{ name, text string }
	var inputs []input
	if r.o.hasText {
		inputs = append(inputs, input{"text", r.o.text})
	}
	for _, f := range files {
		data, err := r.env.ReadFile(f)
		if err != nil {
			return ExitError, fmt.Errorf("cannot read %s: %v", f, rootCause(err))
		}
		inputs = append(inputs, input{f, string(data)})
	}
	if len(t.Conflicts) > 0 {
		r.out("%s\n", r.p.yellow(fmt.Sprintf("warning: the %s table has %s; the parser shifts before it reduces, and reduces by the production written first",
			t.Method, plural(len(t.Conflicts), "conflict", "conflicts"))))
	}
	status := ExitOK
	for i, in := range inputs {
		if len(inputs) > 1 {
			if i > 0 {
				r.out("\n")
			}
			r.out("%s\n", r.p.bold("── "+in.name))
		}
		toks, ok := r.tokens(g, in.name, in.text)
		if !ok {
			status = ExitRejected
			continue
		}
		var steps []parser.Step
		opt := parser.Options{}
		if r.o.trace {
			opt.Trace = func(s parser.Step) { steps = append(steps, s) }
		}
		tree, err := parser.Parse(t, toks, opt)
		if r.o.trace {
			r.trace(g, steps)
		}
		if err != nil {
			var se *parser.SyntaxError
			if !errors.As(err, &se) {
				return ExitError, err
			}
			r.report(r.env.Stdout, in.name, in.text, se.Found.Pos.Line, se.Found.Pos.Column, r.p.red("syntax error:"), se.Message())
			status = ExitRejected
			continue
		}
		if r.o.cst {
			r.out("%s", parser.DrawTree(tree, func(n *parser.Node) string { return r.nodeLabel(g, n) }))
		} else {
			r.out("%s", parser.DrawAST(parser.Abstract(g, tree), r.astLabel))
		}
	}
	return status, nil
}

func (r *runner) at(p parser.Pos) string {
	if !r.o.positions {
		return ""
	}
	return "  " + r.p.dim(p.String())
}

func (r *runner) astLabel(a *parser.AST) string {
	if a.Leaf() {
		text := a.Name
		if a.Token.Text != "" && a.Token.Text != a.Name {
			text += " " + r.p.green(a.Token.Text)
		}
		return r.p.cyan(text) + r.at(a.Pos)
	}
	return r.p.bold(a.Name) + r.at(a.Pos)
}

func (r *runner) nodeLabel(g *grammar.Grammar, n *parser.Node) string {
	label := parser.NodeLabel(g, n)
	if n.Leaf() {
		return r.p.cyan(label) + r.at(n.Pos)
	}
	return label + r.at(n.Pos)
}

func (r *runner) trace(g *grammar.Grammar, steps []parser.Step) {
	gr := grid{header: []string{"step", "stack", "input", "action"}}
	for i, s := range steps {
		var stack []string
		for j, st := range s.States {
			if j > 0 {
				stack = append(stack, g.Bare(s.Symbols[j-1]))
			}
			stack = append(stack, strconv.Itoa(st))
		}
		input := []string{g.Bare(s.Lookahead.Term)}
		for k, tok := range s.Rest {
			if k == 7 && len(s.Rest) > 9 {
				input = append(input, "…")
				input = append(input, g.Bare(s.Rest[len(s.Rest)-1].Term))
				break
			}
			input = append(input, g.Bare(tok.Term))
		}
		action := "error"
		switch s.Action.Kind {
		case lr.Shift:
			action = fmt.Sprintf("shift %s, go to %d", g.Bare(s.Lookahead.Term), s.Action.N)
		case lr.Reduce:
			action = fmt.Sprintf("reduce by %d: %s", s.Action.N, g.FormatProduction(s.Action.N))
		case lr.Accept:
			action = "accept"
		}
		gr.rows = append(gr.rows, []string{strconv.Itoa(i + 1), strings.Join(stack, " "), strings.Join(input, " "), action})
	}
	gr.colour = func(row, col int, text string) string {
		switch {
		case row < 0:
			return r.p.bold(text)
		case col == 3 && strings.HasPrefix(text, "shift"):
			return r.p.blue(text)
		case col == 3 && strings.HasPrefix(text, "reduce"):
			return r.p.yellow(text)
		case col == 3 && text == "accept":
			return r.p.green(text)
		case col == 3:
			return r.p.red(text)
		}
		return text
	}
	r.out("%s\n", gr)
}
