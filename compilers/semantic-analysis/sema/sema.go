// Package sema is the semantic analysis of Tatu: a syntax-directed translation scheme over the parse
// tree of the front end. Each production of the grammar has its semantic rules (rules.go); the
// evaluator visits the parse tree depth first, from left to right, handing inherited attributes down
// and collecting synthesized ones up, and the rules fill the symbol table, check the types and build
// the annotated syntax tree that the back end generates code from.
package sema

import (
	"cmp"
	"slices"
	"strings"

	"github.com/ruanpato/computer-science-studies/compilers/front-end/parser"
	"github.com/ruanpato/computer-science-studies/compilers/front-end/tatu"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/annotated"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/symtab"
)

// Error is a semantic error: a name that is not declared or is declared twice, a type that does not
// match, or a rule of the language that the program breaks.
type Error struct {
	Pos     parser.Pos
	Message string
}

func (e *Error) Error() string { return e.Pos.String() + ": semantic error: " + e.Message }

// Errors are the semantic errors of a program, in the order of their positions.
type Errors []*Error

func (es Errors) Error() string {
	lines := make([]string, len(es))
	for i, e := range es {
		lines[i] = e.Error()
	}
	return strings.Join(lines, "\n")
}

// Event is one step of the evaluation, for a trace: entering a node of the parse tree with its
// inherited attributes, leaving it with its synthesized ones, or a note about the passes.
type Event struct {
	Depth      int
	Enter      bool
	Note       string   // when not empty, the event is this note
	Production int      // the production of the node
	Attrs      []string // name=value
}

// Options change how an analysis runs.
type Options struct {
	Trace  func(Event) // called at each step, when not nil
	Copies bool        // trace the nodes whose rules only copy attributes too
}

// Result is an analysed program.
type Result struct {
	Front  *tatu.Result    // the parse tree and the abstract tree of the front end
	Tree   *annotated.Node // the annotated syntax tree
	Table  *symtab.Table   // the symbol table
	Errors Errors          // the semantic errors; the program is valid when there are none
	attrs  map[*parser.Node]nodeAttrs
}

type nodeAttrs struct {
	in  inh
	out syn
}

// Analyse parses a program with the front end and evaluates the translation scheme over its parse
// tree. A lexical or syntax error comes back as the front end reports it, with no result; semantic
// errors come back as Errors, with the result, whose tree is complete but has types.Error where a
// mistake was found.
func Analyse(src string, opt Options) (*Result, error) {
	front, err := tatu.Parse(src)
	if err != nil {
		return nil, err
	}
	r := Annotate(front, opt)
	if len(r.Errors) > 0 {
		return r, r.Errors
	}
	return r, nil
}

// Annotate evaluates the translation scheme over a parsed program.
func Annotate(front *tatu.Result, opt Options) *Result {
	e := &evaluator{
		g:     front.Grammar,
		rules: Scheme(),
		table: symtab.New(),
		decl:  map[*parser.Node]*symtab.Symbol{},
		attrs: map[*parser.Node]nodeAttrs{},
		opt:   opt,
	}
	out := e.visit(front.Tree, inh{})
	slices.SortStableFunc(e.errs, func(a, b *Error) int { return cmp.Compare(a.Pos.Offset, b.Pos.Offset) })
	return &Result{Front: front, Tree: out.node, Table: e.table, Errors: e.errs, attrs: e.attrs}
}

// Attributes returns the attributes of a node of the parse tree after the evaluation, as name=value:
// its inherited ones, then its synthesized ones. A token has none here; IDENT and NUMBER carry their
// text.
func (r *Result) Attributes(n *parser.Node) (inherited, synthesized []string) {
	a, ok := r.attrs[n]
	if !ok {
		return nil, nil
	}
	sym := r.Front.Grammar.Bare(n.Symbol)
	return formatAttrs(sym, true, a.in, a.out), formatAttrs(sym, false, a.in, a.out)
}
