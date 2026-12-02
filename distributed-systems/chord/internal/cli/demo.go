package cli

import (
	"bytes"
	"fmt"
	"strings"
)

type scene struct {
	title, explain string
	args           []string
	status         int
	expect         []string // text that the output must have, whatever its blanks
	lines          int      // show only the first lines of a long output; 0 shows all
}

var scenes = []scene{
	{
		title:   "A ring of eight nodes",
		explain: "SHA-1 gives each node and each key a place from 0 to 63. A key belongs to the first node at its place or after it, and after the last node comes the first one again.",
		args:    []string{"ring"},
		expect:  []string{"●", "owns the places"},
	},
	{
		title:   "A finger table",
		explain: "A node knows the first node at 1, 2, 4, 8, 16 and 32 places from itself: much about its surroundings, and a little about the far side.",
		args:    []string{"fingers", "capybara-0"},
		expect:  []string{"+ 32 =", "different nodes among the 6 fingers"},
	},
	{
		title:   "A lookup",
		explain: "Each node sends the one who looks to the nearest node that it knows before the place. Each step at least halves the distance that is left, so 1000 nodes need about five.",
		args:    []string{"lookup", "--nodes", "1000", "--bits", "24", "--from", "otter-7", "snack-42"},
		expect:  []string{"otter-7 (", "is between the two", "0 questions to nodes that are gone"},
	},
	{
		title:   "Somebody joins",
		explain: "The newcomer finds its successor, and gets the keys up to its own place at once. The node before it does not know about it until its next round, which the ! marks. A lookup is right all the same: the successor knows better.",
		args:    []string{"play", "--nodes", "4", "join:teapot@40", "get:snack-4", "settle", "check"},
		expect:  []string{"teapot (40) is there", "!", "teapot (40) joined before it", "it is at teapot (40)", "the value came", "✔ every node knows what the whole list says"},
	},
	{
		title:   "Two leave: one says goodbye, and one does not",
		explain: "The first hands its keys over. The second only disappears, and its keys come back from the copies that the nodes after it keep.",
		args:    []string{"play", "--nodes", "6", "--keys", "30", "leave:otter-0", "fail:wombat-0", "settle", "check"},
		expect:  []string{"otter-0 said goodbye", "wombat-0 is gone without a word", "✔ every node knows what the whole list says"},
	},
	{
		title:   "A busy day",
		explain: "Two hundred rounds in which two nodes join, one says goodbye and one fails, and fifty lookups go through in between. The same seed gives the same day.",
		args:    []string{"simulate"},
		expect:  []string{"181–200", "✔ no key was lost", "✔ in the end every node knows"},
	},
	{
		title:   "How fair is a hash?",
		explain: "A hundred nodes with one place each get very different arcs of the ring, and so very different loads. With more places for each node the arcs add up, and the deviation goes down with the square root of their number.",
		args:    []string{"load", "--virtual", "1,64"},
		expect:  []string{"deviation ÷ mean", "64 places for each node"},
	},
	{
		title:   "How far is it?",
		explain: "Four times as many nodes cost one more step. Going from successor to successor would cost four times as many.",
		args:    []string{"hops"},
		expect:  []string{"4096", "2048"},
	},
	{
		title:   "What the rest of the ring notices",
		explain: "A node cannot take a place that somebody has, not even through a node that has not heard of it yet.",
		args:    []string{"play", "--nodes", "3", "join:teapot@40", "join:kettle@40"},
		status:  ExitError,
		expect:  []string{"the identifier is taken: 40, by teapot"},
	},
}

// demo plays every scene, and stops with an error at the first one that does not show what it describes.
func (r *runner) demo(args []string) (int, error) {
	if _, err := parse(r.flags("demo", "", "a scripted tour, without input"), args, 0, 0); err != nil {
		return ExitOK, err
	}
	for i, s := range scenes {
		fmt.Fprintf(r.Stdout, "%s %s\n%s\n", r.p.cyan(fmt.Sprintf("━━ %d/%d", i+1, len(scenes))), r.p.bold(s.title), r.p.dim(wrap(s.explain, 100, "   ")))
		fmt.Fprintf(r.Stdout, "%s chord %s\n", r.p.cyan("$"), strings.Join(s.args, " "))
		var out bytes.Buffer
		env := r.Env
		env.Stdout, env.Stderr, env.Color = &out, &out, bool(r.p)
		status := Main(s.args, env)
		lines := strings.SplitAfter(out.String(), "\n")
		if s.lines > 0 && len(lines) > s.lines {
			lines = append(lines[:s.lines], "  …\n")
		}
		fmt.Fprintln(r.Stdout, strings.Join(lines, ""))
		plain := squeeze(stripANSI(out.String()))
		for _, want := range s.expect {
			if !strings.Contains(plain, squeeze(want)) {
				return 0, fmt.Errorf("scene %d did not print %q", i+1, want)
			}
		}
		if status != s.status {
			return 0, fmt.Errorf("scene %d ended with %d instead of %d", i+1, status, s.status)
		}
	}
	fmt.Fprintf(r.Stdout, "%s all %d scenes showed what they describe.\n", r.p.green("✔"), len(scenes))
	return ExitOK, nil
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

// squeeze turns every run of blanks into one space.
func squeeze(s string) string { return strings.Join(strings.Fields(s), " ") }
