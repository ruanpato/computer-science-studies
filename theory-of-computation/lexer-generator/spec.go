package lexgen

import (
	"errors"
	"fmt"
	"strings"
	"unicode/utf8"

	"github.com/ruanpato/computer-science-studies/theory-of-computation/automata"
)

// Spec is a token specification: named definitions and an ordered list of rules.
type Spec struct {
	Defs  []Def
	Rules []Rule
}

// Def is a named expression, written let name = expression and used in later lines as {name}.
type Def struct {
	Name    string
	Pattern string // as written
	Line    int
	Used    bool // some later line refers to it
	text    string
	cols    []int
}

// Rule is one token rule. The rules are in priority order: when two rules match the same longest
// prefix, the one written first wins.
type Rule struct {
	Name    string          // the token name, as in IDENT
	Pattern string          // the expression as written
	Skip    bool            // the scanner drops what the rule matches, as it does with white space
	Line    int             // the line of the rule in the specification
	Regex   *automata.Regex // the expression, with every {name} replaced by its definition
}

// SpecError is an error in a specification, at a line and a column counted in characters from 1.
// Column 0 means the whole line.
type SpecError struct {
	Line, Column int
	Msg          string
}

func (e *SpecError) Error() string {
	if e.Column == 0 {
		return fmt.Sprintf("line %d: %s", e.Line, e.Msg)
	}
	return fmt.Sprintf("line %d, column %d: %s", e.Line, e.Column, e.Msg)
}

// SpecErrors is the list of errors [ParseSpec] found, in the order of the lines.
type SpecErrors []*SpecError

func (es SpecErrors) Error() string {
	msgs := make([]string, len(es))
	for i, e := range es {
		msgs[i] = e.Error()
	}
	return strings.Join(msgs, "\n")
}

// ParseSpec reads a token specification. Each line is blank, a comment, a definition or a rule:
//
//	# a comment: the line starts with #
//	let digit = [0-9]                      a definition, used as {digit} by the lines after it
//	skip  SPACE   [\ \t\r\n]+              a rule whose matches are dropped
//	token NUMBER  {digit}+                 a rule whose matches become tokens
//
// A rule has a keyword, a name and an expression, which runs to the end of the line. Token names start
// with a capital letter and go on with letters, digits and _. Rules are in priority order: on two
// matches of the same length, the rule written first wins. The expressions have the syntax of
// [automata.ParseRegex], plus {name} for a definition and \r for a carriage return; a space in an
// expression is written \  or inside a class, as in [ \t], and a brace as \{.
//
// ParseSpec reports every error it finds, as [SpecErrors].
func ParseSpec(text string) (*Spec, error) {
	spec := &Spec{}
	var errs SpecErrors
	defs := map[string]int{}
	names := map[string]int{}
	for i, raw := range strings.Split(text, "\n") {
		line := i + 1
		raw = strings.TrimRight(raw, " \t\r")
		trimmed := strings.TrimLeft(raw, " \t")
		if trimmed == "" || strings.HasPrefix(trimmed, "#") {
			continue
		}
		indent := utf8.RuneCountInString(raw) - utf8.RuneCountInString(trimmed)
		keyword, rest, _ := cutSpace(trimmed)
		restCol := indent + utf8.RuneCountInString(trimmed) - utf8.RuneCountInString(rest) + 1
		fail := func(col int, format string, args ...any) {
			errs = append(errs, &SpecError{Line: line, Column: col, Msg: fmt.Sprintf(format, args...)})
		}
		switch keyword {
		case "let":
			name, after, ok := strings.Cut(rest, "=")
			name = strings.TrimSpace(name)
			if !ok || name == "" {
				fail(restCol, "a definition is written let name = expression")
				continue
			}
			if !isDefName(name) {
				fail(restCol, "%q is not a valid definition name: use letters, digits and _, starting with a letter", name)
				continue
			}
			if prev, dup := defs[name]; dup {
				fail(restCol, "%s is already defined on line %d", name, spec.Defs[prev].Line)
				continue
			}
			expr := strings.TrimLeft(after, " \t")
			exprCol := restCol + utf8.RuneCountInString(rest) - utf8.RuneCountInString(expr)
			text, cols, err := expand(expr, exprCol, spec.Defs, defs)
			if err != nil {
				errs = append(errs, &SpecError{Line: line, Column: err.Column, Msg: err.Msg})
				continue
			}
			if _, perr := automata.ParseRegex(text); perr != nil {
				errs = append(errs, regexError(line, perr, cols))
				continue
			}
			defs[name] = len(spec.Defs)
			spec.Defs = append(spec.Defs, Def{Name: name, Pattern: expr, Line: line, text: text, cols: cols})
		case "token", "skip":
			name, expr, _ := cutSpace(rest)
			if name == "" || expr == "" {
				fail(0, "a rule is written %s NAME expression", keyword)
				continue
			}
			if !isTokenName(name) {
				fail(restCol, "%q is not a valid token name: start with a capital letter, then letters, digits and _", name)
				continue
			}
			if name == "EOF" {
				fail(restCol, "EOF is the token at the end of the input: choose another name")
				continue
			}
			if prev, dup := names[name]; dup {
				fail(restCol, "the token %s is already defined on line %d", name, spec.Rules[prev].Line)
				continue
			}
			exprCol := restCol + utf8.RuneCountInString(rest) - utf8.RuneCountInString(expr)
			text, cols, err := expand(expr, exprCol, spec.Defs, defs)
			if err != nil {
				errs = append(errs, &SpecError{Line: line, Column: err.Column, Msg: err.Msg})
				continue
			}
			re, perr := automata.ParseRegex(text)
			if perr != nil {
				errs = append(errs, regexError(line, perr, cols))
				continue
			}
			names[name] = len(spec.Rules)
			spec.Rules = append(spec.Rules, Rule{Name: name, Pattern: expr, Skip: keyword == "skip", Line: line, Regex: re})
		default:
			fail(indent+1, "unknown keyword %q: a line is a definition (let), a rule (token or skip) or a comment (#)", keyword)
		}
	}
	if len(errs) == 0 && len(spec.Rules) == 0 {
		errs = append(errs, &SpecError{Line: 1, Msg: "the specification has no rules: add a line such as token NUMBER [0-9]+"})
	}
	if len(errs) > 0 {
		return nil, errs
	}
	return spec, nil
}

// cutSpace splits s at its first run of spaces or tabs.
func cutSpace(s string) (string, string, bool) {
	i := strings.IndexAny(s, " \t")
	if i < 0 {
		return s, "", false
	}
	return s[:i], strings.TrimLeft(s[i:], " \t"), true
}

func isTokenName(s string) bool {
	for i, r := range s {
		switch {
		case r >= 'A' && r <= 'Z':
		case i > 0 && (r >= 'a' && r <= 'z' || r >= '0' && r <= '9' || r == '_'):
		default:
			return false
		}
	}
	return s != ""
}

func isDefName(s string) bool {
	for i, r := range s {
		switch {
		case r >= 'a' && r <= 'z' || r >= 'A' && r <= 'Z':
		case i > 0 && (r >= '0' && r <= '9' || r == '_'):
		default:
			return false
		}
	}
	return s != ""
}

// expand replaces each {name} of expr with its definition in parentheses and each \r with a carriage
// return, and rejects spaces outside classes. It returns the text for [automata.ParseRegex] and, for
// each rune of that text, the column of expr it comes from, so that a syntax error points at the
// specification. A rune that comes from a definition points at the { of the reference.
func expand(expr string, col int, defs []Def, index map[string]int) (string, []int, *SpecError) {
	src := []rune(expr)
	var out []rune
	var cols []int
	emit := func(r rune, at int) {
		out = append(out, r)
		cols = append(cols, col+at)
	}
	inClass := false
	for i := 0; i < len(src); i++ {
		r := src[i]
		switch {
		case r == '\\' && i+1 < len(src):
			if src[i+1] == 'r' {
				emit('\r', i)
			} else {
				emit(r, i)
				emit(src[i+1], i+1)
			}
			i++
		case inClass:
			if r == ']' {
				inClass = false
			}
			emit(r, i)
		case r == '[':
			inClass = true
			emit(r, i)
		case r == ' ' || r == '\t':
			return "", nil, &SpecError{Column: col + i, Msg: "a space in an expression is written \\  (backslash, space) or inside a class, as in [ \\t]"}
		case r == '{':
			end := i + 1
			for end < len(src) && src[end] != '}' {
				end++
			}
			if end == len(src) {
				return "", nil, &SpecError{Column: col + i, Msg: "this { is never closed: write \\{ for a brace"}
			}
			name := string(src[i+1 : end])
			k, ok := index[name]
			if !ok {
				if isDefName(name) {
					return "", nil, &SpecError{Column: col + i, Msg: fmt.Sprintf("{%s} is not defined: add let %s = ... before this line", name, name)}
				}
				return "", nil, &SpecError{Column: col + i, Msg: "{ starts a reference such as {digit}: write \\{ for a brace"}
			}
			defs[k].Used = true
			emit('(', i)
			for range defs[k].text {
				cols = append(cols, col+i)
			}
			out = append(out, []rune(defs[k].text)...)
			emit(')', i)
			i = end
		default:
			emit(r, i)
		}
	}
	return string(out), cols, nil
}

// regexError turns an error of the expression parser into an error at a column of the specification.
func regexError(line int, err error, cols []int) *SpecError {
	var se *automata.SyntaxError
	if errors.As(err, &se) {
		col := 0
		switch {
		case se.Pos-1 < len(cols):
			col = cols[se.Pos-1]
		case len(cols) > 0:
			col = cols[len(cols)-1] + 1
		}
		return &SpecError{Line: line, Column: col, Msg: se.Msg}
	}
	return &SpecError{Line: line, Msg: err.Error()}
}
