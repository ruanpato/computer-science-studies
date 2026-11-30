// Package cli is the command-line interface of the automata toolkit, fa.
package cli

import (
	"errors"
	"fmt"
	"io"
	"os"
	"slices"
	"strings"

	"github.com/ruanpato/computer-science-studies/theory-of-computation/automata"
)

// Env is what a run of fa reads from and writes to.
type Env struct {
	Stdout   io.Writer
	Stderr   io.Writer
	ReadFile func(name string) ([]byte, error)
	Color    bool // colours are wanted; --no-color and NO_COLOR still turn them off
	Getenv   func(string) string
}

// Exit statuses.
const (
	ExitOK        = 0
	ExitDifferent = 1 // equiv: the automata differ
	ExitError     = 2
)

const usage = `fa, a toolkit for finite automata

Usage: fa <command> [options] <automaton>...

An <automaton> is a file in the text format (see examples/) or re:EXPR, the ε-NFA that Thompson's
construction builds from the regular expression EXPR.

Run words
  run FILE WORD...         accept or reject each word ("" is the empty word); --trace shows each step
  info FILE                kind, size and transition table

Convert
  determinize FILE         subset construction, from an NFA or ε-NFA to a DFA; --trace lists each step
  minimize FILE            minimal DFA by partition refinement; --trace lists the rounds,
                           --complete keeps the dead state
  regex EXPR               Thompson's ε-NFA for EXPR; --to dfa or --to min goes further
  toregex FILE             a regular expression for the language, by state elimination

Combine
  union A B...             ε-NFA for the words of any of them
  concat A B               ε-NFA for a word of A followed by a word of B
  star A                   ε-NFA for zero or more words of A
  complement A             DFA for the words over the alphabet that A rejects
  intersect A B            DFA for the words both accept (product construction)
  difference A B           DFA for the words A accepts and B rejects
  equiv A B                same language? if not, a shortest word that tells them apart (exit status 1)

Show
  dot FILE                 Graphviz drawing; render with: dot -Tsvg
  demo                     a scripted tour of every command, without input
  help                     this text

Options
  --table                  print an automaton as a transition table instead of the text format
  --dot                    print an automaton in the DOT language of Graphviz
  --rename                 name the states q0, q1, ... in order
  --alphabet SYMBOLS       alphabet for re:, regex and complement, written as one string, e.g. abc
  --no-color               no colours (the NO_COLOR variable does the same)
`

type options struct {
	trace, table, dot, rename, complete, noColor bool
	alphabet                                     []rune
	hasAlphabet                                  bool
	to                                           string
	args                                         []string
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
		switch a {
		case "--":
			o.args = append(o.args, args[i+1:]...)
			return o, nil
		case "--trace":
			o.trace = true
		case "--table":
			o.table = true
		case "--dot":
			o.dot = true
		case "--rename":
			o.rename = true
		case "--complete":
			o.complete = true
		case "--no-color":
			o.noColor = true
		case "--alphabet":
			v, err := value()
			if err != nil {
				return o, err
			}
			o.alphabet, o.hasAlphabet = []rune(v), true
		case "--to":
			v, err := value()
			if err != nil {
				return o, err
			}
			if v != "enfa" && v != "dfa" && v != "min" {
				return o, fmt.Errorf("--to takes enfa, dfa or min, not %q", v)
			}
			o.to = v
		default:
			if strings.HasPrefix(a, "--") {
				return o, fmt.Errorf("unknown option %s", a)
			}
			o.args = append(o.args, a)
		}
	}
	return o, nil
}

// Main runs fa with the arguments after the program name and returns the exit status.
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
	command := args[0]
	o, err := parseOptions(args[1:])
	if err != nil {
		fmt.Fprintf(env.Stderr, "fa: %v. Run fa help for the options.\n", err)
		return ExitError
	}
	r := &runner{env: env, o: o, s: style{on: env.Color && !o.noColor && env.Getenv("NO_COLOR") == ""}}
	status, err := r.dispatch(command)
	if err != nil {
		fmt.Fprintf(env.Stderr, "%s %v\n", r.s.red("fa:"), err)
		return ExitError
	}
	return status
}

type runner struct {
	env Env
	o   options
	s   style
}

func (r *runner) out(format string, args ...any) { fmt.Fprintf(r.env.Stdout, format, args...) }

func (r *runner) need(min, max int, what string) error {
	n := len(r.o.args)
	if n < min || max >= 0 && n > max {
		return fmt.Errorf("this command takes %s; run fa help", what)
	}
	return nil
}

func (r *runner) dispatch(command string) (int, error) {
	switch command {
	case "help", "-h", "--help":
		r.out("%s", usage)
		return ExitOK, nil
	case "demo":
		return Demo(r.env, r.s.on), nil
	case "run":
		return r.run()
	case "info":
		if err := r.need(1, 1, "one automaton"); err != nil {
			return ExitError, err
		}
		n, kind, err := r.load(r.o.args[0])
		if err != nil {
			return ExitError, err
		}
		r.out("%s", r.info(n, kind))
		return ExitOK, nil
	case "determinize", "determinise":
		return r.determinize()
	case "minimize", "minimise":
		return r.minimize()
	case "regex":
		if err := r.need(1, 1, "one expression, quoted"); err != nil {
			return ExitError, err
		}
		n, err := r.regex(r.o.args[0])
		if err != nil {
			return ExitError, err
		}
		switch r.o.to {
		case "dfa":
			r.printDFA(automata.Determinize(n))
		case "min":
			r.printDFA(automata.Minimize(automata.Determinize(n)))
		default:
			r.printNFA(n)
		}
		return ExitOK, nil
	case "toregex":
		if err := r.need(1, 1, "one automaton"); err != nil {
			return ExitError, err
		}
		d, err := r.loadDFA(r.o.args[0])
		if err != nil {
			return ExitError, err
		}
		r.out("%s\n", automata.ToRegex(automata.Minimize(d)))
		return ExitOK, nil
	case "union", "concat", "star":
		return r.closure(command)
	case "complement", "intersect", "difference":
		return r.product(command)
	case "equiv":
		return r.equiv()
	case "dot":
		if err := r.need(1, 1, "one automaton"); err != nil {
			return ExitError, err
		}
		n, _, err := r.load(r.o.args[0])
		if err != nil {
			return ExitError, err
		}
		r.out("%s", n.Dot(title(r.o.args[0])))
		return ExitOK, nil
	}
	return ExitError, fmt.Errorf("unknown command %q; run fa help for the list", command)
}

// load reads a file, or builds re:EXPR.
func (r *runner) load(arg string) (*automata.NFA, automata.Kind, error) {
	if expr, ok := strings.CutPrefix(arg, "re:"); ok {
		n, err := r.regex(expr)
		return n, automata.KindENFA, err
	}
	data, err := r.env.ReadFile(arg)
	if err != nil {
		if errors.Is(err, os.ErrNotExist) {
			return nil, 0, fmt.Errorf("%s does not exist: give a path to an automaton file, or re:EXPR", arg)
		}
		return nil, 0, err
	}
	n, kind, err := automata.Parse(string(data))
	if err != nil {
		return nil, 0, fmt.Errorf("%s, %v", arg, err)
	}
	return n, kind, nil
}

// loadDFA reads an automaton and determinises it when it is not a DFA.
func (r *runner) loadDFA(arg string) (*automata.DFA, error) {
	n, _, err := r.load(arg)
	if err != nil {
		return nil, err
	}
	if d, err := n.ToDFA(); err == nil {
		return d, nil
	}
	return automata.Determinize(n), nil
}

func (r *runner) regex(expr string) (*automata.NFA, error) {
	re, err := automata.ParseRegex(expr)
	if err != nil {
		return nil, fmt.Errorf("in the expression %q, %v", expr, err)
	}
	return automata.Thompson(re, r.o.alphabet), nil
}

func (r *runner) run() (int, error) {
	if err := r.need(1, -1, "an automaton and words"); err != nil {
		return ExitError, err
	}
	n, _, err := r.load(r.o.args[0])
	if err != nil {
		return ExitError, err
	}
	words := r.o.args[1:]
	width := 0
	for _, w := range words {
		width = max(width, len([]rune(showWord(w))))
	}
	for _, w := range words {
		shown := showWord(w)
		pad := strings.Repeat(" ", width-len([]rune(shown)))
		verdict := r.s.green("✔ accepted")
		if !n.Accepts(w) {
			verdict = r.s.red("✘ rejected")
		}
		r.out("  %s%s  %s\n", r.s.bold(shown), pad, verdict)
		if r.o.trace {
			r.trace(n, w)
		}
	}
	return ExitOK, nil
}

func (r *runner) trace(n *automata.NFA, word string) {
	steps := n.Trace(word)
	for i, step := range steps {
		read := "start"
		if i > 0 {
			read = "read " + automata.FormatSymbol(step.Symbol)
		}
		states := r.s.cyan(n.SetName(step.States))
		if len(step.States) == 0 {
			states = r.s.red("{} no move: the word is rejected")
		}
		r.out("      %-8s %s\n", read, states)
	}
	if len(steps) <= len([]rune(word)) {
		r.out("      %s\n", r.s.dim("(the rest of the word is not read)"))
	}
}

func (r *runner) determinize() (int, error) {
	if err := r.need(1, 1, "one automaton"); err != nil {
		return ExitError, err
	}
	n, _, err := r.load(r.o.args[0])
	if err != nil {
		return ExitError, err
	}
	d, steps := automata.DeterminizeTrace(n)
	if r.o.trace {
		start := n.EpsilonClosure([]int{n.Start})
		r.out("%s ε-closure({%s}) = %s\n", r.s.bold("start:"), n.Names[n.Start], n.SetName(start))
		t := table{header: []string{"DFA state", "symbol", "move", "ε-closure", ""}}
		for _, st := range steps {
			mark := ""
			if st.New {
				mark = "new"
			}
			t.rows = append(t.rows, []string{n.SetName(st.From), automata.FormatSymbol(st.Symbol),
				n.SetName(st.Move), n.SetName(st.To), mark})
		}
		t.paint = func(row, col int, text string) string {
			if row >= 0 && col == 4 {
				return r.s.yellow(text)
			}
			return text
		}
		r.out("%s\n", t)
	}
	r.printDFA(d)
	return ExitOK, nil
}

func (r *runner) minimize() (int, error) {
	if err := r.need(1, 1, "one automaton"); err != nil {
		return ExitError, err
	}
	d, err := r.loadDFA(r.o.args[0])
	if err != nil {
		return ExitError, err
	}
	var m *automata.DFA
	if r.o.complete {
		m = automata.MinimizeComplete(d)
	} else {
		var ref automata.Refinement
		m, ref = automata.MinimizeTrace(d)
		if r.o.trace {
			c := ref.Automaton
			for i, round := range ref.Rounds {
				blocks := make([]string, len(round))
				for b, members := range round {
					names := make([]string, len(members))
					for j, q := range members {
						names[j] = c.Names[q]
					}
					blocks[b] = "{" + strings.Join(names, ",") + "}"
				}
				r.out("%s %s\n", r.s.bold(fmt.Sprintf("round %d:", i)), strings.Join(blocks, " "))
			}
			r.out("%s\n\n", r.s.dim("no block splits any further: each block is one state of the minimal DFA"))
		}
	}
	r.printDFA(m)
	return ExitOK, nil
}

func (r *runner) closure(command string) (int, error) {
	var out *automata.NFA
	var autos []*automata.NFA
	switch command {
	case "union":
		if err := r.need(2, -1, "two automata or more"); err != nil {
			return ExitError, err
		}
	case "concat":
		if err := r.need(2, 2, "two automata"); err != nil {
			return ExitError, err
		}
	case "star":
		if err := r.need(1, 1, "one automaton"); err != nil {
			return ExitError, err
		}
	}
	for _, a := range r.o.args {
		n, _, err := r.load(a)
		if err != nil {
			return ExitError, err
		}
		autos = append(autos, n)
	}
	switch command {
	case "union":
		out = automata.Union(autos...)
	case "concat":
		out = automata.Concat(autos[0], autos[1])
	case "star":
		out = automata.Star(autos[0])
	}
	r.printNFA(out)
	return ExitOK, nil
}

func (r *runner) product(command string) (int, error) {
	if command == "complement" {
		if err := r.need(1, 1, "one automaton"); err != nil {
			return ExitError, err
		}
	} else if err := r.need(2, 2, "two automata"); err != nil {
		return ExitError, err
	}
	var ds []*automata.DFA
	for _, a := range r.o.args {
		d, err := r.loadDFA(a)
		if err != nil {
			return ExitError, err
		}
		ds = append(ds, d)
	}
	switch command {
	case "complement":
		r.printDFA(automata.Complement(ds[0], r.o.alphabet))
	case "intersect":
		r.printDFA(automata.Intersect(ds[0], ds[1]))
	case "difference":
		r.printDFA(automata.Difference(ds[0], ds[1]))
	}
	return ExitOK, nil
}

func (r *runner) equiv() (int, error) {
	if err := r.need(2, 2, "two automata"); err != nil {
		return ExitError, err
	}
	a, err := r.loadDFA(r.o.args[0])
	if err != nil {
		return ExitError, err
	}
	b, err := r.loadDFA(r.o.args[1])
	if err != nil {
		return ExitError, err
	}
	same, word := automata.Equivalent(a, b)
	if same {
		r.out("%s both accept the same words\n", r.s.green("✔ equivalent:"))
		return ExitOK, nil
	}
	who := r.o.args[0]
	if !a.Accepts(word) {
		who = r.o.args[1]
	}
	r.out("%s %s is accepted by %s only\n", r.s.red("✘ different:"), r.s.bold(showWord(word)), who)
	return ExitDifferent, nil
}

func (r *runner) printDFA(d *automata.DFA) {
	if r.o.rename {
		d.Rename("q")
	}
	r.printNFA(d.ToNFA())
}

func (r *runner) printNFA(n *automata.NFA) {
	if r.o.rename {
		for q := range n.Names {
			n.Names[q] = fmt.Sprintf("q%d", q)
		}
	}
	switch {
	case r.o.dot:
		r.out("%s", n.Dot("automaton"))
	case r.o.table:
		r.out("%s", r.info(n, n.Kind()))
	default:
		r.out("%s", n.Format())
	}
}

// info is a summary line and the transition table: → marks the start and * the accepting states.
func (r *runner) info(n *automata.NFA, kind automata.Kind) string {
	accepting := 0
	for _, a := range n.Accept {
		if a {
			accepting++
		}
	}
	symbols := make([]string, len(n.Alphabet))
	for i, s := range n.Alphabet {
		symbols[i] = automata.FormatSymbol(s)
	}
	var b strings.Builder
	fmt.Fprintf(&b, "%s · %d states, %d accepting · alphabet {%s}\n\n", r.s.bold(kind.String()), n.NumStates(),
		accepting, strings.Join(symbols, ", "))
	columns := slices.Clone(n.Alphabet)
	hasEpsilon := slices.ContainsFunc(n.Delta, func(m map[rune][]int) bool { return len(m[automata.Epsilon]) > 0 })
	if hasEpsilon {
		columns = append([]rune{automata.Epsilon}, columns...)
	}
	t := table{header: []string{"state"}}
	for _, c := range columns {
		t.header = append(t.header, automata.FormatSymbol(c))
	}
	deterministic := n.Kind() == automata.KindDFA
	for q, name := range n.Names {
		mark := " "
		if q == n.Start {
			mark = "→"
		}
		if n.Accept[q] {
			mark += "*"
		} else {
			mark += " "
		}
		if n.Tags[q] != automata.NoTag {
			name = fmt.Sprintf("%s [%d]", name, n.Tags[q])
		}
		row := []string{mark + " " + name}
		for _, c := range columns {
			targets := n.Delta[q][c]
			switch {
			case len(targets) == 0:
				row = append(row, "·")
			case deterministic:
				row = append(row, n.Names[targets[0]])
			default:
				row = append(row, n.SetName(targets))
			}
		}
		t.rows = append(t.rows, row)
	}
	t.paint = func(row, col int, text string) string {
		switch {
		case row < 0:
			return r.s.bold(text)
		case col == 0 && n.Accept[row]:
			return r.s.green(text)
		case text == "·":
			return r.s.dim(text)
		}
		return text
	}
	b.WriteString(t.String())
	return b.String()
}

func showWord(w string) string {
	if w == "" {
		return "ε"
	}
	return w
}

func title(arg string) string {
	name := arg[strings.LastIndexAny(arg, `/\`)+1:]
	return strings.TrimSuffix(name, ".fa")
}
