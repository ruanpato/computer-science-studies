// Package grammar reads context-free grammars from text and computes the sets that bottom-up parsers
// are built from: the symbols that derive the empty string, FIRST and FOLLOW.
//
// A grammar file has one rule per non-terminal, with alternatives separated by |:
//
//	# the textbook expressions
//	E -> E "+" T   @Add
//	   | T
//	T -> T "*" F   @Mul
//	   | F
//	F -> "(" E ")"
//	   | id
//
// A symbol that appears on the left of a rule is a non-terminal; every other symbol is a terminal. A
// terminal in quotes is a literal, written as it appears in the input; a terminal written as a bare name
// is a token kind of the lexer, such as IDENT. ε (or %empty) is the empty alternative. @Name at the end
// of an alternative names the node that the production builds in the abstract syntax tree. Directives:
//
//	%start name       the start symbol (by default, the left side of the first rule)
//	%lexer name       the lexer that turns the input into terminals (by default, the words of the grammar)
//	%list a b ...     non-terminals whose nodes are flattened into their parent in the abstract tree
package grammar

import (
	"fmt"
	"strconv"
	"strings"
)

// Symbol is a terminal or a non-terminal of a grammar. The terminals come first, in the order they
// first appear, then End; the non-terminals follow, the augmented start symbol first.
type Symbol int

// SymbolInfo describes a symbol.
type SymbolInfo struct {
	Name     string // a name as written, or the text of a literal without its quotes
	Terminal bool
	Literal  bool // a terminal written in quotes
	Line     int  // the line where it first appears; 0 for the symbols the grammar adds
}

// Production is one alternative of a rule: Left → Right.
type Production struct {
	Index int
	Left  Symbol
	Right []Symbol // empty for an ε-production
	Label string   // the name written after @, or ""
	Line  int      // 0 for the augmented production
}

// Issue is an error or a warning about a grammar, at a line and column of its file (0 when it has no
// place).
type Issue struct {
	File         string
	Line, Column int
	Message      string
}

func (e *Issue) Error() string {
	if e.Line == 0 {
		return fmt.Sprintf("%s: %s", e.File, e.Message)
	}
	return fmt.Sprintf("%s:%d:%d: %s", e.File, e.Line, e.Column, e.Message)
}

// Grammar is an augmented context-free grammar: Productions[0] is Start → s, where s is the start symbol
// of the file.
type Grammar struct {
	File        string // the name of the file it was read from
	Symbols     []SymbolInfo
	Productions []Production
	Start       Symbol // the augmented start symbol
	End         Symbol // $, the end of the input
	Lexer       string // the %lexer directive, or ""
	Lists       map[Symbol]bool
	Warnings    []*Issue

	numTerminals int
	byLeft       [][]int // the productions of each non-terminal, by symbol
	nullable     []bool
	first        []Set
	follow       []Set
}

// NumTerminals is the number of terminals, End included.
func (g *Grammar) NumTerminals() int { return g.numTerminals }

// NumNonterminals is the number of non-terminals, the augmented start symbol included.
func (g *Grammar) NumNonterminals() int { return len(g.Symbols) - g.numTerminals }

// IsTerminal reports whether s is a terminal.
func (g *Grammar) IsTerminal(s Symbol) bool { return int(s) < g.numTerminals }

// Terminals returns the terminals in order, End last.
func (g *Grammar) Terminals() []Symbol {
	out := make([]Symbol, g.numTerminals)
	for i := range out {
		out[i] = Symbol(i)
	}
	return out
}

// Nonterminals returns the non-terminals in order, the augmented start symbol first.
func (g *Grammar) Nonterminals() []Symbol {
	out := make([]Symbol, 0, g.NumNonterminals())
	for s := g.numTerminals; s < len(g.Symbols); s++ {
		out = append(out, Symbol(s))
	}
	return out
}

// NonterminalIndex is the position of a non-terminal among the non-terminals, from 0.
func (g *Grammar) NonterminalIndex(s Symbol) int { return int(s) - g.numTerminals }

// ProductionsOf returns the indices of the productions of a non-terminal, in the order of the file.
func (g *Grammar) ProductionsOf(s Symbol) []int { return g.byLeft[s] }

// Name returns how a symbol is written: a literal in quotes, any other symbol by its name.
func (g *Grammar) Name(s Symbol) string {
	info := g.Symbols[s]
	if info.Literal {
		return strconv.Quote(info.Name)
	}
	return info.Name
}

// Bare returns a symbol without quotes, for the headers of a table.
func (g *Grammar) Bare(s Symbol) string { return g.Symbols[s].Name }

// Lookup finds a non-terminal or a named terminal by its name.
func (g *Grammar) Lookup(name string) (Symbol, bool) {
	for i, info := range g.Symbols {
		if info.Name == name && !info.Literal {
			return Symbol(i), true
		}
	}
	return 0, false
}

// Literal finds a literal terminal by its text.
func (g *Grammar) Literal(text string) (Symbol, bool) {
	for i, info := range g.Symbols {
		if info.Name == text && info.Literal {
			return Symbol(i), true
		}
	}
	return 0, false
}

// FormatProduction writes a production as A → X Y Z, with ε for an empty right side.
func (g *Grammar) FormatProduction(p int) string {
	return g.FormatItem(p, -1)
}

// FormatItem writes a production with a dot before the symbol at position dot (an LR(0) item); a
// negative dot writes the production alone.
func (g *Grammar) FormatItem(p, dot int) string {
	prod := g.Productions[p]
	var b strings.Builder
	b.WriteString(g.Name(prod.Left))
	b.WriteString(" →")
	for i, s := range prod.Right {
		if i == dot {
			b.WriteString(" ·")
		}
		b.WriteString(" ")
		b.WriteString(g.Name(s))
	}
	if len(prod.Right) == 0 && dot < 0 {
		b.WriteString(" ε")
	}
	if dot >= 0 && dot == len(prod.Right) {
		b.WriteString(" ·")
	}
	return b.String()
}

// String writes the grammar back as a numbered list of productions.
func (g *Grammar) String() string {
	var b strings.Builder
	for i := range g.Productions {
		fmt.Fprintf(&b, "%3d  %s\n", i, g.FormatProduction(i))
	}
	return b.String()
}
