package automata

import "strconv"

// Union returns an ε-NFA for the union of the languages: a new start state with an ε-move to the start
// of each automaton. The states of the i-th automaton are renamed with a prefix, A. for the first, B.
// for the second and so on. Tags are kept, so that the union of tagged automata can be determinised
// into a DFA that knows which automaton accepted.
func Union(automata ...*NFA) *NFA {
	out := NewNFA(nil)
	start := out.AddState("start", false)
	out.Start = start
	for i, n := range automata {
		offset := out.embed(n, prefix(i))
		out.AddTransition(start, Epsilon, offset+n.Start)
		for q := range n.Names {
			out.Tags[offset+q] = n.Tags[q]
		}
	}
	return out
}

// Concat returns an ε-NFA for the concatenation of the languages of a and b: an ε-move from each
// accepting state of a to the start of b. The states of a are renamed with the prefix A. and those of b
// with B.; tags are dropped.
func Concat(a, b *NFA) *NFA {
	out := NewNFA(nil)
	offA := out.embed(a, "A.")
	offB := out.embed(b, "B.")
	out.Start = offA + a.Start
	for q, acc := range a.Accept {
		if acc {
			out.Accept[offA+q] = false
			out.AddTransition(offA+q, Epsilon, offB+b.Start)
		}
	}
	return out
}

// Star returns an ε-NFA for the Kleene star of the language of a: a new accepting start state with an
// ε-move to the start of a, and an ε-move from each accepting state of a back to it. The states of a are
// renamed with the prefix A.; tags are dropped.
func Star(a *NFA) *NFA {
	out := NewNFA(nil)
	start := out.AddState("start", true)
	out.Start = start
	off := out.embed(a, "A.")
	out.AddTransition(start, Epsilon, off+a.Start)
	for q, acc := range a.Accept {
		if acc {
			out.AddTransition(off+q, Epsilon, start)
		}
	}
	return out
}

// Complement returns a DFA for the words over the alphabet of d, joined with the given extra symbols,
// that d rejects. It completes d and swaps accepting and rejecting states. Tags are dropped.
func Complement(d *DFA, extra []rune) *DFA {
	c := d.CompleteOver(extra)
	for q := range c.Accept {
		c.Accept[q] = !c.Accept[q]
		c.Tags[q] = NoTag
	}
	return c
}

// Intersect returns a DFA for the words both a and b accept, by the product construction over the
// union of their alphabets. Only the pairs reachable from the pair of starts are built; a pair is named
// (p,q) after its states.
func Intersect(a, b *DFA) *DFA {
	return Product(a, b, func(x, y bool) bool { return x && y })
}

// Difference returns a DFA for the words a accepts and b rejects.
func Difference(a, b *DFA) *DFA {
	return Product(a, b, func(x, y bool) bool { return x && !y })
}

// Product runs a and b side by side over the union of their alphabets and accepts when accept says so,
// given whether each of them accepts. Both are completed first, so a missing move counts as a reject.
// Only reachable pairs are built. Tags are dropped.
func Product(a, b *DFA, accept func(inA, inB bool) bool) *DFA {
	alphabet := mergeAlphabets(a.Alphabet, b.Alphabet)
	ca, cb := a.CompleteOver(alphabet), b.CompleteOver(alphabet)
	out := NewDFA(alphabet)
	type pair struct{ p, q int }
	index := map[pair]int{}
	var pairs []pair
	add := func(x pair) int {
		if s, ok := index[x]; ok {
			return s
		}
		name := "(" + ca.Names[x.p] + "," + cb.Names[x.q] + ")"
		s := out.AddState(name, accept(ca.Accept[x.p], cb.Accept[x.q]))
		index[x] = s
		pairs = append(pairs, x)
		return s
	}
	out.Start = add(pair{ca.Start, cb.Start})
	for s := 0; s < len(pairs); s++ {
		x := pairs[s]
		for _, sym := range alphabet {
			out.Delta[s][sym] = add(pair{ca.Delta[x.p][sym], cb.Delta[x.q][sym]})
		}
	}
	return out
}

// Equivalent reports whether a and b accept the same words. When they do not, it returns a shortest
// word on which they differ, the first in alphabet order among the shortest ones.
func Equivalent(a, b *DFA) (bool, string) {
	alphabet := mergeAlphabets(a.Alphabet, b.Alphabet)
	ca, cb := a.CompleteOver(alphabet), b.CompleteOver(alphabet)
	type pair struct{ p, q int }
	type visit struct {
		pair
		parent int
		sym    rune
	}
	seen := map[pair]bool{{ca.Start, cb.Start}: true}
	queue := []visit{{pair{ca.Start, cb.Start}, -1, 0}}
	for i := 0; i < len(queue); i++ {
		x := queue[i]
		if ca.Accept[x.p] != cb.Accept[x.q] {
			var word []rune
			for j := i; queue[j].parent >= 0; j = queue[j].parent {
				word = append([]rune{queue[j].sym}, word...)
			}
			return false, string(word)
		}
		for _, sym := range alphabet {
			y := pair{ca.Delta[x.p][sym], cb.Delta[x.q][sym]}
			if !seen[y] {
				seen[y] = true
				queue = append(queue, visit{y, i, sym})
			}
		}
	}
	return true, ""
}

// embed copies the states and moves of n into out, with names prefixed, and returns the number of the
// first copied state. Its alphabet joins the alphabet of out.
func (out *NFA) embed(n *NFA, pre string) int {
	offset := out.NumStates()
	out.Alphabet = mergeAlphabets(out.Alphabet, n.Alphabet)
	for q := range n.Names {
		out.AddState(pre+n.Names[q], n.Accept[q])
	}
	for q, moves := range n.Delta {
		for sym, targets := range moves {
			for _, t := range targets {
				out.AddTransition(offset+q, sym, offset+t)
			}
		}
	}
	return offset
}

func prefix(i int) string {
	if i < 26 {
		return string(rune('A'+i)) + "."
	}
	return "N" + strconv.Itoa(i+1) + "."
}
