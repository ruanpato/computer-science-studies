// Package cli is the command-line interface of the semantic analysis, sema.
package cli

import (
	"errors"
	"fmt"
	"io"
	"os"
	"strconv"
	"strings"

	"github.com/ruanpato/computer-science-studies/compilers/front-end/grammar"
	"github.com/ruanpato/computer-science-studies/compilers/front-end/parser"
	"github.com/ruanpato/computer-science-studies/compilers/front-end/tatu"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/annotated"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/interp"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/sema"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/symtab"
)

// Env is what a run of sema reads from and writes to.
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
	ExitRejected = 1 // a program has errors, or its run stopped with a runtime error
	ExitError    = 2
)

const usage = `sema, the semantic analysis of Tatu: attributes, the symbol table, type checking and the
annotated syntax tree

Usage: sema <command> [options] [FILE...]

Analyse a program (FILE is a Tatu program; --text TEXT reads one from the command line)
  check FILE...      the semantic errors of each program, or a summary (exit status 1 on errors)
  tree FILE          the annotated syntax tree, with the attributes of each node
    --positions      the line and column of each node
    --cst            the parse tree instead, with the inherited (↓) and synthesized (↑) attributes
  symbols FILE       the symbol table: each scope, with its symbols, their kinds, types and slots
  trace FILE         the evaluation node by node: inherited attributes going down, synthesized up
    --copies         the nodes whose rules only copy attributes, too
  dot FILE           the annotated syntax tree for Graphviz; render with: dot -Tsvg
  run FILE           run main by walking the annotated tree, and print what it prints

Look at the translation scheme
  attributes         the attributes of each grammar symbol, inherited or synthesized
  scheme [WHICH]     the semantic rules of each production, placed as a translation scheme; WHICH
                     is a production number or a non-terminal, such as 16 or stmt
    --inline         the actions written inside the bodies, in braces
  deps N             the dependency graph of the attributes of production N, and an order of evaluation
    --dot            for Graphviz instead

  demo               a scripted tour of every command, without input
  help               this text

Options
  --no-color         no colours (the NO_COLOR variable does the same)

Exit status: 0 when all is well, 1 when a program has errors, 2 for a mistake on the command line.
`

type options struct {
	text                                            string
	hasText                                         bool
	positions, cst, copies, inline, dot, plainColor bool
	args                                            []string
}

func parseOptions(args []string) (options, error) {
	var o options
	for i := 0; i < len(args); i++ {
		a := args[i]
		switch a {
		case "--":
			o.args = append(o.args, args[i+1:]...)
			return o, nil
		case "--text":
			if i+1 >= len(args) {
				return o, errors.New("--text needs a value")
			}
			i++
			o.text, o.hasText = args[i], true
		case "--positions":
			o.positions = true
		case "--cst":
			o.cst = true
		case "--copies":
			o.copies = true
		case "--inline":
			o.inline = true
		case "--dot":
			o.dot = true
		case "--no-color":
			o.plainColor = true
		default:
			if strings.HasPrefix(a, "-") && a != "-" {
				return o, fmt.Errorf("unknown option %s", a)
			}
			o.args = append(o.args, a)
		}
	}
	return o, nil
}

// Main runs sema with the arguments after the program name and returns the exit status.
func Main(args []string, env Env) int {
	if env.Getenv == nil {
		env.Getenv = os.Getenv
	}
	if env.ReadFile == nil {
		env.ReadFile = os.ReadFile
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
		fmt.Fprintf(env.Stderr, "sema: %v. Run sema help for the options.\n", err)
		return ExitError
	}
	r := &runner{env: env, o: o, p: paint(env.Color && !o.plainColor && env.Getenv("NO_COLOR") == "")}
	status, err := r.dispatch(args[0])
	if err != nil {
		fmt.Fprintf(env.Stderr, "%s %v\n", r.p.red("sema:"), err)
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
		return nil, fmt.Errorf("%s needs a program: a file, as in sema %s examples/winter.tatu, or --text TEXT", command, command)
	case len(in) > 1 && !many:
		return nil, fmt.Errorf("%s takes one program; check takes several", command)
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
	case "attributes":
		r.attributes()
		return ExitOK, nil
	case "scheme":
		return r.scheme()
	case "deps":
		return r.deps()
	case "check", "tree", "symbols", "trace", "dot", "run":
	default:
		return ExitError, fmt.Errorf("unknown command %q; run sema help for the commands", command)
	}
	in, err := r.inputs(command, command == "check")
	if err != nil {
		return ExitError, err
	}
	if command == "check" {
		status := ExitOK
		for _, i := range in {
			if r.check(i) != ExitOK {
				status = ExitRejected
			}
		}
		return status, nil
	}
	i := in[0]
	opt := sema.Options{Copies: r.o.copies}
	if command == "trace" {
		opt.Trace = r.traceLine
	}
	res, err := sema.Analyse(i.src, opt)
	if res == nil {
		r.frontEndError(i, err)
		return ExitRejected, nil
	}
	switch command {
	case "tree":
		if r.o.cst {
			r.out("%s", r.parseTree(res))
		} else {
			r.out("%s", r.colourTree(annotated.Draw(res.Tree, r.o.positions)))
		}
	case "symbols":
		r.symbols(res.Table)
	case "dot":
		r.out("%s", annotated.Dot(res.Tree, i.name))
	case "run":
		if len(res.Errors) > 0 {
			return r.semanticErrors(i, res.Errors), nil
		}
		return r.run(res), nil
	}
	if len(res.Errors) > 0 {
		r.out("\n")
		return r.semanticErrors(i, res.Errors), nil
	}
	return ExitOK, nil
}

// check prints the errors of one program, or a line that sums it up.
func (r *runner) check(i input) int {
	res, err := sema.Analyse(i.src, sema.Options{})
	if res == nil {
		r.frontEndError(i, err)
		return ExitRejected
	}
	if len(res.Errors) > 0 {
		return r.semanticErrors(i, res.Errors)
	}
	count := map[symtab.Kind]int{}
	for _, s := range res.Table.Symbols {
		count[s.Kind]++
	}
	r.out("%s %s: %s, %s, %s and %s; no semantic errors\n", r.p.green("✔"), i.name,
		plural(count[symtab.Function], "function", "functions"),
		plural(count[symtab.Global], "global", "globals"),
		plural(count[symtab.Param], "parameter", "parameters"),
		plural(count[symtab.Local], "local", "locals"))
	return ExitOK
}

func plural(n int, one, many string) string {
	if n == 1 {
		return "1 " + one
	}
	return strconv.Itoa(n) + " " + many
}

// report prints file:line:column: label message, then the line of the program with a caret under the
// column.
func (r *runner) report(name, text string, pos parser.Pos, label, message string) {
	r.out("%s:%s: %s %s\n", name, pos, label, message)
	lines := strings.Split(text, "\n")
	if pos.Line < 1 || pos.Line > len(lines) {
		return
	}
	src := strings.ReplaceAll(strings.TrimRight(lines[pos.Line-1], "\r"), "\t", " ")
	r.out("  %s\n  %s%s\n", src, strings.Repeat(" ", max(pos.Column-1, 0)), r.p.red("^"))
}

func (r *runner) semanticErrors(i input, errs sema.Errors) int {
	for _, e := range errs {
		r.report(i.name, i.src, e.Pos, r.p.red("semantic error:"), e.Message)
	}
	r.out("%s %s: %s\n", r.p.red("✘"), i.name, plural(len(errs), "semantic error", "semantic errors"))
	return ExitRejected
}

func (r *runner) frontEndError(i input, err error) {
	var lex tatu.LexicalErrors
	var syn *parser.SyntaxError
	switch {
	case errors.As(err, &lex):
		for _, e := range lex {
			pos := parser.Pos{Offset: e.Pos.Offset, Line: e.Pos.Line, Column: e.Pos.Column}
			r.report(i.name, i.src, pos, r.p.red("lexical error:"), e.Message())
		}
		r.out("%s %s: %s; the semantic analysis needs a program that parses\n", r.p.red("✘"), i.name,
			plural(len(lex), "lexical error", "lexical errors"))
	case errors.As(err, &syn):
		r.report(i.name, i.src, syn.Found.Pos, r.p.red("syntax error:"), syn.Message())
		r.out("%s %s: a syntax error; the semantic analysis needs a program that parses\n", r.p.red("✘"), i.name)
	default:
		r.out("%s %s: %v\n", r.p.red("✘"), i.name, err)
	}
}

// colourTree colours the kind of each node and dims the positions.
func (r *runner) colourTree(tree string) string {
	if !r.p {
		return tree
	}
	var b strings.Builder
	for line := range strings.Lines(tree) {
		line = strings.TrimSuffix(line, "\n")
		at := len(line)
		if i := strings.LastIndex(line, "  @"); i >= 0 {
			at = i
		}
		body, pos := line[:at], line[at:]
		start := strings.IndexFunc(body, func(c rune) bool { return c >= 'A' && c <= 'Z' })
		if start < 0 {
			b.WriteString(line + "\n")
			continue
		}
		end := start + strings.IndexByte(body[start:]+" ", ' ')
		b.WriteString(body[:start] + r.p.cyan(body[start:end]) + body[end:] + r.p.dim(pos) + "\n")
	}
	return b.String()
}

// parseTree draws the parse tree with the attributes of each node: ↓ the inherited ones, ↑ the
// synthesized ones. This is the annotated parse tree of the textbooks.
func (r *runner) parseTree(res *sema.Result) string {
	g := res.Front.Grammar
	return parser.DrawTree(res.Front.Tree, func(n *parser.Node) string {
		label := parser.NodeLabel(g, n)
		if n.Leaf() {
			return label
		}
		label = r.p.cyan(label)
		inh, syn := res.Attributes(n)
		if len(inh) > 0 {
			label += "  " + r.p.yellow("↓") + " " + strings.Join(inh, " ")
		}
		if len(syn) > 0 {
			label += "  " + r.p.green("↑") + " " + strings.Join(syn, " ")
		}
		return label
	})
}

func (r *runner) traceLine(ev sema.Event) {
	indent := strings.Repeat("  ", ev.Depth)
	if ev.Note != "" {
		r.out("%s%s\n", indent, r.p.yellow(ev.Note))
		return
	}
	g := tatu.Grammar()
	head := fmt.Sprintf("%d %s", ev.Production, g.FormatProduction(ev.Production))
	if ev.Enter {
		attrs := ""
		if len(ev.Attrs) > 0 {
			attrs = "  " + r.p.yellow("↓") + " " + strings.Join(ev.Attrs, " ")
		}
		r.out("%s→ %s%s\n", indent, r.p.cyan(head), attrs)
		return
	}
	r.out("%s← %s  %s %s\n", indent, r.p.dim(head), r.p.green("↑"), strings.Join(ev.Attrs, " "))
}

func (r *runner) symbols(t *symtab.Table) {
	g := grid{header: []string{"scope", "name", "kind", "type", "slot", "declared"}}
	var walk func(s *symtab.Scope)
	walk = func(s *symtab.Scope) {
		scope := strings.Repeat("  ", s.Depth) + s.String()
		for _, sym := range s.Symbols {
			typ, slot, at := sym.TypeString(), strconv.Itoa(sym.Slot), sym.Pos.String()
			switch sym.Kind {
			case symtab.Global:
				typ += " = " + annotated.ValueString(sym.Type, sym.Value)
			case symtab.Builtin:
				slot, at = "—", "—"
			}
			g.rows = append(g.rows, []string{scope, sym.Name, sym.Kind.String(), typ, slot, at})
			scope = ""
		}
		for _, c := range s.Children {
			walk(c)
		}
	}
	walk(t.Program)
	g.colour = func(row, col int, text string) string {
		if row < 0 {
			return r.p.bold(text)
		}
		if col == 0 {
			return r.p.cyan(text)
		}
		return text
	}
	r.out("%s", g)
	var frames []string
	for _, s := range t.Program.Symbols {
		if s.Kind == symtab.Function {
			frames = append(frames, fmt.Sprintf("%s %d+%d", s.Name, len(s.Params), len(s.Locals)))
		}
	}
	r.out("\nparameters+locals of each function: %s\n", strings.Join(frames, ", "))
}

func (r *runner) run(res *sema.Result) int {
	out, err := interp.Run(res.Tree, r.env.Stdout, interp.Options{})
	if err != nil {
		r.out("%s %v\n", r.p.red("✘"), err)
		return ExitRejected
	}
	if out.HasInt {
		fmt.Fprintf(r.env.Stderr, "%s\n", r.p.dim(fmt.Sprintf("main returned %d after %d steps", out.Value, out.Steps)))
	}
	return ExitOK
}

func (r *runner) attributes() {
	g := tatu.Grammar()
	var order []string
	for _, s := range g.Nonterminals() {
		order = append(order, g.Bare(s))
	}
	order = append(order, "IDENT", "NUMBER")
	signature := func(sym string) string {
		var parts []string
		for _, a := range sema.AttributesOf(sym) {
			parts = append(parts, a.Name+strconv.FormatBool(a.Inherited)+a.Meaning)
		}
		return strings.Join(parts, "|")
	}
	var groups [][]string
	for _, sym := range order {
		if len(sema.AttributesOf(sym)) == 0 {
			continue
		}
		if n := len(groups); n > 0 && signature(groups[n-1][0]) == signature(sym) {
			groups[n-1] = append(groups[n-1], sym)
			continue
		}
		groups = append(groups, []string{sym})
	}
	gr := grid{header: []string{"symbol", "attribute", "kind", "meaning"}}
	for _, group := range groups {
		var names []string
		for i := 0; i < len(group); i += 4 {
			chunk := strings.Join(group[i:min(i+4, len(group))], ", ")
			if i+4 < len(group) {
				chunk += ","
			}
			names = append(names, chunk)
		}
		for j, a := range sema.AttributesOf(group[0]) {
			name := ""
			if j < len(names) {
				name = names[j]
			}
			kind := "synthesized"
			if a.Inherited {
				kind = "inherited"
			}
			gr.rows = append(gr.rows, []string{name, a.Name, kind, a.Meaning})
		}
	}
	gr.colour = func(row, col int, text string) string {
		switch {
		case row < 0:
			return r.p.bold(text)
		case col == 0:
			return r.p.cyan(text)
		case col == 2 && text == "inherited":
			return r.p.yellow(text)
		case col == 2:
			return r.p.green(text)
		}
		return text
	}
	r.out("%s", gr)
	r.out("\nInherited attributes go down the parse tree, from a node to its children; synthesized ones go up.\n")
}

// production writes a production with the subscripts of its rules: sum → sum₁ "+" product.
func production(g *grammar.Grammar, p int) string {
	occ := sema.Occurrences(g, p)
	body := strings.Join(occ[1:], " ")
	if len(occ) == 1 {
		body = "ε"
	}
	return occ[0] + " → " + body
}

func (r *runner) scheme() (int, error) {
	g := tatu.Grammar()
	rules := sema.Scheme()
	var which []int
	switch len(r.o.args) {
	case 0:
		for p := range rules {
			which = append(which, p)
		}
	case 1:
		arg := r.o.args[0]
		if n, err := strconv.Atoi(arg); err == nil {
			if n < 0 || n >= len(rules) {
				return ExitError, fmt.Errorf("there is no production %d; they go from 0 to %d", n, len(rules)-1)
			}
			which = []int{n}
			break
		}
		s, ok := g.Lookup(arg)
		if !ok || g.IsTerminal(s) {
			return ExitError, fmt.Errorf("%q is no non-terminal of Tatu; try stmt, expr or decl", arg)
		}
		which = g.ProductionsOf(s)
	default:
		return ExitError, errors.New("scheme takes one production number or one non-terminal")
	}
	for i, p := range which {
		if i > 0 && !r.o.inline {
			r.out("\n")
		}
		r.rule(g, p, rules[p])
	}
	return ExitOK, nil
}

func (r *runner) rule(g *grammar.Grammar, p int, rule *sema.Rule) {
	occ := sema.Occurrences(g, p)
	placements := sema.Translation(g, p, rule)
	if r.o.inline {
		var parts []string
		for i := 1; i <= len(occ); i++ {
			for _, pl := range placements {
				if pl.Before == i-1 {
					parts = append(parts, r.p.yellow("{ "+strings.Join(pl.Equations, "; ")+" }"))
				}
			}
			if i < len(occ) {
				parts = append(parts, occ[i])
			}
		}
		r.out("%3d  %s → %s\n", p, occ[0], strings.Join(parts, " "))
		return
	}
	label := g.Productions[p].Label
	if label != "" {
		label = "  " + r.p.dim("@"+label)
	}
	copies := ""
	if rule.Copy {
		copies = "  " + r.p.dim("(copies attributes)")
	}
	r.out("%3d  %s%s%s\n", p, r.p.bold(production(g, p)), label, copies)
	for _, pl := range placements {
		where := "at the end"
		if pl.Before < len(occ)-1 {
			where = "before " + occ[pl.Before+1]
		}
		for i, eq := range pl.Equations {
			if i > 0 {
				where = ""
			}
			r.out("       %-14s %s\n", r.p.dim(where)+strings.Repeat(" ", max(0, 14-len([]rune(where)))), eq)
		}
	}
}

func (r *runner) deps() (int, error) {
	g := tatu.Grammar()
	rules := sema.Scheme()
	if len(r.o.args) != 1 {
		return ExitError, errors.New("deps takes one production number, as in sema deps 40")
	}
	p, err := strconv.Atoi(r.o.args[0])
	if err != nil || p < 0 || p >= len(rules) {
		return ExitError, fmt.Errorf("%q is no production number; they go from 0 to %d (sema scheme lists them)", r.o.args[0], len(rules)-1)
	}
	rule := rules[p]
	gr := sema.Dependencies(rule)
	if r.o.dot {
		r.out("%s", dependencyDot(g, p, gr))
		return ExitOK, nil
	}
	r.out("%s\n", r.p.bold(fmt.Sprintf("%d  %s", p, production(g, p))))
	from := map[string][]string{}
	for _, e := range gr.Edges {
		from[e[1]] = append(from[e[1]], e[0])
	}
	var rows [][]string
	actions := 0
	for _, eq := range rule.Equations {
		target := ""
		if def, ok := sema.Defines(eq); ok {
			target = def.String()
		} else {
			actions++
			target = fmt.Sprintf("action %d", actions)
		}
		sources := strings.Join(from[target], ", ")
		if sources == "" {
			sources = "—"
		}
		rows = append(rows, []string{target, sources, eq})
	}
	r.out("%s", grid{header: []string{"attribute", "depends on", "rule"}, rows: rows,
		colour: func(row, col int, text string) string {
			if row < 0 {
				return r.p.bold(text)
			}
			if col == 0 {
				return r.p.cyan(text)
			}
			return text
		}})
	r.out("\norder: %s\n", strings.Join(gr.Order, ", "))
	violations, earlier := sema.LAttributed(g, p, rule)
	switch {
	case len(violations) > 0:
		for _, v := range violations {
			r.out("%s %s\n", r.p.red("not L-attributed:"), v.Message)
		}
	case len(earlier) > 0:
		for _, e := range earlier {
			symbol := strings.SplitN(e.Equation, ".", 2)[0]
			r.out("%s %s %s; one depth-first pass enters %s before it has computed that, so the evaluator visits %s once before, in pass 1\n",
				r.p.yellow("L-attributed, with two passes:"), e.Equation, e.Message, symbol, symbol)
		}
	default:
		r.out("%s every inherited attribute depends only on the head's inherited attributes and on symbols to its left\n", r.p.green("✔ L-attributed:"))
	}
	return ExitOK, nil
}

// dependencyDot draws the dependency graph as the textbooks do: the attributes of each symbol in a box
// labelled with the symbol, the actions apart, and an arrow from each attribute to those computed from
// it.
func dependencyDot(g *grammar.Grammar, p int, gr sema.Graph) string {
	var b strings.Builder
	fmt.Fprintf(&b, "digraph %s {\n", strconv.Quote(production(g, p)))
	b.WriteString("  rankdir=BT;\n  node [fontname=\"Helvetica\", fontsize=10];\n")
	id := map[string]string{}
	for i, n := range gr.Nodes {
		id[n] = "a" + strconv.Itoa(i)
	}
	for i, occ := range sema.Occurrences(g, p) {
		var mine []string
		for _, n := range gr.Nodes {
			if strings.HasPrefix(n, occ+".") {
				mine = append(mine, n)
			}
		}
		if len(mine) == 0 {
			continue
		}
		fmt.Fprintf(&b, "  subgraph cluster_%d {\n    label=%s;\n", i, strconv.Quote(occ))
		for _, n := range mine {
			attr := strings.TrimPrefix(n, occ+".")
			shape := "box"
			if sema.IsInherited(sema.Base(occ), attr) {
				shape = "box, style=dashed"
			}
			fmt.Fprintf(&b, "    %s [label=%s, shape=%s];\n", id[n], strconv.Quote(attr), shape)
		}
		b.WriteString("  }\n")
	}
	for _, n := range gr.Nodes {
		if strings.HasPrefix(n, "action ") {
			fmt.Fprintf(&b, "  %s [label=%s, shape=ellipse];\n", id[n], strconv.Quote(n))
		}
	}
	for _, e := range gr.Edges {
		fmt.Fprintf(&b, "  %s -> %s;\n", id[e[0]], id[e[1]])
	}
	b.WriteString("}\n")
	return b.String()
}
