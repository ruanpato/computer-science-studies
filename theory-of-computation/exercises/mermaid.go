package exercises

import (
	"fmt"
	"regexp"
	"slices"
	"strings"

	"github.com/ruanpato/computer-science-studies/theory-of-computation/automata"
	cfg "github.com/ruanpato/computer-science-studies/theory-of-computation/context-free-grammars"
	turing "github.com/ruanpato/computer-science-studies/theory-of-computation/turing-machines"
)

// chart is a flowchart of Mermaid with one node for each state. The labels of the arrows between the same two
// states go on one arrow.
type chart struct {
	names  []string
	accept []bool
	start  int
	edges  [][2]int
	labels map[[2]int][]string
}

func newChart(names []string, accept []bool, start int) *chart {
	return &chart{names: names, accept: accept, start: start, labels: map[[2]int][]string{}}
}

func (c *chart) edge(from, to int, label string) {
	key := [2]int{from, to}
	if c.labels[key] == nil {
		c.edges = append(c.edges, key)
	}
	c.labels[key] = append(c.labels[key], label)
}

// plain is a name that Mermaid takes as the id of a node, without quotes. The words of its own language are not.
var plain = regexp.MustCompile(`^[a-z][a-z0-9]*$`)

func (c *chart) id(q int) string {
	name := c.names[q]
	if plain.MatchString(name) && !slices.Contains([]string{"end", "start", "graph", "style", "class", "click", "default", "subgraph"}, name) {
		return name
	}
	return fmt.Sprintf("s%d", q)
}

func quoted(text string) string { return `"` + strings.ReplaceAll(text, `"`, "#quot;") + `"` }

// order returns the states by their distance from the start, and then those that it does not reach.
func (c *chart) order() []int {
	out := []int{c.start}
	for i := 0; i < len(out); i++ {
		for _, e := range c.edges {
			if e[0] == out[i] && !slices.Contains(out, e[1]) {
				out = append(out, e[1])
			}
		}
	}
	for q := range c.names {
		if !slices.Contains(out, q) {
			out = append(out, q)
		}
	}
	return out
}

// String writes the flowchart, with separator between the labels of one arrow.
func (c *chart) String(separator string) string {
	var b strings.Builder
	b.WriteString("flowchart LR\n")
	node := func(q int) string {
		if c.accept[q] {
			return fmt.Sprintf("%s(((%s)))", c.id(q), quoted(c.names[q]))
		}
		return fmt.Sprintf("%s((%s))", c.id(q), quoted(c.names[q]))
	}
	fmt.Fprintf(&b, "    start(( )) --> %s\n", node(c.start))
	order := c.order()
	for _, q := range order[1:] {
		fmt.Fprintf(&b, "    %s\n", node(q))
	}
	for _, q := range order {
		for _, e := range c.edges {
			if e[0] == q {
				fmt.Fprintf(&b, "    %s -- %s --> %s\n", c.id(q), quoted(strings.Join(c.labels[e], separator)), c.id(e[1]))
			}
		}
	}
	return b.String()
}

// DrawAutomaton draws a finite automaton, with the symbols of an arrow separated by commas.
func DrawAutomaton(n *automata.NFA) string {
	c := newChart(n.Names, n.Accept, n.Start)
	for q, moves := range n.Delta {
		for _, symbol := range append([]rune{automata.Epsilon}, n.Alphabet...) {
			for _, to := range moves[symbol] {
				c.edge(q, to, automata.FormatSymbol(symbol))
			}
		}
	}
	return c.String(", ")
}

// DrawPDA draws a pushdown automaton. An arrow "a, X / Y Z" reads a with X on the top of the stack and puts Y Z in
// its place.
func DrawPDA(p *cfg.PDA) string {
	accept := p.Accept
	if p.Mode == cfg.EmptyStack {
		accept = make([]bool, len(p.States))
	}
	c := newChart(p.States, accept, p.Start)
	for _, m := range p.Moves {
		input := "ε"
		if !m.Epsilon() {
			input = m.Input.Name
		}
		c.edge(m.From, m.To, fmt.Sprintf("%s, %s / %s", input, m.Top, cfg.FormatStack(m.Push)))
	}
	return c.String("<br/>")
}

// DrawMachine draws a Turing machine with one tape. An arrow "a → b R" reads a, writes b and moves to the right,
// and "a R" leaves the a as it is.
func DrawMachine(m *turing.Machine) string {
	c := newChart(m.States, m.Accept, m.Start)
	name := func(symbol rune) string {
		if symbol == turing.Any {
			return "any"
		}
		return string(symbol)
	}
	for _, r := range m.Rules {
		label := name(r.Read[0])
		if r.Write[0] != r.Read[0] && r.Write[0] != turing.Any {
			label += " → " + name(r.Write[0])
		}
		c.edge(r.From, r.To, label+" "+r.Moves[0].String())
	}
	return c.String("<br/>")
}

// DrawTree draws a parse tree from the top down, with the terminals and ε in circles.
func DrawTree(t *cfg.Tree) string {
	var b strings.Builder
	b.WriteString("flowchart TD\n")
	count := 0
	add := func(parent int, shape string) int {
		if parent < 0 {
			fmt.Fprintf(&b, "    n%d%s\n", count, shape)
		} else {
			fmt.Fprintf(&b, "    n%d --- n%d%s\n", parent, count, shape)
		}
		count++
		return count - 1
	}
	var walk func(parent int, t *cfg.Tree)
	walk = func(parent int, t *cfg.Tree) {
		if t.Symbol.Terminal() {
			add(parent, "(("+quoted(t.Symbol.Name)+"))")
			return
		}
		at := add(parent, "["+quoted(t.Symbol.Name)+"]")
		if len(t.Children) == 0 {
			add(at, "((ε))")
		}
		for _, child := range t.Children {
			walk(at, child)
		}
	}
	walk(-1, t)
	return b.String()
}
