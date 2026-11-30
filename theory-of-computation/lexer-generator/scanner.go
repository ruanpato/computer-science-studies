package lexgen

import (
	"fmt"
	"strconv"
	"unicode/utf8"
)

// EOF is the rule number of the token at the end of the input.
const EOF = -1

// Pos is a position in the input: a byte offset from 0, and a line and a column counted from 1. A
// column counts characters, so a tab or an accented letter is one column.
type Pos struct {
	Offset, Line, Column int
}

func (p Pos) String() string { return strconv.Itoa(p.Line) + ":" + strconv.Itoa(p.Column) }

// Token is one token of the input.
type Token struct {
	Rule int    // the number of the rule that matched it, in the order of the specification, or EOF
	Name string // the name of that rule, or "EOF"
	Text string // the characters it matched
	Pos  Pos    // where it starts
}

// Error is a lexical error: no rule matches any prefix of the input from Pos.
type Error struct {
	Pos  Pos
	Text string // the characters the scanner read before it got stuck, the first one included
}

func (e *Error) Error() string {
	return fmt.Sprintf("line %d, column %d: %s", e.Pos.Line, e.Pos.Column, e.Message())
}

// Message describes the error without its position.
func (e *Error) Message() string {
	first, _ := utf8.DecodeRuneInString(e.Text)
	if utf8.RuneCountInString(e.Text) <= 1 {
		return fmt.Sprintf("unexpected %s", quoteRune(first))
	}
	text := []rune(e.Text)
	shown := strconv.Quote(string(text[:min(len(text), 20)]))
	if len(text) > 20 {
		shown += "…"
	}
	return fmt.Sprintf("unexpected %s: no rule matches %s or a prefix of it", quoteRune(first), shown)
}

func quoteRune(r rune) string {
	if r == utf8.RuneError {
		return "an invalid byte"
	}
	return strconv.QuoteRune(r)
}

// Step is one move of the scanner while it reads a token, for traces.
type Step struct {
	Rune  rune
	Class int
	From  int
	To    int // -1 when the scanner is stuck
	Rule  int // the rule state To accepts, or -1
}

// Scanner reads the tokens of an input one at a time.
type Scanner struct {
	lexer *Lexer
	src   string
	pos   Pos

	// KeepSkipped makes Next return the tokens of skip rules too.
	KeepSkipped bool
	// Steps, when Trace is set, holds the moves the scanner made for the last token or error, the
	// moves past the end of the token included.
	Trace bool
	Steps []Step
}

// Scanner returns a scanner over the input.
func (l *Lexer) Scanner(src string) *Scanner {
	return &Scanner{lexer: l, src: src, pos: Pos{Line: 1, Column: 1}}
}

// Next returns the next token. At the end of the input it returns a token with rule EOF, as many times
// as it is called. When no rule matches at the current position it returns an [*Error] and skips one
// character, so the next call goes on from the character after it.
//
// The scanner takes the longest prefix that some rule matches, and among the rules that match that
// prefix, the one written first: it runs the DFA as far as it can, remembers the last accepting state
// it passed, and goes back to it.
func (s *Scanner) Next() (Token, error) {
	t := s.lexer.Table
	for {
		start := s.pos
		if start.Offset >= len(s.src) {
			return Token{Rule: EOF, Name: "EOF", Pos: start}, nil
		}
		s.Steps = s.Steps[:0]
		state, rule, end := t.Start, -1, start.Offset
		i := start.Offset
		for i < len(s.src) {
			r, w := utf8.DecodeRuneInString(s.src[i:])
			class := t.Class(r)
			to := t.Next[state][class]
			if s.Trace {
				acc := -1
				if to >= 0 {
					acc = t.Accept[to]
				}
				s.Steps = append(s.Steps, Step{Rune: r, Class: class, From: state, To: to, Rule: acc})
			}
			if to < 0 {
				break
			}
			state = to
			i += w
			if t.Accept[state] >= 0 {
				rule, end = t.Accept[state], i
			}
		}
		if rule < 0 {
			_, w := utf8.DecodeRuneInString(s.src[start.Offset:])
			text := s.src[start.Offset:max(i, start.Offset+w)]
			s.advance(start.Offset + w)
			return Token{}, &Error{Pos: start, Text: text}
		}
		text := s.src[start.Offset:end]
		s.advance(end)
		if s.lexer.Spec.Rules[rule].Skip && !s.KeepSkipped {
			continue
		}
		return Token{Rule: rule, Name: s.lexer.Spec.Rules[rule].Name, Text: text, Pos: start}, nil
	}
}

// advance moves the position to the byte offset end, counting lines and columns.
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

// Tokenize scans the whole input. It returns the tokens, the last one with rule EOF, and the lexical
// errors, each of which skipped one character.
func (l *Lexer) Tokenize(src string) ([]Token, []*Error) {
	s := l.Scanner(src)
	var tokens []Token
	var errs []*Error
	for {
		tok, err := s.Next()
		if err != nil {
			errs = append(errs, err.(*Error))
			continue
		}
		tokens = append(tokens, tok)
		if tok.Rule == EOF {
			return tokens, errs
		}
	}
}
