package cfg

import (
	"fmt"
	"slices"
	"strings"
)

// Recursion is a left recursion: a non-terminal that derives a string that begins with itself.
type Recursion struct {
	Cycle []Symbol // from the non-terminal back to itself, as in S, A, S; two symbols when it is direct
	// Hidden is true when a nullable symbol stands before one of the symbols of the cycle, as in
	// A → B A with B nullable: A is leftmost once B derives ε.
	Hidden bool
}

// Direct reports whether a production of the non-terminal begins with itself.
func (r Recursion) Direct() bool { return len(r.Cycle) == 2 }

func (r Recursion) String() string {
	names := make([]string, len(r.Cycle))
	for i, s := range r.Cycle {
		names[i] = s.Name
	}
	kind := "indirect"
	if r.Direct() {
		kind = "direct"
	}
	if r.Hidden {
		kind += ", hidden behind a nullable symbol"
	}
	return strings.Join(names, " ⇒ ") + " (" + kind + ")"
}

type corner struct {
	to     Symbol
	hidden bool
}

// leftCorners returns, for each non-terminal, those that can be the leftmost symbol after one production.
func (g *Grammar) leftCorners() map[Symbol][]corner {
	nullable := g.Nullable()
	edges := map[Symbol][]corner{}
	for _, p := range g.Productions {
		for i, s := range p.Right {
			if !s.Terminal() && !slices.Contains(edges[p.Left], corner{s, i > 0}) {
				edges[p.Left] = append(edges[p.Left], corner{s, i > 0})
			}
			if !nullable[s] {
				break
			}
		}
	}
	return edges
}

// LeftRecursions returns a shortest left recursion of each left-recursive non-terminal.
func LeftRecursions(g *Grammar) []Recursion {
	edges := g.leftCorners()
	var out []Recursion
	for _, start := range g.Nonterminals() {
		type node struct {
			symbol Symbol
			hidden bool
			from   int
		}
		queue := []node{{start, false, -1}}
		seen := map[Symbol]bool{}
	search:
		for i := 0; i < len(queue); i++ {
			for _, e := range edges[queue[i].symbol] {
				if seen[e.to] {
					continue
				}
				seen[e.to] = true
				queue = append(queue, node{e.to, e.hidden, i})
				if e.to != start {
					continue
				}
				r := Recursion{}
				for j := len(queue) - 1; j >= 0; j = queue[j].from {
					r.Cycle = append(r.Cycle, queue[j].symbol)
					r.Hidden = r.Hidden || queue[j].hidden
				}
				slices.Reverse(r.Cycle)
				out = append(out, r)
				break search
			}
		}
	}
	return out
}

// hasUnitCycle reports whether some A ⇒+ A uses unit productions only.
func (g *Grammar) hasUnitCycle() bool {
	reach := map[Symbol]map[Symbol]bool{}
	for changed := true; changed; {
		changed = false
		add := func(from, to Symbol) {
			if reach[from] == nil {
				reach[from] = map[Symbol]bool{}
			}
			if !reach[from][to] {
				reach[from][to] = true
				changed = true
			}
		}
		for _, p := range g.Productions {
			if len(p.Right) != 1 || p.Right[0].Terminal() {
				continue
			}
			add(p.Left, p.Right[0])
			for to := range reach[p.Right[0]] {
				add(p.Left, to)
			}
		}
	}
	for s, to := range reach {
		if to[s] {
			return true
		}
	}
	return false
}

// RemoveLeftRecursion returns a grammar for the same language in which no non-terminal derives a string
// that begins with itself. A grammar without left recursion comes back as it is.
//
// The algorithm needs a grammar without ε-productions and without cycles A ⇒+ A, so those go first, when
// there are any. Then, for each group of non-terminals that reach each other through their first symbols,
// in the order A₁, A₂, … of the grammar:
//
//	for each j < i, replace Aᵢ → Aⱼ γ by Aᵢ → δ γ for every alternative δ of Aⱼ
//	replace Aᵢ → Aᵢ α | β by Aᵢ → β Aᵢ' and Aᵢ' → α Aᵢ' | ε
//
// The first line leaves no alternative of Aᵢ that begins with an earlier non-terminal of the group; the
// second turns the recursion that is left around.
func RemoveLeftRecursion(g *Grammar) (*Grammar, []Step) {
	var steps []Step
	stage := func(name string, next *Grammar, detail string) {
		if next.Format() != g.Format() {
			steps = append(steps, Step{name, detail, next})
		}
		g = next
	}
	if len(LeftRecursions(g)) == 0 {
		return g, nil
	}
	clean := RemoveUseless(g)
	stage("USELESS", clean, "dropped "+strings.Join(useless(g, clean), ", "))
	if nullable := g.Nullable(); len(nullable) > 0 {
		if nullable[g.Start] {
			start, _ := isolateStart(g)
			stage("START", start, fmt.Sprintf("%s is in a right side, so %s takes its place as the start symbol", g.Start, start.Start))
		}
		stage("DEL", removeEpsilon(g), "nullable: "+g.names(nullable))
	}
	if g.hasUnitCycle() {
		stage("UNIT", removeUnit(g), "a chain of unit productions leads back to where it began")
	}

	names := newNamer(g)
	for _, group := range recursiveGroups(g) {
		for i, a := range group {
			for _, earlier := range group[:i] {
				if next, changed := substitute(g, a, earlier); changed {
					stage("SUBSTITUTE", next, fmt.Sprintf("%s → %s … takes the alternatives of %s", a, earlier, earlier))
				}
			}
			if next, prime, changed := removeDirect(g, a, names); changed {
				stage("DIRECT", next, fmt.Sprintf("%s → %s α | β becomes %s → β %s and %s → α %s | ε", a, a, a, prime, prime, prime))
			}
		}
	}
	clean = RemoveUseless(g)
	stage("USELESS", clean, "dropped "+strings.Join(useless(g, clean), ", "))
	return g, steps
}

// recursiveGroups returns the sets of non-terminals that reach each other through left corners, each in
// the order of the grammar.
func recursiveGroups(g *Grammar) [][]Symbol {
	edges := g.leftCorners()
	reach := func(from Symbol) map[Symbol]bool {
		set := map[Symbol]bool{}
		stack := []Symbol{from}
		for len(stack) > 0 {
			s := stack[len(stack)-1]
			stack = stack[:len(stack)-1]
			for _, e := range edges[s] {
				if !set[e.to] {
					set[e.to] = true
					stack = append(stack, e.to)
				}
			}
		}
		return set
	}
	reached := map[Symbol]map[Symbol]bool{}
	for _, s := range g.Nonterminals() {
		reached[s] = reach(s)
	}
	var out [][]Symbol
	grouped := map[Symbol]bool{}
	for _, s := range g.Nonterminals() {
		if grouped[s] || !reached[s][s] {
			continue
		}
		var group []Symbol
		for _, t := range g.Nonterminals() {
			if reached[s][t] && reached[t][s] {
				group = append(group, t)
				grouped[t] = true
			}
		}
		out = append(out, group)
	}
	return out
}

// substitute replaces each a → b γ by a → δ γ for every alternative δ of b.
func substitute(g *Grammar, a, b Symbol) (*Grammar, bool) {
	var out []Production
	changed := false
	for _, p := range g.Productions {
		if p.Left != a || len(p.Right) == 0 || p.Right[0] != b {
			out = append(out, p)
			continue
		}
		changed = true
		for _, alt := range g.Alternatives(b) {
			out = append(out, Production{a, slices.Concat(alt, p.Right[1:])})
		}
	}
	return g.with(out), changed
}

// removeDirect replaces a → a α | β by a → β a' and a' → α a' | ε.
func removeDirect(g *Grammar, a Symbol, names namer) (*Grammar, Symbol, bool) {
	direct := func(p Production) bool { return p.Left == a && len(p.Right) > 0 && p.Right[0] == a }
	if !slices.ContainsFunc(g.Productions, direct) {
		return g, Symbol{}, false
	}
	prime := names.fresh(a.Name+"'", "'")
	var out, tails []Production
	for _, p := range g.Productions {
		switch {
		case p.Left != a:
			out = append(out, p)
		case !direct(p):
			out = append(out, Production{a, append(slices.Clone(p.Right), prime)})
		case len(p.Right) > 1:
			tails = append(tails, Production{prime, append(slices.Clone(p.Right[1:]), prime)})
		}
	}
	tails = append(tails, Production{Left: prime})
	// The new rule goes right after the rule of a.
	last := 0
	for i, p := range out {
		if p.Left == a {
			last = i + 1
		}
	}
	return g.with(slices.Insert(out, last, tails...)), prime, true
}
