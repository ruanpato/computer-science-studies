package editor

import (
	"encoding/json"
	"math/rand"
	"os"
	"path/filepath"
	"regexp"
	"strings"
	"testing"

	lexer "github.com/ruanpato/computer-science-studies/theory-of-computation/lexer-generator/tatu"

	"github.com/ruanpato/computer-science-studies/compilers/tatu-language/samples"
)

type pattern struct {
	Name     string
	Match    string
	Begin    string
	End      string
	Captures map[string]struct{ Name string }

	start, end *regexp.Regexp
}

func load(t *testing.T) []pattern {
	t.Helper()
	data, err := os.ReadFile(filepath.Join("vscode", "syntaxes", "tatu.tmLanguage.json"))
	if err != nil {
		t.Fatal(err)
	}
	var g struct {
		ScopeName string
		Patterns  []pattern
	}
	if err := json.Unmarshal(data, &g); err != nil {
		t.Fatal(err)
	}
	if g.ScopeName != "source.tatu" {
		t.Errorf("the scope is %q", g.ScopeName)
	}
	for i := range g.Patterns {
		p := &g.Patterns[i]
		if p.Begin != "" {
			p.start, p.end = regexp.MustCompile(p.Begin), regexp.MustCompile(p.End)
		} else {
			p.start = regexp.MustCompile(p.Match)
		}
	}
	return g.Patterns
}

// paint gives each byte of a program its scope, as an editor does: line by line; at each position the
// pattern that matches first, and the one written first on a tie; a block comment goes on until its end.
func paint(patterns []pattern, src string) []string {
	scopes := make([]string, len(src))
	offset := 0
	var open *pattern
	for line := range strings.Lines(src) {
		text := strings.TrimRight(line, "\r\n")
		pos := 0
		fill := func(from, to int, name string) {
			for i := from; i < to; i++ {
				scopes[offset+i] = name
			}
		}
		for pos < len(text) {
			if open != nil {
				m := open.end.FindStringIndex(text[pos:])
				if m == nil {
					fill(pos, len(text), open.Name)
					break
				}
				fill(pos, pos+m[1], open.Name)
				pos += m[1]
				open = nil
				continue
			}
			var best *pattern
			var at []int
			for i := range patterns {
				m := patterns[i].start.FindStringSubmatchIndex(text[pos:])
				if m != nil && (at == nil || m[0] < at[0]) {
					best, at = &patterns[i], m
				}
			}
			if best == nil {
				break
			}
			fill(pos+at[0], pos+at[1], best.Name)
			for n, c := range best.Captures {
				i := int(n[0] - '0')
				fill(pos+at[2*i], pos+at[2*i+1], c.Name)
			}
			pos += at[1]
			if best.end != nil {
				open = best
			}
		}
		offset += len(line)
	}
	return scopes
}

// The scope each kind of token must have; a name before a parenthesis, with only
// blanks between them, is a function.
func wanted(src string, tokens []lexer.Token, i int) string {
	t := tokens[i]
	switch t.Kind {
	case lexer.INT, lexer.BOOL, lexer.VOID:
		return "storage.type.tatu"
	case lexer.IF, lexer.ELSE, lexer.WHILE, lexer.RETURN:
		return "keyword.control.tatu"
	case lexer.TRUE, lexer.FALSE:
		return "constant.language.tatu"
	case lexer.NUMBER:
		return "constant.numeric.decimal.tatu"
	case lexer.IDENT:
		switch {
		case i+1 >= len(tokens) || tokens[i+1].Kind != lexer.LPAREN ||
			strings.Trim(src[t.Pos.Offset+len(t.Text):tokens[i+1].Pos.Offset], " \t") != "":
			return "variable.other.tatu"
		case t.Text == "print":
			return "support.function.tatu"
		}
		return "entity.name.function.tatu"
	case lexer.EQ, lexer.NE, lexer.LT, lexer.LE, lexer.GT, lexer.GE:
		return "keyword.operator.comparison.tatu"
	case lexer.AND, lexer.OR, lexer.NOT:
		return "keyword.operator.logical.tatu"
	case lexer.ASSIGN:
		return "keyword.operator.assignment.tatu"
	case lexer.PLUS, lexer.MINUS, lexer.STAR, lexer.SLASH, lexer.PERCENT:
		return "keyword.operator.arithmetic.tatu"
	case lexer.LPAREN, lexer.RPAREN:
		return "punctuation.parenthesis.tatu"
	case lexer.LBRACE, lexer.RBRACE:
		return "punctuation.brace.tatu"
	case lexer.COMMA:
		return "punctuation.separator.comma.tatu"
	case lexer.SEMI:
		return "punctuation.terminator.statement.tatu"
	}
	return "?"
}

// compare checks that the grammar gives the tokens of a program the scopes of their kinds, and that all
// the rest is a comment or white space.
func compare(t *testing.T, patterns []pattern, src string) {
	t.Helper()
	tokens, errs := lexer.Tokenize(src)
	if len(errs) > 0 {
		t.Fatalf("%v in\n%s", errs, src)
	}
	scopes := paint(patterns, src)
	end := 0
	for i, tok := range tokens {
		for j := end; j < tok.Pos.Offset; j++ {
			if !strings.ContainsRune(" \t\r\n", rune(src[j])) && !strings.HasPrefix(scopes[j], "comment.") {
				t.Fatalf("byte %d, %q, is %q and should be a comment, in\n%s", j, src[j], scopes[j], src)
			}
		}
		end = tok.Pos.Offset + len(tok.Text)
		for j := tok.Pos.Offset; j < end; j++ {
			if want := wanted(src, tokens, i); scopes[j] != want {
				t.Fatalf("%s: %s %q is %q and should be %q, in\n%s", tok.Pos, tok.Kind, tok.Text, scopes[j], want, src)
			}
		}
	}
}

// Every program of the compiler is coloured as its lexer reads it.
func TestPrograms(t *testing.T) {
	patterns := load(t)
	for _, s := range samples.All() {
		compare(t, patterns, s.Source)
	}
	files, err := filepath.Glob(filepath.Join("..", "..", "*", "examples", "*.tatu"))
	if err != nil || len(files) < 8 {
		t.Fatalf("%d programs in the other works, %v", len(files), err)
	}
	for _, f := range files {
		data, err := os.ReadFile(f)
		if err != nil {
			t.Fatal(err)
		}
		compare(t, patterns, string(data))
	}
}

// Any sequence of tokens, with and without white space and comments between them, is coloured as the lexer
// reads it: keywords inside names, operators of two characters, a number glued to a name.
func TestRandomTokens(t *testing.T) {
	patterns := load(t)
	pieces := []string{"int", "bool", "void", "if", "else", "while", "return", "true", "false", "print", "dig", "int1", "iffy",
		"_x", "7", "042", "==", "!=", "<=", ">=", "<", ">", "&&", "||", "!", "=", "+", "-", "*", "/", "%", "(", ")", "{", "}", ",", ";"}
	gaps := []string{"", "", "", " ", "\n", "\t", "/* a * b / c */", "/* two\nlines */", " // to the end\n", "/**/", "/***/"}
	rng := rand.New(rand.NewSource(98))
	checked := 0
	for range 4000 {
		var b strings.Builder
		for range 12 {
			b.WriteString(pieces[rng.Intn(len(pieces))] + gaps[rng.Intn(len(gaps))])
		}
		src := b.String()
		// "/" next to "*" may open a comment that nothing closes. The lexer reads it as two operators, and
		// an editor as a comment that goes on, which is what the person is writing.
		if unclosed(src) {
			continue
		}
		compare(t, patterns, src)
		checked++
	}
	if checked < 3000 {
		t.Errorf("only %d of the 4000 programs were compared", checked)
	}
}

func unclosed(src string) bool {
	tokens, _ := lexer.Tokenize(src)
	for _, t := range tokens {
		if t.Kind == lexer.SLASH && strings.HasPrefix(src[t.Pos.Offset:], "/*") {
			return true
		}
	}
	return false
}

// The manifest names the files that are there, and the extension of the programs.
func TestManifest(t *testing.T) {
	data, err := os.ReadFile(filepath.Join("vscode", "package.json"))
	if err != nil {
		t.Fatal(err)
	}
	var m struct {
		Contributes struct {
			Languages []struct {
				ID            string
				Extensions    []string
				Configuration string
			}
			Grammars []struct{ Language, ScopeName, Path string }
		}
	}
	if err := json.Unmarshal(data, &m); err != nil {
		t.Fatal(err)
	}
	if len(m.Contributes.Languages) != 1 || len(m.Contributes.Grammars) != 1 {
		t.Fatalf("%+v", m)
	}
	l, g := m.Contributes.Languages[0], m.Contributes.Grammars[0]
	if l.ID != g.Language || g.ScopeName != "source.tatu" || len(l.Extensions) != 1 || l.Extensions[0] != ".tatu" {
		t.Errorf("%+v %+v", l, g)
	}
	for _, f := range []string{l.Configuration, g.Path} {
		data, err := os.ReadFile(filepath.Join("vscode", filepath.FromSlash(f)))
		if err != nil || !json.Valid(data) {
			t.Errorf("%s: %v, or not JSON", f, err)
		}
	}
}
