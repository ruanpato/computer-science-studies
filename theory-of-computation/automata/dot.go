package automata

import (
	"fmt"
	"strings"
)

// Dot writes the automaton in the DOT language of Graphviz: accepting states are double circles, an
// arrow from nowhere marks the start, and the symbols that lead from one state to the same target share
// one edge. Render it with, for example, dot -Tsvg.
func (n *NFA) Dot(title string) string {
	var b strings.Builder
	fmt.Fprintf(&b, "digraph %s {\n", dotQuote(title))
	b.WriteString("  rankdir=LR;\n  node [shape=circle, fontname=\"Helvetica\"];\n  edge [fontname=\"Helvetica\"];\n")
	b.WriteString("  __start [shape=point, label=\"\"];\n")
	for q, name := range n.Names {
		label := name
		if n.Tags[q] != NoTag {
			label += fmt.Sprintf("\ntag %d", n.Tags[q])
		}
		shape := "circle"
		if n.Accept[q] {
			shape = "doublecircle"
		}
		fmt.Fprintf(&b, "  s%d [label=%s, shape=%s];\n", q, dotQuote(label), shape)
	}
	fmt.Fprintf(&b, "  __start -> s%d;\n", n.Start)
	symbols := append([]rune{Epsilon}, n.Alphabet...)
	for q, moves := range n.Delta {
		labels := map[int][]string{}
		var order []int
		for _, sym := range symbols {
			for _, t := range moves[sym] {
				if _, ok := labels[t]; !ok {
					order = append(order, t)
				}
				labels[t] = append(labels[t], FormatSymbol(sym))
			}
		}
		for _, t := range order {
			fmt.Fprintf(&b, "  s%d -> s%d [label=%s];\n", q, t, dotQuote(strings.Join(labels[t], ",")))
		}
	}
	b.WriteString("}\n")
	return b.String()
}

// Dot writes the automaton in the DOT language of Graphviz, as [NFA.Dot] does.
func (d *DFA) Dot(title string) string { return d.ToNFA().Dot(title) }

func dotQuote(s string) string {
	r := strings.NewReplacer(`\`, `\\`, `"`, `\"`, "\n", `\n`)
	return `"` + r.Replace(s) + `"`
}
