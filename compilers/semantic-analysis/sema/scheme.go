package sema

import (
	"fmt"
	"regexp"
	"slices"
	"strings"
	"sync"

	"github.com/ruanpato/computer-science-studies/compilers/front-end/grammar"
	"github.com/ruanpato/computer-science-studies/compilers/front-end/parser"
	"github.com/ruanpato/computer-science-studies/compilers/front-end/tatu"
)

// Attribute is an attribute of a grammar symbol. A synthesized attribute is computed at a node from the
// attributes of its children; an inherited attribute is computed at a node by its parent, from the
// attributes of the parent and of the siblings.
type Attribute struct {
	Symbol    string
	Name      string
	Inherited bool
	Meaning   string
}

// Attributes are the attributes of the symbols of Tatu. The terminals IDENT and NUMBER bring theirs
// from the lexer.
var Attributes = []Attribute{
	{"program'", "node", false, "the annotated tree of the program"},
	{"program", "node", false, "the annotated tree of the program"},
	{"decls", "env", true, "the program scope: print and every declaration of the program"},
	{"decls", "sigs", false, "the name and type of each declaration, in order; the first pass computes it"},
	{"decls", "nodes", false, "a Global or Function node per declaration"},
	{"decl", "env", true, "the program scope"},
	{"decl", "sig", false, "the name and type of the declaration: a function with its signature, or a global"},
	{"decl", "node", false, "a Global or a Function node"},
	{"type", "type", false, "int, bool or void"},
	{"params", "env", true, "the scope of the function, where the parameters are declared"},
	{"params", "types", false, "the types of the parameters, in order"},
	{"params", "nodes", false, "a Param node per parameter"},
	{"param", "env", true, "the scope of the function"},
	{"param", "type", false, "the type of the parameter"},
	{"param", "node", false, "a Param node"},
	{"block", "env", true, "the scope around the block"},
	{"block", "fn", true, "the function the block is part of"},
	{"block", "fresh", true, "whether the block opens a scope of its own; the body of a function shares the scope of its parameters"},
	{"block", "returns", false, "whether every path through the block ends in a return"},
	{"block", "node", false, "a Block node"},
	{"stmts", "env", true, "the scope where the statements look names up and declare them"},
	{"stmts", "fn", true, "the function the statements are part of"},
	{"stmts", "returns", false, "whether one of the statements always returns"},
	{"stmts", "nodes", false, "a node per statement"},
	{"stmt", "env", true, "the scope of the statement"},
	{"stmt", "fn", true, "the function the statement is part of; a return checks its value against it"},
	{"stmt", "returns", false, "whether every path through the statement ends in a return"},
	{"stmt", "node", false, "the node of the statement"},
	{"if", "env", true, "the scope of the if"},
	{"if", "fn", true, "the function the if is part of"},
	{"if", "returns", false, "whether both branches always return"},
	{"if", "node", false, "an If node"},
	{"call", "env", true, "the scope where the function is looked up"},
	{"call", "type", false, "the result of the function"},
	{"call", "node", false, "a Call node"},
	{"args", "env", true, "the scope of the arguments"},
	{"args", "types", false, "the types of the arguments, in order"},
	{"args", "nodes", false, "a node per argument"},
	{"IDENT", "lexeme", false, "the name, from the lexer"},
	{"NUMBER", "lexval", false, "the digits, from the lexer"},
}

// The eight levels of expressions share their attributes.
func init() {
	for _, s := range []string{"expr", "and", "equality", "relation", "sum", "product", "unary", "primary"} {
		Attributes = append(Attributes,
			Attribute{s, "env", true, "the scope where names are looked up"},
			Attribute{s, "type", false, "the type of the value"},
			Attribute{s, "val", false, "the value, when it is known before the program runs; ⊥ otherwise"},
			Attribute{s, "node", false, "the node of the expression"},
		)
	}
}

// AttributesOf returns the attributes of a symbol, by its name without subscript.
func AttributesOf(symbol string) []Attribute {
	var out []Attribute
	for _, a := range Attributes {
		if a.Symbol == symbol {
			out = append(out, a)
		}
	}
	return out
}

// Rule is the set of semantic rules of one production. An equation written "X.a = …" defines the
// attribute a of the occurrence X; any other equation is an action: a check that reports an error, or a
// declaration in the symbol table. A symbol that appears more than once in a production is written
// with a subscript in the body, as sum → sum₁ "+" product.
type Rule struct {
	Production string // as grammar.FormatProduction writes it
	Equations  []string
	Copy       bool // the rules only pass attributes between the head and one child

	eval evalFunc
	sig  func(e *evaluator, n *parser.Node)
}

var (
	bindOnce sync.Once
	bound    []*Rule
	bindErr  error
)

// Scheme returns the rules of each production of the grammar of Tatu, by the index of the production.
func Scheme() []*Rule {
	bindOnce.Do(func() { bound, bindErr = Bind(tatu.Grammar(), rules) })
	if bindErr != nil {
		panic(bindErr)
	}
	return bound
}

// Bind matches rules to the productions of a grammar by their text. Every production needs exactly one
// rule, and every rule a production.
func Bind(g *grammar.Grammar, rs []*Rule) ([]*Rule, error) {
	byText := map[string]*Rule{}
	for _, r := range rs {
		if _, dup := byText[r.Production]; dup {
			return nil, fmt.Errorf("two rules for %s", r.Production)
		}
		byText[r.Production] = r
	}
	out := make([]*Rule, len(g.Productions))
	var problems []string
	for p := range g.Productions {
		text := g.FormatProduction(p)
		r, ok := byText[text]
		if !ok {
			problems = append(problems, "no rule for "+text)
			continue
		}
		out[p] = r
		delete(byText, text)
	}
	for text := range byText {
		problems = append(problems, "no production for the rule "+text)
	}
	if len(problems) > 0 {
		slices.Sort(problems)
		return nil, fmt.Errorf("the translation scheme does not fit the grammar: %s", strings.Join(problems, "; "))
	}
	return out, nil
}

var subscripts = []string{"", "₁", "₂", "₃", "₄"}

// Occurrences names the symbols of production p as its rules write them: the head first, then each
// symbol of the body. A non-quoted symbol that appears more than once takes a subscript in the body.
func Occurrences(g *grammar.Grammar, p int) []string {
	prod := g.Productions[p]
	count := map[grammar.Symbol]int{prod.Left: 1}
	for _, s := range prod.Right {
		count[s]++
	}
	out := []string{g.Name(prod.Left)}
	seen := map[grammar.Symbol]int{}
	for _, s := range prod.Right {
		name := g.Name(s)
		if count[s] > 1 && !g.Symbols[s].Literal {
			seen[s]++
			name += subscripts[seen[s]]
		}
		out = append(out, name)
	}
	return out
}

// Ref is an attribute of an occurrence, as an equation writes it: sum₁.type.
type Ref struct {
	Occurrence string
	Attr       string
}

func (r Ref) String() string { return r.Occurrence + "." + r.Attr }

var (
	refPattern = regexp.MustCompile(`([A-Za-z_][A-Za-z_']*[₁₂₃₄]?)\.([a-z]+)`)
	defPattern = regexp.MustCompile(`^([A-Za-z_][A-Za-z_']*[₁₂₃₄]?)\.([a-z]+) = (.*)$`)
)

// Defines returns the attribute that an equation defines; ok is false for an action.
func Defines(eq string) (r Ref, ok bool) {
	m := defPattern.FindStringSubmatch(eq)
	if m == nil {
		return Ref{}, false
	}
	return Ref{m[1], m[2]}, true
}

// Uses returns the attributes that an equation reads, in order, without repeats.
func Uses(eq string) []Ref {
	text := eq
	if m := defPattern.FindStringSubmatch(eq); m != nil {
		text = m[3]
	}
	var out []Ref
	for _, m := range refPattern.FindAllStringSubmatch(text, -1) {
		r := Ref{m[1], m[2]}
		if !slices.Contains(out, r) {
			out = append(out, r)
		}
	}
	return out
}

// Base is the symbol of an occurrence, without its subscript.
func Base(occurrence string) string {
	return strings.TrimRight(occurrence, "₁₂₃₄")
}

// IsInherited reports whether an attribute of a symbol is inherited.
func IsInherited(symbol, attr string) bool {
	for _, a := range Attributes {
		if a.Symbol == symbol && a.Name == attr {
			return a.Inherited
		}
	}
	return false
}

// Placement is where an action of the translation scheme goes in the body of its production: before
// the symbol at Before (from 0), or at the end when Before is the length of the body.
type Placement struct {
	Before    int
	Equations []string
}

// Translation turns the rules of production p into a translation scheme: each equation that defines an
// inherited attribute of a body symbol goes right before that symbol, and every other equation at the
// end of the body. Evaluated from left to right, depth first, the actions then find what they read
// already computed, which is what makes the definition L-attributed.
func Translation(g *grammar.Grammar, p int, r *Rule) []Placement {
	occ := Occurrences(g, p)
	n := len(occ) - 1
	byPos := make([][]string, n+1)
	for _, eq := range r.Equations {
		at := n
		if def, ok := Defines(eq); ok {
			for i := 1; i <= n; i++ {
				if occ[i] == def.Occurrence && IsInherited(Base(def.Occurrence), def.Attr) {
					at = i - 1
				}
			}
		}
		byPos[at] = append(byPos[at], eq)
	}
	var out []Placement
	for i, eqs := range byPos {
		if len(eqs) > 0 {
			out = append(out, Placement{Before: i, Equations: eqs})
		}
	}
	return out
}

// Graph is the dependency graph of the attributes of one production: an edge from A to B says that B
// is computed from A. Actions are nodes too, named "action 1", "action 2"…
type Graph struct {
	Nodes []string
	Edges [][2]string
	Order []string // a topological order: an order in which the attributes can be computed
	Cycle bool
}

// Dependencies builds the dependency graph of the rules of a production.
func Dependencies(r *Rule) Graph {
	var g Graph
	add := func(n string) {
		if !slices.Contains(g.Nodes, n) {
			g.Nodes = append(g.Nodes, n)
		}
	}
	actions := 0
	for _, eq := range r.Equations {
		var target string
		if def, ok := Defines(eq); ok {
			target = def.String()
		} else {
			actions++
			target = fmt.Sprintf("action %d", actions)
		}
		for _, u := range Uses(eq) {
			add(u.String())
			g.Edges = append(g.Edges, [2]string{u.String(), target})
		}
		add(target)
	}
	// Kahn's algorithm, taking the nodes in the order they were met.
	in := map[string]int{}
	for _, e := range g.Edges {
		in[e[1]]++
	}
	done := map[string]bool{}
	for len(g.Order) < len(g.Nodes) {
		progress := false
		for _, n := range g.Nodes {
			if done[n] || in[n] > 0 {
				continue
			}
			done[n] = true
			g.Order = append(g.Order, n)
			for _, e := range g.Edges {
				if e[0] == n {
					in[e[1]]--
				}
			}
			progress = true
		}
		if !progress {
			g.Cycle = true
			break
		}
	}
	return g
}

// Finding is a way in which an equation departs from an L-attributed definition, or comes close to it.
type Finding struct {
	Production int
	Equation   string
	Message    string
}

// LAttributed checks the rules of a production against the definition of an L-attributed SDD: an
// inherited attribute of a body symbol X may depend on the inherited attributes of the head, on any
// attribute of the symbols left of X, and on the attributes of X itself if that makes no cycle. It
// returns the violations, and apart from them the equations that read a synthesized attribute of the
// symbol they define an inherited attribute of: these are allowed, but a single depth-first pass
// cannot compute them, so the evaluator visits that subtree once before.
func LAttributed(g *grammar.Grammar, p int, r *Rule) (violations, earlier []Finding) {
	occ := Occurrences(g, p)
	position := map[string]int{}
	for i, o := range occ {
		position[o] = i
	}
	for _, eq := range r.Equations {
		def, ok := Defines(eq)
		if !ok || position[def.Occurrence] == 0 || !IsInherited(Base(def.Occurrence), def.Attr) {
			continue
		}
		at := position[def.Occurrence]
		for _, u := range Uses(eq) {
			j, known := position[u.Occurrence]
			inh := IsInherited(Base(u.Occurrence), u.Attr)
			switch {
			case !known:
				violations = append(violations, Finding{p, eq, u.String() + " is no symbol of the production"})
			case j == 0 && !inh:
				violations = append(violations, Finding{p, eq, "reads " + u.String() + ", a synthesized attribute of the head"})
			case j > at:
				violations = append(violations, Finding{p, eq, "reads " + u.String() + ", right of " + def.Occurrence})
			case j == at && !inh:
				earlier = append(earlier, Finding{p, eq, "reads " + u.String() + ", synthesized by the same " + def.Occurrence})
			}
		}
	}
	if Dependencies(r).Cycle {
		violations = append(violations, Finding{p, "", "the dependency graph has a cycle"})
	}
	return violations, earlier
}
