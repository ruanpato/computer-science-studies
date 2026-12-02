package turing

import (
	"fmt"
	"slices"
	"strings"
)

// Encoding says which number each state and symbol of a machine has in its code.
type Encoding struct {
	States  []int  // by state: 1 is the start, 2 accepts, 3 rejects, and the others follow from 4 on
	Symbols []rune // the symbol number n is Symbols[n-1]; the blank is number 1
	Rules   int    // how many rules the code has, with each * written out for every symbol
}

func zeros(n int) string { return strings.Repeat("0", n) }

// Encode writes a machine with one tape as a word over 0 and 1. A rule that goes from state q on symbol a to
// state p, writes b and moves d is 0^q 1 0^a 1 0^p 1 0^b 1 0^d, with the numbers of [Encoding] and L = 1, R = 2
// and S = 3. Rules have 11 between them, and 111 ends the code.
func Encode(m *Machine) (string, *Encoding, error) {
	if m.Tapes != 1 {
		return "", nil, fmt.Errorf("the code is for machines with one tape, and this one has %d", m.Tapes)
	}
	if m.Halts(m.Start) {
		return "", nil, fmt.Errorf("the start state %s halts at once: the code needs a start state with a move", m.States[m.Start])
	}
	e := &Encoding{States: make([]int, len(m.States)), Symbols: m.Alphabet()}
	next := 4
	for q := range m.States {
		switch {
		case q == m.Start:
			e.States[q] = 1
		case m.Accept[q]:
			e.States[q] = 2
		case m.Reject[q]:
			e.States[q] = 3
		default:
			e.States[q] = next
			next++
		}
	}
	number := func(a rune) int { return slices.Index(e.Symbols, a) + 1 }
	var rules []string
	for q := range m.States {
		for _, a := range e.Symbols {
			for _, r := range m.Rules {
				if r.From != q || !r.matches([]rune{a}) {
					continue
				}
				b := r.Write[0]
				if b == Any {
					b = a
				}
				d := map[Move]int{Left: 1, Right: 2, Stay: 3}[r.Moves[0]]
				rules = append(rules, strings.Join([]string{
					zeros(e.States[q]), zeros(number(a)), zeros(e.States[r.To]), zeros(number(b)), zeros(d),
				}, "1"))
				break
			}
		}
	}
	e.Rules = len(rules)
	return strings.Join(rules, "11") + "111", e, nil
}

// Word writes a word of the machine in its code: the symbols with a 1 between them.
func (e *Encoding) Word(word []rune) string {
	parts := make([]string, len(word))
	for i, a := range word {
		parts[i] = zeros(slices.Index(e.Symbols, a) + 1)
	}
	return strings.Join(parts, "1")
}

// DecodeUniversal reads, from the tapes of the universal machine of examples/universal.tm, the configuration
// of the machine it was running: the number of the state, and the tape. Position 0 of that tape is the
// farthest cell to the left that the universal machine still has on its second tape.
func (e *Encoding) DecodeUniversal(tapes []Tape) (state int, tape Tape, err error) {
	if len(tapes) != 5 {
		return 0, Tape{}, fmt.Errorf("the universal machine has 5 tapes, not %d", len(tapes))
	}
	text := func(i int) string { return string(tapes[i].Trim('_').Cells) }
	symbol := func(code string) (rune, error) {
		if n := len(code); n == 0 || n > len(e.Symbols) || code != zeros(n) {
			return 0, fmt.Errorf("%q is not the code of a symbol", code)
		}
		return e.Symbols[len(code)-1], nil
	}
	// A stack is 1 0^a 1 0^b …, with the top at the end.
	stack := func(i int) ([]rune, error) {
		var out []rune
		if text(i) == "" {
			return nil, nil
		}
		for _, code := range strings.Split(text(i), "1")[1:] {
			a, err := symbol(code)
			if err != nil {
				return nil, err
			}
			out = append(out, a)
		}
		return out, nil
	}
	left, err := stack(1)
	if err != nil {
		return 0, Tape{}, err
	}
	right, err := stack(2)
	if err != nil {
		return 0, Tape{}, err
	}
	here, err := symbol(text(4))
	if err != nil {
		return 0, Tape{}, err
	}
	slices.Reverse(right)
	return len(text(3)), Tape{Cells: slices.Concat(left, []rune{here}, right), Head: len(left)}, nil
}
