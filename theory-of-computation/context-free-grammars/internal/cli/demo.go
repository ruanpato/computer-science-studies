package cli

import (
	"bytes"
	"fmt"
	"io/fs"
	"strings"

	"github.com/ruanpato/computer-science-studies/theory-of-computation/context-free-grammars/examples"
)

type demoStep struct {
	title    string
	explain  string
	args     []string
	status   int
	expect   []string // text the output must contain, whatever its blanks
	maxLines int      // show only the first lines of a long output; 0 shows all
}

var demoSteps = []demoStep{
	{
		title:   "A grammar of sums and products",
		explain: "The file is in the format of the compiler's front end. E and T derive strings that begin with themselves, which a top-down parser cannot follow, and the right sides are too long for CYK: the next steps mend both.",
		args:    []string{"info", "examples/arithmetic.grammar"},
		expect:  []string{"left recursion E ⇒ E (direct); T ⇒ T (direct)", "language infinite, without the empty word"},
	},
	{
		title:   "Its words, from the shortest",
		explain: "The words of each symbol are built from the words of the symbols in its alternatives. This list works on the grammar as written, so it can judge the transformations.",
		args:    []string{"words", "--max", "5", "examples/arithmetic.grammar"},
		expect:  []string{"3 (x) x+x x*x", "15 words of up to 5 terminals"},
	},
	{
		title:   "Direct left recursion",
		explain: "E → E + T | T says: a T, then any number of + T. The new symbol E' derives that tail.",
		args:    []string{"unleft", "examples/arithmetic.grammar"},
		expect:  []string{`E' -> "+" T E' | ε`, `T' -> "*" F T' | ε`},
	},
	{
		title:   "Indirect left recursion",
		explain: "A rumour begins with a tale and a tale with a rumour. The alternatives of rumour go into tale, where the recursion becomes direct; then it is turned around as before.",
		args:    []string{"unleft", "--trace", "examples/gossip.grammar"},
		expect:  []string{"SUBSTITUTE: tale → rumour …", `+ tale → tale "allegedly" "says" "who"`, `tale' -> "allegedly" "says" "who" tale'`},
	},
	{
		title:   "Chomsky normal form, stage by stage",
		explain: "Only A → B C and A → a are allowed. The café orders need four stages: TERM moves terminals out of long right sides, BIN cuts them into pairs, DEL drops ε and UNIT drops A → B.",
		args:    []string{"cnf", "--trace", "examples/orders.grammar"},
		expect:  []string{"BIN: right sides", "+ order.1 → drink extras", "DEL: nullable: size, extras", "the result, 16 productions"},
	},
	{
		title:   "The empty word, with care",
		explain: "The macaws may say nothing at all. The normal form keeps ε at a new start symbol that no right side has, so that ε cannot come back in the middle of a word.",
		args:    []string{"cnf", "examples/palindromes.grammar"},
		expect:  []string{"P0 -> [a] P.1", "| ε", `[a] -> "a"`},
	},
	{
		title:   "The table of Cocke, Younger and Kasami",
		explain: "Each cell holds the symbols that derive a part of the word: its column is where the part begins, its row how long it is. A cell comes from two shorter parts side by side. The last one is the whole word.",
		args:    []string{"cyk", "examples/arithmetic.grammar", "x+x*x"},
		expect:  []string{"3 E0 E · E0 E T", "5 E0 E", "has the start symbol, E0", "└── T.1"},
	},
	{
		title:   "A word that is not in the language",
		explain: "x+*x: no pair of parts gives the whole word, and the last cell is empty.",
		args:    []string{"cyk", "examples/arithmetic.grammar", "x+*x"},
		status:  ExitNo,
		expect:  []string{"x+*x ✘ rejected", "4 ·", "does not have the start symbol"},
	},
	{
		title:   "The tree in the grammar as written",
		explain: "The normal form changes the trees. This one uses the original productions, and the leftmost derivation reads it from the top: one production at a time, always on the leftmost symbol.",
		args:    []string{"tree", "--derivation", "examples/balanced.grammar", "()()"},
		expect:  []string{"()() has one parse tree", "S ─ ε", `⇒ "(" ")" "(" S ")" S`},
	},
	{
		title:   "An ambiguous grammar",
		explain: "One rule for all the expressions, and x+x+x has two trees: the grammar does not say which + comes first. The exit status is 1.",
		args:    []string{"ambiguous", "examples/arithmetic-ambiguous.grammar"},
		status:  ExitNo,
		expect:  []string{"ambiguous: x+x+x has 2 parse trees", "one tree", "another"},
	},
	{
		title:   "Counting trees",
		explain: "With n operators, the number of trees is the n-th Catalan number: the ways to put the parentheses. Seven operators give 429.",
		args:    []string{"tree", "examples/arithmetic-ambiguous.grammar", "x+x*x+x*x+x*x+x"},
		expect:  []string{"has 429 parse trees"}, maxLines: 1,
	},
	{
		title:   "Three rules against one",
		explain: "Both grammars of expressions have the same words, as far as the comparison goes; only the trees differ. No algorithm can compare every length.",
		args:    []string{"equiv", "examples/arithmetic.grammar", "examples/arithmetic-ambiguous.grammar"},
		expect:  []string{"the same words of up to 7 terminals"},
	},
	{
		title:   "A pushdown automaton that counts tunnels",
		explain: "The armadillo puts an O on the stack for each ( and takes one off for each ). The word is accepted when the stack ends up empty.",
		args:    []string{"run", "--trace", "examples/balanced.pda", "(())"},
		expect:  []string{"(()) ✔ accepted in 5 moves", "dig )) O O Z", "dig ε ε dig ε Z -> dig ε"},
	},
	{
		title:   "An automaton that guesses",
		explain: "Nothing marks the middle of a palindrome, so the macaw tries every place at once; arara is accepted because one guess works. This one accepts by final state.",
		args:    []string{"run", "--trace", "examples/palindromes.pda", "arara", "araa"},
		status:  ExitNo,
		expect:  []string{"arara ✔ accepted in 6 moves", "second ra R A Z first a R -> second R", "araa ✘ rejected"},
	},
	{
		title:   "From a grammar to an automaton",
		explain: "One state, and the stack holds what is still to be derived: a symbol on the top gives way to one of its alternatives, and a terminal on the top is read. Its computations are leftmost derivations.",
		args:    []string{"topda", "examples/balanced.grammar"},
		expect:  []string{`q ε S -> q "(" S ")" S`, `q "(" "(" -> q ε`},
	},
	{
		title:   "And back to a grammar",
		explain: "[p,X,q] derives the words that take the automaton from p to q and remove X from the stack. Here [dig,O,dig] derives everything up to the ) that closes a tunnel, that one included.",
		args:    []string{"togrammar", "examples/balanced.pda"},
		expect:  []string{"S -> [dig,Z,dig]", "[dig,O,dig] -> ( [dig,O,dig] [dig,O,dig]"},
	},
	{
		title:   "The automaton and the grammar agree",
		explain: "equiv takes automata too, by way of their grammars.",
		args:    []string{"equiv", "examples/arithmetic.pda", "examples/arithmetic.grammar"},
		expect:  []string{"the same words of up to 7 terminals"},
	},
	{
		title:    "A drawing for Graphviz",
		explain:  "Pipe this into dot -Tsvg to draw the tree; cfg dot does the same for an automaton.",
		args:     []string{"tree", "--dot", "examples/arithmetic.grammar", "x*x"},
		expect:   []string{"digraph tree", "rank=same"},
		maxLines: 8,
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
		fmt.Fprintf(env.Stdout, "%s cfg %s\n", p.yellow("$"), quoteArgs(step.args))
		var out bytes.Buffer
		inner.Stdout, inner.Stderr = &out, &out
		status := Main(step.args, inner)
		fmt.Fprint(env.Stdout, clip(out.String(), step.maxLines))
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

// clip keeps the first lines of a text and says how many more there are.
func clip(text string, lines int) string {
	all := strings.SplitAfter(strings.TrimSuffix(text, "\n"), "\n")
	if lines == 0 || len(all) <= lines {
		return text
	}
	return strings.Join(all[:lines], "") + fmt.Sprintf("   … %d more lines\n", len(all)-lines)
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

// squeeze turns every run of blanks into one space, so that the expected text of a step does not depend on
// the width of a column.
func squeeze(s string) string { return strings.Join(strings.Fields(s), " ") }
