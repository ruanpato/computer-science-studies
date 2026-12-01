// Package parser runs an LR parsing table over a list of tokens and builds the syntax tree: the parse
// tree, with one node per production used, and the abstract syntax tree derived from it by the labels
// and lists of the grammar.
package parser

import (
	"fmt"
	"strconv"
	"strings"

	"github.com/ruanpato/computer-science-studies/compilers/front-end/grammar"
	"github.com/ruanpato/computer-science-studies/compilers/front-end/lr"
)

// Pos is a place in the input: a byte offset from 0, and a line and a column counted from 1.
type Pos struct {
	Offset, Line, Column int
}

func (p Pos) String() string { return strconv.Itoa(p.Line) + ":" + strconv.Itoa(p.Column) }

// Token is a terminal of the grammar as the lexer found it.
type Token struct {
	Term grammar.Symbol
	Text string
	Pos  Pos
}

// Node is a node of the parse tree: a token, or a non-terminal with the production that built it and
// one child per symbol of its right side.
type Node struct {
	Symbol   grammar.Symbol
	Prod     int // the production, or -1 for a token
	Token    Token
	Children []*Node
	Pos      Pos // where its first token is; for an empty production, where the next token is
}

// Leaf reports whether the node is a token.
func (n *Node) Leaf() bool { return n.Prod < 0 }

// Step is one move of the parser, for a trace.
type Step struct {
	States    []int            // the stack of states, bottom first
	Symbols   []grammar.Symbol // the symbols between them: Symbols[i] led to States[i+1]
	Lookahead Token
	Rest      []Token // the input after the lookahead
	Action    lr.Action
}

// SyntaxError is a token that no action of the table accepts.
type SyntaxError struct {
	G        *grammar.Grammar
	Found    Token
	Expected []grammar.Symbol // the terminals that would have been accepted there
}

func (e *SyntaxError) Error() string {
	return fmt.Sprintf("%s: syntax error: %s", e.Found.Pos, e.Message())
}

// Message describes the error without its position: what came and what was expected.
func (e *SyntaxError) Message() string {
	return fmt.Sprintf("unexpected %s; expected %s", Describe(e.G, e.Found), Alternatives(e.G, e.Expected))
}

// Describe names a token for a message: the end of the input, a literal, or a kind with its text.
func Describe(g *grammar.Grammar, t Token) string {
	switch {
	case t.Term == g.End:
		return "end of input"
	case g.Symbols[t.Term].Literal:
		return g.Name(t.Term)
	case t.Text != "" && t.Text != g.Symbols[t.Term].Name:
		return fmt.Sprintf("%s %s", g.Name(t.Term), strconv.Quote(t.Text))
	}
	return g.Name(t.Term)
}

// Alternatives lists terminals as a, b or c.
func Alternatives(g *grammar.Grammar, terms []grammar.Symbol) string {
	names := make([]string, len(terms))
	for i, t := range terms {
		names[i] = g.Name(t)
		if t == g.End {
			names[i] = "end of input"
		}
	}
	switch len(names) {
	case 0:
		return "nothing"
	case 1:
		return names[0]
	}
	return strings.Join(names[:len(names)-1], ", ") + " or " + names[len(names)-1]
}

// Options change how Parse runs.
type Options struct {
	Trace func(Step) // called before each move, when not nil
}

// Parse runs the table over the tokens and returns the parse tree. The tokens end with a token of the
// terminal End; Parse adds one when they do not. The error, when there is one, is a *SyntaxError at the
// first token the table rejects.
func Parse(t *lr.Table, tokens []Token, opt Options) (*Node, error) {
	g := t.G
	if len(tokens) == 0 || tokens[len(tokens)-1].Term != g.End {
		var pos Pos
		if len(tokens) > 0 {
			last := tokens[len(tokens)-1]
			pos = last.Pos
			pos.Offset += len(last.Text)
			pos.Column += len([]rune(last.Text))
		} else {
			pos = Pos{Line: 1, Column: 1}
		}
		tokens = append(tokens, Token{Term: g.End, Pos: pos})
	}
	states := []int{0}
	var symbols []grammar.Symbol
	var nodes []*Node
	i := 0
	// The stack as it was when the lookahead was read: the reductions made on it may be wrong ones, which
	// SLR allows, so the expected terminals are worked out from here.
	seen := append([]int(nil), states...)
	for {
		look := tokens[i]
		top := states[len(states)-1]
		act := t.Action(top, look.Term)
		if opt.Trace != nil {
			opt.Trace(Step{
				States:    append([]int(nil), states...),
				Symbols:   append([]grammar.Symbol(nil), symbols...),
				Lookahead: look,
				Rest:      tokens[i+1:],
				Action:    act,
			})
		}
		switch act.Kind {
		case lr.Shift:
			states = append(states, act.N)
			symbols = append(symbols, look.Term)
			nodes = append(nodes, &Node{Symbol: look.Term, Prod: -1, Token: look, Pos: look.Pos})
			i++
			seen = append(seen[:0], states...)
		case lr.Reduce:
			p := g.Productions[act.N]
			n := len(p.Right)
			node := &Node{Symbol: p.Left, Prod: act.N, Pos: look.Pos}
			node.Children = append([]*Node(nil), nodes[len(nodes)-n:]...)
			if n > 0 {
				node.Pos = node.Children[0].Pos
			}
			states = states[:len(states)-n]
			symbols = symbols[:len(symbols)-n]
			nodes = nodes[:len(nodes)-n]
			to := t.Goto(states[len(states)-1], p.Left)
			states = append(states, to)
			symbols = append(symbols, p.Left)
			nodes = append(nodes, node)
		case lr.Accept:
			return nodes[0], nil
		default:
			return nil, &SyntaxError{G: g, Found: look, Expected: Expected(t, seen)}
		}
	}
}

// Expected returns the terminals that the parser would shift, or accept, from a stack of states: for
// each terminal it makes the reductions the table asks for on a copy of the stack and sees whether a
// shift comes at the end.
func Expected(t *lr.Table, stack []int) []grammar.Symbol {
	g := t.G
	var out []grammar.Symbol
	for _, term := range g.Terminals() {
		if accepts(t, stack, term) {
			out = append(out, term)
		}
	}
	return out
}

func accepts(t *lr.Table, stack []int, term grammar.Symbol) bool {
	states := append([]int(nil), stack...)
	for range 100000 {
		act := t.Action(states[len(states)-1], term)
		switch act.Kind {
		case lr.Shift, lr.Accept:
			return true
		case lr.Error:
			return false
		}
		p := t.G.Productions[act.N]
		states = states[:len(states)-len(p.Right)]
		to := t.Goto(states[len(states)-1], p.Left)
		if to < 0 {
			return false
		}
		states = append(states, to)
	}
	return false
}
