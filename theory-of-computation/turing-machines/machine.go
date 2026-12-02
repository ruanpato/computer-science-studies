package turing

import (
	"fmt"
	"slices"
	"strconv"
	"strings"
	"unicode/utf8"
)

// Any, in what a rule reads, matches every symbol; in what it writes, it leaves the symbol as it is.
const Any rune = -1

// Move is what a head does after writing.
type Move int8

const (
	Left  Move = -1
	Stay  Move = 0
	Right Move = 1
)

func (m Move) String() string { return [...]string{"L", "S", "R"}[m+1] }

// Rule is a line of the transition function: in state From, with Read under the heads, write Write, move the
// heads and go to To. Read, Write and Moves have one element per tape.
type Rule struct {
	From  int
	Read  []rune
	To    int
	Write []rune
	Moves []Move
}

func (r Rule) matches(read []rune) bool {
	for i, a := range r.Read {
		if a != Any && a != read[i] {
			return false
		}
	}
	return true
}

// Machine is a deterministic Turing machine. When several rules match, the first one is taken; when none
// does, the machine halts and rejects.
type Machine struct {
	Tapes  int
	Blank  rune
	Input  []rune // the alphabet of the words
	States []string
	Start  int
	Accept []bool // by state
	Reject []bool
	Rules  []Rule
}

// Halts reports whether the machine stops in a state.
func (m *Machine) Halts(state int) bool { return m.Accept[state] || m.Reject[state] }

// Alphabet returns the symbols that can be on a tape: the blank, the input alphabet, and the others in the
// order in which the rules name them.
func (m *Machine) Alphabet() []rune {
	out := []rune{m.Blank}
	add := func(a rune) {
		if a != Any && !slices.Contains(out, a) {
			out = append(out, a)
		}
	}
	for _, a := range m.Input {
		add(a)
	}
	for _, r := range m.Rules {
		for i := range m.Tapes {
			add(r.Read[i])
			add(r.Write[i])
		}
	}
	return out
}

// Word reads a word: each character is a symbol of the input alphabet.
func (m *Machine) Word(text string) ([]rune, error) {
	word := []rune(text)
	for _, a := range word {
		if !slices.Contains(m.Input, a) {
			return nil, fmt.Errorf("%q is not in the alphabet of the machine: %s", a, string(m.Input))
		}
	}
	return word, nil
}

// ParseError is an error in the text of a machine, at a line counted from 1.
type ParseError struct {
	Line int
	Msg  string
}

func (e *ParseError) Error() string { return fmt.Sprintf("line %d: %s", e.Line, e.Msg) }

// Parse reads a machine in a text format that follows the one of the finite automata of the area:
//
//	# add one to a number in unary
//	alphabet  1            # the symbols of the words
//	blank     _            # optional: the blank, _ when there is no such line
//	tapes     1            # optional: how many tapes
//	states    find done    # optional: the order of the states
//	start     find
//	accept    done         # the machine stops in these states and accepts
//	reject    no           # optional: it stops in these and rejects
//	find 1 -> find 1 R     # state, symbol read -> state, symbol written, move: L, R or S (stay)
//	find _ -> done 1 S
//
// With k tapes, a rule has k symbols read, k written and k moves, in the order of the tapes. The symbol *
// matches anything when it is read and leaves what is there when it is written; the first rule that matches
// is taken. A symbol is one character; \* is the star itself and \# the hash. A # that starts a field begins a
// comment. A state and symbols without a rule make the machine stop and reject.
func Parse(text string) (*Machine, error) {
	m := &Machine{Tapes: 1, Blank: '_', Start: -1}
	index := map[string]int{}
	state := func(name string) int {
		if q, ok := index[name]; ok {
			return q
		}
		index[name] = len(m.States)
		m.States = append(m.States, name)
		m.Accept = append(m.Accept, false)
		m.Reject = append(m.Reject, false)
		return index[name]
	}
	hasAlphabet, hasTapes := false, false
	var lines []int // the line of each rule
	for n, line := range strings.Split(text, "\n") {
		fail := func(format string, args ...any) error { return &ParseError{n + 1, fmt.Sprintf(format, args...)} }
		fields := strings.Fields(line)
		if i := slices.IndexFunc(fields, func(f string) bool { return f[0] == '#' }); i >= 0 {
			fields = fields[:i]
		}
		if len(fields) == 0 {
			continue
		}
		if slices.Contains(fields, "->") {
			if len(fields) != 3+3*m.Tapes || fields[1+m.Tapes] != "->" {
				if m.Tapes == 1 {
					return nil, fail("a rule is: state read -> state write move, as in: q0 a -> q1 x R")
				}
				return nil, fail("with %d tapes, a rule is: state, %d symbols read, ->, state, %d symbols written and %d moves", m.Tapes, m.Tapes, m.Tapes, m.Tapes)
			}
			r := Rule{From: state(fields[0]), To: state(fields[2+m.Tapes])}
			for i := range m.Tapes {
				read, err := parseSymbol(fields[1+i])
				if err != nil {
					return nil, fail("%v", err)
				}
				write, err := parseSymbol(fields[3+m.Tapes+i])
				if err != nil {
					return nil, fail("%v", err)
				}
				move, ok := map[string]Move{"L": Left, "R": Right, "S": Stay}[fields[3+2*m.Tapes+i]]
				if !ok {
					return nil, fail("%q is not a move: write L, R or S", fields[3+2*m.Tapes+i])
				}
				r.Read, r.Write, r.Moves = append(r.Read, read), append(r.Write, write), append(r.Moves, move)
			}
			for i, other := range m.Rules {
				if other.From == r.From && slices.Equal(other.Read, r.Read) {
					return nil, fail("line %d already says what to do there, and a machine has one move at a time", lines[i])
				}
			}
			m.Rules = append(m.Rules, r)
			lines = append(lines, n+1)
			continue
		}
		args := fields[1:]
		switch fields[0] {
		case "alphabet":
			hasAlphabet = true
			for _, f := range args {
				a, err := parseSymbol(f)
				if err != nil || a == Any {
					return nil, fail("%q is not a symbol of a word: a symbol is one character, \\* the star and \\# the hash", f)
				}
				if !slices.Contains(m.Input, a) {
					m.Input = append(m.Input, a)
				}
			}
		case "blank":
			if len(args) != 1 {
				return nil, fail("blank takes one symbol")
			}
			a, err := parseSymbol(args[0])
			if err != nil || a == Any {
				return nil, fail("%q cannot be the blank: a symbol is one character", args[0])
			}
			m.Blank = a
		case "tapes":
			k := 0
			if len(args) == 1 {
				k, _ = strconv.Atoi(args[0])
			}
			if k < 1 || k > 9 {
				return nil, fail("tapes takes a number from 1 to 9")
			}
			if hasTapes || len(m.Rules) > 0 {
				return nil, fail("the tapes line comes once, before the rules")
			}
			m.Tapes, hasTapes = k, true
		case "states":
			for _, name := range args {
				state(name)
			}
		case "start":
			if len(args) != 1 || m.Start >= 0 {
				return nil, fail("a machine has one start state, on one line")
			}
			m.Start = state(args[0])
		case "accept", "reject":
			for _, name := range args {
				if fields[0] == "accept" {
					m.Accept[state(name)] = true
				} else {
					m.Reject[state(name)] = true
				}
			}
		default:
			return nil, fail("%q is not a keyword (alphabet, blank, tapes, states, start, accept, reject) nor a rule like: q0 a -> q1 x R", fields[0])
		}
	}
	switch {
	case m.Start < 0:
		return nil, &ParseError{1, "no start state: add a line like: start q0"}
	case !hasAlphabet:
		return nil, &ParseError{1, "no alphabet: add a line with the symbols of the words, like: alphabet a b"}
	case !slices.Contains(m.Accept, true):
		return nil, &ParseError{1, "no accepting state: add a line like: accept yes"}
	case slices.Contains(m.Input, m.Blank):
		return nil, &ParseError{1, fmt.Sprintf("%c is the blank, and cannot be in the alphabet of the words", m.Blank)}
	}
	for q, name := range m.States {
		if m.Accept[q] && m.Reject[q] {
			return nil, &ParseError{1, fmt.Sprintf("state %s both accepts and rejects", name)}
		}
	}
	for i, r := range m.Rules {
		if m.Halts(r.From) {
			return nil, &ParseError{lines[i], fmt.Sprintf("the machine stops in state %s, which can have no rule", m.States[r.From])}
		}
	}
	if n := len(m.Alphabet()); n > 255 {
		return nil, &ParseError{1, fmt.Sprintf("%d symbols are too many: a tape has 255 at most", n)}
	}
	return m, nil
}

func parseSymbol(f string) (rune, error) {
	switch f {
	case "*":
		return Any, nil
	case `\*`:
		return '*', nil
	case `\#`:
		return '#', nil
	}
	if utf8.RuneCountInString(f) != 1 {
		return 0, fmt.Errorf("%q is not a symbol: a symbol is one character, * for any, \\* for the star or \\# for the hash", f)
	}
	a, _ := utf8.DecodeRuneInString(f)
	return a, nil
}

func formatSymbols(symbols []rune) string {
	out := make([]string, len(symbols))
	for i, a := range symbols {
		switch a {
		case Any:
			out[i] = "*"
		case '*':
			out[i] = `\*`
		case '#':
			out[i] = `\#`
		default:
			out[i] = string(a)
		}
	}
	return strings.Join(out, " ")
}

// FormatRule writes a rule as the text format does.
func (m *Machine) FormatRule(r Rule) string {
	moves := make([]string, len(r.Moves))
	for i, d := range r.Moves {
		moves[i] = d.String()
	}
	return fmt.Sprintf("%s %s -> %s %s %s", m.States[r.From], formatSymbols(r.Read), m.States[r.To], formatSymbols(r.Write), strings.Join(moves, " "))
}

// Format writes the machine in the text format that [Parse] reads.
func (m *Machine) Format() string {
	var b strings.Builder
	fmt.Fprintf(&b, "alphabet  %s\nblank     %s\ntapes     %d\n", formatSymbols(m.Input), formatSymbols([]rune{m.Blank}), m.Tapes)
	fmt.Fprintf(&b, "states    %s\nstart     %s\n", strings.Join(m.States, " "), m.States[m.Start])
	for _, halting := range []struct {
		name string
		set  []bool
	}{{"accept", m.Accept}, {"reject", m.Reject}} {
		if slices.Contains(halting.set, true) {
			fmt.Fprintf(&b, "%-9s", halting.name)
			for q, in := range halting.set {
				if in {
					b.WriteString(" " + m.States[q])
				}
			}
			b.WriteByte('\n')
		}
	}
	for _, r := range m.Rules {
		b.WriteString(m.FormatRule(r) + "\n")
	}
	return b.String()
}

// Dot writes the machine for Graphviz. An edge "a → x R" reads a, writes x and moves right; with more tapes,
// commas separate them.
func (m *Machine) Dot() string {
	var b strings.Builder
	b.WriteString("digraph tm {\n  rankdir=LR;\n  node [shape=circle, fontname=\"monospace\"];\n  edge [fontname=\"monospace\"];\n  start [shape=point];\n")
	for q, name := range m.States {
		shape := ""
		switch {
		case m.Accept[q]:
			shape = ", shape=doublecircle"
		case m.Reject[q]:
			shape = ", shape=doublecircle, style=dashed"
		}
		fmt.Fprintf(&b, "  q%d [label=%s%s];\n", q, strconv.Quote(name), shape)
	}
	fmt.Fprintf(&b, "  start -> q%d;\n", m.Start)
	labels := map[[2]int][]string{}
	var order [][2]int
	list := func(symbols []rune) string { return strings.ReplaceAll(formatSymbols(symbols), " ", ",") }
	for _, r := range m.Rules {
		edge := [2]int{r.From, r.To}
		if labels[edge] == nil {
			order = append(order, edge)
		}
		moves := make([]string, len(r.Moves))
		for i, d := range r.Moves {
			moves[i] = d.String()
		}
		labels[edge] = append(labels[edge], fmt.Sprintf("%s → %s %s", list(r.Read), list(r.Write), strings.Join(moves, ",")))
	}
	for _, edge := range order {
		fmt.Fprintf(&b, "  q%d -> q%d [label=%s];\n", edge[0], edge[1], strconv.Quote(strings.Join(labels[edge], "\n")))
	}
	b.WriteString("}\n")
	return b.String()
}
