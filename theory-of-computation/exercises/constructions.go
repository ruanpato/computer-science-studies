package exercises

import (
	"fmt"

	"github.com/ruanpato/computer-science-studies/theory-of-computation/automata"
	turing "github.com/ruanpato/computer-science-studies/theory-of-computation/turing-machines"
)

// Reverse returns an automaton for the words of d read from right to left: each arrow turns around, the start
// state is the only one that accepts, and a new start state has an ε-move to each state that accepted.
func Reverse(d *automata.DFA) *automata.NFA {
	n := automata.NewNFA(d.Alphabet)
	for q, name := range d.Names {
		n.AddState(name, q == d.Start)
	}
	for q, moves := range d.Delta {
		for symbol, to := range moves {
			n.AddTransition(to, symbol, q)
		}
	}
	n.Start = n.AddState("end", false)
	for q, accepts := range d.Accept {
		if accepts {
			n.AddTransition(n.Start, automata.Epsilon, q)
		}
	}
	return n
}

// Stain returns an automaton for the words of d without one of their symbols. It has two copies of d, the second
// with a ' in the names. For each move of d there is an ε-move from the first copy to the second, which skips the
// symbol, so a run goes to the second copy once, and only there does it accept.
func Stain(d *automata.DFA) *automata.NFA {
	n := automata.NewNFA(d.Alphabet)
	for _, name := range d.Names {
		n.AddState(name, false)
	}
	for q, name := range d.Names {
		n.AddState(name+"'", d.Accept[q])
	}
	n.Start = d.Start
	stained := d.NumStates()
	for q, moves := range d.Delta {
		for symbol, to := range moves {
			n.AddTransition(q, symbol, to)
			n.AddTransition(stained+q, symbol, stained+to)
			n.AddTransition(q, automata.Epsilon, stained+to)
		}
	}
	return n
}

// Contained reports whether every word of a is a word of b, and gives a shortest word that is not.
func Contained(a, b *automata.DFA) (bool, string) {
	nothing := automata.NewDFA(a.Alphabet)
	nothing.AddState("", false)
	return automata.Equivalent(automata.Difference(a, b), nothing)
}

// Multiples returns the DFA of the multiples of m in binary, from left to right. The state is the remainder of the
// number read so far.
func Multiples(m int) *automata.DFA {
	d := automata.NewDFA([]rune("01"))
	for r := range m {
		d.AddState(fmt.Sprintf("r%d", r), r == 0)
	}
	for r := range m {
		d.SetTransition(r, '0', 2*r%m)
		d.SetTransition(r, '1', (2*r+1)%m)
	}
	return d
}

// Spill returns a machine that accepts the words that m accepts, and that writes the mark when it accepts and at
// no other moment. The mark must not be in the alphabet of m.
func Spill(m *turing.Machine, mark rune) *turing.Machine {
	out := *m
	spill := len(m.States)
	out.States = append(append([]string{}, m.States...), "spill")
	out.Accept = make([]bool, spill+1)
	out.Accept[spill] = true
	out.Reject = append(append([]bool{}, m.Reject...), false)
	out.Rules = append([]turing.Rule{}, m.Rules...)
	for q, accepts := range m.Accept {
		if accepts {
			out.Rules = append(out.Rules, turing.Rule{
				From: q, Read: []rune{turing.Any}, To: spill, Write: []rune{mark}, Moves: []turing.Move{turing.Stay},
			})
		}
	}
	return &out
}

// Before returns a machine with two tapes that first runs m on w, whatever its own word is, and then, if m accepts,
// runs t on its own word. Both machines have one tape and the same blank. When m accepts w, the language of the
// result is that of t, and when it does not, the result accepts nothing.
func Before(m *turing.Machine, w []rune, t *turing.Machine) *turing.Machine {
	out := &turing.Machine{Tapes: 2, Blank: t.Blank, Input: t.Input}
	state := func(name string, accepts bool) int {
		out.States = append(out.States, name)
		out.Accept = append(out.Accept, accepts)
		out.Reject = append(out.Reject, false)
		return len(out.States) - 1
	}
	rule := func(from int, read [2]rune, to int, write [2]rune, first, second turing.Move) {
		out.Rules = append(out.Rules, turing.Rule{
			From: from, Read: read[:], To: to, Write: write[:], Moves: []turing.Move{first, second},
		})
	}
	const any, stay = turing.Any, turing.Stay

	// Write w on the second tape, one state for each symbol, and go back to its beginning.
	for i := range w {
		state(fmt.Sprintf("write%d", i+1), false)
	}
	back := state("back", false)
	firstM := len(out.States)
	for _, name := range m.States {
		state("M."+name, false)
	}
	firstT := len(out.States)
	for q, name := range t.States {
		state("T."+name, t.Accept[q])
	}
	for i, symbol := range w {
		rule(i, [2]rune{any, any}, i+1, [2]rune{any, symbol}, stay, turing.Right)
	}
	if len(w) > 0 {
		// The head is after the word; back goes left over it and one step to the right.
		home := state("home", false)
		rule(back, [2]rune{any, any}, home, [2]rune{any, any}, stay, turing.Left)
		rule(home, [2]rune{any, m.Blank}, firstM+m.Start, [2]rune{any, any}, stay, turing.Right)
		rule(home, [2]rune{any, any}, home, [2]rune{any, any}, stay, turing.Left)
	} else {
		rule(back, [2]rune{any, any}, firstM+m.Start, [2]rune{any, any}, stay, stay)
	}

	// m on the second tape, t on the first.
	for _, r := range m.Rules {
		rule(firstM+r.From, [2]rune{any, r.Read[0]}, firstM+r.To, [2]rune{any, r.Write[0]}, stay, r.Moves[0])
	}
	for q, accepts := range m.Accept {
		if accepts {
			rule(firstM+q, [2]rune{any, any}, firstT+t.Start, [2]rune{any, any}, stay, stay)
		}
	}
	for _, r := range t.Rules {
		rule(firstT+r.From, [2]rune{r.Read[0], any}, firstT+r.To, [2]rune{r.Write[0], any}, r.Moves[0], stay)
	}
	return out
}
