package grammar

import (
	"math/bits"
	"strings"
)

// Set is a set of terminals, one bit per terminal.
type Set []uint64

// NewSet returns an empty set for the terminals of g.
func (g *Grammar) NewSet() Set { return make(Set, (g.numTerminals+63)/64) }

// Has reports whether t is in the set.
func (s Set) Has(t Symbol) bool { return s[t/64]&(1<<(uint(t)%64)) != 0 }

// Add puts t in the set and reports whether it was new.
func (s Set) Add(t Symbol) bool {
	if s.Has(t) {
		return false
	}
	s[t/64] |= 1 << (uint(t) % 64)
	return true
}

// Union adds the members of o and reports whether the set grew.
func (s Set) Union(o Set) bool {
	grew := false
	for i := range s {
		if n := s[i] | o[i]; n != s[i] {
			s[i] = n
			grew = true
		}
	}
	return grew
}

// Len is the number of members.
func (s Set) Len() int {
	n := 0
	for _, w := range s {
		n += bits.OnesCount64(w)
	}
	return n
}

// Members returns the terminals of the set in order.
func (s Set) Members() []Symbol {
	var out []Symbol
	for i, w := range s {
		for w != 0 {
			b := bits.TrailingZeros64(w)
			out = append(out, Symbol(i*64+b))
			w &^= 1 << uint(b)
		}
	}
	return out
}

// Clone returns a copy of the set.
func (s Set) Clone() Set { return append(Set(nil), s...) }

// Equal reports whether two sets have the same members.
func (s Set) Equal(o Set) bool {
	for i := range s {
		if s[i] != o[i] {
			return false
		}
	}
	return true
}

// computeSets finds the nullable non-terminals, FIRST of every symbol and FOLLOW of every non-terminal,
// each by iterating its equations until nothing changes.
func (g *Grammar) computeSets() {
	n := len(g.Symbols)
	g.nullable = make([]bool, n)
	for changed := true; changed; {
		changed = false
		for _, p := range g.Productions {
			if g.nullable[p.Left] {
				continue
			}
			all := true
			for _, s := range p.Right {
				all = all && g.nullable[s]
			}
			if all {
				g.nullable[p.Left] = true
				changed = true
			}
		}
	}

	g.first = make([]Set, n)
	for s := range n {
		g.first[s] = g.NewSet()
		if s < g.numTerminals {
			g.first[s].Add(Symbol(s))
		}
	}
	for changed := true; changed; {
		changed = false
		for _, p := range g.Productions {
			// FIRST(A) takes FIRST(X1), and FIRST(X2) while X1 derives ε, and so on.
			for _, s := range p.Right {
				if g.first[p.Left].Union(g.first[s]) {
					changed = true
				}
				if !g.nullable[s] {
					break
				}
			}
		}
	}

	g.follow = make([]Set, n)
	for s := range n {
		g.follow[s] = g.NewSet()
	}
	g.follow[g.Start].Add(g.End)
	for changed := true; changed; {
		changed = false
		for _, p := range g.Productions {
			// For A → α B β: FOLLOW(B) takes FIRST(β), and FOLLOW(A) when β derives ε.
			for i, b := range p.Right {
				if g.IsTerminal(b) {
					continue
				}
				first, nullable := g.FirstOf(p.Right[i+1:])
				if g.follow[b].Union(first) {
					changed = true
				}
				if nullable && g.follow[b].Union(g.follow[p.Left]) {
					changed = true
				}
			}
		}
	}
}

// Nullable reports whether a symbol derives the empty string.
func (g *Grammar) Nullable(s Symbol) bool { return g.nullable[s] }

// First returns FIRST of a symbol: the terminals that can begin a string it derives. Whether ε belongs
// to it too is Nullable.
func (g *Grammar) First(s Symbol) Set { return g.first[s] }

// Follow returns FOLLOW of a non-terminal: the terminals that can come right after it in a sentential
// form, End included when it can end one.
func (g *Grammar) Follow(s Symbol) Set { return g.follow[s] }

// FirstOf returns FIRST of a string of symbols, and whether the whole string derives ε.
func (g *Grammar) FirstOf(seq []Symbol) (Set, bool) {
	out := g.NewSet()
	for _, s := range seq {
		out.Union(g.first[s])
		if !g.nullable[s] {
			return out, false
		}
	}
	return out, true
}

// FormatSet writes a set as { a, b, c }, with ε last when withEpsilon is true.
func (g *Grammar) FormatSet(s Set, withEpsilon bool) string {
	var names []string
	for _, t := range s.Members() {
		names = append(names, g.Name(t))
	}
	if withEpsilon {
		names = append(names, "ε")
	}
	if len(names) == 0 {
		return "{ }"
	}
	return "{ " + strings.Join(names, ", ") + " }"
}
