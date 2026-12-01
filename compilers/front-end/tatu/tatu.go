// Package tatu is the front end of Tatu, the small language of the compiler track: the lexer that
// lexgen generated from tatu.lex, the grammar in examples/tatu.grammar and its SLR(1) table. Parse turns
// a program into its parse tree and its abstract syntax tree, which the semantic analysis annotates.
package tatu

import (
	"fmt"
	"strconv"
	"strings"
	"sync"

	"github.com/ruanpato/computer-science-studies/compilers/front-end/examples"
	"github.com/ruanpato/computer-science-studies/compilers/front-end/grammar"
	"github.com/ruanpato/computer-science-studies/compilers/front-end/lr"
	"github.com/ruanpato/computer-science-studies/compilers/front-end/parser"
	lexer "github.com/ruanpato/computer-science-studies/theory-of-computation/lexer-generator/tatu"
)

// Binding maps the token kinds of the Tatu lexer to the terminals of a grammar.
type Binding map[lexer.Kind]grammar.Symbol

// Bind finds, for each terminal of a grammar, the token kind of the Tatu lexer: a terminal written by
// name must be the name of a kind, such as IDENT, and a literal must scan as exactly one token, as "("
// scans as LPAREN. Two spellings of one kind are an error, and so is a kind that skip rules drop.
func Bind(g *grammar.Grammar) (Binding, error) {
	b := Binding{}
	names := map[string]lexer.Kind{}
	for k := lexer.Kind(0); !strings.HasPrefix(k.String(), "Kind("); k++ {
		names[k.String()] = k
	}
	for _, t := range g.Terminals() {
		if t == g.End {
			continue
		}
		info := g.Symbols[t]
		var kind lexer.Kind
		if info.Literal {
			tokens, errs := lexer.Tokenize(info.Name)
			if len(errs) > 0 || len(tokens) != 2 || tokens[0].Text != info.Name {
				return nil, &grammar.Issue{File: g.File, Line: info.Line, Column: 1,
					Message: fmt.Sprintf("%s is not one token of Tatu", g.Name(t))}
			}
			kind = tokens[0].Kind
		} else {
			k, ok := names[info.Name]
			if !ok {
				return nil, &grammar.Issue{File: g.File, Line: info.Line, Column: 1,
					Message: fmt.Sprintf("%s is not a token of Tatu; the tokens are named in tatu.lex, such as IDENT and NUMBER", info.Name)}
			}
			kind = k
		}
		if kind.Skipped() {
			return nil, &grammar.Issue{File: g.File, Line: info.Line, Column: 1,
				Message: fmt.Sprintf("%s is dropped by the lexer and never reaches the parser", g.Name(t))}
		}
		if other, dup := b[kind]; dup {
			return nil, &grammar.Issue{File: g.File, Line: info.Line, Column: 1,
				Message: fmt.Sprintf("%s and %s are the same token, %s; write it one way", g.Name(other), g.Name(t), kind)}
		}
		b[kind] = t
	}
	return b, nil
}

// LexicalErrors are the errors of the Tatu lexer in one input, in order.
type LexicalErrors []*lexer.Error

func (e LexicalErrors) Error() string {
	lines := make([]string, len(e))
	for i, err := range e {
		lines[i] = err.Pos.String() + ": " + err.Message()
	}
	return strings.Join(lines, "\n")
}

// UnusedToken is a token of the lexer that the grammar has no terminal for.
type UnusedToken struct {
	Token lexer.Token
}

func (e *UnusedToken) Error() string {
	return fmt.Sprintf("%s: the grammar has no terminal for %s %s", e.Token.Pos, e.Token.Kind, strconv.Quote(e.Token.Text))
}

// Tokens scans a program with the Tatu lexer and turns its tokens into terminals of the grammar. The
// error is LexicalErrors, with every lexical error of the input, or an *UnusedToken.
func Tokens(g *grammar.Grammar, b Binding, src string) ([]parser.Token, error) {
	raw, errs := lexer.Tokenize(src)
	if len(errs) > 0 {
		return nil, LexicalErrors(errs)
	}
	out := make([]parser.Token, 0, len(raw))
	for _, tok := range raw {
		pos := parser.Pos{Offset: tok.Pos.Offset, Line: tok.Pos.Line, Column: tok.Pos.Column}
		if tok.Kind == lexer.EOF {
			out = append(out, parser.Token{Term: g.End, Pos: pos})
			continue
		}
		term, ok := b[tok.Kind]
		if !ok {
			return nil, &UnusedToken{Token: tok}
		}
		out = append(out, parser.Token{Term: term, Text: tok.Text, Pos: pos})
	}
	return out, nil
}

var (
	once    sync.Once
	theG    *grammar.Grammar
	theB    Binding
	theT    *lr.Table
	loadErr error
)

func load() {
	g, err := grammar.Parse("tatu.grammar", examples.TatuGrammar)
	if err != nil {
		loadErr = err
		return
	}
	b, err := Bind(g)
	if err != nil {
		loadErr = err
		return
	}
	t := lr.SLR(lr.LR0(g))
	if len(t.Conflicts) > 0 {
		loadErr = fmt.Errorf("tatu.grammar: the SLR(1) table has %d conflicts", len(t.Conflicts))
		return
	}
	theG, theB, theT = g, b, t
}

// Grammar returns the grammar of Tatu.
func Grammar() *grammar.Grammar { once.Do(load); mustLoad(); return theG }

// Table returns the SLR(1) table of Tatu.
func Table() *lr.Table { once.Do(load); mustLoad(); return theT }

func mustLoad() {
	if loadErr != nil {
		panic(loadErr)
	}
}

// Result is a parsed program: its parse tree, where each node knows the production that built it, and
// its abstract syntax tree.
type Result struct {
	Grammar *grammar.Grammar
	Tree    *parser.Node
	AST     *parser.AST
}

// Parse reads a Tatu program. The error is LexicalErrors when the lexer rejects the input, and a
// *parser.SyntaxError, with the line, the column and the expected tokens, when the parser does.
func Parse(src string) (*Result, error) {
	g, t := Grammar(), Table()
	tokens, err := Tokens(g, theB, src)
	if err != nil {
		return nil, err
	}
	tree, err := parser.Parse(t, tokens, parser.Options{})
	if err != nil {
		return nil, err
	}
	return &Result{Grammar: g, Tree: tree, AST: parser.Abstract(g, tree)}, nil
}
