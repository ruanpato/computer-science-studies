package cfg

import (
	"slices"
	"strings"
)

// Verdict is the outcome of a run.
type Verdict uint8

const (
	Rejected Verdict = iota
	Accepted
	Undecided // the search stopped at its limit
)

func (v Verdict) String() string { return [...]string{"rejected", "accepted", "undecided"}[v] }

// DefaultLimit is how many configurations [PDA.Run] visits before it gives up.
const DefaultLimit = 100_000

// Config is a configuration: the state, how many terminals were read, and the stack, top first.
type Config struct {
	State int
	Read  int
	Stack []string
	Via   *Move // the move that led here; nil at the start
}

// Run is the result of running a word.
type Run struct {
	Verdict Verdict
	Path    []Config // when accepted, a shortest accepting computation
	Visited int      // how many configurations the search reached
	Read    int      // the most terminals that a computation read
}

// Run searches the computations of the automaton on a word, breadth first, so that an accepting one is
// found after finitely many steps and is a shortest one. Each configuration is visited once. A computation
// can grow its stack for ever on ε-moves, and then the search of a rejected word does not end: it stops
// after limit configurations with the verdict Undecided, which [PDA.Decide] settles.
func (p *PDA) Run(word []Symbol, mode Mode, limit int) Run {
	// Stacks share their tails: a stack is a symbol over another stack, and stack 0 is empty.
	type cell struct {
		symbol string
		below  int
	}
	cells := []cell{{}}
	ids := map[cell]int{}
	push := func(stack int, symbols []string) int {
		for _, x := range slices.Backward(symbols) {
			c := cell{x, stack}
			if _, ok := ids[c]; !ok {
				ids[c] = len(cells)
				cells = append(cells, c)
			}
			stack = ids[c]
		}
		return stack
	}

	type config struct{ state, read, stack int }
	type step struct{ from, move int }
	moves := map[int][]int{}
	for i, m := range p.Moves {
		moves[m.From] = append(moves[m.From], i)
	}
	queue := []config{{p.Start, 0, push(0, []string{p.Bottom})}}
	steps := []step{{-1, -1}}
	seen := map[config]bool{queue[0]: true}

	r := Run{Verdict: Rejected}
	for i := 0; i < len(queue); i++ {
		c := queue[i]
		r.Read = max(r.Read, c.read)
		if c.read == len(word) && (mode == FinalState && p.Accept[c.state] || mode == EmptyStack && c.stack == 0) {
			for j := i; j >= 0; j = steps[j].from {
				at := Config{State: queue[j].state, Read: queue[j].read}
				for s := queue[j].stack; s != 0; s = cells[s].below {
					at.Stack = append(at.Stack, cells[s].symbol)
				}
				if steps[j].move >= 0 {
					at.Via = &p.Moves[steps[j].move]
				}
				r.Path = append(r.Path, at)
			}
			slices.Reverse(r.Path)
			r.Verdict = Accepted
			break
		}
		if c.stack == 0 {
			continue
		}
		for _, m := range moves[c.state] {
			move := p.Moves[m]
			if move.Top != cells[c.stack].symbol {
				continue
			}
			next := config{move.To, c.read, 0}
			if !move.Epsilon() {
				if c.read == len(word) || word[c.read].Name != move.Input.Name {
					continue
				}
				next.read++
			}
			next.stack = push(cells[c.stack].below, move.Push)
			if !seen[next] {
				seen[next] = true
				queue = append(queue, next)
				steps = append(steps, step{i, m})
			}
		}
		if len(queue) > limit {
			r.Verdict = Undecided
			break
		}
	}
	r.Visited = len(queue)
	return r
}

// Decide runs a word and, when the search gives up, asks the grammar of the automaton: CYK answers for
// every word. byGrammar says that it did.
func (p *PDA) Decide(word []Symbol, mode Mode, limit int) (r Run, byGrammar bool) {
	r = p.Run(word, mode, limit)
	if r.Verdict != Undecided {
		return r, false
	}
	q := *p
	q.Mode = mode
	g := q.ToGrammar()
	// The terminals of the word may be written another way, quoted or not.
	same := map[string]Symbol{}
	for _, t := range g.Terminals() {
		same[t.Name] = t
	}
	own := make([]Symbol, len(word))
	for i, s := range word {
		own[i] = s
		if t, ok := same[s.Name]; ok {
			own[i] = t
		}
	}
	r.Verdict = Rejected
	if Accepts(g, own) {
		r.Verdict = Accepted
	}
	return r, true
}

// FormatStack writes a stack with its top first, or ε.
func FormatStack(stack []string) string {
	if len(stack) == 0 {
		return "ε"
	}
	return strings.Join(stack, " ")
}
