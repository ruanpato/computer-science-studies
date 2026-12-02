package cfg

import (
	"fmt"
	"slices"
	"strconv"
	"strings"
	"unicode"
	"unicode/utf8"

	"github.com/ruanpato/computer-science-studies/compilers/front-end/grammar"
)

// Kind says what a symbol is.
type Kind uint8

const (
	Nonterminal Kind = iota
	Literal          // a terminal written in quotes, as "+"
	Token            // a terminal written by name, as id
)

// Symbol is a terminal or a non-terminal. Symbols compare with ==.
type Symbol struct {
	Kind Kind
	Name string // without quotes
}

// Terminal reports whether the symbol is a terminal.
func (s Symbol) Terminal() bool { return s.Kind != Nonterminal }

// String writes the symbol as a grammar file does: a literal in quotes, anything else by its name.
func (s Symbol) String() string {
	if s.Kind == Literal {
		return strconv.Quote(s.Name)
	}
	return s.Name
}

// Production is one alternative of a rule, Left → Right; an empty Right is ε.
type Production struct {
	Left  Symbol
	Right []Symbol
}

func (p Production) String() string { return p.Left.String() + " → " + FormatSymbols(p.Right) }

// FormatSymbols writes a string of symbols separated by spaces, or ε.
func FormatSymbols(symbols []Symbol) string {
	if len(symbols) == 0 {
		return "ε"
	}
	names := make([]string, len(symbols))
	for i, s := range symbols {
		names[i] = s.String()
	}
	return strings.Join(names, " ")
}

// FormatWord writes a word of terminals without quotes: together when each is one character, as in
// (()), and separated by spaces otherwise, as in id + id. The empty word is ε.
func FormatWord(word []Symbol) string {
	if len(word) == 0 {
		return "ε"
	}
	names := make([]string, len(word))
	sep := ""
	for i, s := range word {
		names[i] = s.Name
		if utf8.RuneCountInString(s.Name) > 1 {
			sep = " "
		}
	}
	return strings.Join(names, sep)
}

// Grammar is a context-free grammar.
type Grammar struct {
	Start       Symbol
	Productions []Production
	Lexer       string // the %lexer directive of the file, or ""
}

// Parse reads a grammar in the text format of compilers/front-end (see its package grammar); name is the
// name of the file, for messages. Labels (@Add) and %list, which shape the abstract syntax tree of the
// compiler, do not change the language and are dropped. The error is a *grammar.Issue, with its line and
// column.
func Parse(name, text string) (*Grammar, error) {
	parsed, err := grammar.Parse(name, text)
	if err != nil {
		return nil, err
	}
	return FromParsed(parsed), nil
}

// FromParsed copies a grammar of the compiler's front end, without the start production it adds.
func FromParsed(parsed *grammar.Grammar) *Grammar {
	g := &Grammar{Start: FromSymbol(parsed, parsed.Productions[0].Right[0]), Lexer: parsed.Lexer}
	for _, p := range parsed.Productions[1:] {
		right := make([]Symbol, len(p.Right))
		for i, s := range p.Right {
			right[i] = FromSymbol(parsed, s)
		}
		g.Productions = append(g.Productions, Production{FromSymbol(parsed, p.Left), right})
	}
	return g
}

// FromSymbol is the symbol of this package for a symbol of the compiler's front end.
func FromSymbol(parsed *grammar.Grammar, s grammar.Symbol) Symbol {
	info := parsed.Symbols[s]
	switch {
	case !info.Terminal:
		return Symbol{Nonterminal, info.Name}
	case info.Literal:
		return Symbol{Literal, info.Name}
	}
	return Symbol{Token, info.Name}
}

// Nonterminals returns the non-terminals, in the order of their first rule; any that has no rule comes
// last.
func (g *Grammar) Nonterminals() []Symbol {
	var out []Symbol
	seen := map[Symbol]bool{}
	add := func(s Symbol) {
		if !s.Terminal() && !seen[s] {
			seen[s] = true
			out = append(out, s)
		}
	}
	for _, p := range g.Productions {
		add(p.Left)
	}
	add(g.Start)
	for _, p := range g.Productions {
		for _, s := range p.Right {
			add(s)
		}
	}
	return out
}

// Terminals returns the terminals, in the order they first appear.
func (g *Grammar) Terminals() []Symbol {
	var out []Symbol
	seen := map[Symbol]bool{}
	for _, p := range g.Productions {
		for _, s := range p.Right {
			if s.Terminal() && !seen[s] {
				seen[s] = true
				out = append(out, s)
			}
		}
	}
	return out
}

// Alternatives returns the right sides of a non-terminal.
func (g *Grammar) Alternatives(left Symbol) [][]Symbol {
	var out [][]Symbol
	for _, p := range g.Productions {
		if p.Left == left {
			out = append(out, p.Right)
		}
	}
	return out
}

// Format writes the grammar in the text format that [Parse] reads, one alternative per line. A grammar
// without productions, which generates no word, becomes a comment.
func (g *Grammar) Format() string {
	if len(g.Productions) == 0 {
		return "# the empty language: " + g.Start.String() + " derives no word\n"
	}
	var b strings.Builder
	if g.Lexer != "" {
		fmt.Fprintf(&b, "%%lexer %s\n", g.Lexer)
	}
	lefts := g.Nonterminals()
	if lefts[0] != g.Start {
		fmt.Fprintf(&b, "%%start %s\n", g.Start)
	}
	width := 0
	for _, left := range lefts {
		width = max(width, utf8.RuneCountInString(left.Name))
	}
	for _, left := range lefts {
		for i, right := range g.Alternatives(left) {
			if i == 0 {
				fmt.Fprintf(&b, "%s%s -> %s\n", left, strings.Repeat(" ", width-utf8.RuneCountInString(left.Name)), FormatSymbols(right))
			} else {
				fmt.Fprintf(&b, "%s  | %s\n", strings.Repeat(" ", width), FormatSymbols(right))
			}
		}
	}
	return b.String()
}

// Tokenize reads a word: at each place it takes the longest terminal whose name is written there, and it
// skips blanks.
func (g *Grammar) Tokenize(text string) ([]Symbol, error) { return tokenize(g.Terminals(), text) }

func tokenize(terminals []Symbol, text string) ([]Symbol, error) {
	word := []Symbol{}
	for i := 0; i < len(text); {
		best := Symbol{}
		for _, t := range terminals {
			if len(t.Name) > len(best.Name) && strings.HasPrefix(text[i:], t.Name) {
				best = t
			}
		}
		r, size := utf8.DecodeRuneInString(text[i:])
		switch {
		case best.Name != "":
			word = append(word, best)
			i += len(best.Name)
		case unicode.IsSpace(r):
			i += size
		default:
			names := make([]string, len(terminals))
			for i, t := range terminals {
				names[i] = t.Name
			}
			return nil, fmt.Errorf("no terminal starts at %q in %q; the terminals are %s", r, text, strings.Join(names, " "))
		}
	}
	return word, nil
}

// clone copies a grammar, so that its productions can be changed.
func (g *Grammar) clone() *Grammar {
	out := *g
	out.Productions = make([]Production, len(g.Productions))
	for i, p := range g.Productions {
		out.Productions[i] = Production{p.Left, slices.Clone(p.Right)}
	}
	return &out
}

// with returns a grammar with other productions, grouped by left side, without repetitions. The groups
// follow the order in which the left sides first appear.
func (g *Grammar) with(productions []Production) *Grammar {
	out := &Grammar{Start: g.Start, Lexer: g.Lexer}
	groups := map[Symbol][]Production{}
	var order []Symbol
	seen := map[string]bool{}
	for _, p := range productions {
		key := p.String()
		if seen[key] {
			continue
		}
		seen[key] = true
		if groups[p.Left] == nil {
			order = append(order, p.Left)
		}
		groups[p.Left] = append(groups[p.Left], p)
	}
	for _, left := range order {
		out.Productions = append(out.Productions, groups[left]...)
	}
	return out
}

// namer makes names that no symbol of a grammar has.
type namer map[string]bool

func newNamer(g *Grammar) namer {
	n := namer{}
	for _, s := range append(g.Nonterminals(), g.Terminals()...) {
		n[s.Name] = true
	}
	return n
}

// fresh returns base, or base followed by as many copies of mark as it takes to make it new.
func (n namer) fresh(base, mark string) Symbol {
	for n[base] {
		base += mark
	}
	n[base] = true
	return Symbol{Nonterminal, base}
}
