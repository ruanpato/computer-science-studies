package cfg

import (
	"fmt"
	"strings"
)

// ToCNF converts a grammar to Chomsky normal form: every production is A → B C, with neither B nor C the
// start symbol, or A → a, and only the start symbol may have S → ε. The language stays the same, the
// empty word included. The steps hold the grammar after each stage that changed something:
//
//	USELESS  drop symbols that derive no word or that nothing reaches
//	START    a new start symbol, when the old one is in a right side
//	TERM     a non-terminal [a] for each terminal a inside a longer right side
//	BIN      right sides of two symbols: A → X Y Z becomes A → X A.1 and A.1 → Y Z
//	DEL      no ε-productions, except at the start symbol
//	UNIT     no unit productions A → B
//
// BIN comes before DEL because a right side of k nullable symbols has 2^k versions without them; with
// two symbols there are never more than four, and the grammar grows at most quadratically.
func ToCNF(g *Grammar) (*Grammar, []Step) {
	var steps []Step
	stage := func(name string, next *Grammar, detail string) {
		if next.Format() != g.Format() {
			steps = append(steps, Step{name, detail, next})
		}
		g = next
	}

	clean := RemoveUseless(g)
	stage("USELESS", clean, "dropped "+strings.Join(useless(g, clean), ", "))

	start, _ := isolateStart(g)
	stage("START", start, fmt.Sprintf("%s is in a right side, so %s takes its place as the start symbol", g.Start, start.Start))

	stage("TERM", separateTerminals(g), "each terminal of a longer right side gets a non-terminal of its own")
	stage("BIN", splitLong(g), "right sides of three symbols or more become chains of two")

	nullable := g.Nullable()
	detail := "nullable: " + g.names(nullable)
	if nullable[g.Start] {
		detail += fmt.Sprintf("; the empty word stays as %s → ε", g.Start)
	}
	stage("DEL", removeEpsilon(g), detail)
	stage("UNIT", removeUnit(g), "each A → B becomes the alternatives of B")
	return g, steps
}

func separateTerminals(g *Grammar) *Grammar {
	names := newNamer(g)
	proxy := map[Symbol]Symbol{}
	var proxies []Production
	out := g.clone()
	for _, p := range out.Productions {
		if len(p.Right) < 2 {
			continue
		}
		for i, s := range p.Right {
			if !s.Terminal() {
				continue
			}
			if _, ok := proxy[s]; !ok {
				name := s.Name
				if strings.ContainsAny(name, "\"# \t\r\n") {
					name = fmt.Sprintf("t%d", len(proxy)+1)
				}
				proxy[s] = names.fresh("["+name+"]", "'")
				proxies = append(proxies, Production{proxy[s], []Symbol{s}})
			}
			p.Right[i] = proxy[s]
		}
	}
	return out.with(append(out.Productions, proxies...))
}

func splitLong(g *Grammar) *Grammar {
	names := newNamer(g)
	next := map[Symbol]int{}
	var out []Production
	for _, p := range g.Productions {
		left, right := p.Left, p.Right
		for len(right) > 2 {
			next[p.Left]++
			tail := names.fresh(fmt.Sprintf("%s.%d", p.Left, next[p.Left]), "'")
			out = append(out, Production{left, []Symbol{right[0], tail}})
			left, right = tail, right[1:]
		}
		out = append(out, Production{left, right})
	}
	return g.with(out)
}

// CheckCNF returns an error that names the first production that breaks Chomsky normal form, or nil.
func CheckCNF(g *Grammar) error {
	for _, p := range g.Productions {
		switch {
		case len(p.Right) == 0 && p.Left == g.Start:
		case len(p.Right) == 1 && p.Right[0].Terminal():
		case len(p.Right) == 2 && !p.Right[0].Terminal() && !p.Right[1].Terminal():
			if p.Right[0] == g.Start || p.Right[1] == g.Start {
				return fmt.Errorf("%s has the start symbol in its right side", p)
			}
		default:
			return fmt.Errorf("%s is neither A → B C nor A → a", p)
		}
	}
	return nil
}

// Finite reports whether the language of a grammar is finite. In Chomsky normal form without useless
// symbols, it is infinite exactly when some non-terminal reaches itself: each turn adds terminals.
func Finite(g *Grammar) bool {
	cnf, _ := ToCNF(g)
	edges := map[Symbol][]Symbol{}
	for _, p := range cnf.Productions {
		if len(p.Right) == 2 {
			edges[p.Left] = append(edges[p.Left], p.Right...)
		}
	}
	const visiting, done = 1, 2
	state := map[Symbol]int{}
	var cyclic func(s Symbol) bool
	cyclic = func(s Symbol) bool {
		state[s] = visiting
		for _, t := range edges[s] {
			if state[t] == visiting || state[t] == 0 && cyclic(t) {
				return true
			}
		}
		state[s] = done
		return false
	}
	return !cyclic(cnf.Start)
}
