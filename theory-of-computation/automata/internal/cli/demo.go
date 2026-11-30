package cli

import (
	"bytes"
	"fmt"
	"io/fs"
	"strings"

	"github.com/ruanpato/computer-science-studies/theory-of-computation/automata/examples"
)

type demoStep struct {
	title   string
	explain string
	args    []string
	status  int
	expect  []string // text the output must contain
}

var demoSteps = []demoStep{
	{
		title:   "A DFA and its transition table",
		explain: "The espresso machine takes quarters (q) and half coins (h) and pours at exactly one real. → marks the start state, * the accepting one, and · a missing move.",
		args:    []string{"info", "examples/coffee-machine.fa"},
		expect:  []string{"dfa · 5 states, 1 accepting", "→  broke"},
	},
	{
		title:   "Running words through it",
		explain: "Four quarters, two half coins, or a mix that adds up to one real pours an espresso; one coin too many, or none, does not.",
		args:    []string{"run", "examples/coffee-machine.fa", "qqqq", "hh", "qhq", "qhh", ""},
		expect:  []string{"qqqq  ✔ accepted", "qhh   ✘ rejected", "ε     ✘ rejected"},
	},
	{
		title:   "An ε-NFA, step by step",
		explain: "Numbers on planet Zorg: an optional sign, bits, and an optional fraction. The trace shows the set of states after each symbol; the ε-move lets the run skip the sign.",
		args:    []string{"run", "--trace", "examples/zorg-numbers.fa", "-10.1", "1."},
		expect:  []string{"-10.1  ✔ accepted", "1.     ✘ rejected", "{begin,sign}"},
	},
	{
		title:   "Subset construction",
		explain: "Each DFA state is a set of NFA states. From each set, on each symbol, take the moves and then the ε-closure; a set not seen before becomes a new DFA state.",
		args:    []string{"determinize", "--trace", "--table", "examples/cat-on-keyboard.fa"},
		expect:  []string{"{idle,m}", "new", "dfa · 8 states, 4 accepting"},
	},
	{
		title:   "Minimisation",
		explain: "Partition refinement starts from accepting against rejecting states and splits a block whenever two of its states move to different blocks. The cat needs only five states.",
		args:    []string{"minimize", "--trace", "--table", "examples/cat-on-keyboard.fa"},
		expect:  []string{"round 0:", "dfa · 5 states, 1 accepting"},
	},
	{
		title:   "A blow-up the minimal DFA cannot avoid",
		explain: "The third bit from the end is a 1: the NFA has four states, and the minimal DFA eight, one for each combination of the last three bits.",
		args:    []string{"minimize", "--table", "--rename", "examples/third-from-last.fa"},
		expect:  []string{"dfa · 8 states, 4 accepting"},
	},
	{
		title:   "Two states drawn twice",
		explain: "The turnstile was drawn with four states; two of them repeat the other two, and minimisation merges them.",
		args:    []string{"minimize", "--trace", "--table", "examples/turnstile.fa"},
		expect:  []string{"dfa · 2 states, 1 accepting", "{open,tipped}"},
	},
	{
		title:   "From a regular expression to the minimal DFA",
		explain: "Thompson's construction turns (a|b)*abb into an ε-NFA, the subset construction into a DFA, and minimisation into the four-state DFA.",
		args:    []string{"regex", "--to", "min", "--table", "--rename", "(a|b)*abb"},
		expect:  []string{"dfa · 4 states, 1 accepting"},
	},
	{
		title:   "Intersection by the product construction",
		explain: "Run the espresso machine and the quarter counter side by side: a pair of states accepts when both do. The only accepting pair is (espresso,even).",
		args:    []string{"intersect", "--table", "examples/coffee-machine.fa", "examples/even-quarters.fa"},
		expect:  []string{"dfa · 7 states, 1 accepting", "* (espresso,even)"},
	},
	{
		title:   "Difference, and an empty language",
		explain: "The words the machine accepts with an odd number of quarters: there are none, because 25 cents an odd number of times never makes a whole real.",
		args:    []string{"difference", "--table", "examples/coffee-machine.fa", "examples/even-quarters.fa"},
		expect:  []string{"0 accepting"},
	},
	{
		title:   "Complement",
		explain: "Complete the DFA with a dead state and swap accepting and rejecting states: an even number of quarters becomes an odd one.",
		args:    []string{"complement", "--table", "examples/even-quarters.fa"},
		expect:  []string{"* odd"},
	},
	{
		title:   "Equivalent expressions",
		explain: "(a|b)* and (a*b*)* look different and accept the same words.",
		args:    []string{"equiv", "re:(a|b)*", "re:(a*b*)*"},
		expect:  []string{"✔ equivalent"},
	},
	{
		title:   "Different expressions, and the word that tells them apart",
		explain: "a*b* and (ab)* differ; the check walks both DFAs together and stops at the shortest word where one accepts and the other does not.",
		args:    []string{"equiv", "re:a*b*", "re:(ab)*"},
		status:  ExitDifferent,
		expect:  []string{"✘ different: a is accepted by re:a*b* only"},
	},
	{
		title:   "Back to a regular expression",
		explain: "State elimination removes the states of the minimal turnstile one at a time, writing what each path through a removed state reads as an expression.",
		args:    []string{"toregex", "examples/turnstile.fa"},
		expect:  []string{"p*c(c|p+c)*"},
	},
	{
		title:   "A drawing for Graphviz",
		explain: "Pipe this into dot -Tsvg to draw the machine: double circles accept, and the arrow from nowhere marks the start.",
		args:    []string{"dot", "examples/coffee-machine.fa"},
		expect:  []string{"digraph \"coffee-machine\"", "shape=doublecircle"},
	},
}

// Demo plays every step of the tour and returns ExitOK, or ExitError at the first step whose output
// is not what the step describes. The sample files come from the program itself, so it runs anywhere.
func Demo(env Env, color bool) int {
	s := style{on: color}
	inner := env
	inner.ReadFile = func(name string) ([]byte, error) {
		if rest, ok := strings.CutPrefix(name, "examples/"); ok {
			return fs.ReadFile(examples.Files, rest)
		}
		return env.ReadFile(name)
	}
	inner.Color = color
	for i, step := range demoSteps {
		fmt.Fprintf(env.Stdout, "%s %s\n", s.cyan(fmt.Sprintf("━━ %d/%d", i+1, len(demoSteps))), s.bold(step.title))
		fmt.Fprintf(env.Stdout, "%s\n", s.dim(wrap(step.explain, 100, "   ")))
		fmt.Fprintf(env.Stdout, "%s fa %s\n", s.yellow("$"), quoteArgs(step.args))
		var out, errOut bytes.Buffer
		inner.Stdout, inner.Stderr = &out, &errOut
		args := step.args
		if !color {
			args = append([]string{args[0], "--no-color"}, args[1:]...)
		}
		status := Main(args, inner)
		env.Stdout.Write(out.Bytes())
		env.Stdout.Write(errOut.Bytes())
		plain := stripANSI(out.String())
		var missing []string
		for _, want := range step.expect {
			if !strings.Contains(plain, want) {
				missing = append(missing, want)
			}
		}
		if status != step.status || len(missing) > 0 {
			fmt.Fprintf(env.Stdout, "%s step %d exited with %d (expected %d)", s.red("✘"), i+1, status, step.status)
			if len(missing) > 0 {
				fmt.Fprintf(env.Stdout, " and did not print %q", missing)
			}
			fmt.Fprintln(env.Stdout)
			return ExitError
		}
		fmt.Fprintln(env.Stdout)
	}
	fmt.Fprintf(env.Stdout, "%s all %d steps showed what they describe.\n", s.green("✔"), len(demoSteps))
	return ExitOK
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
		if a == "" || strings.ContainsAny(a, " |*()?+[]'\"$\\") {
			a = "'" + a + "'"
		}
		out[i] = a
	}
	return strings.Join(out, " ")
}

func stripANSI(s string) string {
	var b strings.Builder
	for i := 0; i < len(s); i++ {
		if s[i] == 0x1b {
			for i < len(s) && s[i] != 'm' {
				i++
			}
			continue
		}
		b.WriteByte(s[i])
	}
	return b.String()
}
