// Package diagnose writes what a person needs to see about a Tatu program: its source in colours and its
// errors, each with the line it is on, a mark under the place and, for common mistakes, what to write
// instead.
package diagnose

import (
	"strings"

	"github.com/ruanpato/computer-science-studies/compilers/tatu-language/internal/term"
	lexer "github.com/ruanpato/computer-science-studies/theory-of-computation/lexer-generator/tatu"
)

// Highlight colours a program with the kinds of its tokens, as the lexer of the compiler finds them. What
// is between two tokens is white space and comments.
func Highlight(src string, p term.Paint) string {
	if !p {
		return src
	}
	tokens, errs := lexer.Tokenize(src)
	if len(errs) > 0 {
		return src
	}
	var b strings.Builder
	end := 0
	for i, t := range tokens {
		b.WriteString(eachLine(src[end:t.Pos.Offset], p.Dim))
		end = t.Pos.Offset + len(t.Text)
		switch t.Kind {
		case lexer.INT, lexer.BOOL, lexer.VOID:
			b.WriteString(p.Cyan(t.Text))
		case lexer.IF, lexer.ELSE, lexer.WHILE, lexer.RETURN:
			b.WriteString(p.Magenta(t.Text))
		case lexer.NUMBER, lexer.TRUE, lexer.FALSE:
			b.WriteString(p.Yellow(t.Text))
		case lexer.IDENT:
			if i+1 < len(tokens) && tokens[i+1].Kind == lexer.LPAREN {
				b.WriteString(p.Blue(t.Text))
			} else {
				b.WriteString(t.Text)
			}
		default:
			b.WriteString(t.Text)
		}
	}
	return b.String()
}

// eachLine paints each line of a text apart, so that no colour runs past the end of a line, and leaves
// white space alone.
func eachLine(text string, paint func(string) string) string {
	lines := strings.Split(text, "\n")
	for i, l := range lines {
		if strings.TrimSpace(l) != "" {
			lines[i] = paint(l)
		}
	}
	return strings.Join(lines, "\n")
}
