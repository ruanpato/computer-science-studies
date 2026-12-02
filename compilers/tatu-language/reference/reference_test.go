package reference

import (
	"bytes"
	"errors"
	"flag"
	"fmt"
	"os"
	"path/filepath"
	"regexp"
	"slices"
	"strings"
	"testing"

	"github.com/ruanpato/computer-science-studies/compilers/front-end/grammar"
	"github.com/ruanpato/computer-science-studies/compilers/front-end/parser"
	"github.com/ruanpato/computer-science-studies/compilers/front-end/tatu"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/annotated"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/sema"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/types"
	"github.com/ruanpato/computer-science-studies/compilers/tatu-language/internal/cli"
	"github.com/ruanpato/computer-science-studies/compilers/tatu-language/measure"
	lexgen "github.com/ruanpato/computer-science-studies/theory-of-computation/lexer-generator"
	lexerexamples "github.com/ruanpato/computer-science-studies/theory-of-computation/lexer-generator/examples"
)

var update = flag.Bool("update", false, "write the outputs of the programs and commands in the READMEs")

var readmes = []string{"README.md", "README.pt-BR.md"}

// block is one fenced block of a Markdown file.
type block struct {
	info     string
	text     string
	line     int // of the line after the fence
	from, to int // where its text is in the file
}

func read(t *testing.T, name string) string {
	t.Helper()
	data, err := os.ReadFile(filepath.Join("..", name))
	if err != nil {
		t.Fatal(err)
	}
	return string(data)
}

var fence = regexp.MustCompile("(?ms)^```([^\n`]*)\n(.*?)^```$")

func blocks(text string) []block {
	var out []block
	for _, m := range fence.FindAllStringSubmatchIndex(text, -1) {
		out = append(out, block{info: text[m[2]:m[3]], text: text[m[4]:m[5]], from: m[4], to: m[5],
			line: 1 + strings.Count(text[:m[4]], "\n")})
	}
	return out
}

// needTools skips a test that runs programs where RARS and Python are missing.
func needTools(t *testing.T) {
	t.Helper()
	if measure.Available() {
		return
	}
	if os.Getenv("TATU_REQUIRE_RARS") != "" {
		t.Fatal("rars, rars-trace or python3 is not on the PATH")
	}
	t.Skip("rars, rars-trace and python3 are not on the PATH")
}

// command runs tatu and returns its status and everything it printed, without colours.
func command(args ...string) (int, string) {
	var out bytes.Buffer
	status := cli.Main(args, cli.Env{Stdin: strings.NewReader(""), Stdout: &out, Stderr: &out, Getenv: func(string) string { return "" }})
	return status, out.String()
}

// runProgram runs a program and describes the run as a block of the README does. The compiled program, with
// and without the optimiser, and the interpreter must agree.
func runProgram(t *testing.T, src string) (text string, rejected bool) {
	t.Helper()
	var first string
	for i, way := range [][]string{{}, {"--no-opt"}, {"--interpret"}} {
		status, out := command(append(append([]string{"run"}, way...), "--text", src)...)
		out = strings.ReplaceAll(out, "text:", "program.tatu:")
		if strings.Contains(out, "the program did not run") {
			return out[:strings.LastIndex(strings.TrimSuffix(out, "\n"), "\n")+1], true
		}
		if status != 0 && !strings.Contains(out, "runtime error") {
			out += fmt.Sprintf("exit status %d\n", status)
		}
		if i == 0 {
			first = out
		} else if out != first {
			t.Errorf("with %s the program gives\n%sand compiled\n%s\n%s", way[0], out, first, src)
		}
	}
	return first, false
}

// Every program of the reference prints what the block after it says, or gives those errors, and every
// tatu command prints the text under it.
func TestExamples(t *testing.T) {
	needTools(t)
	done := map[string]string{} // the two READMEs share programs and commands
	for _, name := range readmes {
		text := read(t, name)
		all := blocks(text)
		programs, commands := 0, 0
		type change struct {
			at   block
			text string
		}
		var changes []change
		expect := func(b block, want string) {
			if b.text == want {
				return
			}
			if *update {
				changes = append(changes, change{b, want})
				return
			}
			t.Errorf("%s:%d: the block is\n%sand the run gives\n%s", name, b.line, b.text, want)
		}
		for i, b := range all {
			switch {
			case b.info == "tatu":
				programs++
				if i+1 == len(all) || all[i+1].info != "text output" && all[i+1].info != "text errors" {
					t.Errorf("%s:%d: no output or errors after the program", name, b.line)
					continue
				}
				got, ok := done[b.text]
				if !ok {
					out, rejected := runProgram(t, b.text)
					got = "text output" + out
					if rejected {
						got = "text errors" + out
					}
					done[b.text] = got
				}
				out, ok := strings.CutPrefix(got, all[i+1].info)
				if !ok {
					t.Errorf("%s:%d: the block after the program is %q, and the run gives\n%s", name, b.line, all[i+1].info, got)
					continue
				}
				expect(all[i+1], out)
			case b.info == "text" && strings.HasPrefix(b.text, "$ tatu "):
				commands++
				line, _, _ := strings.Cut(b.text, "\n")
				out, ok := done[line]
				if !ok {
					_, out = command(split(t, strings.TrimPrefix(line, "$ tatu "))...)
					done[line] = out
				}
				expect(b, line+"\n"+out)
			case b.info == "text output" || b.info == "text errors":
				if i == 0 || all[i-1].info != "tatu" {
					t.Errorf("%s:%d: no program before the output", name, b.line)
				}
			}
		}
		if programs < 11 || commands < 6 {
			t.Errorf("%s has %d programs and %d commands", name, programs, commands)
		}
		if len(changes) > 0 {
			slices.Reverse(changes)
			for _, c := range changes {
				text = text[:c.at.from] + c.text + text[c.at.to:]
			}
			if err := os.WriteFile(filepath.Join("..", name), []byte(text), 0o644); err != nil {
				t.Fatal(err)
			}
		}
	}
}

// split reads a command line with single quotes.
func split(t *testing.T, line string) []string {
	t.Helper()
	var out []string
	for i, part := range strings.Split(line, "'") {
		if i%2 == 1 {
			out = append(out, part)
		} else {
			out = append(out, strings.Fields(part)...)
		}
	}
	return out
}

// The two READMEs have the same programs, outputs, commands, tokens and grammar, in the same order.
func TestSameInBothLanguages(t *testing.T) {
	checked := func(name string) []string {
		var out []string
		for _, b := range blocks(read(t, name)) {
			out = append(out, b.info+"\n"+b.text)
		}
		return out
	}
	a, b := checked(readmes[0]), checked(readmes[1])
	if len(a) != len(b) {
		t.Fatalf("%d blocks in English and %d in Portuguese", len(a), len(b))
	}
	for i := range a {
		// The comments of the shell commands are in the language of the file.
		if a[i] != b[i] && !strings.HasPrefix(a[i], "sh\n") {
			t.Errorf("block %d differs:\n%s\n%s", i+1, a[i], b[i])
		}
	}
}

func only(t *testing.T, name, info string) block {
	t.Helper()
	var found []block
	for _, b := range blocks(read(t, name)) {
		if b.info == info {
			found = append(found, b)
		}
	}
	if len(found) != 1 {
		t.Fatalf("%s has %d blocks %q", name, len(found), info)
	}
	return found[0]
}

// The tokens of the reference are the rules of tatu.lex, from which the lexer was generated, in the same
// order, since the order decides between rules that match the same text.
func TestTokens(t *testing.T) {
	data, err := lexerexamples.Files.ReadFile("tatu.lex")
	if err != nil {
		t.Fatal(err)
	}
	rules := func(text string) []string {
		spec, err := lexgen.ParseSpec(text)
		if err != nil {
			t.Fatal(err)
		}
		var out []string
		for _, d := range spec.Defs {
			out = append(out, fmt.Sprintf("let %s = %s", d.Name, d.Pattern))
		}
		for _, r := range spec.Rules {
			out = append(out, fmt.Sprintf("%v %s %s", r.Skip, r.Name, r.Pattern))
		}
		return out
	}
	want := rules(string(data))
	if len(want) != 37 {
		t.Errorf("tatu.lex has %d definitions and rules", len(want))
	}
	for _, name := range readmes {
		if got := rules(only(t, name, "text tokens").text); !slices.Equal(got, want) {
			t.Errorf("%s: the tokens are\n%s\nand tatu.lex has\n%s", name, strings.Join(got, "\n"), strings.Join(want, "\n"))
		}
	}
}

// The grammar of the reference has the productions of tatu.grammar, from which the parser is built, and the
// number of them that the text gives.
func TestGrammar(t *testing.T) {
	productions := func(g *grammar.Grammar) []string {
		var out []string
		for i, p := range g.Productions {
			if i == 0 {
				continue // the augmented production, which the file does not have
			}
			var right []string
			for _, s := range p.Right {
				right = append(right, g.Name(s))
			}
			out = append(out, g.Name(p.Left)+" → "+strings.Join(right, " "))
		}
		return out
	}
	want := productions(tatu.Grammar())
	for _, name := range readmes {
		text := read(t, name)
		g, err := grammar.Parse(name, only(t, name, "text grammar").text)
		if err != nil {
			t.Fatal(err)
		}
		if got := productions(g); !slices.Equal(got, want) {
			t.Errorf("%s: the productions are\n%s\nand tatu.grammar has\n%s", name, strings.Join(got, "\n"), strings.Join(want, "\n"))
		}
		if !strings.Contains(text, fmt.Sprintf(" %d pro", len(want))) {
			t.Errorf("%s does not say that there are %d productions", name, len(want))
		}
	}
}

// operators reads the table of operators: one list for each row, from the loosest to the tightest.
func operators(t *testing.T, name string) (binary [][]string, unary []string) {
	t.Helper()
	quoted := regexp.MustCompile("`([^`]+)`")
	inside := false
	for line := range strings.Lines(read(t, name)) {
		switch {
		case strings.HasPrefix(line, "| `\\|\\|` | `bool`"):
			inside = true
		case !strings.HasPrefix(line, "|"):
			inside = false
		}
		if !inside {
			continue
		}
		cell, _, _ := strings.Cut(strings.TrimPrefix(strings.ReplaceAll(line, `\|`, "¦"), "|"), "|")
		var row []string
		for _, m := range quoted.FindAllStringSubmatch(cell, -1) {
			row = append(row, strings.ReplaceAll(m[1], "¦", "|"))
		}
		binary = append(binary, row)
	}
	if len(binary) != 7 {
		t.Fatalf("%s: the table of operators has %d rows", name, len(binary))
	}
	return binary[:6], binary[6]
}

// What the table says of each pair of operators is what the parser does with them: the one of the lower row
// takes its operands first, those of one row group from the left, and comparisons do not chain.
func TestPrecedence(t *testing.T) {
	tree := func(expr string) (*parser.AST, error) {
		r, err := tatu.Parse("void main() { x = " + expr + "; }")
		if err != nil {
			return nil, err
		}
		n := r.AST
		for !strings.HasPrefix(parser.ASTLabel(n), "Assign") {
			n = n.Children[len(n.Children)-1]
		}
		return n.Children[len(n.Children)-1], nil
	}
	for _, name := range readmes {
		binary, unary := operators(t, name)
		count := 0
		for i, row := range binary {
			for _, a := range row {
				for _, u := range unary {
					n, err := tree(u + "a " + a + " b")
					if err != nil || len(n.Children) != 2 || len(n.Children[0].Children) != 1 {
						t.Errorf("%sa %s b: %s does not take its operand first, %v", u, a, u, err)
					}
				}
				for j, other := range binary {
					for _, b := range other {
						count++
						n, err := tree("a " + a + " b " + b + " c")
						if i == j && slices.Contains(row, "<") {
							var syntax *parser.SyntaxError
							if !errors.As(err, &syntax) {
								t.Errorf("a %s b %s c parses", a, b)
							}
							continue
						}
						if err != nil {
							t.Errorf("a %s b %s c: %v", a, b, err)
							continue
						}
						left := len(n.Children[0].Children) == 2
						if left != (j <= i) {
							t.Errorf("a %s b %s c: the left pair is together: %v", a, b, left)
						}
					}
				}
			}
		}
		if count != 13*13 {
			t.Errorf("%s: %d pairs of operators, want %d", name, count, 13*13)
		}
	}
}

// The types of the table are the ones the semantic analysis asks for and gives.
func TestOperatorTypes(t *testing.T) {
	result := func(expr string) (types.Type, bool) {
		for _, declared := range []string{"int", "bool"} {
			s, err := sema.Analyse("void main() { "+declared+" x = "+expr+"; }", sema.Options{})
			if err == nil {
				var local *annotated.Node
				annotated.Walk(s.Tree, func(n *annotated.Node) bool {
					if n.Kind == annotated.Local {
						local = n
					}
					return true
				})
				return local.Children[0].Type, true
			}
		}
		return types.Error, false
	}
	literal := map[string]string{"int": "1", "bool": "true"}
	binary, unary := operators(t, readmes[0])
	for i, row := range binary {
		for _, op := range row {
			for a, x := range literal {
				for b, y := range literal {
					got, ok := result(x + " " + op + " " + y)
					wantOK := a == b && (i == 2 || (i < 2) == (a == "bool"))
					if ok != wantOK || ok && (got == types.Bool) != (i < 4) {
						t.Errorf("%s %s %s: accepted %v, as %v", a, op, b, ok, got)
					}
				}
			}
		}
	}
	for _, op := range unary {
		for a, x := range literal {
			_, ok := result(op + x)
			if ok != ((op == "!") == (a == "bool")) {
				t.Errorf("%s%s: accepted %v", op, a, ok)
			}
		}
	}
}

// The numbers that the text gives are those of a comparison run now: the ratios of the instructions, and the
// table of rows of the Stirling numbers.
func TestNumbersInTheText(t *testing.T) {
	needTools(t)
	root, err := measure.Root()
	if err != nil {
		t.Fatal(err)
	}
	run := func(name string, size int) map[string]measure.Result {
		c, _ := measure.Find(name)
		results, err := c.Run(root, t.TempDir(), size)
		if err != nil {
			t.Fatal(err)
		}
		out := map[string]measure.Result{}
		for _, r := range results {
			out[r.Version] = r
		}
		return out
	}
	var want []string
	for _, rows := range []int{4, 8, 12} {
		r := run("stirling-second", rows)
		hand, compiled := r["by hand"], r["compiled"]
		ratio := float64(compiled.Routine.Run) / float64(hand.Routine.Run)
		want = append(want, fmt.Sprintf("| %d | %d | %d | %d | %.2f | %d | %d |", rows, hand.Routine.Calls, hand.Routine.Run,
			compiled.Routine.Run, ratio, hand.Stack, compiled.Stack))
	}
	f := run("factorial", 12)
	compiled := float64(f["compiled"].Routine.Run)
	want = append(want, fmt.Sprintf("%.2f ", compiled/float64(f["by hand, shifts and adds"].Routine.Run)),
		fmt.Sprintf("%.2f ", compiled/float64(f["by hand, with mul"].Routine.Run)))
	for _, name := range readmes {
		text := strings.ReplaceAll(read(t, name), ",", ".") // the decimal comma of Portuguese
		for _, w := range want {
			if !strings.Contains(text, w) {
				t.Errorf("%s does not have %q", name, w)
			}
		}
	}
}
