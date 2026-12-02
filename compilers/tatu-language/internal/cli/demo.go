package cli

import (
	"bytes"
	"fmt"
	"strings"

	"github.com/ruanpato/computer-science-studies/compilers/tatu-language/internal/term"
	"github.com/ruanpato/computer-science-studies/compilers/tatu-language/measure"
)

type demoStep struct {
	title   string
	explain string
	args    []string
	status  int
	expect  []string // text the output must contain, with any white space
	tools   bool     // the step runs RARS or the cache simulator
	lines   int      // show only the first lines of a long output; 0 shows all
}

// A program with the mistakes people make when they come from another language.
const oops = `int nights = 0;
void main() {
    int snacks = 7;
    while (snacks) {
        snacks = snacks - 1;
    }
    print(snacks > 0);
    nights = burrow + 1;
}`

var demoSteps = []demoStep{
	{
		title:   "A program in Tatu",
		explain: "Functions, variables, if and while, ints and bools: that is the whole language. The colours come from the tokens that the lexer of the compiler finds.",
		args:    []string{"show", "samples/gcd.tatu"},
		expect:  []string{"return gcd(b, a % b);", "while (a != b)"},
		lines:   30,
	},
	{
		title:   "Compile and run, in one step",
		explain: "Each line has the sides of a floor, the side of its largest square tile, how many tiles it takes and the calls of gcd. The program becomes RISC-V and runs in RARS; the last line, which --stats adds, says what that cost.",
		args:    []string{"run", "--stats", "samples/gcd.tatu"},
		expect:  []string{"48 36 12 12 3", "1071 462 21 1122 4", "instructions of assembly"},
		tools:   true,
	},
	{
		title:   "Three mistakes, three answers",
		explain: "An int as a condition, a bool in print and a name nobody declared. Each one is shown at its place, and the common ones say what to write instead.",
		args:    []string{"run", "--text", oops},
		status:  ExitRejected,
		expect:  []string{"4 │ while (snacks) {", "^^^^^^", "compare it, as in x != 0", "burrow is not declared", "3 errors"},
	},
	{
		title:   "A comparison that does not chain",
		explain: "The parser stops at the second <, because the grammar has no a < b < c.",
		args:    []string{"run", "--text", "void main() { if (1 < 2 < 3) { print(1); } }"},
		status:  ExitRejected,
		expect:  []string{"syntax error", "comparisons do not chain: write a < b && b < c."},
	},
	{
		title:   "An error that only the run finds",
		explain: "The division stops the compiled program, which names the place in the source; the 4 was already printed.",
		args:    []string{"run", "--text", "void main() { int crumbs = 4; print(crumbs); print(12 / (crumbs - 4)); }"},
		status:  ExitRejected,
		expect:  []string{"4", "runtime error: division by zero", "^"},
		tools:   true,
	},
	{
		title:   "Every sample, checked",
		explain: "Each program is compiled twice, with and without the optimiser, runs in RARS and must print exactly the recorded text.",
		args:    []string{"samples"},
		expect:  []string{"✔ factorial", "✔ stirling-second", "5 samples compiled, ran in RARS and printed what they should"},
		tools:   true,
	},
	{
		title:   "Two ways to write one routine",
		explain: "The numbers of the second kind: how many ways to put n odd socks in k equal drawers. On the left, the routine written by hand, which makes its frame only when it has to call itself; on the right, the compiled one, which makes it first and saves more registers.",
		args:    []string{"beside", "stirling-second"},
		expect:  []string{"stirling2_word: │ fn_stirling2:", "addi sp, sp, -32"},
	},
	{
		title:   "What the difference costs",
		explain: "Both print the same triangle. The table counts the machine instructions of each routine, its frame and what it did, then the whole program; last, the memory traces of the runs in five sizes of cache. A larger cache narrows the gap in hit rate, not the gap in accesses.",
		args:    []string{"compare", "stirling-second"},
		expect:  []string{"the 3 versions print the same 36 lines", "by hand 27 16 968 12471", "compiled 36 32 968", "hit rate by cache size", "misses by cache size"},
		tools:   true,
	},
	{
		title:   "Multiplying without a multiply instruction",
		explain: "The factorial of the RISC-V exercises uses the base instruction set, so it multiplies by shifts and adds. The compiler writes mul, and takes fewer instructions than that version, but not fewer than one written by hand with mul.",
		args:    []string{"compare", "factorial"},
		expect:  []string{"the 4 versions print the same 13 lines", "by hand, shifts and adds", "by hand, with mul"},
		tools:   true,
		lines:   9,
	},
}

// Demo plays every step of the tour and returns ExitOK, or ExitError at the first step whose output is not
// what the step describes. The steps that need RARS or Python are skipped, with a note, where they are
// missing.
func Demo(env Env, p term.Paint) int {
	tools, skipped := measure.Available(), 0
	for i, step := range demoSteps {
		fmt.Fprintf(env.Stdout, "%s %s\n", p.Cyan(fmt.Sprintf("━━ %d/%d", i+1, len(demoSteps))), p.Bold(step.title))
		fmt.Fprintf(env.Stdout, "%s\n", p.Dim(wrap(step.explain, 100, "   ")))
		fmt.Fprintf(env.Stdout, "%s tatu %s\n", p.Yellow("$"), commandLine(step.args))
		if step.tools && !tools {
			fmt.Fprintf(env.Stdout, "%s skipped: it needs rars, rars-trace and python3, which the riscv image has\n\n", p.Yellow("—"))
			skipped++
			continue
		}
		var out bytes.Buffer
		status := Main(step.args, Env{Stdin: strings.NewReader(""), Stdout: &out, Stderr: &out, Color: bool(p), Getenv: env.Getenv})
		fmt.Fprint(env.Stdout, clip(out.String(), step.lines))
		plain := squeeze(term.Strip(out.String()))
		var missing []string
		for _, want := range step.expect {
			if !strings.Contains(plain, squeeze(want)) {
				missing = append(missing, want)
			}
		}
		if status != step.status || len(missing) > 0 {
			fmt.Fprintf(env.Stdout, "%s step %d exited with %d (expected %d)", p.Red("✘"), i+1, status, step.status)
			if len(missing) > 0 {
				fmt.Fprintf(env.Stdout, " and did not print %q", missing)
			}
			fmt.Fprintln(env.Stdout)
			return ExitError
		}
		fmt.Fprintln(env.Stdout)
	}
	if skipped > 0 {
		fmt.Fprintf(env.Stdout, "%s %d steps showed what they describe; %d were skipped.\n", p.Yellow("✔"), len(demoSteps)-skipped, skipped)
		return ExitOK
	}
	fmt.Fprintf(env.Stdout, "%s all %d steps showed what they describe.\n", p.Green("✔"), len(demoSteps))
	return ExitOK
}

// commandLine writes arguments as a shell would read them.
func commandLine(args []string) string {
	out := make([]string, len(args))
	for i, a := range args {
		if strings.ContainsAny(a, " \n") {
			a = "'" + a + "'"
		}
		out[i] = a
	}
	return strings.Join(out, " ")
}

// clip keeps the first lines of a text and says how many it left.
func clip(text string, lines int) string {
	all := strings.SplitAfter(strings.TrimSuffix(text, "\n"), "\n")
	if lines == 0 || len(all) <= lines {
		return text
	}
	return strings.Join(all[:lines], "") + fmt.Sprintf("   … %d more lines\n", len(all)-lines)
}

// squeeze turns every run of white space into one space, so that a step may name text of a table without
// its alignment.
func squeeze(s string) string { return strings.Join(strings.Fields(s), " ") }

// wrap breaks a text into lines of at most width characters, each with an indent.
func wrap(text string, width int, indent string) string {
	var lines []string
	line := ""
	for _, word := range strings.Fields(text) {
		if line != "" && len([]rune(line))+1+len([]rune(word)) > width {
			lines = append(lines, indent+line)
			line = word
			continue
		}
		line = strings.TrimSpace(line + " " + word)
	}
	return strings.Join(append(lines, indent+line), "\n")
}
