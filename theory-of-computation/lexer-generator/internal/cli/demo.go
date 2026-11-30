package cli

import (
	"bytes"
	"fmt"
	"io/fs"
	"strings"

	"github.com/ruanpato/computer-science-studies/theory-of-computation/lexer-generator/examples"
)

type demoStep struct {
	title    string
	explain  string
	args     []string
	status   int
	expect   []string // text the output must contain
	maxLines int      // show only the first lines of a long output; 0 shows all
	tail     int      // and this many lines of its end
}

var demoSteps = []demoStep{
	{
		title:   "The token specification of Tatu",
		explain: "Tatu is the small language of the compiler track. Each rule names a token and gives a regular expression; skip rules drop what they match. The order is the priority: the keywords come before IDENT.",
		args:    []string{"rules", "examples/tatu.lex"},
		expect:  []string{"BLOCK_COMMENT", "IDENT", "{letter}"},
	},
	{
		title:   "From the expressions to one minimal DFA",
		explain: "Thompson's construction gives an ε-NFA per rule; their union, the subset construction and minimisation give one DFA whose accepting states remember their rule. Grouping the characters that every state treats alike shrinks the table again.",
		args:    []string{"stats", "examples/tatu.lex"},
		expect:  []string{"subset construction", "over character classes"},
	},
	{
		title:    "The tokens of a program",
		explain:  "The armadillo's Fibonacci, scanned: each token with its line and column. White space and comments are gone.",
		args:     []string{"tokens", "examples/tatu.lex", "examples/fibonacci.tatu"},
		expect:   []string{"2:1    INT", "fib_fast", "130 tokens, no errors"},
		maxLines: 20,
		tail:     2,
	},
	{
		title:   "Longest match, then the rule written first",
		explain: "iffy is one IDENT, not IF followed by fy, because the scanner takes the longest prefix. if alone matches both IF and IDENT, and IF wins because it comes first. <= is one token; < = is two.",
		args:    []string{"tokens", "examples/tatu.lex", "--text", "iffy if x<=y x< =y"},
		expect:  []string{"IDENT  iffy", "IF     if", "LE     <=", "ASSIGN"},
	},
	{
		title:   "Going back to the last accepting state",
		explain: "/* opens a comment that never closes. The scanner reads on, hoping for */, until the input ends; then it goes back to the last accepting state it passed, after the /, and the rest is scanned again.",
		args:    []string{"tokens", "--trace", "examples/tatu.lex", "--text", "/*x"},
		expect:  []string{"SLASH", "went 2 characters past the last accepting state, and back to /", "STAR"},
	},
	{
		title:   "Lexical errors, with line and column",
		explain: "ç is no letter of Tatu, a single & is no operator, and $ starts nothing. Each error skips one character, so the scanner reports all three and the exit status is 1.",
		args:    []string{"tokens", "examples/tatu.lex", "examples/broken.tatu"},
		status:  ExitLexical,
		expect:  []string{"unexpected 'ç'", "unexpected '&'", "unexpected '$'", "3 lexical errors"},
	},
	{
		title:   "A smaller lexer: orders at Café Quântico",
		explain: "The same generator on another specification. espresso is a DRINK, but espressos is a WORD: the longer match wins. Notes for the barista, in parentheses, are skipped.",
		args:    []string{"tokens", "examples/cafe.lex", "examples/order.txt"},
		expect:  []string{"DRINK  espresso", "WORD   espressos", "PRICE  R$1,50"},
	},
	{
		title:   "An error that reads more than one character",
		explain: "A price needs two digits after the comma. R$4,5 starts like a price and stops short, and R alone is no token either, so the error shows everything the scanner read.",
		args:    []string{"tokens", "examples/cafe.lex", "--text", "tip R$4,5."},
		status:  ExitLexical,
		expect:  []string{`unexpected 'R': no rule matches "R$4,5" or a prefix of it`},
	},
	{
		title:   "Character classes and the transition table",
		explain: "On planet Zorg numbers are bits and zorp means equals. The characters that every state treats alike form a class, and the table has one column per class: here 0 and 1 go together, and so do most letters.",
		args:    []string{"table", "examples/zorg.lex"},
		expect:  []string{"c4 0 1", "→ q0", "ZORP"},
	},
	{
		title:   "Tokens on Zorg",
		explain: "zorp is the keyword, zorpy a longer NAME, ** one POW rather than two TIMES. A lone z starts a NAME that never gets its second letter.",
		args:    []string{"tokens", "examples/zorg.lex", "--text", "zib + 101 ** 10 zorp zorpy z"},
		status:  ExitLexical,
		expect:  []string{"POW **", "ZORP zorp", "NAME zorpy", "unexpected 'z'"},
	},
	{
		title:   "Rules in the wrong order",
		explain: "In this draft IDENT comes before the keywords, so if and while are always identifiers. The generator finds the rules no word reaches, and the definition nobody uses.",
		args:    []string{"check", "examples/shadowed.lex"},
		expect:  []string{"the rule IF never wins: IDENT, on line 7, matches every word it matches; put IF first", "the definition digit is never used"},
	},
	{
		title:    "The lexer as Go code",
		explain:  "lexgen go writes the table and the scanning loop as one Go file with no dependencies; the compiler takes such a file for Tatu. Only the first lines are shown here.",
		args:     []string{"go", "examples/zorg.lex"},
		expect:   []string{"// Code generated by lexgen from zorg.lex; DO NOT EDIT.", "package zorg", "ZORP Kind = 1", "var next = [...][10]int16{"},
		maxLines: 30,
	},
	{
		title:    "The table as JSON, for a scanner in another language",
		explain:  "The same table, with the rules, the class of each ASCII character and the ranges above it.",
		args:     []string{"json", "examples/zorg.lex"},
		expect:   []string{`"name": "SPACE"`, `"other_class"`},
		maxLines: 16,
	},
	{
		title:   "A drawing for Graphviz",
		explain: "Pipe this into dot -Tsvg to draw the minimal DFA: each accepting state names its token, and each edge lists its characters.",
		args:    []string{"dot", "examples/zorg.lex"},
		expect:  []string{"digraph \"zorg\"", "shape=doublecircle"},
	},
}

// Demo plays every step of the tour and returns ExitOK, or ExitError at the first step whose output is
// not what the step describes. The sample files come from the program itself, so it runs anywhere.
func Demo(env Env, color bool) int {
	p := paint(color)
	inner := env
	inner.ReadFile = func(name string) ([]byte, error) {
		if rest, ok := strings.CutPrefix(name, "examples/"); ok {
			return fs.ReadFile(examples.Files, rest)
		}
		return env.ReadFile(name)
	}
	inner.Color = color
	for i, step := range demoSteps {
		fmt.Fprintf(env.Stdout, "%s %s\n", p.cyan(fmt.Sprintf("━━ %d/%d", i+1, len(demoSteps))), p.bold(step.title))
		fmt.Fprintf(env.Stdout, "%s\n", p.dim(wrap(step.explain, 100, "   ")))
		fmt.Fprintf(env.Stdout, "%s lexgen %s\n", p.yellow("$"), quoteArgs(step.args))
		var out bytes.Buffer
		inner.Stdout, inner.Stderr = &out, &out
		args := step.args
		if !color {
			args = append([]string{args[0], "--no-color"}, args[1:]...)
		}
		status := Main(args, inner)
		env.Stdout.Write([]byte(clip(out.String(), step.maxLines, step.tail)))
		plain := squeeze(stripANSI(out.String()))
		var missing []string
		for _, want := range step.expect {
			if !strings.Contains(plain, squeeze(want)) {
				missing = append(missing, want)
			}
		}
		if status != step.status || len(missing) > 0 {
			fmt.Fprintf(env.Stdout, "%s step %d exited with %d (expected %d)", p.red("✘"), i+1, status, step.status)
			if len(missing) > 0 {
				fmt.Fprintf(env.Stdout, " and did not print %q", missing)
			}
			fmt.Fprintln(env.Stdout)
			return ExitError
		}
		fmt.Fprintln(env.Stdout)
	}
	fmt.Fprintf(env.Stdout, "%s all %d steps showed what they describe.\n", p.green("✔"), len(demoSteps))
	return ExitOK
}

// clip keeps the first lines and the last tail lines of a text, and says how many it left out.
func clip(text string, lines, tail int) string {
	if lines == 0 {
		return text
	}
	all := strings.SplitAfter(text, "\n")
	if all[len(all)-1] == "" {
		all = all[:len(all)-1]
	}
	if len(all) <= lines+tail {
		return text
	}
	cut := len(all) - lines - tail
	return strings.Join(all[:lines], "") + fmt.Sprintf("   … %d more lines\n", cut) + strings.Join(all[len(all)-tail:], "")
}

func wrap(text string, width int, indent string) string {
	var lines []string
	line := indent
	for _, word := range strings.Fields(text) {
		if len([]rune(line))+len([]rune(word))+1 > width && line != indent {
			lines = append(lines, strings.TrimRight(line, " "))
			line = indent
		}
		line += word + " "
	}
	return strings.Join(append(lines, strings.TrimRight(line, " ")), "\n")
}

func quoteArgs(args []string) string {
	out := make([]string, len(args))
	for i, a := range args {
		if a == "" || strings.ContainsAny(a, " |*()?+[]'\"$\\<>&;") {
			a = "'" + a + "'"
		}
		out[i] = a
	}
	return strings.Join(out, " ")
}

// squeeze turns every run of blanks into one space, so that the expected text of a step does not
// depend on the width of a column.
func squeeze(s string) string { return strings.Join(strings.Fields(s), " ") }
