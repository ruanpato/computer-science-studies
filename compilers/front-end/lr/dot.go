package lr

import (
	"fmt"
	"path"
	"strings"
)

// Dot writes the LR(0) automaton for Graphviz: one box per state with its items, the kernel above a
// line, and one edge per goto. States with a complete item are drawn with a double border.
func (a *Automaton) Dot() string {
	g := a.G
	var b strings.Builder
	name := strings.TrimSuffix(path.Base(strings.ReplaceAll(g.File, "\\", "/")), path.Ext(g.File))
	fmt.Fprintf(&b, "digraph %q {\n", name)
	b.WriteString("  rankdir=LR;\n  node [shape=box, fontname=\"monospace\", fontsize=10];\n  edge [fontname=\"monospace\", fontsize=10];\n")
	for _, st := range a.States {
		var lines []string
		reduces := false
		for i, it := range st.Items {
			if i == st.Kernel && st.Kernel < len(st.Items) {
				lines = append(lines, "────")
			}
			lines = append(lines, g.FormatItem(it.Prod, it.Dot))
			reduces = reduces || Complete(g, it)
		}
		label := fmt.Sprintf("I%d\\l%s\\l", st.Index, strings.Join(escapeAll(lines), "\\l"))
		style := ""
		if reduces {
			style = ", peripheries=2"
		}
		fmt.Fprintf(&b, "  I%d [label=\"%s\"%s];\n", st.Index, label, style)
	}
	for _, st := range a.States {
		for _, tr := range st.Trans {
			fmt.Fprintf(&b, "  I%d -> I%d [label=\"%s\"];\n", st.Index, tr.To, escape(g.Name(tr.Symbol)))
		}
	}
	b.WriteString("}\n")
	return b.String()
}

func escape(s string) string {
	return strings.NewReplacer(`\`, `\\`, `"`, `\"`).Replace(s)
}

func escapeAll(lines []string) []string {
	out := make([]string, len(lines))
	for i, l := range lines {
		out[i] = escape(l)
	}
	return out
}
