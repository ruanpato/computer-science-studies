package cfg

import (
	"fmt"
	"slices"
	"strings"
)

// Step is one stage of a transformation: what it did, and the grammar after it.
type Step struct {
	Name    string
	Detail  string
	Grammar *Grammar
}

// Nullable returns the non-terminals that derive ε.
func (g *Grammar) Nullable() map[Symbol]bool {
	return g.closure(func(s Symbol) bool { return false })
}

// Productive returns the non-terminals that derive at least one word.
func (g *Grammar) Productive() map[Symbol]bool {
	return g.closure(Symbol.Terminal)
}

// closure finds the non-terminals with an alternative made only of symbols that are in the set or that
// given accepts.
func (g *Grammar) closure(given func(Symbol) bool) map[Symbol]bool {
	set := map[Symbol]bool{}
	for changed := true; changed; {
		changed = false
		for _, p := range g.Productions {
			if !set[p.Left] && !slices.ContainsFunc(p.Right, func(s Symbol) bool { return !set[s] && !given(s) }) {
				set[p.Left] = true
				changed = true
			}
		}
	}
	return set
}

// Reachable returns the symbols of the derivations that begin at the start symbol.
func (g *Grammar) Reachable() map[Symbol]bool {
	set := map[Symbol]bool{g.Start: true}
	for changed := true; changed; {
		changed = false
		for _, p := range g.Productions {
			if !set[p.Left] {
				continue
			}
			for _, s := range p.Right {
				if !set[s] {
					set[s] = true
					changed = true
				}
			}
		}
	}
	return set
}

// RemoveUseless drops the non-terminals that derive no word, and then those that the start symbol does
// not reach, with every production that uses them. The order matters: dropping the first kind can cut
// the path to others.
func RemoveUseless(g *Grammar) *Grammar {
	productive := g.Productive()
	var kept []Production
	for _, p := range g.Productions {
		if !slices.ContainsFunc(p.Right, func(s Symbol) bool { return !s.Terminal() && !productive[s] }) {
			kept = append(kept, p)
		}
	}
	out := g.with(kept)
	reachable := out.Reachable()
	out.Productions = slices.DeleteFunc(out.Productions, func(p Production) bool { return !reachable[p.Left] })
	return out
}

// useless names the non-terminals that g has and h does not.
func useless(g, h *Grammar) []string {
	kept := h.Nonterminals()
	var out []string
	for _, s := range g.Nonterminals() {
		if !slices.Contains(kept, s) {
			out = append(out, s.Name)
		}
	}
	return out
}

// onRight reports whether a symbol is in the right side of a production.
func (g *Grammar) onRight(s Symbol) bool {
	return slices.ContainsFunc(g.Productions, func(p Production) bool { return slices.Contains(p.Right, s) })
}

// isolateStart gives the grammar a new start symbol when the old one is in a right side, so that S → ε
// can stay without ε coming back in the middle of a word.
func isolateStart(g *Grammar) (*Grammar, bool) {
	if !g.onRight(g.Start) {
		return g, false
	}
	start := newNamer(g).fresh(g.Start.Name+"0", "0")
	out := g.with(append([]Production{{start, []Symbol{g.Start}}}, g.Productions...))
	out.Start = start
	return out, true
}

// removeEpsilon drops the ε-productions: each production gets a copy without each choice of its nullable
// symbols. The start symbol keeps S → ε when the empty word is in the language; isolateStart comes first.
func removeEpsilon(g *Grammar) *Grammar {
	nullable := g.Nullable()
	var out []Production
	for _, p := range g.Productions {
		var choose func(i int, right []Symbol)
		choose = func(i int, right []Symbol) {
			if i == len(p.Right) {
				if len(right) > 0 && !(len(right) == 1 && right[0] == p.Left) {
					out = append(out, Production{p.Left, slices.Clone(right)})
				}
				return
			}
			choose(i+1, append(right[:len(right):len(right)], p.Right[i]))
			if nullable[p.Right[i]] {
				choose(i+1, right)
			}
		}
		choose(0, nil)
	}
	if nullable[g.Start] {
		out = append(out, Production{Left: g.Start})
	}
	return RemoveUseless(g.with(out))
}

// removeUnit replaces each unit production A → B by the alternatives of B that are not unit productions,
// where they were, following chains of them.
func removeUnit(g *Grammar) *Grammar {
	var out []Production
	for _, left := range g.Nonterminals() {
		seen := map[Symbol]bool{left: true}
		var copyFrom func(s Symbol)
		copyFrom = func(s Symbol) {
			for _, right := range g.Alternatives(s) {
				if len(right) != 1 || right[0].Terminal() {
					out = append(out, Production{left, right})
				} else if !seen[right[0]] {
					seen[right[0]] = true
					copyFrom(right[0])
				}
			}
		}
		copyFrom(left)
	}
	return RemoveUseless(g.with(out))
}

// nullableNames writes a set of non-terminals in the order of the grammar.
func (g *Grammar) names(set map[Symbol]bool) string {
	var out []string
	for _, s := range g.Nonterminals() {
		if set[s] {
			out = append(out, s.Name)
		}
	}
	if len(out) == 0 {
		return "none"
	}
	return strings.Join(out, ", ")
}

func count(n int, one, many string) string {
	if n == 1 {
		return "1 " + one
	}
	return fmt.Sprintf("%d %s", n, many)
}
