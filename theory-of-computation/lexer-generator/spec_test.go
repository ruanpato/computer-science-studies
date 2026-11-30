package lexgen

import (
	"errors"
	"strings"
	"testing"
)

func TestParseSpecReadsDefinitionsAndRules(t *testing.T) {
	spec, err := ParseSpec(`# a comment
let digit = [0-9]
   let  number = {digit}+

skip  SPACE  [\ \t]+
token NUM    {number}(\.{number})?
token CR     \r
`)
	if err != nil {
		t.Fatal(err)
	}
	if len(spec.Defs) != 2 || spec.Defs[1].Name != "number" || spec.Defs[1].Pattern != "{digit}+" || spec.Defs[1].Line != 3 {
		t.Fatalf("definitions: %+v", spec.Defs)
	}
	if !spec.Defs[0].Used || !spec.Defs[1].Used {
		t.Error("both definitions are used")
	}
	want := []struct {
		name, pattern, regex string
		skip                 bool
		line                 int
	}{
		{"SPACE", `[\ \t]+`, `[\t ]+`, true, 5},
		{"NUM", `{number}(\.{number})?`, `[0-9]+(\.[0-9]+)?`, false, 6},
		{"CR", `\r`, "\r", false, 7},
	}
	if len(spec.Rules) != len(want) {
		t.Fatalf("got %d rules", len(spec.Rules))
	}
	for i, w := range want {
		r := spec.Rules[i]
		if r.Name != w.name || r.Pattern != w.pattern || r.Skip != w.skip || r.Line != w.line {
			t.Errorf("rule %d: got %+v", i, r)
		}
		if got := r.Regex.String(); got != w.regex {
			t.Errorf("rule %s: regex %q, want %q", r.Name, got, w.regex)
		}
	}
}

func TestParseSpecReportsEachErrorWithItsPosition(t *testing.T) {
	cases := []struct {
		name, text string
		line, col  int
		msg        string
	}{
		{"unknown keyword", "  rule X a", 1, 3, `unknown keyword "rule"`},
		{"rule without expression", "token X", 1, 0, "a rule is written token NAME expression"},
		{"lower-case token name", "token ident [a-z]+", 1, 7, `"ident" is not a valid token name`},
		{"reserved EOF", "token EOF x", 1, 7, "EOF is the token at the end of the input"},
		{"duplicate token", "token A a\ntoken A b", 2, 7, "the token A is already defined on line 1"},
		{"definition without =", "let digit [0-9]", 1, 5, "a definition is written let name = expression"},
		{"duplicate definition", "let d = a\nlet d = b\ntoken A {d}", 2, 5, "d is already defined on line 1"},
		{"undefined reference", "token A ab{digit}", 1, 11, "{digit} is not defined: add let digit = ... before this line"},
		{"unclosed brace", "token A a{b", 1, 10, "this { is never closed"},
		{"brace that is no reference", "token A {}", 1, 9, "{ starts a reference such as {digit}"},
		{"space in an expression", "token A a b", 1, 10, `a space in an expression is written \  (backslash, space)`},
		{"syntax error", "token A ab)", 1, 11, "a ) has no matching ("},
		{"syntax error after a reference", "let d = [0-9]\ntoken A {d}+*(", 2, 14, "this ( is never closed"},
		{"syntax error inside a definition", "let d = [9-0]", 1, 13, "range 9-0 is backwards"},
		{"no rules", "# nothing\nlet d = a", 1, 0, "the specification has no rules"},
	}
	for _, c := range cases {
		t.Run(c.name, func(t *testing.T) {
			_, err := ParseSpec(c.text)
			var errs SpecErrors
			if !errors.As(err, &errs) {
				t.Fatalf("got %v, want SpecErrors", err)
			}
			e := errs[0]
			if e.Line != c.line || e.Column != c.col || !strings.Contains(e.Msg, c.msg) {
				t.Errorf("got line %d, column %d: %s\nwant line %d, column %d: %s", e.Line, e.Column, e.Msg, c.line, c.col, c.msg)
			}
		})
	}
}

func TestParseSpecReportsEveryError(t *testing.T) {
	_, err := ParseSpec("token a x\ntoken B (\nfoo\ntoken C c")
	var errs SpecErrors
	if !errors.As(err, &errs) || len(errs) != 3 {
		t.Fatalf("got %v, want three errors", err)
	}
	if got := err.Error(); !strings.Contains(got, "line 1, column 7:") || !strings.Contains(got, "line 3, column 1:") {
		t.Errorf("message: %s", got)
	}
}

func TestBracesInsideClassesAreCharacters(t *testing.T) {
	spec, err := ParseSpec("token BRACES [{}]+\ntoken OPEN \\{")
	if err != nil {
		t.Fatal(err)
	}
	if got := spec.Rules[0].Regex.Subs[0].Set; string(got) != "{}" {
		t.Errorf("class: %q", string(got))
	}
}
