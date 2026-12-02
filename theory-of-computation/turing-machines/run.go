package turing

import (
	"slices"
	"strings"
)

// Verdict is the outcome of a run.
type Verdict uint8

const (
	Accepted  Verdict = iota
	Rejected          // in a rejecting state, or without a rule to follow
	Loops             // a configuration came back, so the machine never halts
	Unsettled         // the run stopped at its limit of steps
)

func (v Verdict) String() string {
	return [...]string{"accepted", "rejected", "loops", "unsettled"}[v]
}

// DefaultLimit is the usual limit of steps of a run.
const DefaultLimit = 1_000_000

// Tape is what a tape holds: Cells from position First on, with the head at position Head. Position 0 is
// where the word began, and every cell outside Cells is blank.
type Tape struct {
	First int
	Cells []rune
	Head  int
}

// At returns the symbol at a position.
func (t Tape) At(position int, blank rune) rune {
	if i := position - t.First; i >= 0 && i < len(t.Cells) {
		return t.Cells[i]
	}
	return blank
}

// Trim returns the tape without the blanks at its ends.
func (t Tape) Trim(blank rune) Tape {
	written := func(a rune) bool { return a != blank }
	i := slices.IndexFunc(t.Cells, written)
	if i < 0 {
		return Tape{First: t.Head, Head: t.Head}
	}
	j := len(t.Cells)
	for t.Cells[j-1] == blank {
		j--
	}
	return Tape{First: t.First + i, Cells: t.Cells[i:j], Head: t.Head}
}

// Result is a finished run.
type Result struct {
	Verdict Verdict
	Steps   int
	State   int
	Tapes   []Tape
	Visited int    // how many cells the heads were on, over all the tapes
	Loop    [2]int // when the verdict is Loops, the steps of the two equal configurations
}

// Output returns what is on the first tape between its first and its last symbol that is not blank.
func (r Result) Output(m *Machine) string { return string(r.Tapes[0].Trim(m.Blank).Cells) }

// tape holds symbols by their place in the alphabet; the blank is 0. mark is a copy of the cells at an
// earlier step, and diff counts the cells that have changed since.
type tape struct {
	cells, mark []uint8
	origin      int // the index of position 0
	head        int // an index of cells
	diff        int
	low, high   int // the first and last index that the head was on
}

// step writes a symbol, moves the head, and makes room when it leaves the cells.
func (t *tape) step(write uint8, move Move) {
	if old := t.cells[t.head]; old != write {
		t.cells[t.head] = write
		if old == t.mark[t.head] {
			t.diff++
		} else if write == t.mark[t.head] {
			t.diff--
		}
	}
	t.head += int(move)
	if t.head < 0 {
		n := len(t.cells)
		t.cells = slices.Concat(make([]uint8, n), t.cells)
		t.mark = slices.Concat(make([]uint8, n), t.mark)
		t.head, t.origin, t.low, t.high = t.head+n, t.origin+n, t.low+n, t.high+n
	} else if t.head == len(t.cells) {
		n := len(t.cells)
		t.cells = append(t.cells, make([]uint8, n)...)
		t.mark = append(t.mark, make([]uint8, n)...)
	}
	t.low, t.high = min(t.low, t.head), max(t.high, t.head)
}

// action is a rule with its symbols replaced by their places in the alphabet.
type action struct {
	to     int32
	write  []uint8
	moves  []Move
	exists bool
}

// program answers "what now?" for a state and the symbols under the heads. It looks a question up in the
// rules once and remembers the answer, in an array when the questions are few and in a map when they are not.
type program struct {
	m        *Machine
	alphabet []rune
	size     int // the number of symbols
	array    []*action
	table    map[int]*action
}

func newProgram(m *Machine) *program {
	p := &program{m: m, alphabet: m.Alphabet()}
	p.size = len(p.alphabet)
	questions := len(m.States)
	for range m.Tapes {
		questions *= p.size
		if questions > 1<<20 {
			p.table = map[int]*action{}
			return p
		}
	}
	p.array = make([]*action, questions)
	return p
}

func (p *program) next(state int, tapes []tape) *action {
	key := state
	for i := range tapes {
		key = key*p.size + int(tapes[i].cells[tapes[i].head])
	}
	if p.array != nil {
		if a := p.array[key]; a != nil {
			return a
		}
	} else if a := p.table[key]; a != nil {
		return a
	}
	a := &action{}
	read := make([]rune, len(tapes))
	for i := range tapes {
		read[i] = p.alphabet[tapes[i].cells[tapes[i].head]]
	}
	for _, r := range p.m.Rules {
		if r.From != state || !r.matches(read) {
			continue
		}
		*a = action{to: int32(r.To), moves: r.Moves, exists: true}
		for i, w := range r.Write {
			if w == Any {
				w = read[i]
			}
			a.write = append(a.write, uint8(slices.Index(p.alphabet, w)))
		}
		break
	}
	if p.array != nil {
		p.array[key] = a
	} else {
		p.table[key] = a
	}
	return a
}

// Config is a configuration: the state and the tapes after some steps.
type Config struct {
	Step  int
	State int
	Tapes []Tape
}

// Run starts the machine on a word, which is on the first tape with the head on its first symbol, and follows
// it for at most limit steps. see, when it is not nil, is called with each configuration, the first one
// included; it makes the run slower, since it copies the tapes.
//
// To find configurations that come back, the run keeps a copy of one configuration and, at each step, knows
// how many cells differ from it. The copy is renewed at the steps 1, 2, 4, 8, …, so that at some point it is
// inside the cycle, if there is one, and not older than its length.
func (m *Machine) Run(word []rune, limit int, see func(Config)) Result {
	p := newProgram(m)
	tapes := make([]tape, m.Tapes)
	for i := range tapes {
		tapes[i] = tape{cells: make([]uint8, 16), mark: make([]uint8, 16)}
	}
	if len(word) > 0 {
		tapes[0].cells = make([]uint8, len(word)+1)
		tapes[0].mark = make([]uint8, len(word)+1)
		for i, a := range word {
			tapes[0].cells[i] = uint8(slices.Index(p.alphabet, a))
		}
		copy(tapes[0].mark, tapes[0].cells)
	}
	// The word belongs to the tape even where the head never goes.
	snapshot := func() []Tape {
		out := make([]Tape, len(tapes))
		for i, t := range tapes {
			low, high := t.low, t.high
			for j, a := range t.cells {
				if a != 0 {
					low, high = min(low, j), max(high, j)
				}
			}
			cells := make([]rune, high-low+1)
			for j := range cells {
				cells[j] = p.alphabet[t.cells[low+j]]
			}
			out[i] = Tape{First: low - t.origin, Cells: cells, Head: t.head - t.origin}
		}
		return out
	}

	state, step := m.Start, 0
	markState, markStep, nextMark := state, 0, 1
	markHeads := make([]int, len(tapes)) // positions, not indices
	finish := func(v Verdict) Result {
		r := Result{Verdict: v, Steps: step, State: state, Tapes: snapshot()}
		for _, t := range tapes {
			r.Visited += t.high - t.low + 1
		}
		if v == Loops {
			r.Loop = [2]int{markStep, step}
		}
		return r
	}
	for {
		if see != nil {
			see(Config{step, state, snapshot()})
		}
		switch {
		case m.Accept[state]:
			return finish(Accepted)
		case m.Reject[state]:
			return finish(Rejected)
		case step > 0 && state == markState && same(tapes, markHeads):
			return finish(Loops)
		}
		if step == nextMark {
			markState, markStep, nextMark = state, step, 2*step
			for i := range tapes {
				copy(tapes[i].mark, tapes[i].cells)
				tapes[i].diff = 0
				markHeads[i] = tapes[i].head - tapes[i].origin
			}
		}
		a := p.next(state, tapes)
		if !a.exists {
			return finish(Rejected)
		}
		if step == limit {
			return finish(Unsettled)
		}
		for i := range tapes {
			tapes[i].step(a.write[i], a.moves[i])
		}
		state = int(a.to)
		step++
	}
}

// same reports whether the tapes are as they were at the mark, heads included.
func same(tapes []tape, heads []int) bool {
	for i := range tapes {
		if tapes[i].diff != 0 || tapes[i].head-tapes[i].origin != heads[i] {
			return false
		}
	}
	return true
}

// FormatTape writes the cells from one position to another, with the one under the head in brackets:
//
//	1 1[+]1 1
func FormatTape(t Tape, blank rune, from, to int) string {
	var b strings.Builder
	for p := from; p <= to+1; p++ {
		switch {
		case p == t.Head:
			b.WriteByte('[')
		case p-1 == t.Head:
			b.WriteByte(']')
		default:
			b.WriteByte(' ')
		}
		if p <= to {
			b.WriteRune(t.At(p, blank))
		}
	}
	return strings.TrimRight(b.String(), " ")
}
