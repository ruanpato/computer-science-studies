package lexgen

import (
	"errors"
	"fmt"
	"strings"
	"testing"
)

// zorg is the calculator of examples/zorg.lex, small enough to check by hand.
const zorg = `skip  SPACE  [\ \t\r\n]+
token ZORP   zorp
token NAME   z[a-z]+
token BITS   [01]+
token POW    \*\*
token TIMES  \*
token PLUS   \+
`

// summary writes tokens as NAME:text@line:column, one string for the whole input.
func summary(tokens []Token) string {
	parts := make([]string, len(tokens))
	for i, t := range tokens {
		parts[i] = fmt.Sprintf("%s:%s@%s", t.Name, t.Text, t.Pos)
	}
	return strings.Join(parts, " ")
}

func TestCompileBuildsTheMinimalTable(t *testing.T) {
	l := MustCompile(zorg)
	st := l.Stats()
	// q0, blanks, *, **, +, bits, z, zo, zor, zorp, and the NAME state any other letter leads to.
	if st.MinStates != 11 || st.Classes != 10 || st.Rules != 7 {
		t.Errorf("stats: %+v", st)
	}
	if st.DFAStates < st.MinStates || st.NFAStates < st.DFAStates {
		t.Errorf("the automata should shrink along the pipeline: %+v", st)
	}
	tb := l.Table
	if tb.Class('0') != tb.Class('1') || tb.Class('a') != tb.Class('q') || tb.Class('o') == tb.Class('a') {
		t.Error("0 and 1 share a class, as do a and q; o has its own")
	}
	if tb.Class('é') != tb.Other || tb.Class('@') != tb.Other || tb.Class(Other) != tb.Other {
		t.Error("a character no rule names falls in the class of Other")
	}
	for q, rule := range tb.Accept {
		if rule == 0 && tb.Next[q][tb.Class(' ')] != q {
			t.Error("the state of SPACE loops on blanks")
		}
	}
}

func TestLongestMatchThenFirstRule(t *testing.T) {
	l := MustCompile(zorg)
	tokens, errs := l.Tokenize("zorp zorpy zo ***+101")
	want := "ZORP:zorp@1:1 NAME:zorpy@1:6 NAME:zo@1:12 POW:**@1:15 TIMES:*@1:17 PLUS:+@1:18 BITS:101@1:19 EOF:@1:22"
	if got := summary(tokens); got != want || len(errs) != 0 {
		t.Errorf("got %s %v\nwant %s", got, errs, want)
	}
}

func TestPositionsCountLinesAndCharacters(t *testing.T) {
	l := MustCompile("skip S [\\ \\t\\n]+\ntoken W [a-zé]+")
	tokens, _ := l.Tokenize("é\tab\n\n  café x")
	want := "W:é@1:1 W:ab@1:3 W:café@3:3 W:x@3:8 EOF:@3:9"
	if got := summary(tokens); got != want {
		t.Errorf("got %s\nwant %s", got, want)
	}
	if tokens[2].Pos.Offset != len("é\tab\n\n  ") {
		t.Errorf("offset %d", tokens[2].Pos.Offset)
	}
}

func TestErrorsSkipOneCharacterAndGoOn(t *testing.T) {
	l := MustCompile(zorg)
	tokens, errs := l.Tokenize("10 @ z\n1é0 zorq!")
	if got := summary(tokens); got != "BITS:10@1:1 BITS:1@2:1 BITS:0@2:3 NAME:zorq@2:5 EOF:@2:10" {
		t.Errorf("tokens: %s", got)
	}
	want := []string{
		"line 1, column 4: unexpected '@'",
		"line 1, column 6: unexpected 'z'",
		"line 2, column 2: unexpected 'é'",
		"line 2, column 9: unexpected '!'",
	}
	if len(errs) != len(want) {
		t.Fatalf("errors: %v", errs)
	}
	for i, e := range errs {
		if e.Error() != want[i] {
			t.Errorf("error %d: %s, want %s", i, e, want[i])
		}
	}
}

func TestAnErrorShowsWhatTheScannerRead(t *testing.T) {
	l := MustCompile("token PRICE R\\$[0-9]+,[0-9][0-9]\ntoken W [a-z]+")
	_, errs := l.Tokenize("R$4,5")
	if len(errs) == 0 || errs[0].Text != "R$4,5" {
		t.Fatalf("errors: %v", errs)
	}
	if got := errs[0].Message(); got != `unexpected 'R': no rule matches "R$4,5" or a prefix of it` {
		t.Errorf("message: %s", got)
	}
	_, errs = l.Tokenize("R$" + strings.Repeat("9", 30))
	if got := errs[0].Message(); !strings.HasSuffix(got, `"R$999999999999999999"… or a prefix of it`) {
		t.Errorf("a long text is cut: %s", got)
	}
}

func TestScannerKeepsSkippedTokensWhenAsked(t *testing.T) {
	l := MustCompile(zorg)
	s := l.Scanner("1 \n+")
	s.KeepSkipped = true
	var names []string
	for {
		tok, err := s.Next()
		if err != nil {
			t.Fatal(err)
		}
		names = append(names, tok.Name)
		if tok.Rule == EOF {
			break
		}
	}
	if got := strings.Join(names, " "); got != "BITS SPACE PLUS EOF" {
		t.Errorf("got %s", got)
	}
	if tok, _ := s.Next(); tok.Rule != EOF {
		t.Error("the scanner keeps returning EOF")
	}
}

func TestTraceRecordsTheMovesPastTheToken(t *testing.T) {
	l := MustCompile(zorg)
	s := l.Scanner("zor+")
	s.Trace = true
	tok, err := s.Next()
	if err != nil || tok.Name != "NAME" || tok.Text != "zor" {
		t.Fatalf("got %+v %v", tok, err)
	}
	// z, o, r, and then + where the scanner gets stuck.
	if len(s.Steps) != 4 || s.Steps[3].To != -1 || s.Steps[3].Rune != '+' || s.Steps[2].Rule != 2 {
		t.Errorf("steps: %+v", s.Steps)
	}
}

func TestDotAndAnyCharacterReachAllOfUnicode(t *testing.T) {
	l := MustCompile("token ARROW →\ntoken COMMENT \\#[^\\n]*\ntoken NL \\n\ntoken ANY .")
	tokens, errs := l.Tokenize("→#ação 🦫\n🦫")
	want := "ARROW:→@1:1 COMMENT:#ação 🦫@1:2 NL:\n@1:9 ANY:🦫@2:1 EOF:@2:2"
	if got := summary(tokens); got != want || len(errs) != 0 {
		t.Errorf("got %s %v\nwant %s", got, errs, want)
	}
	if l.Table.Class('→') == l.Table.Other {
		t.Error("a character named in a rule has a class of its own")
	}
}

func TestARuleThatMatchesTheEmptyWordIsAnError(t *testing.T) {
	spec, err := ParseSpec("token A a\ntoken B b*")
	if err != nil {
		t.Fatal(err)
	}
	_, err = Compile(spec)
	var errs SpecErrors
	if !errors.As(err, &errs) || errs[0].Line != 2 || !strings.Contains(errs[0].Msg, "the rule B matches the empty word") {
		t.Errorf("got %v", err)
	}
}

func TestWarningsNameTheRulesThatNeverWin(t *testing.T) {
	l := MustCompile(`let letter = [a-z]
let digit = [0-9]
token ID {letter}+
token IF if
token KW if|else
token X x
token XY xy?
token Y y
`)
	var got []string
	for _, w := range l.Warnings {
		got = append(got, w.Error())
	}
	want := []string{
		"line 2: the definition digit is never used",
		"line 4: the rule IF never wins: ID, on line 3, matches every word it matches; put IF first",
		"line 5: the rule KW never wins: ID, on line 3, matches every word it matches; put KW first",
		"line 6: the rule X never wins: ID, on line 3, matches every word it matches; put X first",
		"line 7: the rule XY never wins: ID, on line 3, matches every word it matches; put XY first",
		"line 8: the rule Y never wins: ID, on line 3, matches every word it matches; put Y first",
	}
	if strings.Join(got, "\n") != strings.Join(want, "\n") {
		t.Errorf("got\n%s\nwant\n%s", strings.Join(got, "\n"), strings.Join(want, "\n"))
	}
}

func TestAWarningWhenSeveralRulesTogetherCoverOne(t *testing.T) {
	l := MustCompile("token A a\ntoken B b\ntoken AB a|b")
	if len(l.Warnings) != 1 || l.Warnings[0].Msg != "the rule AB never wins: the rules before it match every word it matches" {
		t.Errorf("warnings: %v", l.Warnings)
	}
}

func TestFormatRunes(t *testing.T) {
	got := FormatRunes([]rune{'b', 'a', 'c', ' ', '\n', 'x', 'z', '0', '1', Other})
	if want := `\n \s 0 1 a-c x z other`; got != want {
		t.Errorf("got %q, want %q", got, want)
	}
}

func TestDotNamesTheTokenOfEachAcceptingState(t *testing.T) {
	dot := MustCompile(zorg).Dot("zorg")
	for _, want := range []string{`digraph "zorg"`, `[label="q10\nZORP", shape=doublecircle]`, `q5 -> q8 [label="o"]`, `q8 -> q7 [label="a-q s-z"]`} {
		if !strings.Contains(dot, want) {
			t.Errorf("the drawing lacks %s:\n%s", want, dot)
		}
	}
}
