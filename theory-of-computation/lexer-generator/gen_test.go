package lexgen

import (
	"encoding/json"
	"fmt"
	"go/ast"
	"go/importer"
	"go/parser"
	"go/token"
	"go/types"
	"math/rand/v2"
	"os"
	"path/filepath"
	"strings"
	"testing"
	"unicode/utf8"

	"github.com/ruanpato/computer-science-studies/theory-of-computation/lexer-generator/internal/handwritten"
	"github.com/ruanpato/computer-science-studies/theory-of-computation/lexer-generator/tatu"
)

func compileFile(t testing.TB, name string) *Lexer {
	t.Helper()
	data, err := os.ReadFile(name)
	if err != nil {
		t.Fatal(err)
	}
	spec, err := ParseSpec(string(data))
	if err != nil {
		t.Fatalf("%s: %v", name, err)
	}
	l, err := Compile(spec)
	if err != nil {
		t.Fatalf("%s: %v", name, err)
	}
	return l
}

func TestGeneratedTatuPackageIsUpToDate(t *testing.T) {
	src, err := compileFile(t, "examples/tatu.lex").GoSource("tatu", "tatu.lex")
	if err != nil {
		t.Fatal(err)
	}
	have, err := os.ReadFile("tatu/lexer.go")
	if err != nil {
		t.Fatal(err)
	}
	if string(have) != string(src) {
		t.Error("tatu/lexer.go is not what lexgen writes for examples/tatu.lex; run go generate ./tatu")
	}
}

func TestGeneratedCodeTypeChecks(t *testing.T) {
	fset := token.NewFileSet()
	imp := importer.ForCompiler(fset, "source", nil)
	specs, _ := filepath.Glob("examples/*.lex")
	for _, name := range specs {
		pkg := strings.TrimSuffix(filepath.Base(name), ".lex")
		src, err := compileFile(t, name).GoSource(pkg, filepath.Base(name))
		if err != nil {
			t.Fatalf("%s: %v", name, err)
		}
		file, err := parser.ParseFile(fset, pkg+".go", src, parser.ParseComments)
		if err != nil {
			t.Fatalf("%s: %v", name, err)
		}
		conf := types.Config{Importer: imp}
		if _, err := conf.Check(pkg, fset, []*ast.File{file}, nil); err != nil {
			t.Errorf("%s: the generated code does not type-check: %v", name, err)
		}
	}
}

func TestGoSourceRefusesClashingNames(t *testing.T) {
	if _, err := MustCompile("token Token t").GoSource("x", "x.lex"); err == nil || !strings.Contains(err.Error(), "rename the rule") {
		t.Errorf("got %v", err)
	}
	if _, err := MustCompile("token A a").GoSource("not-a-name", "x.lex"); err == nil {
		t.Error("a package name must be an identifier")
	}
}

// tatuSummary writes the tokens and errors of the generated or the handwritten lexer as summary does.
func tatuSummary(tokens []tatu.Token, errs []*tatu.Error) string {
	parts := make([]string, 0, len(tokens)+len(errs))
	for _, t := range tokens {
		parts = append(parts, fmt.Sprintf("%s:%s@%s", t.Kind, t.Text, t.Pos))
	}
	for _, e := range errs {
		parts = append(parts, e.Error())
	}
	return strings.Join(parts, " ")
}

func lexgenSummary(tokens []Token, errs []*Error) string {
	parts := []string{summary(tokens)}
	for _, e := range errs {
		parts = append(parts, e.Error())
	}
	return strings.Join(parts, " ")
}

// randomTatu glues pieces of Tatu, and a few things that are not Tatu, into a random input.
func randomTatu(r *rand.Rand) string {
	pieces := []string{
		"int", "intx", "if", "iff", "else", "while", "return", "true", "false", "bool", "void", "fib_2", "_x", "n",
		"0", "42", "007", "=", "==", "!", "!=", "<", "<=", ">", ">=", "&&", "&", "||", "|", "+", "-", "*", "/", "%",
		"(", ")", "{", "}", ",", ";", " ", "\t", "\n", "\r\n", "// note\n", "//", "/* a */", "/* b * c **/", "/*", "*/",
		"/**/", "é", "$", "🦫", "\x00",
	}
	var b strings.Builder
	for range r.IntN(25) {
		b.WriteString(pieces[r.IntN(len(pieces))])
	}
	return b.String()
}

func TestGeneratedHandwrittenAndTableLexersAgree(t *testing.T) {
	l := compileFile(t, "examples/tatu.lex")
	inputs := []string{}
	for _, name := range []string{"examples/fibonacci.tatu", "examples/broken.tatu"} {
		data, err := os.ReadFile(name)
		if err != nil {
			t.Fatal(err)
		}
		inputs = append(inputs, string(data))
	}
	r := rand.New(rand.NewPCG(61, 62))
	for range 3000 {
		inputs = append(inputs, randomTatu(r))
	}
	for _, input := range inputs {
		table := lexgenSummary(l.Tokenize(input))
		generated := tatuSummary(tatu.Tokenize(input))
		hand := tatuSummary(handwritten.Tokenize(input))
		if table != generated || generated != hand {
			t.Fatalf("input %q\ntable       %s\ngenerated   %s\nhandwritten %s", input, table, generated, hand)
		}
	}
}

// jsonTable is the JSON output, read back.
type jsonTable struct {
	Rules []struct {
		Name string `json:"name"`
		Skip bool   `json:"skip"`
	} `json:"rules"`
	Start  int     `json:"start"`
	Accept []int   `json:"accept"`
	Next   [][]int `json:"next"`
	ASCII  []int   `json:"ascii"`
	Ranges []struct {
		Lo, Hi rune
		Class  int
	} `json:"ranges"`
	OtherClass int `json:"other_class"`
}

// scan is the scanning loop written against the JSON alone, as a scanner in another language would be.
func (j *jsonTable) scan(src string) string {
	class := func(r rune) int {
		if r >= 0 && r < 128 {
			return j.ASCII[r]
		}
		for _, g := range j.Ranges {
			if r >= g.Lo && r <= g.Hi {
				return g.Class
			}
		}
		return j.OtherClass
	}
	var out []string
	for i := 0; i < len(src); {
		state, rule, end := j.Start, -1, i
		for k := i; k < len(src); {
			r, w := utf8.DecodeRuneInString(src[k:])
			if state = j.Next[state][class(r)]; state < 0 {
				break
			}
			k += w
			if j.Accept[state] >= 0 {
				rule, end = j.Accept[state], k
			}
		}
		if rule < 0 {
			_, w := utf8.DecodeRuneInString(src[i:])
			out = append(out, "error@"+fmt.Sprint(i))
			i += w
			continue
		}
		if !j.Rules[rule].Skip {
			out = append(out, j.Rules[rule].Name+":"+src[i:end])
		}
		i = end
	}
	return strings.Join(out, " ")
}

func TestJSONHoldsEverythingAScannerNeeds(t *testing.T) {
	for _, name := range []string{"examples/tatu.lex", "examples/cafe.lex"} {
		l := compileFile(t, name)
		data, err := l.JSON()
		if err != nil {
			t.Fatal(err)
		}
		var j jsonTable
		if err := json.Unmarshal(data, &j); err != nil {
			t.Fatalf("%s: %v", name, err)
		}
		r := rand.New(rand.NewPCG(7, 7))
		for range 500 {
			input := randomTatu(r) + " espresso R$1,50 latte (oat)"
			tokens, errs := l.Tokenize(input)
			var want []string
			ti, ei := 0, 0
			for ti < len(tokens)-1 || ei < len(errs) {
				if ei < len(errs) && (ti >= len(tokens)-1 || errs[ei].Pos.Offset < tokens[ti].Pos.Offset) {
					want = append(want, "error@"+fmt.Sprint(errs[ei].Pos.Offset))
					ei++
				} else {
					want = append(want, tokens[ti].Name+":"+tokens[ti].Text)
					ti++
				}
			}
			if got := j.scan(input); got != strings.Join(want, " ") {
				t.Fatalf("%s, input %q\njson  %s\ntable %s", name, input, got, strings.Join(want, " "))
			}
		}
	}
}
