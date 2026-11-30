package automata

import "slices"

// Dead is the state a DFA trace reports after a missing move.
const Dead = -1

// EpsilonClosure returns the states reachable from the given ones by ε-moves alone, the given ones
// included, sorted.
func (n *NFA) EpsilonClosure(states []int) []int {
	seen := make([]bool, n.NumStates())
	stack := make([]int, 0, len(states))
	for _, q := range states {
		if !seen[q] {
			seen[q] = true
			stack = append(stack, q)
		}
	}
	for len(stack) > 0 {
		q := stack[len(stack)-1]
		stack = stack[:len(stack)-1]
		for _, t := range n.Delta[q][Epsilon] {
			if !seen[t] {
				seen[t] = true
				stack = append(stack, t)
			}
		}
	}
	return setOf(seen)
}

// Move returns the states reachable from the given ones by one move on sym, without ε-closure, sorted.
func (n *NFA) Move(states []int, sym rune) []int {
	seen := make([]bool, n.NumStates())
	for _, q := range states {
		for _, t := range n.Delta[q][sym] {
			seen[t] = true
		}
	}
	return setOf(seen)
}

// Step is one step of a run: the symbol read and the states the automaton is in after reading it.
// The first step of a trace has Symbol Epsilon and holds the initial states.
type Step struct {
	Symbol rune
	States []int // for a DFA, one state, or none after a missing move
}

// Trace runs the word and returns every step, starting from the ε-closure of the start state. The run
// stops early when the set of states becomes empty.
func (n *NFA) Trace(word string) []Step {
	current := n.EpsilonClosure([]int{n.Start})
	steps := []Step{{Symbol: Epsilon, States: current}}
	for _, sym := range word {
		current = n.EpsilonClosure(n.Move(current, sym))
		steps = append(steps, Step{Symbol: sym, States: current})
		if len(current) == 0 {
			break
		}
	}
	return steps
}

// Accepts reports whether the automaton accepts the word.
func (n *NFA) Accepts(word string) bool {
	current := n.EpsilonClosure([]int{n.Start})
	for _, sym := range word {
		current = n.EpsilonClosure(n.Move(current, sym))
		if len(current) == 0 {
			return false
		}
	}
	return n.anyAccepts(current)
}

// AcceptsSet reports whether any of the states accepts.
func (n *NFA) AcceptsSet(states []int) bool { return n.anyAccepts(states) }

func (n *NFA) anyAccepts(states []int) bool {
	return slices.ContainsFunc(states, func(q int) bool { return n.Accept[q] })
}

// Trace runs the word and returns every step, starting from the start state. After a missing move the
// step has no states and the run stops.
func (d *DFA) Trace(word string) []Step {
	q := d.Start
	steps := []Step{{Symbol: Epsilon, States: []int{q}}}
	for _, sym := range word {
		t, ok := d.Delta[q][sym]
		if !ok {
			steps = append(steps, Step{Symbol: sym})
			break
		}
		q = t
		steps = append(steps, Step{Symbol: sym, States: []int{q}})
	}
	return steps
}

// Accepts reports whether the automaton accepts the word.
func (d *DFA) Accepts(word string) bool {
	q, ok := d.Run(word)
	return ok && d.Accept[q]
}

// Run returns the state reached after the word, and false when a move is missing on the way.
func (d *DFA) Run(word string) (int, bool) {
	q := d.Start
	for _, sym := range word {
		t, ok := d.Delta[q][sym]
		if !ok {
			return Dead, false
		}
		q = t
	}
	return q, true
}

func setOf(seen []bool) []int {
	var out []int
	for q, in := range seen {
		if in {
			out = append(out, q)
		}
	}
	return out
}
