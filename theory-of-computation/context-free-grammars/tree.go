package cfg

import (
	"fmt"
	"slices"
	"strconv"
	"strings"
)

// Tree is a parse tree. A non-terminal has one child per symbol of the production used there, and none
// when that production is A → ε; a terminal has no children.
type Tree struct {
	Symbol   Symbol
	Children []*Tree
}

// Word returns the terminals at the leaves, from left to right.
func (t *Tree) Word() []Symbol {
	if t.Symbol.Terminal() {
		return []Symbol{t.Symbol}
	}
	word := []Symbol{}
	for _, c := range t.Children {
		word = append(word, c.Word()...)
	}
	return word
}

// Check returns an error when a node of the tree is not an application of a production of the grammar,
// or when the root is not its start symbol.
func (t *Tree) Check(g *Grammar) error {
	if t.Symbol != g.Start {
		return fmt.Errorf("the root is %s, not the start symbol %s", t.Symbol, g.Start)
	}
	used := map[string]bool{}
	for _, p := range g.Productions {
		used[p.String()] = true
	}
	var check func(t *Tree) error
	check = func(t *Tree) error {
		if t.Symbol.Terminal() {
			return nil
		}
		if p := t.production(); !used[p.String()] {
			return fmt.Errorf("%s is not a production of the grammar", p)
		}
		for _, c := range t.Children {
			if err := check(c); err != nil {
				return err
			}
		}
		return nil
	}
	return check(t)
}

func (t *Tree) production() Production {
	p := Production{Left: t.Symbol}
	for _, c := range t.Children {
		p.Right = append(p.Right, c.Symbol)
	}
	return p
}

// Draw draws the tree with one node per line.
func (t *Tree) Draw() string {
	var b strings.Builder
	var draw func(t *Tree, prefix, branch, below string)
	draw = func(t *Tree, prefix, branch, below string) {
		label := t.Symbol.String()
		if !t.Symbol.Terminal() && len(t.Children) == 0 {
			label += " ─ ε"
		}
		b.WriteString(prefix + branch + label + "\n")
		for i, c := range t.Children {
			if i == len(t.Children)-1 {
				draw(c, prefix+below, "└── ", "    ")
			} else {
				draw(c, prefix+below, "├── ", "│   ")
			}
		}
	}
	draw(t, "", "", "")
	return b.String()
}

// Leftmost returns the leftmost derivation that the tree stands for: the sentential forms from the start
// symbol to the word, each one production after the one before.
func (t *Tree) Leftmost() [][]Symbol {
	form := []*Tree{t}
	var out [][]Symbol
	for {
		symbols := make([]Symbol, len(form))
		for i, n := range form {
			symbols[i] = n.Symbol
		}
		out = append(out, symbols)
		i := slices.IndexFunc(form, func(n *Tree) bool { return !n.Symbol.Terminal() })
		if i < 0 {
			return out
		}
		form = slices.Concat(form[:i], form[i].Children, form[i+1:])
	}
}

// Dot writes the tree for Graphviz. The leaves are on one line, so that the word reads from left to right.
func (t *Tree) Dot() string {
	var b strings.Builder
	b.WriteString("digraph tree {\n  ordering=out;\n  node [shape=plain, fontname=\"monospace\"];\n  edge [arrowhead=none];\n")
	next := 0
	var leaves []string
	var draw func(t *Tree) string
	node := func(label string, leaf bool) string {
		id := fmt.Sprintf("n%d", next)
		next++
		fmt.Fprintf(&b, "  %s [label=%s];\n", id, strconv.Quote(label))
		if leaf {
			leaves = append(leaves, id)
		}
		return id
	}
	draw = func(t *Tree) string {
		id := node(t.Symbol.Name, t.Symbol.Terminal())
		for _, c := range t.Children {
			fmt.Fprintf(&b, "  %s -> %s;\n", id, draw(c))
		}
		if !t.Symbol.Terminal() && len(t.Children) == 0 {
			fmt.Fprintf(&b, "  %s -> %s;\n", id, node("ε", true))
		}
		return id
	}
	draw(t)
	fmt.Fprintf(&b, "  { rank=same; %s }\n}\n", strings.Join(leaves, "; "))
	return b.String()
}
