// Package lr builds the automata and the parsing tables of bottom-up parsers: the canonical collection
// of LR(0) item sets, the SLR(1) table with its conflicts, and, for comparison, the canonical LR(1)
// collection and the LALR(1) table.
package lr

import (
	"fmt"
	"sort"
	"strings"

	"github.com/ruanpato/computer-science-studies/compilers/front-end/grammar"
)

// Item is an LR(0) item: a production with a dot before the symbol at position Dot.
type Item struct {
	Prod, Dot int
}

// Transition is an edge of the automaton: from a state, on a symbol, to another state.
type Transition struct {
	Symbol grammar.Symbol
	To     int
}

// State is a set of items: its kernel first (the items the state was reached with), then the items
// that closure added.
type State struct {
	Index  int
	Items  []Item
	Kernel int // Items[:Kernel] is the kernel
	Trans  []Transition
}

// Automaton is the canonical collection of LR(0) item sets with goto between them.
type Automaton struct {
	G      *grammar.Grammar
	States []State
	gotoOf []map[grammar.Symbol]int
}

// Goto returns the state reached from state s on symbol x, or -1.
func (a *Automaton) Goto(s int, x grammar.Symbol) int {
	if to, ok := a.gotoOf[s][x]; ok {
		return to
	}
	return -1
}

// next returns the symbol after the dot of an item, and false when the dot is at the end.
func next(g *grammar.Grammar, it Item) (grammar.Symbol, bool) {
	right := g.Productions[it.Prod].Right
	if it.Dot < len(right) {
		return right[it.Dot], true
	}
	return 0, false
}

// Complete reports whether the dot of an item is at the end of its production.
func Complete(g *grammar.Grammar, it Item) bool {
	_, more := next(g, it)
	return !more
}

// Closure adds to a set of items, for every item A → α · B β, the items B → · γ of every production of
// B, until no item is new. The items keep the order in which they were added.
func Closure(g *grammar.Grammar, kernel []Item) []Item {
	items := append([]Item(nil), kernel...)
	added := map[grammar.Symbol]bool{}
	for i := 0; i < len(items); i++ {
		b, ok := next(g, items[i])
		if !ok || g.IsTerminal(b) || added[b] {
			continue
		}
		added[b] = true
		for _, p := range g.ProductionsOf(b) {
			it := Item{Prod: p}
			if !contains(items, it) {
				items = append(items, it)
			}
		}
	}
	return items
}

func contains(items []Item, it Item) bool {
	for _, x := range items {
		if x == it {
			return true
		}
	}
	return false
}

// GotoKernel moves the dot over x in every item of a state that has x after its dot; the closure of
// the result is goto(I, x).
func GotoKernel(g *grammar.Grammar, items []Item, x grammar.Symbol) []Item {
	var kernel []Item
	for _, it := range items {
		if s, ok := next(g, it); ok && s == x {
			kernel = append(kernel, Item{it.Prod, it.Dot + 1})
		}
	}
	return kernel
}

func kernelKey(kernel []Item) string {
	sorted := append([]Item(nil), kernel...)
	sort.Slice(sorted, func(i, j int) bool {
		if sorted[i].Prod != sorted[j].Prod {
			return sorted[i].Prod < sorted[j].Prod
		}
		return sorted[i].Dot < sorted[j].Dot
	})
	var b strings.Builder
	for _, it := range sorted {
		fmt.Fprintf(&b, "%d.%d ", it.Prod, it.Dot)
	}
	return b.String()
}

// LR0 builds the canonical collection of LR(0) item sets. State 0 is the closure of S' → · S; the
// other states are numbered in the order they are found, taking the states in order and, in each, the
// symbols in the order they appear after the dots. That is the numbering of the textbooks.
func LR0(g *grammar.Grammar) *Automaton {
	a := &Automaton{G: g}
	index := map[string]int{}
	add := func(kernel []Item) int {
		key := kernelKey(kernel)
		if i, ok := index[key]; ok {
			return i
		}
		i := len(a.States)
		index[key] = i
		a.States = append(a.States, State{Index: i, Items: Closure(g, kernel), Kernel: len(kernel)})
		a.gotoOf = append(a.gotoOf, map[grammar.Symbol]int{})
		return i
	}
	add([]Item{{Prod: 0}})
	for s := 0; s < len(a.States); s++ {
		for _, x := range symbolsAfterDot(g, a.States[s].Items) {
			to := add(GotoKernel(g, a.States[s].Items, x))
			a.States[s].Trans = append(a.States[s].Trans, Transition{Symbol: x, To: to})
			a.gotoOf[s][x] = to
		}
	}
	return a
}

func symbolsAfterDot(g *grammar.Grammar, items []Item) []grammar.Symbol {
	var out []grammar.Symbol
	seen := map[grammar.Symbol]bool{}
	for _, it := range items {
		if x, ok := next(g, it); ok && !seen[x] {
			seen[x] = true
			out = append(out, x)
		}
	}
	return out
}

// kernelIndex maps the key of each kernel to its state, so that the LR(1) states can find their core.
func (a *Automaton) kernelIndex() map[string]int {
	m := make(map[string]int, len(a.States))
	for _, s := range a.States {
		m[kernelKey(s.Items[:s.Kernel])] = s.Index
	}
	return m
}
