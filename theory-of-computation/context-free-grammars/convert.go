package cfg

import (
	"fmt"
	"slices"
	"strings"
)

// freshName returns base, or base followed by as many primes as it takes to differ from the names used.
func freshName(used []string, base string) string {
	for slices.Contains(used, base) {
		base += "'"
	}
	return base
}

// FromGrammar returns an automaton with one state that accepts the language of a grammar by empty stack.
// The stack holds what is still to be derived: a non-terminal on the top gives way to one of its
// alternatives without reading, and a terminal on the top is read. Its computations are the leftmost
// derivations of the word, so it is the skeleton of a top-down parser.
func FromGrammar(g *Grammar) *PDA {
	p := &PDA{Bottom: g.Start.String(), Mode: EmptyStack}
	q := p.addState("q")
	for _, prod := range g.Productions {
		push := make([]string, len(prod.Right))
		for i, s := range prod.Right {
			push[i] = s.String()
		}
		p.Moves = append(p.Moves, Move{From: q, Top: prod.Left.String(), To: q, Push: push})
	}
	for _, t := range g.Terminals() {
		p.Moves = append(p.Moves, Move{From: q, Input: t, Top: t.String(), To: q})
	}
	return p
}

func (p *PDA) clone() *PDA {
	out := *p
	out.States = slices.Clone(p.States)
	out.Accept = slices.Clone(p.Accept)
	out.Moves = slices.Clone(p.Moves)
	return &out
}

// ToEmptyStack returns an automaton that accepts by empty stack the words that p accepts by final state.
// A new symbol under the old bottom keeps the stack from emptying too soon, and each accepting state can
// go to a state that empties it.
func (p *PDA) ToEmptyStack() *PDA {
	out := p.clone()
	out.Mode = EmptyStack
	out.Accept = make([]bool, len(p.States))
	stack := p.StackSymbols()
	out.Bottom = freshName(stack, "bottom")
	begin := out.addState(freshName(out.States, "begin"))
	drain := out.addState(freshName(out.States, "drain"))
	out.Start = begin
	out.Moves = append(out.Moves, Move{From: begin, Top: out.Bottom, To: p.Start, Push: []string{p.Bottom, out.Bottom}})
	for _, x := range append(stack, out.Bottom) {
		for q, accepts := range p.Accept {
			if accepts {
				out.Moves = append(out.Moves, Move{From: q, Top: x, To: drain})
			}
		}
		out.Moves = append(out.Moves, Move{From: drain, Top: x, To: drain})
	}
	return out
}

// ToFinalState returns an automaton that accepts by final state the words that p accepts by empty stack.
// A new symbol under the old bottom comes to the top exactly when the old stack is empty, and leads to the
// accepting state.
func (p *PDA) ToFinalState() *PDA {
	out := p.clone()
	out.Mode = FinalState
	out.Accept = make([]bool, len(p.States))
	out.Bottom = freshName(p.StackSymbols(), "bottom")
	begin := out.addState(freshName(out.States, "begin"))
	done := out.addState(freshName(out.States, "done"))
	out.Start = begin
	out.Accept[done] = true
	out.Moves = append(out.Moves, Move{From: begin, Top: out.Bottom, To: p.Start, Push: []string{p.Bottom, out.Bottom}})
	for q := range p.States {
		out.Moves = append(out.Moves, Move{From: q, Top: out.Bottom, To: done, Push: []string{out.Bottom}})
	}
	return out
}

// triple stands for the words that take the automaton from one state to another while they remove one
// symbol from the stack.
type triple struct {
	from int
	top  string
	to   int
}

// ToGrammar returns a grammar for the language of the automaton, by the triple construction. The
// non-terminal [p,X,q] derives the words that take the automaton from state p to state q and whose net
// effect on the stack is to remove X. A move from p to r that reads a and puts Y₁ … Yₖ in the place of X
// gives, for every choice of states r₁ … rₖ,
//
//	[p,X,rₖ] → a [r,Y₁,r₁] [r₁,Y₂,r₂] … [rₖ₋₁,Yₖ,rₖ]
//
// Only the triples that derive some word and that the start symbol reaches are written. An automaton that
// accepts by final state goes through [PDA.ToEmptyStack] first.
func (p *PDA) ToGrammar() *Grammar {
	if p.Mode == FinalState {
		return p.ToEmptyStack().ToGrammar()
	}
	// ends[p, X] lists the states q for which [p,X,q] derives some word.
	type place struct {
		state int
		top   string
	}
	ends := map[place][]int{}
	// paths calls yield with each choice of states r₁ … rₖ for a move, among the triples known so far.
	paths := func(m Move, yield func(states []int)) {
		var walk func(state int, push []string, states []int)
		walk = func(state int, push []string, states []int) {
			if len(push) == 0 {
				yield(states)
				return
			}
			for _, r := range slices.Clone(ends[place{state, push[0]}]) {
				walk(r, push[1:], append(states[:len(states):len(states)], r))
			}
		}
		walk(m.To, m.Push, nil)
	}
	last := func(m Move, states []int) int {
		if len(states) == 0 {
			return m.To
		}
		return states[len(states)-1]
	}
	for changed := true; changed; {
		changed = false
		for _, m := range p.Moves {
			at := place{m.From, m.Top}
			paths(m, func(states []int) {
				if q := last(m, states); !slices.Contains(ends[at], q) {
					ends[at] = append(ends[at], q)
					changed = true
				}
			})
		}
	}

	names := namer{}
	for _, t := range p.Terminals() {
		names[t.Name] = true
	}
	g := &Grammar{Start: names.fresh("S", "'")}
	symbols := map[triple]Symbol{}
	var queue []triple
	symbol := func(t triple) Symbol {
		if _, ok := symbols[t]; !ok {
			// A name of a grammar file has no quotes, blanks or #.
			name := strings.NewReplacer(`"`, "", "#", "hash", " ", "_").Replace(fmt.Sprintf("[%s,%s,%s]", p.States[t.from], t.top, p.States[t.to]))
			symbols[t] = names.fresh(name, "'")
			queue = append(queue, t)
		}
		return symbols[t]
	}
	for _, q := range ends[place{p.Start, p.Bottom}] {
		g.Productions = append(g.Productions, Production{g.Start, []Symbol{symbol(triple{p.Start, p.Bottom, q})}})
	}
	for i := 0; i < len(queue); i++ {
		t := queue[i]
		for _, m := range p.Moves {
			if m.From != t.from || m.Top != t.top {
				continue
			}
			paths(m, func(states []int) {
				if last(m, states) != t.to {
					return
				}
				var right []Symbol
				if !m.Epsilon() {
					right = append(right, m.Input)
				}
				from := m.To
				for k, y := range m.Push {
					right = append(right, symbol(triple{from, y, states[k]}))
					from = states[k]
				}
				g.Productions = append(g.Productions, Production{symbols[t], right})
			})
		}
	}
	return g.with(g.Productions)
}
