// Package handwritten is a lexical analyser for Tatu written by hand, with a switch on the next
// character instead of a table. It gives the same tokens and errors as the generated package tatu, and
// serves as a second reference in the tests and as the baseline of the benchmarks.
package handwritten

import (
	"strings"
	"unicode/utf8"

	"github.com/ruanpato/computer-science-studies/theory-of-computation/lexer-generator/tatu"
)

var keywords = map[string]tatu.Kind{
	"int": tatu.INT, "bool": tatu.BOOL, "void": tatu.VOID, "if": tatu.IF, "else": tatu.ELSE,
	"while": tatu.WHILE, "return": tatu.RETURN, "true": tatu.TRUE, "false": tatu.FALSE,
}

// twoChar holds the operators of two characters, which win over their first character alone.
var twoChar = map[string]tatu.Kind{
	"==": tatu.EQ, "!=": tatu.NE, "<=": tatu.LE, ">=": tatu.GE, "&&": tatu.AND, "||": tatu.OR,
}

var oneChar = map[byte]tatu.Kind{
	'=': tatu.ASSIGN, '<': tatu.LT, '>': tatu.GT, '!': tatu.NOT, '+': tatu.PLUS, '-': tatu.MINUS,
	'*': tatu.STAR, '/': tatu.SLASH, '%': tatu.PERCENT, '(': tatu.LPAREN, ')': tatu.RPAREN,
	'{': tatu.LBRACE, '}': tatu.RBRACE, ',': tatu.COMMA, ';': tatu.SEMI,
}

func isLetter(c byte) bool { return c >= 'a' && c <= 'z' || c >= 'A' && c <= 'Z' || c == '_' }
func isDigit(c byte) bool  { return c >= '0' && c <= '9' }
func isBlank(c byte) bool  { return c == ' ' || c == '\t' || c == '\r' || c == '\n' }

// Scanner reads the tokens of a Tatu input one at a time, as tatu.Scanner does.
type Scanner struct {
	src string
	pos tatu.Pos
}

// NewScanner returns a scanner over the input.
func NewScanner(src string) *Scanner { return &Scanner{src: src, pos: tatu.Pos{Line: 1, Column: 1}} }

func (s *Scanner) advance(end int) {
	for _, r := range s.src[s.pos.Offset:end] {
		if r == '\n' {
			s.pos.Line++
			s.pos.Column = 1
		} else {
			s.pos.Column++
		}
	}
	s.pos.Offset = end
}

// Next returns the next token, or a *tatu.Error after which the scanner skips one character.
func (s *Scanner) Next() (tatu.Token, error) {
	src := s.src
	for s.pos.Offset < len(src) {
		i := s.pos.Offset
		c := src[i]
		kind, end := tatu.EOF, i
		switch {
		case isBlank(c):
			end = i + 1
			for end < len(src) && isBlank(src[end]) {
				end++
			}
			kind = tatu.SPACE
		case strings.HasPrefix(src[i:], "//"):
			end = strings.IndexByte(src[i:], '\n')
			if end < 0 {
				end = len(src)
			} else {
				end += i
			}
			kind = tatu.LINE_COMMENT
		case strings.HasPrefix(src[i:], "/*"):
			// A comment ends at the first */; without one, the / is a token of its own.
			if close := strings.Index(src[i+2:], "*/"); close >= 0 {
				kind, end = tatu.BLOCK_COMMENT, i+2+close+2
			} else {
				kind, end = tatu.SLASH, i+1
			}
		case isLetter(c):
			end = i + 1
			for end < len(src) && (isLetter(src[end]) || isDigit(src[end])) {
				end++
			}
			kind = tatu.IDENT
			if k, ok := keywords[src[i:end]]; ok {
				kind = k
			}
		case isDigit(c):
			end = i + 1
			for end < len(src) && isDigit(src[end]) {
				end++
			}
			kind = tatu.NUMBER
		default:
			if i+2 <= len(src) {
				if k, ok := twoChar[src[i:i+2]]; ok {
					kind, end = k, i+2
					break
				}
			}
			if k, ok := oneChar[c]; ok {
				kind, end = k, i+1
			}
		}
		start := s.pos
		if kind == tatu.EOF {
			_, w := utf8.DecodeRuneInString(src[i:])
			s.advance(i + w)
			return tatu.Token{}, &tatu.Error{Pos: start, Text: src[i : i+w]}
		}
		s.advance(end)
		if !kind.Skipped() {
			return tatu.Token{Kind: kind, Text: src[i:end], Pos: start}, nil
		}
	}
	return tatu.Token{Kind: tatu.EOF, Pos: s.pos}, nil
}

// Tokenize scans the whole input, as tatu.Tokenize does.
func Tokenize(src string) ([]tatu.Token, []*tatu.Error) {
	s := NewScanner(src)
	var tokens []tatu.Token
	var errs []*tatu.Error
	for {
		tok, err := s.Next()
		if err != nil {
			errs = append(errs, err.(*tatu.Error))
			continue
		}
		tokens = append(tokens, tok)
		if tok.Kind == tatu.EOF {
			return tokens, errs
		}
	}
}
