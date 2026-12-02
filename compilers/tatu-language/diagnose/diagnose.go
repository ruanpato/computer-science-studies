package diagnose

import (
	"errors"
	"fmt"
	"regexp"
	"strconv"
	"strings"
	"unicode"
	"unicode/utf8"

	"github.com/ruanpato/computer-science-studies/compilers/front-end/parser"
	"github.com/ruanpato/computer-science-studies/compilers/front-end/tatu"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/sema"
	"github.com/ruanpato/computer-science-studies/compilers/tatu-language/internal/term"
	lexer "github.com/ruanpato/computer-science-studies/theory-of-computation/lexer-generator/tatu"
)

// Problem is one thing wrong with a program, at a place in its source.
type Problem struct {
	Line, Column int    // from 1; a column counts characters
	Stage        string // "lexical error", "syntax error", "semantic error" or "runtime error"
	Message      string // what the compiler, or the running program, says
	Hint         string // what to write instead, for the mistakes people make most; or ""
}

// Problems turns an error of the compiler into the problems it holds, in the order of the source. An error
// that is not about the source, such as a frame too large for the back end, gives none.
func Problems(src string, err error) []Problem {
	var lex tatu.LexicalErrors
	var syn *parser.SyntaxError
	var sem sema.Errors
	var out []Problem
	switch {
	case errors.As(err, &lex):
		for _, e := range lex {
			out = append(out, Problem{e.Pos.Line, e.Pos.Column, "lexical error", e.Message(), lexicalHint(e)})
		}
	case errors.As(err, &syn):
		pos := syn.Found.Pos
		out = append(out, Problem{pos.Line, pos.Column, "syntax error", syn.Message(), syntaxHint(src, syn)})
	case errors.As(err, &sem):
		for _, e := range sem {
			out = append(out, Problem{e.Pos.Line, e.Pos.Column, "semantic error", e.Message, semanticHint(e.Message)})
		}
	}
	return out
}

var runtimeError = regexp.MustCompile(`^(\d+):(\d+): runtime error: (.*)\n?$`)

// Runtime reads the message that a compiled program writes on standard error when it stops.
func Runtime(stderr string) (Problem, bool) {
	m := runtimeError.FindStringSubmatch(stderr)
	if m == nil {
		return Problem{}, false
	}
	line, _ := strconv.Atoi(m[1])
	column, _ := strconv.Atoi(m[2])
	return Problem{Line: line, Column: column, Stage: "runtime error", Message: m[3]}, true
}

// Format writes a problem: its place and message, the line of the source, and a mark under the token.
func Format(name, src string, pr Problem, p term.Paint) string {
	var b strings.Builder
	fmt.Fprintf(&b, "%s %s %s\n", p.Bold(fmt.Sprintf("%s:%d:%d:", name, pr.Line, pr.Column)), p.Red(pr.Stage+":"), pr.Message)
	lines := strings.Split(src, "\n")
	if pr.Line >= 1 && pr.Line <= len(lines) {
		number := strconv.Itoa(pr.Line)
		gutter := strings.Repeat(" ", len(number))
		text := strings.TrimRight(lines[pr.Line-1], "\r")
		// A tab stays a tab in both lines, so that the mark is under the same place whatever its width.
		var indent strings.Builder
		for i, r := range []rune(text) {
			if i >= pr.Column-1 {
				break
			}
			if r != '\t' {
				r = ' '
			}
			indent.WriteRune(r)
		}
		fmt.Fprintf(&b, "  %s\n", p.Dim(number+" │ ")+text)
		fmt.Fprintf(&b, "  %s\n", p.Dim(gutter+" │ ")+indent.String()+p.Red(strings.Repeat("^", width(src, pr))))
		if pr.Hint != "" {
			fmt.Fprintf(&b, "  %s\n", p.Dim(gutter+" = ")+p.Green("hint: ")+pr.Hint)
		}
	}
	return b.String()
}

// width is the length of the token at the place of a problem, or 1 where no token starts.
func width(src string, pr Problem) int {
	scanner := lexer.NewScanner(src)
	for {
		t, err := scanner.Next()
		if err == nil && t.Pos.Line == pr.Line && t.Pos.Column == pr.Column && t.Text != "" {
			return utf8.RuneCountInString(t.Text)
		}
		if err == nil && t.Kind == lexer.EOF {
			return 1
		}
	}
}

func lexicalHint(e *lexer.Error) string {
	r, _ := utf8.DecodeRuneInString(e.Text)
	switch {
	case r == '&' || r == '|':
		return "Tatu has && and || for bools, and no operators on bits."
	case r == '"' || r == '\'':
		return "Tatu has no strings or characters; print takes ints."
	case r == '.':
		return "Tatu has no fractions: an int is a whole number."
	case r == '[' || r == ']':
		return "Tatu has no arrays."
	case r > unicode.MaxASCII && unicode.IsLetter(r):
		return "a name has the letters A to Z and a to z, digits and _; other letters go only in comments."
	}
	return ""
}

func syntaxHint(src string, e *parser.SyntaxError) string {
	found := e.Found.Text
	expects := map[string]bool{}
	for _, s := range e.Expected {
		expects[e.G.Symbols[s].Name] = true
	}
	comparison := func(op string) bool { return op == "<" || op == "<=" || op == ">" || op == ">=" }
	switch {
	case found == "/" && strings.HasPrefix(src[min(e.Found.Pos.Offset, len(src)):], "/*"):
		return "this comment is never closed; write */ where it ends."
	case len(e.Expected) == 1 && expects["{"]:
		return "the body of if, else and while is always a block, in braces."
	case comparison(found) && !expects[found]:
		return "comparisons do not chain: write a < b && b < c."
	case e.Found.Term == e.G.End && expects["}"]:
		return "a block is still open; write the } that closes it."
	case found == ";" && expects["="] && expects["("]:
		return "a global needs its value, as in int pantry = 0; only a local may go without one."
	}
	return ""
}

func semanticHint(message string) string {
	switch {
	case strings.Contains(message, "must be bool, not int"):
		return "an int is not a condition: compare it, as in x != 0."
	case strings.Contains(message, "of print must be int, not bool"):
		return "to print a bool, choose an int for it: if (b) { print(1); } else { print(0); }"
	case strings.Contains(message, "can be reached without a return"):
		return "return a value after the last if or while, or in an else."
	case strings.Contains(message, "must be a constant"):
		return "give the global a constant, and assign the rest at the start of main."
	}
	return ""
}
