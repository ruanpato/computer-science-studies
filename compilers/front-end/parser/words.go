package parser

import (
	"fmt"
	"strconv"
	"strings"
	"unicode"
	"unicode/utf8"

	"github.com/ruanpato/computer-science-studies/compilers/front-end/grammar"
)

// LexicalError is a place where the lexer found no token.
type LexicalError struct {
	Pos  Pos
	Text string
}

func (e *LexicalError) Error() string { return e.Pos.String() + ": " + e.Message() }

// Message describes the error without its position.
func (e *LexicalError) Message() string {
	return fmt.Sprintf("unexpected %s", strconv.Quote(e.Text))
}

// Words is the lexer of a grammar without a %lexer directive: it skips white space and, at each place,
// takes the longest terminal of the grammar written there, a literal by its text and any other terminal
// by its name. "id + id * id" gives five tokens of the textbook grammar. A place where no terminal is
// written is an error that skips one character.
func Words(g *grammar.Grammar, src string) ([]Token, []*LexicalError) {
	var tokens []Token
	var errs []*LexicalError
	pos := Pos{Line: 1, Column: 1}
	move := func(text string) {
		for _, r := range text {
			if r == '\n' {
				pos.Line++
				pos.Column = 1
			} else {
				pos.Column++
			}
		}
		pos.Offset += len(text)
	}
	for pos.Offset < len(src) {
		r, w := utf8.DecodeRuneInString(src[pos.Offset:])
		if unicode.IsSpace(r) {
			move(src[pos.Offset : pos.Offset+w])
			continue
		}
		best, length := grammar.Symbol(-1), 0
		for _, t := range g.Terminals() {
			if t == g.End {
				continue
			}
			text := g.Symbols[t].Name
			if len(text) > length && strings.HasPrefix(src[pos.Offset:], text) {
				best, length = t, len(text)
			}
		}
		if best < 0 {
			errs = append(errs, &LexicalError{Pos: pos, Text: src[pos.Offset : pos.Offset+w]})
			move(src[pos.Offset : pos.Offset+w])
			continue
		}
		tokens = append(tokens, Token{Term: best, Text: src[pos.Offset : pos.Offset+length], Pos: pos})
		move(src[pos.Offset : pos.Offset+length])
	}
	tokens = append(tokens, Token{Term: g.End, Pos: pos})
	return tokens, errs
}
