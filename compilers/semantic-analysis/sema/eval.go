package sema

import (
	"fmt"
	"strconv"
	"strings"

	"github.com/ruanpato/computer-science-studies/compilers/front-end/grammar"
	"github.com/ruanpato/computer-science-studies/compilers/front-end/parser"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/annotated"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/symtab"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/types"
)

// inh holds the inherited attributes a node receives from its parent. Each symbol uses some of them;
// Attributes says which.
type inh struct {
	env   *symtab.Scope
	fn    *symtab.Symbol
	fresh bool
}

// syn holds the synthesized attributes a node hands to its parent.
type syn struct {
	typ     types.Type
	known   bool // val is known
	val     int32
	returns bool
	types   []types.Type
	sigs    []*symtab.Symbol
	node    *annotated.Node
	nodes   []*annotated.Node
}

type evalFunc func(e *evaluator, n *parser.Node, in inh) syn

type evaluator struct {
	g     *grammar.Grammar
	rules []*Rule
	table *symtab.Table
	errs  Errors
	decl  map[*parser.Node]*symtab.Symbol // the symbol the first pass declared for each decl
	attrs map[*parser.Node]nodeAttrs
	opt   Options
	depth int
}

// visit evaluates the rules of a node of the parse tree: its parent gives the inherited attributes,
// and the rules of its production return the synthesized ones.
func (e *evaluator) visit(n *parser.Node, in inh) syn {
	r := e.rules[n.Prod]
	traced := e.opt.Trace != nil && (e.opt.Copies || !r.Copy)
	sym := e.g.Bare(n.Symbol)
	if traced {
		e.opt.Trace(Event{Depth: e.depth, Enter: true, Production: n.Prod, Attrs: formatAttrs(sym, true, in, syn{})})
		e.depth++
	}
	out := r.eval(e, n, in)
	if traced {
		e.depth--
		e.opt.Trace(Event{Depth: e.depth, Production: n.Prod, Attrs: formatAttrs(sym, false, in, out)})
	}
	e.attrs[n] = nodeAttrs{in, out}
	return out
}

func (e *evaluator) note(format string, args ...any) {
	if e.opt.Trace != nil {
		e.opt.Trace(Event{Depth: e.depth, Note: fmt.Sprintf(format, args...)})
	}
}

func (e *evaluator) errorf(pos parser.Pos, format string, args ...any) {
	e.errs = append(e.errs, &Error{Pos: pos, Message: fmt.Sprintf(format, args...)})
}

// node makes a node of the annotated tree for a node of the parse tree, at the same place as the
// abstract tree of the front end puts it: its first token, or where it starts.
func (e *evaluator) node(k annotated.Kind, n *parser.Node, children ...*annotated.Node) *annotated.Node {
	pos := n.Pos
	for _, c := range n.Children {
		if c.Leaf() {
			pos = c.Pos
			break
		}
	}
	return &annotated.Node{Kind: k, Pos: pos, Prod: n.Prod, Children: children}
}

// expression makes the node of an expression with its type and value.
func (e *evaluator) expression(k annotated.Kind, n *parser.Node, out syn, children ...*annotated.Node) syn {
	node := e.node(k, n, children...)
	node.Type, node.Const, node.Value = out.typ, out.known, out.val
	out.node = node
	return out
}

func token(n *parser.Node, i int) parser.Token { return n.Children[i].Token }

// keyword reads the type a type node names, without evaluating it; the first pass needs it.
func keyword(n *parser.Node) types.Type {
	t, _ := types.Keyword(n.Children[0].Token.Text)
	return t
}

// declare puts a symbol in a scope, or reports that the name is taken there.
func (e *evaluator) declare(s *symtab.Scope, sym *symtab.Symbol) {
	prev := e.table.Declare(s, sym)
	switch {
	case prev == nil && (sym.Kind == symtab.Param || sym.Kind == symtab.Local):
		e.note("declare(%s, %s, %s, %s): slot %d", s, sym.Name, sym.Kind, sym.Type, sym.Slot)
	case prev == nil:
	case prev.Kind == symtab.Builtin:
		e.errorf(sym.Pos, "%s is a built-in function and cannot be declared again", sym.Name)
	default:
		e.errorf(sym.Pos, "%s is already declared in this scope, as %s", sym.Name, symtab.Describe(prev))
	}
}

// signatures is the first pass: it evaluates decls.sigs, which needs only the types and the names of
// the declarations, and declares them in the program scope, so that every function and global is known
// in every body, whatever its place in the file.
func (e *evaluator) signatures(n *parser.Node) {
	if r := e.rules[n.Prod]; r.sig != nil {
		r.sig(e, n)
	}
}

func (e *evaluator) declareTop(n *parser.Node, sym *symtab.Symbol) {
	e.decl[n] = sym
	e.declare(e.table.Program, sym)
	e.note("%s %s: %s", sym.Kind, sym.Name, sym.TypeString())
}

// paramTypes collects the types of the parameters under a params node, for the first pass. A void
// parameter counts as an error, which the second pass reports.
func (e *evaluator) paramTypes(n *parser.Node) []types.Type {
	var out []types.Type
	var walk func(n *parser.Node)
	walk = func(n *parser.Node) {
		if n.Leaf() {
			return
		}
		if e.g.Bare(n.Symbol) == "param" {
			t := keyword(n.Children[0])
			if t == types.Void {
				t = types.Error
			}
			out = append(out, t)
			return
		}
		for _, c := range n.Children {
			walk(c)
		}
	}
	walk(n)
	return out
}

func describeKind(sym *symtab.Symbol) string {
	switch sym.Kind {
	case symtab.Global:
		return "a global variable"
	case symtab.Local:
		return "a local variable"
	case symtab.Param:
		return "a parameter"
	}
	return "a function"
}

func plural(n int, word string) string {
	switch n {
	case 0:
		return "no " + word + "s"
	case 1:
		return "1 " + word
	}
	return strconv.Itoa(n) + " " + word + "s"
}

// condition checks that the condition of an if or a while is a bool.
func (e *evaluator) condition(keyword string, c syn) {
	if !types.Matches(types.Bool, c.typ) {
		e.errorf(c.node.Pos, "the condition of %s must be bool, not %s", keyword, c.typ)
	}
}

// operands checks the types of the operands of a binary operator, reports a mismatch, and says whether
// both are right, so that the value can be folded.
func (e *evaluator) operands(k annotated.Kind, pos parser.Pos, l, r types.Type) bool {
	op := k.Operator()
	if k == annotated.Eq || k == annotated.Ne {
		if l == types.Error || r == types.Error {
			return false
		}
		if l != r {
			e.errorf(pos, "%s compares two values of the same type, not %s and %s", op, l, r)
			return false
		}
		return true
	}
	want := types.Int
	if k == annotated.Or || k == annotated.And {
		want = types.Bool
	}
	badL, badR := !types.Matches(want, l), !types.Matches(want, r)
	switch {
	case badL && badR && l == r:
		e.errorf(pos, "the operands of %s must be %s, but both are %s", op, want, l)
	case badL && badR:
		e.errorf(pos, "the operands of %s must be %s, but they are %s and %s", op, want, l, r)
	case badL:
		e.errorf(pos, "the operands of %s must be %s, but the left one is %s", op, want, l)
	case badR:
		e.errorf(pos, "the operands of %s must be %s, but the right one is %s", op, want, r)
	}
	return !badL && !badR && l != types.Error && r != types.Error
}

// arguments checks the arguments of a call against the signature of the function.
func (e *evaluator) arguments(f *symtab.Symbol, pos parser.Pos, args syn) {
	sig, got := f.Sig, len(args.types)
	switch {
	case sig.Variadic && got == 0:
		e.errorf(pos, "%s takes one or more arguments, not none", f.Name)
		return
	case !sig.Variadic && got != len(sig.Params):
		e.errorf(pos, "%s takes %s, not %d", f.Name, plural(len(sig.Params), "argument"), got)
		return
	}
	for i, t := range args.types {
		want := sig.Params[min(i, len(sig.Params)-1)]
		if !types.Matches(want, t) {
			e.errorf(args.nodes[i].Pos, "argument %d of %s must be %s, not %s", i+1, f.Name, want, t)
		}
	}
}

// checkMain checks the function where a program starts.
func (e *evaluator) checkMain(prog *annotated.Node) {
	m := e.table.Program.Here("main")
	switch {
	case m == nil:
		e.errorf(prog.Pos, "the program has no function main, where it would start")
	case m.Kind != symtab.Function:
		e.errorf(m.Pos, "main must be a function, not a global variable")
	default:
		if n := len(m.Sig.Params); n > 0 {
			e.errorf(m.Pos, "main takes no parameters, but this one takes %d", n)
		}
		if m.Type != types.Int && m.Type != types.Void {
			e.errorf(m.Pos, "main returns int or void, not %s", m.Type)
		}
	}
}

// formatAttrs writes the attributes of a symbol, inherited or synthesized, as name=value.
func formatAttrs(symbol string, inherited bool, in inh, out syn) []string {
	var list []string
	for _, a := range AttributesOf(symbol) {
		if a.Inherited != inherited {
			continue
		}
		list = append(list, a.Name+"="+formatAttr(a.Name, in, out))
	}
	return list
}

func formatAttr(name string, in inh, out syn) string {
	switch name {
	case "env":
		if in.env == nil {
			return "—"
		}
		return in.env.String()
	case "fn":
		if in.fn == nil {
			return "—"
		}
		return in.fn.Name
	case "fresh":
		return strconv.FormatBool(in.fresh)
	case "type":
		return out.typ.String()
	case "val":
		if !out.known {
			return "⊥"
		}
		return annotated.ValueString(out.typ, out.val)
	case "returns":
		return strconv.FormatBool(out.returns)
	case "types":
		ts := make([]string, len(out.types))
		for i, t := range out.types {
			ts[i] = t.String()
		}
		return "(" + strings.Join(ts, ", ") + ")"
	case "sig":
		if len(out.sigs) == 0 {
			return "—"
		}
		return out.sigs[0].Name + ": " + out.sigs[0].TypeString()
	case "sigs":
		names := make([]string, len(out.sigs))
		for i, s := range out.sigs {
			names[i] = s.Name
		}
		return "[" + strings.Join(names, " ") + "]"
	case "node":
		if out.node == nil {
			return "—"
		}
		return nodeName(out.node)
	case "nodes":
		names := make([]string, len(out.nodes))
		for i, n := range out.nodes {
			names[i] = nodeName(n)
		}
		return "[" + strings.Join(names, ", ") + "]"
	}
	return "?"
}

func nodeName(n *annotated.Node) string {
	switch {
	case n.Kind == annotated.Number:
		return "Number " + strconv.Itoa(int(n.Value))
	case n.Sym != nil && n.Kind != annotated.Return:
		return n.Kind.String() + " " + n.Sym.Name
	}
	return n.Kind.String()
}
