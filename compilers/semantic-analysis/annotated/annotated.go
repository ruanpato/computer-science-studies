// Package annotated is the annotated syntax tree of Tatu: the abstract syntax tree that the translation
// scheme builds, with the type and the constant value of each expression, the symbol each name refers
// to, the scope of each function and block, and whether each statement always returns. The back end of
// the compiler generates code from it.
package annotated

import (
	"fmt"
	"strconv"
	"strings"

	"github.com/ruanpato/computer-science-studies/compilers/front-end/parser"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/symtab"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/types"
)

// Kind is what a node is. The names are the labels of the grammar of Tatu, as in the abstract tree of
// the front end, and Name, Number, True and False for its leaves.
type Kind int

const (
	Program Kind = iota
	Global
	Function
	Param
	Block
	Local
	Assign
	If
	While
	Return
	Call
	Or
	And
	Eq
	Ne
	Lt
	Le
	Gt
	Ge
	Add
	Sub
	Mul
	Div
	Mod
	Not
	Neg
	Name
	Number
	True
	False
)

var kindNames = [...]string{"Program", "Global", "Function", "Param", "Block", "Local", "Assign", "If",
	"While", "Return", "Call", "Or", "And", "Eq", "Ne", "Lt", "Le", "Gt", "Ge", "Add", "Sub", "Mul",
	"Div", "Mod", "Not", "Neg", "Name", "Number", "True", "False"}

var operators = map[Kind]string{Or: "||", And: "&&", Eq: "==", Ne: "!=", Lt: "<", Le: "<=", Gt: ">",
	Ge: ">=", Add: "+", Sub: "-", Mul: "*", Div: "/", Mod: "%", Not: "!", Neg: "-"}

func (k Kind) String() string {
	if int(k) < len(kindNames) {
		return kindNames[k]
	}
	return "Kind(" + strconv.Itoa(int(k)) + ")"
}

// KindOf finds a kind by its name.
func KindOf(name string) (Kind, bool) {
	for i, n := range kindNames {
		if n == name {
			return Kind(i), true
		}
	}
	return 0, false
}

// Operator is how an operator is written, as "+" for Add; "" for a kind that is no operator.
func (k Kind) Operator() string { return operators[k] }

// Binary reports whether the kind is an operator with two operands.
func (k Kind) Binary() bool { return k >= Or && k <= Mod }

// Unary reports whether the kind is an operator with one operand.
func (k Kind) Unary() bool { return k == Not || k == Neg }

// Expression reports whether a node of this kind has a value: an operator, a call, a name or a literal.
func (k Kind) Expression() bool { return k >= Call }

// Statement reports whether a node of this kind is a statement. A Call is a statement as well as an
// expression.
func (k Kind) Statement() bool { return k >= Block && k <= Call }

// Node is a node of the annotated tree. Which fields mean something depends on the kind:
//
//	Program   Children: the Global and Function nodes, in the order of the source. Scope: the program.
//	Global    Sym: the global. Type: its type. Children: its initial value, a constant expression;
//	          Const and Value hold the value, which Sym.Value holds too.
//	Function  Sym: the function. Type: its result. Scope: the scope of its parameters and body.
//	          Children: a Param node per parameter, then the Block of its body. Returns: whether
//	          every path through the body ends in a return.
//	Param     Sym: the parameter. Type: its type.
//	Block     Scope: the scope it opens; the body of a function shares the scope of the function.
//	          Children: its statements.
//	Local     Sym: the local. Type: its type. Children: its initial value, or none, and then the
//	          local starts at 0.
//	Assign    Sym: the variable. Type: its type. Children: the value.
//	If        Children: the condition, the Block, and an else: a Block, an If, or none.
//	While     Children: the condition and the Block.
//	Return    Sym: the function it returns from. Children: the value, or none in a void function.
//	Call      Sym: the function or the built-in. Type: its result. Children: the arguments.
//	Or … Neg  Type: the type of the result. Children: the operands.
//	Name      Sym: the variable. Type: its type.
//	Number    Type: int. Value: the number.
//	True      Type: bool. Value: 1.
//	False     Type: bool. Value: 0.
//
// Every expression has Type, and Const with Value when its value is known before the program runs; a
// bool value is 1 or 0. Every statement has Returns. After an analysis without errors no Type is
// types.Error.
type Node struct {
	Kind     Kind
	Pos      parser.Pos // the operator, keyword or name of the node, as in the abstract tree of the front end
	Type     types.Type
	Const    bool
	Value    int32
	Returns  bool
	Sym      *symtab.Symbol
	Scope    *symtab.Scope
	Children []*Node
	Ident    string // for Name, Assign and Call: the name as written, even when it means no symbol
	Prod     int    // the production of the parse tree node that built this node
}

// Walk calls visit on the node and then on its children, depth first, while visit returns true.
func Walk(n *Node, visit func(*Node) bool) {
	if !visit(n) {
		return
	}
	for _, c := range n.Children {
		Walk(c, visit)
	}
}

// Fold computes an operator on values known before the program runs, as the program would when it
// runs: ints of 32 bits that wrap around, division that truncates toward zero, and bools as 1 and 0.
// The minimum int divided by -1 is the minimum int again, with remainder 0, as on RISC-V. For a unary
// operator b is not used. ok is false for a division or a remainder by zero.
func Fold(k Kind, a, b int32) (v int32, ok bool) {
	bit := func(c bool) int32 {
		if c {
			return 1
		}
		return 0
	}
	switch k {
	case Or:
		return bit(a != 0 || b != 0), true
	case And:
		return bit(a != 0 && b != 0), true
	case Eq:
		return bit(a == b), true
	case Ne:
		return bit(a != b), true
	case Lt:
		return bit(a < b), true
	case Le:
		return bit(a <= b), true
	case Gt:
		return bit(a > b), true
	case Ge:
		return bit(a >= b), true
	case Add:
		return a + b, true
	case Sub:
		return a - b, true
	case Mul:
		return a * b, true
	case Div:
		if b == 0 {
			return 0, false
		}
		return a / b, true
	case Mod:
		if b == 0 {
			return 0, false
		}
		return a % b, true
	case Not:
		return bit(a == 0), true
	case Neg:
		return -a, true
	}
	panic("annotated.Fold: " + k.String() + " is no operator")
}

// ValueString writes a value of a type: a number for an int, true or false for a bool.
func ValueString(t types.Type, v int32) string {
	if t == types.Bool {
		return strconv.FormatBool(v != 0)
	}
	return strconv.Itoa(int(v))
}

// Ref names the symbol a node refers to, for the drawings: "local rooms (slot 0)".
func Ref(sym *symtab.Symbol) string {
	switch {
	case sym == nil:
		return "?"
	case sym.IsVariable():
		return fmt.Sprintf("%s %s (slot %d)", sym.Kind, sym.Name, sym.Slot)
	}
	return sym.String()
}

// Attributes lists the attributes of a node as name=value pairs, in the order the drawings show them.
func Attributes(n *Node) []string {
	var out []string
	add := func(name, value string) { out = append(out, name+"="+value) }
	switch n.Kind {
	case Program:
	case Function:
		add("type", n.Sym.TypeString())
		add("locals", strconv.Itoa(len(n.Sym.Locals)))
		add("returns", strconv.FormatBool(n.Returns))
	case Global:
		add("type", n.Type.String())
		if n.Const {
			add("value", ValueString(n.Type, n.Value))
		}
		add("slot", strconv.Itoa(n.Sym.Slot))
	case Param, Local:
		add("type", n.Type.String())
		add("slot", strconv.Itoa(n.Sym.Slot))
	case Block:
		add("scope", n.Scope.String())
		add("returns", strconv.FormatBool(n.Returns))
	case Assign:
		add("to", Ref(n.Sym))
	case If, While, Return:
		add("returns", strconv.FormatBool(n.Returns))
	default:
		add("type", n.Type.String())
		if n.Const {
			add("value", ValueString(n.Type, n.Value))
		}
		if n.Kind == Name {
			add("of", Ref(n.Sym))
		}
	}
	return out
}

// Label is the text of a node in the drawings: its kind, the name it declares, uses or calls, and its
// attributes.
func Label(n *Node) string {
	head := n.Kind.String()
	switch n.Kind {
	case Global, Function, Param, Local, Assign, Call, Name:
		if n.Sym != nil {
			head += " " + n.Sym.Name
		} else if n.Ident != "" {
			head += " " + n.Ident
		}
	case Number:
		head += " " + strconv.Itoa(int(n.Value))
	}
	attrs := Attributes(n)
	if len(attrs) == 0 {
		return head
	}
	return head + "  " + strings.Join(attrs, "  ")
}

// Draw draws the tree with box-drawing lines, one node per line, each with its attributes and, when
// positions is true, its line and column.
func Draw(root *Node, positions bool) string {
	var b strings.Builder
	var walk func(n *Node, prefix, branch, child string)
	walk = func(n *Node, prefix, branch, child string) {
		b.WriteString(prefix + branch + Label(n))
		if positions {
			b.WriteString("  @" + n.Pos.String())
		}
		b.WriteString("\n")
		for i, c := range n.Children {
			if i == len(n.Children)-1 {
				walk(c, prefix+child, "└── ", "    ")
			} else {
				walk(c, prefix+child, "├── ", "│   ")
			}
		}
	}
	walk(root, "", "", "")
	return b.String()
}

// Dot writes the tree for Graphviz: one box per node, with its kind and name on the first line and an
// attribute on each line below. Render it with dot -Tsvg.
func Dot(root *Node, title string) string {
	var b strings.Builder
	fmt.Fprintf(&b, "digraph %s {\n", strconv.Quote(title))
	b.WriteString("  node [shape=box, fontname=\"Helvetica\", fontsize=10];\n")
	b.WriteString("  edge [arrowhead=none];\n")
	id := 0
	var walk func(n *Node) int
	walk = func(n *Node) int {
		me := id
		id++
		lines := []string{strings.SplitN(Label(n), "  ", 2)[0]}
		lines = append(lines, Attributes(n)...)
		lines = append(lines, "@"+n.Pos.String())
		label := ""
		for _, l := range lines {
			label += dotEscape(l) + `\l`
		}
		style := ""
		if n.Kind.Expression() {
			style = ", style=rounded"
		}
		fmt.Fprintf(&b, "  n%d [label=\"%s\"%s];\n", me, label, style)
		for _, c := range n.Children {
			fmt.Fprintf(&b, "  n%d -> n%d;\n", me, walk(c))
		}
		return me
	}
	walk(root)
	b.WriteString("}\n")
	return b.String()
}

func dotEscape(s string) string {
	return strings.NewReplacer(`\`, `\\`, `"`, `\"`).Replace(s)
}
