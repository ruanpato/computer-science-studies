package cli

import (
	"bytes"
	"fmt"
	"io/fs"
	"strings"

	"github.com/ruanpato/computer-science-studies/compilers/front-end/examples"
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
		title:   "A grammar from the textbooks",
		explain: "Sums and products of ids, with parentheses. The parser adds production 0, E' → E, so that accepting is one more reduction. @Add and @Mul name the nodes of the abstract syntax tree.",
		args:    []string{"grammar", "examples/expr.grammar"},
		expect:  []string{`1 E → E "+" T @Add`, `terminals "+" "*" "(" ")" id $`},
	},
	{
		title:   "FIRST and FOLLOW",
		explain: "Without left recursion the same expressions need ε. FIRST(E') holds \"+\" and ε; FOLLOW(F) collects what can come after a factor: the operators, \")\" and the end of the input.",
		args:    []string{"sets", "examples/expr-ll.grammar"},
		expect:  []string{`E' yes { "+", ε } { ")", $ }`, `F no { "(", id } { "+", "*", ")", $ }`},
	},
	{
		title:    "The canonical collection of LR(0) items",
		explain:  "Each state is a set of items, a production with a dot where the parser is. Closure adds the productions of the non-terminal after a dot; goto moves the dot over a symbol. Twelve states, numbered as in the books.",
		args:     []string{"items", "examples/expr.grammar"},
		expect:   []string{`goto: E → I1, T → I2, F → I3, "(" → I4, id → I5`, `F → "(" E ")" ·`, "12 states, 34 items, 16 of them in kernels"},
		maxLines: 22,
		tail:     4,
	},
	{
		title:   "The SLR(1) table",
		explain: "A shift for each goto on a terminal, a goto for each goto on a non-terminal, and a reduction by A → α on each terminal of FOLLOW(A). No cell has two actions.",
		args:    []string{"table", "examples/expr.grammar"},
		expect:  []string{"2 r2 s7 r2 r2", "8 s6 s11", "12 states, 36 action cells and 9 goto cells filled, 0 conflicts"},
	},
	{
		title:   "The parser at work",
		explain: "The stack holds states with the symbols between them; each move shifts the next token or reduces the top of the stack by a production. Each reduction builds a node of the tree; here the parentheses make the sum a factor of the product.",
		args:    []string{"parse", "--trace", "examples/expr.grammar", "--text", "id * ( id + id )"},
		expect:  []string{"1 0 id * ( id + id ) $ shift id, go to 5", "reduce by 6: F → id", "accept", "Mul", "└── Add"},
	},
	{
		title:   "Without lookahead, the same automaton conflicts",
		explain: "An LR(0) table reduces on every terminal. In I2 the parser cannot tell whether T is done or a * follows. FOLLOW is what settles it in SLR(1).",
		args:    []string{"check", "--method", "lr0", "examples/expr.grammar"},
		status:  ExitRejected,
		expect:  []string{`I2 on "*": shift/reduce`, "reduce by 2, on every terminal", "with 2 conflicts"},
	},
	{
		title:   "The dangling else",
		explain: "When the bodies need no braces, an else after two ifs could belong to either. The conflict names the two items that want different moves in the same cell.",
		args:    []string{"check", "examples/dangling-else.grammar"},
		status:  ExitRejected,
		expect:  []string{`on "else": shift/reduce`, `since "else" is in FOLLOW(stmt)`, "the parser takes s"},
	},
	{
		title:   "Which if gets the else",
		explain: "Taking the shift gives the else to the nearest if, as C does. The parse tree shows it inside the second if. Tatu avoids the question: its bodies are always blocks.",
		args:    []string{"parse", "--cst", "examples/dangling-else.grammar", "--text", "if rain then if sun then dig else nap"},
		expect:  []string{"warning: the SLR(1) table has 1 conflict", `└── stmt (2)`, `"else"`},
	},
	{
		title:   "SLR(1) against LALR(1) and LR(1)",
		explain: "Assignments through pointers. SLR(1) reduces L to R whenever = can follow R somewhere, which is a conflict; the LR(1) items know where they are, and LALR(1) keeps that knowledge in the ten LR(0) states.",
		args:    []string{"compare", "examples/pointers.grammar"},
		expect:  []string{"SLR(1) 10 1 0", "LALR(1) 10 0 0", "LR(1) 14 0 0"},
	},
	{
		title:    "The LR(1) items behind it",
		explain:  "Each item carries the terminals that may follow it. In I2 the item R → L · may only be reduced at the end of the input, so = is free for the shift.",
		args:     []string{"items", "--lr1", "examples/pointers.grammar"},
		expect:   []string{`S → L · "=" R { $ }`, `R → L · { $ }`, "14 states of the canonical LR(1) collection"},
		maxLines: 16,
		tail:     1,
	},
	{
		title:   "A reduce/reduce conflict on Zorg",
		explain: "zib is a drink and a snack. Both reductions want \"please\" next, and no lookahead tells them apart: the parser takes the production written first.",
		args:    []string{"check", "examples/zib.grammar"},
		status:  ExitRejected,
		expect:  []string{`on "please": reduce/reduce`, "the production written first"},
	},
	{
		title:   "The grammar of Tatu",
		explain: "The language of the compiler track: functions, globals, blocks, if with else if, while, return, calls and seven levels of operators. Its tokens come from the lexer that lexgen generated.",
		args:    []string{"check", "examples/tatu.grammar"},
		expect:  []string{"60 productions", "LR(0) automaton of 111 states", "with no conflicts"},
	},
	{
		title:   "How big the tables of Tatu are",
		explain: "The same grammar under the four methods. LR(0) is not enough for Tatu, SLR(1) is; canonical LR(1) needs several times the states for the same result.",
		args:    []string{"compare", "examples/tatu.grammar"},
		expect:  []string{"SLR(1)", "LR(1)"},
	},
	{
		title:   "A Tatu program, as an abstract syntax tree",
		explain: "The armadillo's first burrow. Punctuation and keywords leave no node; labels name the nodes, lists come out flat, and * sits below + as precedence says.",
		args:    []string{"parse", "examples/tatu.grammar", "examples/first-burrow.tatu"},
		expect:  []string{"Program", "Function", "Local", "Add", "Mul", "Return"},
	},
	{
		title:   "The parse tree, for the semantic analysis",
		explain: "One node per production, with its number and the place of its first token: the shape that a translation scheme annotates, one semantic rule per production.",
		args:    []string{"parse", "--cst", "--positions", "examples/tatu.grammar", "--text", "int burrows = 1 + 2;"},
		expect:  []string{"decl (6)", "sum (40)", "NUMBER 2 1:19"},
	},
	{
		title:   "A syntax error, with what was expected",
		explain: "A sum is no statement in Tatu. The parser stops at the + with the line, the column and the tokens that could have come there.",
		args:    []string{"parse", "examples/tatu.grammar", "examples/oops.tatu"},
		status:  ExitRejected,
		expect:  []string{`examples/oops.tatu:3:10: syntax error: unexpected "+"; expected "(" or "="`},
	},
	{
		title:   "Lexical errors come first",
		explain: "The generated lexer of Tatu reads the input before the parser; ç is no letter of Tatu.",
		args:    []string{"parse", "examples/tatu.grammar", "--text", "int preço = 3;"},
		status:  ExitRejected,
		expect:  []string{"text:1:8: lexical error: unexpected 'ç'", "1 lexical error"},
	},
	{
		title:    "A whole program",
		explain:  "The armadillo plans the winter: globals, functions with parameters, while, else if and nested calls.",
		args:     []string{"parse", "examples/tatu.grammar", "examples/burrows.tatu"},
		expect:   []string{"Global", "While", "If", "Call", "Neg"},
		maxLines: 18,
		tail:     3,
	},
	{
		title:    "A drawing for Graphviz",
		explain:  "Pipe this into dot -Tsvg to draw the LR(0) automaton: each box is a state with its kernel above the line, and states that reduce have a double border.",
		args:     []string{"dot", "examples/expr.grammar"},
		expect:   []string{`digraph "expr"`, "peripheries=2", `I0 -> I1 [label="E"]`},
		maxLines: 6,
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
		fmt.Fprintf(env.Stdout, "%s slr %s\n", p.yellow("$"), quoteArgs(step.args))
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
