// Package cli is the command-line interface of the context-free grammar toolkit, cfg.
package cli

import (
	"errors"
	"fmt"
	"io"
	"os"
	"strconv"
	"strings"
	"unicode/utf8"

	"github.com/ruanpato/computer-science-studies/compilers/front-end/grammar"
	"github.com/ruanpato/computer-science-studies/compilers/front-end/tatu"
	cfg "github.com/ruanpato/computer-science-studies/theory-of-computation/context-free-grammars"
)

// Env is what a run of cfg reads from and writes to.
type Env struct {
	Stdout   io.Writer
	Stderr   io.Writer
	ReadFile func(name string) ([]byte, error)
	Color    bool // colours are wanted; --no-color and NO_COLOR still turn them off
	Getenv   func(string) string
}

// Exit statuses.
const (
	ExitOK    = 0
	ExitNo    = 1 // a word was rejected, a grammar is ambiguous or two languages differ
	ExitError = 2
)

const usage = `cfg, a toolkit for context-free grammars and pushdown automata

Usage: cfg <command> [options] FILE [WORD...]

A file whose name ends in .pda is a pushdown automaton (see examples/balanced.pda); any other is a grammar,
in the format of the compiler's front end (see examples/arithmetic.grammar). A WORD is written as its
terminals, with or without blanks; '' is the empty word.

Look at a language
  info FILE               symbols, ε, left recursion, normal form; or the states and moves of an automaton
  words FILE              every word of up to 6 terminals (--max N changes that)
  ambiguous GRAMMAR       look for a word with two parse trees, up to 7 terminals (--max N)
  equiv FILE FILE         look for a word that only one of them has, up to 7 terminals (--max N)

Transform a grammar
  unleft GRAMMAR          remove left recursion, direct, indirect and hidden; --trace shows each step
  cnf GRAMMAR             Chomsky normal form; --trace shows each step

Parse words
  cyk GRAMMAR WORD...     the CYK table and a parse tree in the normal form; --brief prints the verdict only
  tree GRAMMAR WORD...    the parse tree in the grammar as written, and a second one when the word has it
    --derivation          the leftmost derivation too
    --dot                 the first tree for Graphviz
  --file FILE             for cyk and tree: a word from a file

Pushdown automata
  run AUTOMATON WORD...   accept or reject; --trace shows a shortest accepting computation
    --by MODE             accept by final-state or by empty-stack, whatever the file says
    --limit N             configurations to visit before asking the grammar of the automaton (100000)
  topda GRAMMAR           an automaton with one state that accepts the language by empty stack
  togrammar AUTOMATON     a grammar for the language, by the triple construction
  toempty AUTOMATON       an automaton that accepts by empty stack instead of by final state
  tofinal AUTOMATON       and the other way round
  dot AUTOMATON           a drawing for Graphviz; render with: dot -Tsvg

  demo                    a scripted tour of every command, without input
  help                    this text

Options
  --no-color              no colours (the NO_COLOR variable does the same)

cyk, tree and run exit with status 1 when a word is rejected, ambiguous when it finds an ambiguous word, and
equiv when the languages differ. Mistakes in the command line or in a file exit with status 2.
`

type options struct {
	max, limit                           int
	mode                                 string
	files                                []string
	trace, brief, derivation, dot, plain bool
	args                                 []string
}

func parseOptions(args []string) (options, error) {
	o := options{max: -1, limit: cfg.DefaultLimit}
	for i := 0; i < len(args); i++ {
		a := args[i]
		value := func() (string, error) {
			if i+1 >= len(args) {
				return "", fmt.Errorf("%s needs a value", a)
			}
			i++
			return args[i], nil
		}
		number := func(low int) (int, error) {
			text, err := value()
			if err != nil {
				return 0, err
			}
			n, err := strconv.Atoi(text)
			if err != nil || n < low {
				return 0, fmt.Errorf("%s takes a whole number from %d up, not %q", a, low, text)
			}
			return n, nil
		}
		var err error
		switch a {
		case "--":
			o.args = append(o.args, args[i+1:]...)
			return o, nil
		case "--max":
			o.max, err = number(0)
		case "--limit":
			o.limit, err = number(1)
		case "--by":
			o.mode, err = value()
		case "--file":
			var name string
			name, err = value()
			o.files = append(o.files, name)
		case "--trace":
			o.trace = true
		case "--brief":
			o.brief = true
		case "--derivation":
			o.derivation = true
		case "--dot":
			o.dot = true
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

// Main runs cfg with the arguments after the program name and returns the exit status.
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
		fmt.Fprintf(env.Stderr, "cfg: %v. Run cfg help for the options.\n", err)
		return ExitError
	}
	r := &runner{env: env, o: o, p: paint(env.Color && !o.plain && env.Getenv("NO_COLOR") == "")}
	status, err := r.dispatch(args[0])
	if err != nil {
		fmt.Fprintf(env.Stderr, "%s %v\n", r.p.red("cfg:"), err)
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

// source is a file that was read: a grammar or an automaton.
type source struct {
	name    string
	parsed  *grammar.Grammar // the grammar as the front end read it
	grammar *cfg.Grammar
	pda     *cfg.PDA
}

func (r *runner) dispatch(command string) (int, error) {
	const aGrammar, anAutomaton, either = 1, 2, 3
	needs := map[string]struct{ kind, files, words int }{
		"info": {either, 1, 0}, "words": {either, 1, 0}, "ambiguous": {aGrammar, 1, 0}, "equiv": {either, 2, 0},
		"unleft": {aGrammar, 1, 0}, "cnf": {aGrammar, 1, 0},
		"cyk": {aGrammar, 1, 1}, "tree": {aGrammar, 1, 1}, "run": {anAutomaton, 1, 1},
		"topda": {aGrammar, 1, 0}, "togrammar": {anAutomaton, 1, 0}, "toempty": {anAutomaton, 1, 0},
		"tofinal": {anAutomaton, 1, 0}, "dot": {anAutomaton, 1, 0},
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
		return 0, fmt.Errorf("unknown command %q; run cfg help for the commands", command)
	}
	example := "examples/arithmetic.grammar"
	if need.kind == anAutomaton {
		example = "examples/balanced.pda"
	}
	if len(r.o.args) < need.files {
		if need.files == 2 {
			return 0, fmt.Errorf("%s needs two files, as in: cfg %s examples/balanced.grammar examples/balanced.pda", command, command)
		}
		return 0, fmt.Errorf("%s needs a file, as in: cfg %s %s", command, command, example)
	}
	words := r.o.args[need.files:]
	if need.words == 0 && len(words) > 0 {
		return 0, fmt.Errorf("%s does not take %q; run cfg help", command, words[0])
	}
	if need.words > 0 && len(words) == 0 && len(r.o.files) == 0 {
		return 0, fmt.Errorf("%s needs a word, as in: cfg %s %s 'x+x'; '' is the empty word", command, command, r.o.args[0])
	}
	var sources []*source
	for _, name := range r.o.args[:need.files] {
		s, err := r.load(name)
		if err != nil || s == nil {
			return ExitError, err
		}
		if need.kind == aGrammar && s.grammar == nil {
			return 0, fmt.Errorf("%s works on grammars, and %s is an automaton; cfg togrammar %s turns it into one", command, name, name)
		}
		if need.kind == anAutomaton && s.pda == nil {
			return 0, fmt.Errorf("%s works on pushdown automata, whose names end in .pda; cfg topda %s turns a grammar into one", command, name)
		}
		sources = append(sources, s)
	}
	s := sources[0]
	switch command {
	case "info":
		if s.pda != nil {
			r.infoPDA(s)
		} else {
			r.infoGrammar(s)
		}
	case "words":
		r.words(s)
	case "ambiguous":
		return r.ambiguous(s), nil
	case "equiv":
		return r.equiv(s, sources[1]), nil
	case "unleft":
		g, steps := cfg.RemoveLeftRecursion(s.grammar)
		r.transformed(s.grammar, g, steps, "the grammar has no left recursion")
	case "cnf":
		g, steps := cfg.ToCNF(s.grammar)
		r.transformed(s.grammar, g, steps, "the grammar is in Chomsky normal form already")
	case "cyk":
		return r.eachWord(s, words, r.cyk(s))
	case "tree":
		return r.eachWord(s, words, func(word []cfg.Symbol) bool { return r.tree(s, word) })
	case "run":
		return r.run(s, words)
	case "topda":
		r.out("%s", cfg.FromGrammar(s.grammar).Format())
	case "togrammar":
		r.out("%s", s.pda.ToGrammar().Format())
	case "toempty", "tofinal":
		want, convert := cfg.EmptyStack, s.pda.ToEmptyStack
		if command == "tofinal" {
			want, convert = cfg.FinalState, s.pda.ToFinalState
		}
		if s.pda.Mode == want {
			return 0, fmt.Errorf("%s accepts by %s already", s.name, want)
		}
		r.out("%s", convert().Format())
	case "dot":
		r.out("%s", s.pda.Dot())
	}
	return ExitOK, nil
}

// load reads a file; on a mistake inside it, it prints the line and returns nil.
func (r *runner) load(name string) (*source, error) {
	data, err := r.env.ReadFile(name)
	if err != nil {
		return nil, fmt.Errorf("cannot read %s: %v", name, rootCause(err))
	}
	text := string(data)
	if strings.HasSuffix(name, ".pda") {
		pda, err := cfg.ParsePDA(text)
		if err != nil {
			var at *cfg.PDAError
			if errors.As(err, &at) {
				r.report(name, text, at.Line, 0, at.Msg)
				return nil, nil
			}
			return nil, err
		}
		return &source{name: name, pda: pda}, nil
	}
	parsed, err := grammar.Parse(name, text)
	if err == nil && parsed.Lexer == "tatu" {
		_, err = tatu.Bind(parsed)
	} else if err == nil && parsed.Lexer != "" && parsed.Lexer != "words" {
		err = &grammar.Issue{File: name, Message: fmt.Sprintf("unknown lexer %q; the lexers are tatu and words (the default)", parsed.Lexer)}
	}
	var issue *grammar.Issue
	if errors.As(err, &issue) {
		r.report(name, text, issue.Line, issue.Column, issue.Message)
		return nil, nil
	}
	if err != nil {
		return nil, err
	}
	return &source{name: name, parsed: parsed, grammar: cfg.FromParsed(parsed)}, nil
}

func rootCause(err error) error {
	for next := errors.Unwrap(err); next != nil; next = errors.Unwrap(err) {
		err = next
	}
	return err
}

// report prints file:line:column: error: message, then the line, with a caret under the column if any.
func (r *runner) report(name, text string, line, column int, message string) {
	place := name
	if line > 0 {
		place += fmt.Sprintf(":%d", line)
	}
	if column > 0 {
		place += fmt.Sprintf(":%d", column)
	}
	fmt.Fprintf(r.env.Stderr, "%s: %s %s\n", place, r.p.red("error:"), message)
	lines := strings.Split(text, "\n")
	if line == 0 || line > len(lines) {
		return
	}
	src := strings.ReplaceAll(strings.TrimRight(lines[line-1], "\r"), "\t", " ")
	fmt.Fprintf(r.env.Stderr, "  %s\n", src)
	if column > 0 {
		fmt.Fprintf(r.env.Stderr, "  %s%s\n", strings.Repeat(" ", column-1), r.p.red("^"))
	}
}

// tokenize reads a word with the lexer of the grammar.
func (s *source) tokenize(text string) ([]cfg.Symbol, error) {
	switch {
	case s.pda != nil:
		return s.pda.Tokenize(text)
	case s.parsed.Lexer != "tatu":
		return s.grammar.Tokenize(text)
	}
	binding, err := tatu.Bind(s.parsed)
	if err != nil {
		return nil, err
	}
	tokens, err := tatu.Tokens(s.parsed, binding, text)
	if err != nil {
		return nil, err
	}
	word := []cfg.Symbol{}
	for _, t := range tokens {
		if t.Term != s.parsed.End {
			word = append(word, cfg.FromSymbol(s.parsed, t.Term))
		}
	}
	return word, nil
}

func plural(n int, one, many string) string {
	if n == 1 {
		return "1 " + one
	}
	return strconv.Itoa(n) + " " + many
}

func symbolList[S fmt.Stringer](symbols []S) string {
	names := make([]string, len(symbols))
	for i, s := range symbols {
		names[i] = s.String()
	}
	if len(names) == 0 {
		return "none"
	}
	return strings.Join(names, " ")
}

func (r *runner) facts(rows [][2]string) {
	width := 0
	for _, row := range rows {
		width = max(width, utf8.RuneCountInString(row[0]))
	}
	for _, row := range rows {
		r.out("  %s%s  %s\n", r.p.cyan(row[0]), strings.Repeat(" ", width-utf8.RuneCountInString(row[0])), row[1])
	}
}

func (r *runner) infoGrammar(s *source) {
	g := s.grammar
	nullable, productive, reachable := g.Nullable(), g.Productive(), g.Reachable()
	var empty, useless []cfg.Symbol
	for _, nt := range g.Nonterminals() {
		if nullable[nt] {
			empty = append(empty, nt)
		}
		if !productive[nt] || !reachable[nt] {
			useless = append(useless, nt)
		}
	}
	recursion := "none"
	if left := cfg.LeftRecursions(g); len(left) > 0 {
		names := make([]string, len(left))
		for i, l := range left {
			names[i] = l.String()
		}
		recursion = strings.Join(names, "; ")
	}
	form := "yes"
	if err := cfg.CheckCNF(g); err != nil {
		form = "no: " + err.Error()
	}
	language := "infinite"
	if cfg.Finite(g) {
		language = "finite"
	}
	if nullable[g.Start] {
		language += ", with the empty word"
	} else {
		language += ", without the empty word"
	}
	r.out("%s: a grammar of %s\n", r.p.bold(s.name), plural(len(g.Productions), "production", "productions"))
	r.facts([][2]string{
		{"start symbol", g.Start.String()},
		{"non-terminals", symbolList(g.Nonterminals())},
		{"terminals", symbolList(g.Terminals())},
		{"derive ε", symbolList(empty)},
		{"useless", symbolList(useless)},
		{"left recursion", recursion},
		{"normal form", form},
		{"language", language},
	})
}

func (r *runner) infoPDA(s *source) {
	p := s.pda
	var accepting []string
	for q, ok := range p.Accept {
		if ok {
			accepting = append(accepting, p.States[q])
		}
	}
	how := "by " + p.Mode.String()
	if p.Mode == cfg.FinalState {
		how += ": " + strings.Join(accepting, " ")
	}
	choice := "yes"
	if a, b, ok := p.Choice(); ok {
		choice = fmt.Sprintf("no: it can choose between %s and %s", p.FormatMove(a), p.FormatMove(b))
	}
	r.out("%s: a pushdown automaton of %s and %s\n", r.p.bold(s.name), plural(len(p.States), "state", "states"), plural(len(p.Moves), "move", "moves"))
	r.facts([][2]string{
		{"states", strings.Join(p.States, " ")},
		{"starts in", p.States[p.Start] + " with " + p.Bottom + " on the stack"},
		{"accepts", how},
		{"reads", symbolList(p.Terminals())},
		{"stack symbols", strings.Join(p.StackSymbols(), " ")},
		{"deterministic", choice},
	})
}

func (s *source) asGrammar() *cfg.Grammar {
	if s.pda != nil {
		return s.pda.ToGrammar()
	}
	return s.grammar
}

func (o options) maxOr(n int) int {
	if o.max >= 0 {
		return o.max
	}
	return n
}

func (r *runner) words(s *source) {
	most := r.o.maxOr(6)
	words := cfg.Language(s.asGrammar(), most)
	for i := 0; i < len(words); {
		n, j := len(words[i]), i
		var line []string
		for ; j < len(words) && len(words[j]) == n; j++ {
			line = append(line, cfg.FormatWord(words[j]))
		}
		sep := "  "
		if strings.Contains(strings.Join(line, ""), " ") {
			sep = " · "
		}
		r.out("  %s  %s\n", r.p.cyan(fmt.Sprintf("%2d", n)), strings.Join(line, sep))
		i = j
	}
	r.out("%s of up to %s\n", plural(len(words), "word", "words"), plural(most, "terminal", "terminals"))
}

func (r *runner) ambiguous(s *source) int {
	most := r.o.maxOr(7)
	chart, words := cfg.Ambiguity(s.grammar, most)
	if chart == nil {
		r.out("%s no ambiguous word among the %s of up to %s; longer ones were not tried\n",
			r.p.green("✔"), plural(words, "word", "words"), plural(most, "terminal", "terminals"))
		return ExitOK
	}
	r.out("%s ambiguous: %s\n", r.p.red("✘"), r.describeTrees(chart))
	r.bothTrees(chart)
	return ExitNo
}

func (r *runner) describeTrees(chart *cfg.Chart) string {
	word := r.p.bold(cfg.FormatWord(chart.Word()))
	switch n := chart.Count(); {
	case n == nil:
		return word + " has infinitely many parse trees: a symbol derives itself"
	case n.IsInt64() && n.Int64() == 1:
		return word + " has one parse tree"
	default:
		return word + " has " + n.String() + " parse trees"
	}
}

func (r *runner) bothTrees(chart *cfg.Chart) {
	for i, t := range chart.Trees() {
		r.out("\n%s\n%s", r.p.cyan([]string{"one tree", "another"}[i]), indent(t.Draw()))
	}
}

func indent(text string) string {
	lines := strings.SplitAfter(text, "\n")
	return "  " + strings.TrimSuffix(strings.Join(lines, "  "), "  ")
}

func (r *runner) equiv(a, b *source) int {
	most := r.o.maxOr(7)
	if d := cfg.Compare(a.asGrammar(), b.asGrammar(), most); d != nil {
		name := a.name
		if !d.InFirst {
			name = b.name
		}
		r.out("%s different: only %s has %s\n", r.p.red("✘"), name, r.p.bold(cfg.FormatWord(d.Word)))
		return ExitNo
	}
	r.out("%s the same words of up to %s; longer ones were not compared\n", r.p.green("✔"), plural(most, "terminal", "terminals"))
	return ExitOK
}

// transformed prints a grammar so that the output is a grammar file; the steps of a trace are comments.
func (r *runner) transformed(from, to *cfg.Grammar, steps []cfg.Step, nothing string) {
	comment := func(format string, a ...any) { r.out("%s\n", r.p.dim("# "+fmt.Sprintf(format, a...))) }
	if len(steps) == 0 {
		comment("%s", nothing)
	} else if r.o.trace {
		before := from
		for _, s := range steps {
			comment("%s: %s", s.Name, s.Detail)
			r.changes(before, s.Grammar)
			r.out("\n")
			before = s.Grammar
		}
		comment("the result, %s:", plural(len(to.Productions), "production", "productions"))
	}
	r.out("%s", to.Format())
}

// changes lists the productions that a step took away and those it added.
func (r *runner) changes(before, after *cfg.Grammar) {
	set := func(g *cfg.Grammar) map[string]bool {
		out := map[string]bool{}
		for _, p := range g.Productions {
			out[p.String()] = true
		}
		return out
	}
	old, new := set(before), set(after)
	for _, p := range before.Productions {
		if !new[p.String()] {
			r.out("%s\n", r.p.red("#   - "+p.String()))
		}
	}
	for _, p := range after.Productions {
		if !old[p.String()] {
			r.out("%s\n", r.p.green("#   + "+p.String()))
		}
	}
}

// eachWord reads the words of the command line and those of --file, and says whether all were accepted.
func (r *runner) eachWord(s *source, texts []string, do func(word []cfg.Symbol) bool) (int, error) {
	var words [][]cfg.Symbol
	read := func(where, text string) error {
		word, err := s.tokenize(text)
		if err != nil {
			return fmt.Errorf("%s%v", where, err)
		}
		words = append(words, word)
		return nil
	}
	for _, text := range texts {
		if err := read("", text); err != nil {
			return 0, err
		}
	}
	for _, name := range r.o.files {
		data, err := r.env.ReadFile(name)
		if err != nil {
			return 0, fmt.Errorf("cannot read %s: %v", name, rootCause(err))
		}
		if err := read(name+": ", string(data)); err != nil {
			return 0, err
		}
	}
	status := ExitOK
	for i, word := range words {
		if i > 0 && !r.o.brief {
			r.out("\n")
		}
		if !do(word) {
			status = ExitNo
		}
	}
	return status, nil
}

// shown writes a word, or the beginning of a long one.
func shown(word []cfg.Symbol) string {
	if len(word) <= 16 {
		return cfg.FormatWord(word)
	}
	return fmt.Sprintf("%s … (%d terminals)", cfg.FormatWord(word[:12]), len(word))
}

func (r *runner) verdict(v cfg.Verdict) string {
	if v == cfg.Accepted {
		return r.p.green("✔ accepted")
	}
	return r.p.red("✘ rejected")
}

func verdictOf(ok bool) cfg.Verdict {
	if ok {
		return cfg.Accepted
	}
	return cfg.Rejected
}

// widestTable is the longest word whose table is printed.
const widestTable = 12

func (r *runner) cyk(s *source) func(word []cfg.Symbol) bool {
	cnf, _ := cfg.ToCNF(s.grammar)
	cyk, err := cfg.NewCYK(cnf)
	if err != nil {
		panic(err)
	}
	return func(word []cfg.Symbol) bool {
		t := cyk.Run(word)
		r.out("  %s  %s\n", shown(word), r.verdict(verdictOf(t.Accepted())))
		if r.o.brief {
			return t.Accepted()
		}
		switch n := len(word); {
		case n == 0 && t.Accepted():
			r.out("\nThe empty word has no table: the normal form has %s → ε.\n", cnf.Start)
		case n == 0:
			r.out("\nThe empty word has no table: the normal form has no %s → ε.\n", cnf.Start)
		case n > widestTable:
			r.out("\nThe table of a word of more than %d terminals is too wide to print.\n", widestTable)
		default:
			r.out("\n%s", r.cykTable(t))
			has := "has"
			if !t.Accepted() {
				has = "does not have"
			}
			r.out("\n  The cell of the whole word %s the start symbol, %s.\n", has, cnf.Start)
		}
		if t.Accepted() && len(word) > 0 && len(word) <= widestTable {
			r.out("\n%s", indent(t.Tree().Draw()))
		}
		return t.Accepted()
	}
}

func (r *runner) cykTable(t *cfg.Table) string {
	n := len(t.Word)
	gr := grid{header: []string{"length"}}
	for _, s := range t.Word {
		gr.header = append(gr.header, s.Name)
	}
	for length := 1; length <= n; length++ {
		row := []string{strconv.Itoa(length)}
		for i := 0; i+length <= n; i++ {
			cell := t.Cell(i, length)
			if len(cell) == 0 {
				row = append(row, "·")
			} else {
				row = append(row, symbolList(cell))
			}
		}
		gr.rows = append(gr.rows, row)
	}
	gr.colour = func(row, col int, text string) string {
		switch {
		case row < 0 || col == 0:
			return r.p.bold(text)
		case row == n-1 && t.Accepted():
			return r.p.green(text)
		case row == n-1:
			return r.p.red(text)
		case text == "·":
			return r.p.dim(text)
		}
		return text
	}
	return gr.String()
}

func (r *runner) tree(s *source, word []cfg.Symbol) bool {
	chart := cfg.NewChart(s.grammar, word)
	if !chart.Accepted() {
		r.out("  %s  %s\n", shown(word), r.verdict(cfg.Rejected))
		return false
	}
	trees := chart.Trees()
	if r.o.dot {
		r.out("%s", trees[0].Dot())
		return true
	}
	r.out("%s\n", r.describeTrees(chart))
	if len(trees) == 1 {
		r.out("\n%s", indent(trees[0].Draw()))
	} else {
		r.bothTrees(chart)
	}
	if r.o.derivation {
		r.out("\n%s\n", r.p.cyan("leftmost derivation"))
		for i, form := range trees[0].Leftmost() {
			arrow := "⇒"
			if i == 0 {
				arrow = " "
			}
			r.out("  %s %s\n", r.p.dim(arrow), cfg.FormatSymbols(form))
		}
	}
	return true
}

func (r *runner) run(s *source, texts []string) (int, error) {
	mode := s.pda.Mode
	if r.o.mode != "" {
		var err error
		if mode, err = cfg.ParseMode(r.o.mode); err != nil {
			return 0, err
		}
	}
	width := 0
	for _, text := range texts {
		if word, err := s.pda.Tokenize(text); err == nil {
			width = max(width, utf8.RuneCountInString(shown(word)))
		}
	}
	r.o.brief = true // one line per word
	return r.eachWord(s, texts, func(word []cfg.Symbol) bool {
		result, byGrammar := s.pda.Decide(word, mode, r.o.limit)
		why := ""
		switch {
		case byGrammar:
			why = fmt.Sprintf("  by its grammar: the search passed %d configurations", r.o.limit)
		case result.Verdict == cfg.Rejected:
			why = fmt.Sprintf("  after %s; read at most %d of %s",
				plural(result.Visited, "configuration", "configurations"), result.Read, plural(len(word), "terminal", "terminals"))
		case r.o.trace:
			why = fmt.Sprintf("  in %s", plural(len(result.Path)-1, "move", "moves"))
		}
		name := shown(word)
		r.out("  %s%s  %s%s\n", name, strings.Repeat(" ", max(width-utf8.RuneCountInString(name), 0)), r.verdict(result.Verdict), r.p.dim(why))
		if r.o.trace && result.Path != nil {
			r.path(s.pda, word, result.Path)
		}
		return result.Verdict == cfg.Accepted
	})
}

func (r *runner) path(p *cfg.PDA, word []cfg.Symbol, path []cfg.Config) {
	gr := grid{header: []string{"state", "still to read", "stack", "move"}}
	for _, c := range path {
		move := ""
		if c.Via != nil {
			move = p.FormatMove(*c.Via)
		}
		gr.rows = append(gr.rows, []string{p.States[c.State], cfg.FormatWord(word[c.Read:]), cfg.FormatStack(c.Stack), move})
	}
	gr.colour = func(row, col int, text string) string {
		switch {
		case row < 0:
			return r.p.bold(text)
		case col == 3:
			return r.p.dim(text)
		}
		return text
	}
	for _, line := range strings.SplitAfter(strings.TrimSuffix(gr.String(), "\n"), "\n") {
		r.out("    %s", line)
	}
	r.out("\n")
}
