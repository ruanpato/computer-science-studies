package automata

import "slices"

// ToRegex returns a regular expression for the language of d by state elimination. It adds a new start
// state with an ε-move to the start of d and a new final state reached by ε from every accepting state;
// then it removes the states of d one at a time, each time the one with the fewest paths through it,
// relabelling every path p → k → q with R(p,k) R(k,k)* R(k,q). The expression left on the edge from the
// new start to the new final state is the answer.
//
// The expression is simplified on the way (∅ and ε vanish where they can, symbols on the same edge
// become a class, r r* becomes r+), but it is in general not the shortest one.
func ToRegex(d *DFA) *Regex {
	n := d.NumStates()
	start, final := n, n+1
	edges := map[[2]int]*Regex{}
	addEdge := func(p, q int, re *Regex) {
		key := [2]int{p, q}
		if old, ok := edges[key]; ok {
			edges[key] = mkUnion(old, re)
		} else {
			edges[key] = re
		}
	}
	addEdge(start, d.Start, &Regex{Op: OpEpsilon})
	for q := range n {
		if d.Accept[q] {
			addEdge(q, final, &Regex{Op: OpEpsilon})
		}
		for _, sym := range d.Alphabet {
			if t, ok := d.Delta[q][sym]; ok {
				addEdge(q, t, &Regex{Op: OpSymbol, Sym: sym})
			}
		}
	}

	alive := make([]bool, n)
	for q := range alive {
		alive[q] = true
	}
	for range n {
		k := pickState(edges, alive)
		alive[k] = false
		loop := edges[[2]int{k, k}]
		var preds, succs []int
		for key := range edges {
			switch {
			case key[1] == k && key[0] != k:
				preds = append(preds, key[0])
			case key[0] == k && key[1] != k:
				succs = append(succs, key[1])
			}
		}
		slices.Sort(preds)
		slices.Sort(succs)
		for _, p := range preds {
			for _, q := range succs {
				path := edges[[2]int{p, k}]
				if loop != nil {
					path = mkConcat(path, mkStar(loop))
				}
				addEdge(p, q, mkConcat(path, edges[[2]int{k, q}]))
			}
		}
		for key := range edges {
			if key[0] == k || key[1] == k {
				delete(edges, key)
			}
		}
	}
	if re, ok := edges[[2]int{start, final}]; ok {
		return re
	}
	return &Regex{Op: OpEmpty}
}

// pickState returns the live state with the fewest paths through it, the smallest on ties.
func pickState(edges map[[2]int]*Regex, alive []bool) int {
	in := make([]int, len(alive))
	out := make([]int, len(alive))
	for key := range edges {
		if key[0] == key[1] {
			continue
		}
		if key[1] < len(alive) {
			in[key[1]]++
		}
		if key[0] < len(alive) {
			out[key[0]]++
		}
	}
	best := -1
	for q := range alive {
		if alive[q] && (best < 0 || in[q]*out[q] < in[best]*out[best]) {
			best = q
		}
	}
	return best
}

func mkUnion(a, b *Regex) *Regex {
	var alts []*Regex
	for _, r := range []*Regex{a, b} {
		if r.Op == OpUnion {
			alts = append(alts, r.Subs...)
		} else {
			alts = append(alts, r)
		}
	}
	// Symbols and classes join one class, in the place of the first of them.
	var set []rune
	classAt := -1
	var rest []*Regex
	seen := map[string]bool{}
	hasStar := false
	for _, r := range alts {
		switch {
		case r.Op == OpEmpty:
			continue
		case r.Op == OpSymbol || r.Op == OpClass && !r.Negated:
			if classAt < 0 {
				classAt = len(rest)
				rest = append(rest, nil)
			}
			if r.Op == OpSymbol {
				set = append(set, r.Sym)
			} else {
				set = append(set, r.Set...)
			}
			continue
		}
		if s := r.String(); !seen[s] {
			seen[s] = true
			rest = append(rest, r)
			hasStar = hasStar || r.Op == OpStar
		}
	}
	if classAt >= 0 {
		set = normalizeAlphabet(set)
		if len(set) == 1 {
			rest[classAt] = &Regex{Op: OpSymbol, Sym: set[0]}
		} else {
			rest[classAt] = &Regex{Op: OpClass, Set: set}
		}
	}
	// ε is redundant beside a starred expression.
	if hasStar {
		rest = slices.DeleteFunc(rest, func(r *Regex) bool { return r.Op == OpEpsilon })
	}
	switch len(rest) {
	case 0:
		return &Regex{Op: OpEmpty}
	case 1:
		return rest[0]
	case 2:
		// ε|r is r?
		for i, r := range rest {
			if r.Op == OpEpsilon {
				return mkOptional(rest[1-i])
			}
		}
	}
	return &Regex{Op: OpUnion, Subs: rest}
}

func mkConcat(a, b *Regex) *Regex {
	if a.Op == OpEmpty || b.Op == OpEmpty {
		return &Regex{Op: OpEmpty}
	}
	var parts []*Regex
	for _, r := range []*Regex{a, b} {
		switch r.Op {
		case OpEpsilon:
		case OpConcat:
			parts = append(parts, r.Subs...)
		default:
			parts = append(parts, r)
		}
	}
	// r r* is r+.
	var out []*Regex
	for _, r := range parts {
		if len(out) > 0 && r.Op == OpStar && out[len(out)-1].String() == r.Subs[0].String() {
			out[len(out)-1] = &Regex{Op: OpPlus, Subs: r.Subs}
			continue
		}
		out = append(out, r)
	}
	switch len(out) {
	case 0:
		return &Regex{Op: OpEpsilon}
	case 1:
		return out[0]
	}
	return &Regex{Op: OpConcat, Subs: out}
}

func mkStar(a *Regex) *Regex {
	switch a.Op {
	case OpEmpty, OpEpsilon:
		return &Regex{Op: OpEpsilon}
	case OpStar:
		return a
	case OpPlus, OpOptional:
		return &Regex{Op: OpStar, Subs: a.Subs}
	}
	return &Regex{Op: OpStar, Subs: []*Regex{a}}
}

func mkOptional(a *Regex) *Regex {
	switch a.Op {
	case OpEmpty, OpEpsilon:
		return &Regex{Op: OpEpsilon}
	case OpStar, OpOptional:
		return a
	case OpPlus:
		return &Regex{Op: OpStar, Subs: a.Subs}
	}
	return &Regex{Op: OpOptional, Subs: []*Regex{a}}
}
