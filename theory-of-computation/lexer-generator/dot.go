package lexgen

import (
	"fmt"
	"slices"
	"strconv"
	"strings"
)

// FormatRune writes one character of the alphabet for a table or a drawing: \s, \t, \n and \r for the
// blanks, "other" for [Other], and the character itself otherwise.
func FormatRune(r rune) string {
	switch r {
	case ' ':
		return `\s`
	case '\t':
		return `\t`
	case '\n':
		return `\n`
	case '\r':
		return `\r`
	case Other:
		return "other"
	}
	if r < ' ' || r == 0x7f {
		return fmt.Sprintf(`\x%02x`, r)
	}
	return string(r)
}

// FormatRunes writes a set of characters compactly, with runs of three or more as ranges: 0-9 A-Z _ a-z.
func FormatRunes(set []rune) string {
	set = slices.Clone(set)
	slices.Sort(set)
	var parts []string
	for i := 0; i < len(set); {
		j := i
		for j+1 < len(set) && set[j+1] == set[j]+1 && set[j+1] != Other {
			j++
		}
		if j-i >= 2 {
			parts = append(parts, FormatRune(set[i])+"-"+FormatRune(set[j]))
		} else {
			for k := i; k <= j; k++ {
				parts = append(parts, FormatRune(set[k]))
			}
		}
		i = j + 1
	}
	return strings.Join(parts, " ")
}

// Dot writes the minimal DFA in the DOT language of Graphviz. Each state shows its number and the token
// it accepts; an edge is labelled with the characters that take it, grouped into ranges.
func (l *Lexer) Dot(title string) string {
	t := l.Table
	var b strings.Builder
	fmt.Fprintf(&b, "digraph %s {\n", dotQuote(title))
	b.WriteString("  rankdir=LR;\n  node [shape=circle, fontname=\"Helvetica\"];\n  edge [fontname=\"Helvetica\"];\n")
	b.WriteString("  __start [shape=point, label=\"\"];\n")
	for q := range t.Next {
		label, shape := "q"+strconv.Itoa(q), "circle"
		if r := t.Accept[q]; r >= 0 {
			label += "\n" + l.Spec.Rules[r].Name
			shape = "doublecircle"
		}
		fmt.Fprintf(&b, "  q%d [label=%s, shape=%s];\n", q, dotQuote(label), shape)
	}
	fmt.Fprintf(&b, "  __start -> q%d;\n", t.Start)
	for q, row := range t.Next {
		targets := map[int][]rune{}
		var order []int
		for c, to := range row {
			if to < 0 {
				continue
			}
			if _, ok := targets[to]; !ok {
				order = append(order, to)
			}
			targets[to] = append(targets[to], t.Classes[c]...)
		}
		slices.Sort(order)
		for _, to := range order {
			fmt.Fprintf(&b, "  q%d -> q%d [label=%s];\n", q, to, dotQuote(edgeLabel(targets[to], l.Alphabet)))
		}
	}
	b.WriteString("}\n")
	return b.String()
}

// edgeLabel writes the characters of an edge, or "any but" the rest of the alphabet when that is shorter.
func edgeLabel(set, alphabet []rune) string {
	direct := FormatRunes(set)
	if len(set)*2 <= len(alphabet) {
		return direct
	}
	var rest []rune
	for _, r := range alphabet {
		if !slices.Contains(set, r) {
			rest = append(rest, r)
		}
	}
	if len(rest) == 0 {
		return "any"
	}
	if other := "any but " + FormatRunes(rest); len(other) < len(direct) {
		return other
	}
	return direct
}

func dotQuote(s string) string {
	r := strings.NewReplacer(`\`, `\\`, `"`, `\"`, "\n", `\n`)
	return `"` + r.Replace(s) + `"`
}
