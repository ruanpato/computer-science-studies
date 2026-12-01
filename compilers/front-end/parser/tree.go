package parser

import (
	"strconv"
	"strings"

	"github.com/ruanpato/computer-science-studies/compilers/front-end/grammar"
)

// AST is a node of the abstract syntax tree. Abstract derives it from the parse tree:
//
//   - a terminal written in quotes in the grammar (punctuation, keywords) leaves no node; a terminal
//     written by name (IDENT, NUMBER) becomes a leaf with its token;
//   - a production with a label, such as @Add, becomes a node of that name;
//   - a non-terminal of a %list becomes a node named after it, and its elements are spliced into the
//     node above it, so that a list written with left recursion comes out flat;
//   - any other production passes up its only child, or becomes a node named after its left side when
//     it keeps more than one, or leaves nothing when it keeps none.
type AST struct {
	Name     string         // the label, the non-terminal or the terminal
	Symbol   grammar.Symbol // the symbol of the parse tree node it comes from
	Prod     int            // the production of that node, or -1 for a token
	Token    Token          // for a leaf
	Children []*AST
	Pos      Pos // a token where it is; for an inner node, the first terminal of its production
	list     bool
}

// Leaf reports whether the node is a token.
func (a *AST) Leaf() bool { return a.Prod < 0 }

// Abstract derives the abstract syntax tree from a parse tree. The root is never spliced or dropped: an
// input that leaves nothing gives a node named after the start symbol.
func Abstract(g *grammar.Grammar, root *Node) *AST {
	a := abstract(g, root)
	if a == nil {
		return &AST{Name: g.Bare(root.Symbol), Symbol: root.Symbol, Prod: root.Prod, Pos: root.Pos}
	}
	a.list = false
	return a
}

func abstract(g *grammar.Grammar, n *Node) *AST {
	if n.Leaf() {
		if g.Symbols[n.Symbol].Literal {
			return nil
		}
		return &AST{Name: g.Bare(n.Symbol), Symbol: n.Symbol, Prod: -1, Token: n.Token, Pos: n.Pos}
	}
	var kept []*AST
	for _, c := range n.Children {
		if a := abstract(g, c); a != nil {
			kept = append(kept, a)
		}
	}
	p := g.Productions[n.Prod]
	node := func(name string) *AST {
		out := &AST{Name: name, Symbol: n.Symbol, Prod: n.Prod, Pos: anchor(n), list: g.Lists[n.Symbol]}
		for _, k := range kept {
			if k.list {
				out.Children = append(out.Children, k.Children...)
			} else {
				out.Children = append(out.Children, k)
			}
		}
		return out
	}
	switch {
	case p.Label != "":
		a := node(p.Label)
		a.list = false
		return a
	case g.Lists[n.Symbol]:
		return node(g.Bare(n.Symbol))
	case len(kept) == 1:
		return kept[0]
	case len(kept) == 0:
		return nil
	}
	return node(g.Bare(n.Symbol))
}

// anchor is where an inner node of the abstract tree is said to be: at the first terminal of its own
// production, such as the operator of a sum, the keyword of a while or the name of a function, or where
// it starts when its production has no terminal.
func anchor(n *Node) Pos {
	for _, c := range n.Children {
		if c.Leaf() {
			return c.Pos
		}
	}
	return n.Pos
}

// ASTLabel is the text of a node of the abstract tree when it is drawn: the name, and for a leaf its
// text when that is not the name itself.
func ASTLabel(a *AST) string {
	if a.Leaf() && a.Token.Text != "" && a.Token.Text != a.Name {
		return a.Name + " " + a.Token.Text
	}
	return a.Name
}

// DrawAST draws the abstract tree with box-drawing lines, one node per line; label gives the text of
// each node.
func DrawAST(root *AST, label func(*AST) string) string {
	var b strings.Builder
	var walk func(a *AST, prefix, branch string)
	walk = func(a *AST, prefix, branch string) {
		b.WriteString(prefix + branch + label(a) + "\n")
		child := prefix
		switch branch {
		case "├── ":
			child += "│   "
		case "└── ":
			child += "    "
		}
		for i, c := range a.Children {
			if i == len(a.Children)-1 {
				walk(c, child, "└── ")
			} else {
				walk(c, child, "├── ")
			}
		}
	}
	walk(root, "", "")
	return b.String()
}

// NodeLabel is the text of a node of the parse tree when it is drawn: a non-terminal with the number of
// its production, or a token with its text.
func NodeLabel(g *grammar.Grammar, n *Node) string {
	if n.Leaf() {
		if n.Symbol == g.End {
			return "$"
		}
		if g.Symbols[n.Symbol].Literal {
			return g.Name(n.Symbol)
		}
		return g.Bare(n.Symbol) + " " + n.Token.Text
	}
	if len(n.Children) == 0 {
		return g.Bare(n.Symbol) + " (" + strconv.Itoa(n.Prod) + ") ε"
	}
	return g.Bare(n.Symbol) + " (" + strconv.Itoa(n.Prod) + ")"
}

// DrawTree draws the parse tree; label gives the text of each node.
func DrawTree(root *Node, label func(*Node) string) string {
	var b strings.Builder
	var walk func(n *Node, prefix, branch string)
	walk = func(n *Node, prefix, branch string) {
		b.WriteString(prefix + branch + label(n) + "\n")
		child := prefix
		switch branch {
		case "├── ":
			child += "│   "
		case "└── ":
			child += "    "
		}
		for i, c := range n.Children {
			if i == len(n.Children)-1 {
				walk(c, child, "└── ")
			} else {
				walk(c, child, "├── ")
			}
		}
	}
	walk(root, "", "")
	return b.String()
}

// Yield returns the tokens at the leaves of a parse tree, from left to right: the input it was built
// from, without the end marker.
func Yield(n *Node) []Token {
	if n.Leaf() {
		return []Token{n.Token}
	}
	var out []Token
	for _, c := range n.Children {
		out = append(out, Yield(c)...)
	}
	return out
}
