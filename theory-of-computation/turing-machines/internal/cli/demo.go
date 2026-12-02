package cli

import (
	"bytes"
	"fmt"
	"io/fs"
	"strings"

	"github.com/ruanpato/computer-science-studies/theory-of-computation/turing-machines/examples"
)

type demoStep struct {
	title    string
	explain  string
	args     []string
	status   int
	expect   []string // text the output must contain, whatever its blanks
	maxLines int      // show only the first lines of a long output; 0 shows all
	tail     int      // and this many lines of its end
}

var demoSteps = []demoStep{
	{
		title:   "A machine in a text file",
		explain: "Each rule says what to do in a state with a symbol under the head: write, move, and go to a state. This one adds two numbers written in ones.",
		args:    []string{"info", "examples/unary-addition.tm"},
		expect:  []string{"5 states, 7 rules, 1 tape", "shoo 1 -> home _ L"},
	},
	{
		title:   "Every configuration",
		explain: "The brackets are the head. The + becomes a 1, which makes one too many, and the machine takes one off the end.",
		args:    []string{"run", "--trace", "examples/unary-addition.tm", "11+1"},
		expect:  []string{"2 first _ 1 1[+]1 _", "5 shoo _ 1 1 1[1]_", "✔ accepted after 10 steps, with 111 on the tape"},
	},
	{
		title:   "Words that are not a sum",
		explain: "A state without a rule for the symbol under the head stops the machine, and it rejects. The exit status is 1.",
		args:    []string{"run", "examples/unary-addition.tm", "111+11", "111", "1+1+1"},
		status:  ExitNo,
		expect:  []string{"with 11111 on the tape", "in state first, which has no rule for _", "in state second, which has no rule for +"},
	},
	{
		title:    "Beyond the reach of a stack",
		explain:  "As many a as b and as many b as c: no context-free grammar has these words. Each round crosses out one of each and walks back for the next.",
		args:     []string{"run", "--trace", "examples/anbncn.tm", "aabbcc"},
		expect:   []string{"9 next X[a]Y b Z c _", "✔ accepted after 23 steps, with XXYYZZ on the tape"},
		maxLines: 12,
		tail:     3,
	},
	{
		title:   "Copying a word, with one tape and with two",
		explain: "With one tape the parrot walks to the end and back for every letter; with a second tape it goes over the word three times. The steps are 2n²+5n+3 against 3n+3.",
		args:    []string{"steps", "examples/copy.tm", "examples/copy-two-tapes.tm", "", "ab", "abab", "abababab", "abababababababab"},
		expect:  []string{"8 171 27", "16 595 51"},
	},
	{
		title:   "A machine with two tapes",
		explain: "One line per tape. While it listens, the order goes on both; then it reads the second tape and writes on the first.",
		args:    []string{"run", "--trace", "examples/copy-two-tapes.tm", "ab"},
		expect:  []string{"3 rewind a b #[_]_ _ _ a[b]_", "✔ accepted after 9 steps, with ab#ab on the tape"},
	},
	{
		title:   "A run that never ends, and can be seen not to",
		explain: "The capybara paces up and down. When a configuration comes back, the machine will do for ever what it did since, and that settles it.",
		args:    []string{"run", "--trace", "--limit", "6", "examples/pacing.tm", "..."},
		status:  ExitNo,
		expect:  []string{"↻ never halts: the configuration of step 2 comes back at step 4"},
	},
	{
		title:   "A run without a verdict",
		explain: "The armadillo walks to the right looking for coffee. Without any, no configuration ever comes back, and a limit on the steps is the only way out. No program can tell, for every machine, a long run from an endless one.",
		args:    []string{"run", "examples/coffee.tm", "...c", "..."},
		status:  ExitNo,
		expect:  []string{"...c ✔ accepted after 4 steps", "... ? no verdict after 1,000,000 steps"},
	},
	{
		title:   "How long can a small machine take?",
		explain: "Four states and an empty tape: 107 steps, and then it stops. A similar machine with five states takes 47,176,870.",
		args:    []string{"run", "examples/busy-beaver-4.tm", ""},
		expect:  []string{"after 107 steps"},
	},
	{
		title:   "A machine is a word",
		explain: "Number the states, the symbols and the moves, and write each rule as five numbers in zeros. After the 111 comes the word.",
		args:    []string{"encode", "--table", "examples/unary-addition.tm", "1+1"},
		expect:  []string{"states first=1 done=2 second=4", "010010100100", "word 001000100"},
	},
	{
		title:   "A machine that runs every other",
		explain: "examples/universal.tm reads that code and does what the machine would do, to the same state and the same tape.",
		args:    []string{"universal", "examples/unary-addition.tm", "11+1"},
		expect:  []string{"directly ✔ accepted after 10 steps, with 111 on the tape", "universal ✔ accepted after 2,199 steps, in state done with 111 on its tapes"},
	},
	{
		title:   "It inherits their endless runs",
		explain: "The universal machine recognises the pairs of a machine and a word that it accepts. It does not decide them: where the armadillo goes on, so does it.",
		args:    []string{"universal", "examples/coffee.tm", ".."},
		status:  ExitNo,
		expect:  []string{"directly ? no verdict", "universal ? no verdict"},
	},
	{
		title:   "The diagonal",
		explain: "Since a machine is a word, it can be asked about itself. D turns the answers of the diagonal around, and so it is different from every machine in the list, however long the list.",
		args: []string{"diagonal", "examples/diagonal/anything.tm", "examples/diagonal/even.tm", "examples/diagonal/nothing.tm",
			"examples/diagonal/seeker.tm", "examples/diagonal/thirds.tm"},
		expect: []string{"⟨anything⟩ ⟨even⟩ ⟨nothing⟩ ⟨seeker⟩ ⟨thirds⟩", "anything yes yes yes yes yes", "seeker ? ? ? ? ?", "so D is none of these machines"},
	},
	{
		title:    "The animated tape",
		explain:  "In a terminal, play draws each step over the one before; --delay sets the pace. Here it prints them one after the other.",
		args:     []string{"play", "--delay", "0", "examples/copy.tm", "a"},
		expect:   []string{"step 10 state done", "✔ accepted after 10 steps, with a#a on the tape"},
		maxLines: 6,
		tail:     3,
	},
	{
		title:    "A drawing for Graphviz",
		explain:  "Pipe this into dot -Tsvg to draw the machine.",
		args:     []string{"dot", "examples/unary-addition.tm"},
		expect:   []string{"digraph tm", `label="+ → 1 R"`},
		maxLines: 8,
	},
}

// Demo plays every step of the tour and returns ExitOK, or ExitError at the first step whose output is not
// what the step describes. The sample files come from the program itself, so it runs anywhere.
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
	inner.Terminal = false
	for i, step := range demoSteps {
		fmt.Fprintf(env.Stdout, "%s %s\n", p.cyan(fmt.Sprintf("━━ %d/%d", i+1, len(demoSteps))), p.bold(step.title))
		fmt.Fprintf(env.Stdout, "%s\n", p.dim(wrap(step.explain, 100, "   ")))
		fmt.Fprintf(env.Stdout, "%s tm %s\n", p.yellow("$"), quoteArgs(step.args))
		var out bytes.Buffer
		inner.Stdout, inner.Stderr = &out, &out
		status := Main(step.args, inner)
		fmt.Fprint(env.Stdout, clip(out.String(), step.maxLines, step.tail))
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

// clip keeps the first lines and the last tail lines of a text, and says how many are between them.
func clip(text string, lines, tail int) string {
	all := strings.SplitAfter(strings.TrimSuffix(text, "\n"), "\n")
	if lines == 0 || len(all) <= lines+tail {
		return text
	}
	between := len(all) - lines - tail
	end := strings.Join(all[len(all)-tail:], "")
	if tail > 0 {
		end += "\n"
	}
	return strings.Join(all[:lines], "") + fmt.Sprintf("   … %d more lines\n", between) + end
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
		if a == "" || strings.ContainsAny(a, " |*()?+[]'\"$\\<>&;#") {
			a = "'" + a + "'"
		}
		out[i] = a
	}
	return strings.Join(out, " ")
}

// squeeze turns every run of blanks into one space, so that the expected text of a step does not depend on
// the width of a column.
func squeeze(s string) string { return strings.Join(strings.Fields(s), " ") }
