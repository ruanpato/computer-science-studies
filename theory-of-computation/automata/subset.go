package automata

import (
	"strconv"
	"strings"
)

// SubsetStep is one step of the subset construction: from the DFA state that stands for the NFA states
// From, reading Symbol leads to the NFA states Move, whose ε-closure To is a DFA state, new or not.
type SubsetStep struct {
	From   []int
	Symbol rune
	Move   []int
	To     []int
	New    bool
}

// Determinize builds a DFA that accepts the same language as n by the subset construction. Each DFA
// state stands for the ε-closure of a set of NFA states and is named after them, as in {q0,q2}. Only
// the sets reachable from the start are built, and the empty set is left out, so the DFA is partial.
// An accepting DFA state takes the smallest tag among its accepting NFA states.
func Determinize(n *NFA) *DFA {
	d, _ := determinize(n, false)
	return d
}

// DeterminizeTrace is [Determinize] that also returns every step of the construction, in the order the
// steps were taken: the DFA states are visited first in, first out, and the symbols in alphabet order.
func DeterminizeTrace(n *NFA) (*DFA, []SubsetStep) {
	return determinize(n, true)
}

func determinize(n *NFA, trace bool) (*DFA, []SubsetStep) {
	d := NewDFA(n.Alphabet)
	index := map[string]int{}
	var sets [][]int
	var steps []SubsetStep

	add := func(set []int) (int, bool) {
		key := setKey(set)
		if q, ok := index[key]; ok {
			return q, false
		}
		q := d.AddState(n.setName(set), n.anyAccepts(set))
		d.Tags[q] = n.smallestTag(set)
		index[key] = q
		sets = append(sets, set)
		return q, true
	}

	d.Start, _ = add(n.EpsilonClosure([]int{n.Start}))
	for q := 0; q < len(sets); q++ {
		for _, sym := range n.Alphabet {
			move := n.Move(sets[q], sym)
			if len(move) == 0 {
				continue
			}
			to := n.EpsilonClosure(move)
			t, isNew := add(to)
			d.Delta[q][sym] = t
			if trace {
				steps = append(steps, SubsetStep{From: sets[q], Symbol: sym, Move: move, To: to, New: isNew})
			}
		}
	}
	return d, steps
}

// SetName returns the name the subset construction gives to a set of states, as in {q0,q2}.
func (n *NFA) SetName(states []int) string { return n.setName(states) }

func (n *NFA) setName(states []int) string {
	names := make([]string, len(states))
	for i, q := range states {
		names[i] = n.Names[q]
	}
	return "{" + strings.Join(names, ",") + "}"
}

func (n *NFA) smallestTag(states []int) int {
	tag := NoTag
	for _, q := range states {
		if n.Accept[q] && n.Tags[q] != NoTag && (tag == NoTag || n.Tags[q] < tag) {
			tag = n.Tags[q]
		}
	}
	return tag
}

func setKey(states []int) string {
	var b strings.Builder
	for i, q := range states {
		if i > 0 {
			b.WriteByte(',')
		}
		b.WriteString(strconv.Itoa(q))
	}
	return b.String()
}
