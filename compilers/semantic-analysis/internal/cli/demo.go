package cli

import (
	"bytes"
	"fmt"
	"io/fs"
	"strings"

	frontexamples "github.com/ruanpato/computer-science-studies/compilers/front-end/examples"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/examples"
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
		title:   "The attributes of Tatu",
		explain: "Each grammar symbol carries attributes. Inherited ones, such as env, the scope where names are looked up, come down from the parent; synthesized ones, such as type and val, go up from the children.",
		args:    []string{"attributes"},
		expect:  []string{"decls env inherited", "fresh inherited whether the block opens a scope of its own", "expr, and, equality, relation, env inherited", "sum, product, unary, primary type synthesized"},
	},
	{
		title:   "The semantic rules of one production",
		explain: "A local with an initial value. The rule that sets the scope of the expression goes before it; the check, the declaration and the node go at the end, so the initial value is read before the new name exists.",
		args:    []string{"scheme", "16"},
		expect:  []string{"before expr expr.env = stmt.env", "declare(stmt.env, IDENT.lexeme, local, type.type)", "stmt.node = Local(expr.node)"},
	},
	{
		title:   "The same rules as a translation scheme",
		explain: "The actions written in braces inside the bodies, where a left-to-right pass meets them: this is the translation scheme of the statements.",
		args:    []string{"scheme", "--inline", "stmt"},
		expect:  []string{`{ expr.env = stmt.env } expr ";"`, `"while" "(" { expr.env = stmt.env } expr ")"`},
	},
	{
		title:   "A dependency graph",
		explain: "Which attribute is computed from which in a sum. Any topological order of the graph is an order of evaluation, and no inherited attribute looks to its right: the rule is L-attributed.",
		args:    []string{"deps", "40"},
		expect:  []string{"sum.val sum₁.val, product.val", "order: sum.env", "✔ L-attributed"},
	},
	{
		title:   "The rule that needs two passes",
		explain: "The program scope holds every function and global, so a function may call another declared below it. That scope is computed from decls.sigs, synthesized by the same decls it is handed to.",
		args:    []string{"deps", "1"},
		expect:  []string{"decls.env decls.sigs", "with two passes"},
	},
	{
		title:   "The annotated parse tree",
		explain: "Every node of the parse tree with its attributes after the evaluation: ↓ what its parent gave it, ↑ what it gave back. 2 + 3 * 4 folds to 14 as it goes up.",
		args:    []string{"tree", "--cst", "--text", "int main() { return 2 + 3 * 4; }"},
		expect:  []string{"sum (40) ↓ env=function main ↑ type=int val=14 node=Add", "block (13) ↓ env=function main fn=main fresh=false"},
	},
	{
		title:    "The evaluation, step by step",
		explain:  "The first pass collects the signatures; the second visits the parse tree depth first, from left to right. The rules that only copy attributes are not traced.",
		args:     []string{"trace", "examples/first-burrow.tatu"},
		expect:   []string{"pass 1: decls.sigs", "function main: int()", "→ 16 stmt → type IDENT \"=\" expr \";\" ↓ env=function main fn=main"},
		maxLines: 16,
		tail:     3,
	},
	{
		title:    "The annotated syntax tree",
		explain:  "What the back end reads: each expression with its type and, when it is known, its value; each name with the symbol it means and its slot. The parameter beetles of snack hides the global.",
		args:     []string{"tree", "examples/winter.tatu"},
		expect:   []string{"Global beetles type=int value=23 slot=0", "Function snack type=int(int) locals=1 returns=true", "of=parameter beetles (slot 0)", "While returns=true"},
		maxLines: 26,
		tail:     4,
	},
	{
		title:   "The symbol table",
		explain: "Scopes nest: the program, each function, each block. A local gets a slot of its function whatever block declares it, so the back end knows the size of each frame.",
		args:    []string{"symbols", "examples/winter.tatu"},
		expect:  []string{"program print built-in void(int, ...)", "beetles global int = 23 0 2:5", "beetles local int 1 33:17", "main 0+2"},
	},
	{
		title:   "Whole programs that pass",
		explain: "The programs of the front end and of this work, checked at once.",
		args:    []string{"check", "examples/burrows.tatu", "examples/first-burrow.tatu", "examples/winter.tatu"},
		expect:  []string{"✔ examples/burrows.tatu: 5 functions, 2 globals, 6 parameters and 3 locals; no semantic errors"},
	},
	{
		title:   "Every mistake, with its place",
		explain: "A program that parses but breaks the rules: a global that is not a constant, an int as a condition, a bool assigned to an int, a function that does not exist, a wrong number of arguments, a name declared twice and a bool in a sum.",
		args:    []string{"check", "examples/mistakes.tatu"},
		status:  ExitRejected,
		expect:  []string{"examples/mistakes.tatu:12:19: semantic error: dig takes 1 argument, not 2", "examples/mistakes.tatu:13:9: semantic error: burrows is already declared in this scope, as the local at 12:9", "7 semantic errors"},
	},
	{
		title:   "One mistake, one error",
		explain: "An undeclared name gets the error type, shown as ?, which matches every type: the operators above it say nothing more.",
		args:    []string{"tree", "--text", "int main() { return (ghost + 1) * 2; }"},
		status:  ExitRejected,
		expect:  []string{"Mul type=?", "Name ghost type=?", "text:1:22: semantic error: ghost is not declared", "1 semantic error"},
	},
	{
		title:   "A path without a return",
		explain: "The synthesized attribute returns says whether every path through a statement ends in a return; a function that returns int needs it true for its body.",
		args:    []string{"check", "--text", "int nap(int hours) { if (hours > 8) { return hours; } } void main() { }"},
		status:  ExitRejected,
		expect:  []string{"nap returns int, but the end of its body can be reached without a return"},
	},
	{
		title:   "Ints of 32 bits",
		explain: "Constant values fold as RISC-V computes them: the largest int plus one wraps around to the smallest.",
		args:    []string{"tree", "--text", "int wrapped = 2147483647 + 1; void main() { }"},
		expect:  []string{"Global wrapped type=int value=-2147483648"},
	},
	{
		title:   "Running the annotated tree",
		explain: "The tree holds all a back end needs: walking it runs the program. The armadillo eats five beetles on even nights.",
		args:    []string{"run", "examples/winter.tatu"},
		expect:  []string{"1 0 -20", "2 5", "18"},
	},
	{
		title:    "A drawing for Graphviz",
		explain:  "Pipe this into dot -Tsvg to draw the annotated tree, each node with its attributes.",
		args:     []string{"dot", "examples/first-burrow.tatu"},
		expect:   []string{`digraph "examples/first-burrow.tatu"`, `type=int\lvalue=14`},
		maxLines: 6,
	},
}

// readSample finds a sample program: those of this work, then those of the front end.
func readSample(name string) ([]byte, bool) {
	rest, ok := strings.CutPrefix(name, "examples/")
	if !ok {
		return nil, false
	}
	if data, err := fs.ReadFile(examples.Files, rest); err == nil {
		return data, true
	}
	if data, err := fs.ReadFile(frontexamples.Files, rest); err == nil {
		return data, true
	}
	return nil, false
}

// Demo plays every step of the tour and returns ExitOK, or ExitError at the first step whose output is
// not what the step describes. The sample programs come from the program itself, so it runs anywhere.
func Demo(env Env, color bool) int {
	p := paint(color)
	inner := env
	inner.ReadFile = func(name string) ([]byte, error) {
		if data, ok := readSample(name); ok {
			return data, nil
		}
		return env.ReadFile(name)
	}
	inner.Color = color
	for i, step := range demoSteps {
		fmt.Fprintf(env.Stdout, "%s %s\n", p.cyan(fmt.Sprintf("━━ %d/%d", i+1, len(demoSteps))), p.bold(step.title))
		fmt.Fprintf(env.Stdout, "%s\n", p.dim(wrap(step.explain, 100, "   ")))
		fmt.Fprintf(env.Stdout, "%s sema %s\n", p.yellow("$"), quoteArgs(step.args))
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

// clip keeps the first lines and the last tail lines of a text, and says how many it skipped.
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
		if a == "" || strings.ContainsAny(a, " |*()?+[]'\"$\\<>&;{}") {
			a = "'" + a + "'"
		}
		out[i] = a
	}
	return strings.Join(out, " ")
}

// squeeze turns every run of blanks into one space, so that the expected text of a step does not
// depend on the width of a column.
func squeeze(s string) string { return strings.Join(strings.Fields(s), " ") }
