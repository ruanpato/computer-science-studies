package cfg

import (
	"fmt"
	"slices"
	"strconv"
	"strings"
	"unicode"
)

// Mode is how a pushdown automaton accepts once it has read the whole word.
type Mode uint8

const (
	FinalState Mode = iota // in an accepting state, with anything on the stack
	EmptyStack             // with nothing on the stack, in any state
)

func (m Mode) String() string {
	if m == EmptyStack {
		return "empty-stack"
	}
	return "final-state"
}

// ParseMode reads final-state (or final) and empty-stack (or empty).
func ParseMode(s string) (Mode, error) {
	switch s {
	case "final-state", "final":
		return FinalState, nil
	case "empty-stack", "empty":
		return EmptyStack, nil
	}
	return 0, fmt.Errorf("%q is not a way of accepting: write final-state or empty-stack", s)
}

// Move is a transition: in state From, with Top on the top of the stack, read Input, go to To and put
// Push in the place of Top. The first symbol of Push ends on the top.
type Move struct {
	From  int
	Input Symbol // the zero Symbol reads nothing: an ε-move
	Top   string
	To    int
	Push  []string
}

// Epsilon reports whether the move reads nothing.
func (m Move) Epsilon() bool { return m.Input.Name == "" }

// PDA is a nondeterministic pushdown automaton.
type PDA struct {
	States []string
	Start  int
	Bottom string // the only symbol on the stack at the start
	Accept []bool
	Mode   Mode
	Moves  []Move
}

func (p *PDA) addState(name string) int {
	p.States = append(p.States, name)
	p.Accept = append(p.Accept, false)
	return len(p.States) - 1
}

// FormatMove writes a move as the text format does: state input top -> state push.
func (p *PDA) FormatMove(m Move) string {
	input, push := "ε", "ε"
	if !m.Epsilon() {
		input = m.Input.String()
	}
	if len(m.Push) > 0 {
		push = strings.Join(m.Push, " ")
	}
	return fmt.Sprintf("%s %s %s -> %s %s", p.States[m.From], input, m.Top, p.States[m.To], push)
}

// Terminals returns the symbols that the moves read, in the order they first appear.
func (p *PDA) Terminals() []Symbol {
	var out []Symbol
	for _, m := range p.Moves {
		if !m.Epsilon() && !slices.Contains(out, m.Input) {
			out = append(out, m.Input)
		}
	}
	return out
}

// StackSymbols returns the symbols of the stack: the bottom one, then in the order they first appear.
func (p *PDA) StackSymbols() []string {
	out := []string{p.Bottom}
	for _, m := range p.Moves {
		for _, x := range append([]string{m.Top}, m.Push...) {
			if !slices.Contains(out, x) {
				out = append(out, x)
			}
		}
	}
	return out
}

// Tokenize reads a word, as [Grammar.Tokenize] does.
func (p *PDA) Tokenize(text string) ([]Symbol, error) { return tokenize(p.Terminals(), text) }

// Choice returns two moves that can both be taken in one configuration, or false when there are none,
// which is what makes the automaton deterministic.
func (p *PDA) Choice() (Move, Move, bool) {
	for i, a := range p.Moves {
		for _, b := range p.Moves[i+1:] {
			if a.From == b.From && a.Top == b.Top && (a.Epsilon() || b.Epsilon() || a.Input == b.Input) {
				return a, b, true
			}
		}
	}
	return Move{}, Move{}, false
}

// PDAError is an error in the text of an automaton, at a line counted from 1.
type PDAError struct {
	Line int
	Msg  string
}

func (e *PDAError) Error() string { return fmt.Sprintf("line %d: %s", e.Line, e.Msg) }

// ParsePDA reads a pushdown automaton in a text format that follows the one of finite automata, with the
// terminals of a grammar file:
//
//	# as many a as b, the a first
//	mode    empty-stack      # or final-state, the default when there is an accept line
//	states  push pop         # optional: the order of the states
//	start   push
//	bottom  Z                # the symbol that is on the stack at the start
//	accept  done             # the accepting states, for final-state
//	push a Z -> push A       # state, input, top of the stack -> state, what replaces the top
//	push a A -> push A A     # the first symbol after the state ends on the top
//	push b A -> pop  ε
//	pop  b A -> pop  ε
//
// The input is a terminal as in a grammar file, quoted or by name, and ε (or eps) reads nothing. Each
// move takes one symbol from the stack; ε after the target state puts none back. A # that starts a field
// begins a comment.
func ParsePDA(text string) (*PDA, error) {
	p := &PDA{}
	index := map[string]int{}
	state := func(name string) int {
		if q, ok := index[name]; ok {
			return q
		}
		index[name] = p.addState(name)
		return index[name]
	}
	hasStart, hasMode, accepts := false, false, 0
	for n, line := range strings.Split(text, "\n") {
		fail := func(format string, args ...any) error { return &PDAError{n + 1, fmt.Sprintf(format, args...)} }
		fields, err := splitFields(line)
		if err != nil {
			return nil, fail("%v", err)
		}
		if len(fields) == 0 {
			continue
		}
		if i := slices.Index(fields, "->"); i >= 0 {
			if i != 3 || len(fields) < 5 {
				return nil, fail("a move is: state input top -> state push, as in: q a Z -> q A Z")
			}
			m := Move{From: state(fields[0]), Top: fields[2], To: state(fields[4])}
			switch input := fields[1]; {
			case input == "ε" || input == "eps":
			case input[0] == '"':
				name, err := strconv.Unquote(input)
				if err != nil || name == "" {
					return nil, fail("%s is not a literal", input)
				}
				m.Input = Symbol{Literal, name}
			default:
				m.Input = Symbol{Token, input}
			}
			push := fields[5:]
			if len(push) == 1 && (push[0] == "ε" || push[0] == "eps") {
				push = nil
			}
			for _, x := range append([]string{m.Top}, push...) {
				if x == "ε" || x == "eps" {
					return nil, fail("ε is no symbol of the stack: each move takes exactly one symbol, and ε alone puts none back")
				}
			}
			m.Push = slices.Clone(push)
			p.Moves = append(p.Moves, m)
			continue
		}
		args := fields[1:]
		one := len(args) == 1
		switch fields[0] {
		case "mode":
			if !one {
				return nil, fail("mode takes one word: final-state or empty-stack")
			}
			if p.Mode, err = ParseMode(args[0]); err != nil {
				return nil, fail("%v", err)
			}
			hasMode = true
		case "states":
			for _, name := range args {
				state(name)
			}
		case "start":
			if !one || hasStart {
				return nil, fail("an automaton has one start state, on one line")
			}
			p.Start, hasStart = state(args[0]), true
		case "bottom":
			if !one || p.Bottom != "" {
				return nil, fail("the stack starts with one symbol, on one bottom line")
			}
			p.Bottom = args[0]
		case "accept":
			for _, name := range args {
				p.Accept[state(name)] = true
				accepts++
			}
		default:
			return nil, fail("%q is not a keyword (mode, states, start, bottom, accept) nor a move like: q a Z -> q A Z", fields[0])
		}
	}
	switch {
	case !hasStart:
		return nil, &PDAError{1, "no start state: add a line like: start q"}
	case p.Bottom == "":
		return nil, &PDAError{1, "nothing on the stack at the start: add a line like: bottom Z"}
	case !hasMode && accepts == 0:
		p.Mode = EmptyStack
	case p.Mode == FinalState && accepts == 0:
		return nil, &PDAError{1, "no accepting state: add a line like: accept q, or write: mode empty-stack"}
	}
	return p, nil
}

// splitFields splits a line at blanks, keeps quoted literals whole, and stops at a comment.
func splitFields(line string) ([]string, error) {
	var fields []string
	for {
		line = strings.TrimLeftFunc(line, unicode.IsSpace)
		if line == "" || line[0] == '#' {
			return fields, nil
		}
		if line[0] == '"' {
			literal, err := strconv.QuotedPrefix(line)
			if err != nil {
				return nil, fmt.Errorf("this literal has no closing quote: %s", line)
			}
			fields = append(fields, literal)
			line = line[len(literal):]
			continue
		}
		end := strings.IndexFunc(line, unicode.IsSpace)
		if end < 0 {
			end = len(line)
		}
		fields = append(fields, line[:end])
		line = line[end:]
	}
}

// Format writes the automaton in the text format that [ParsePDA] reads.
func (p *PDA) Format() string {
	var b strings.Builder
	fmt.Fprintf(&b, "mode    %s\nstates  %s\nstart   %s\nbottom  %s\n", p.Mode, strings.Join(p.States, " "), p.States[p.Start], p.Bottom)
	if slices.Contains(p.Accept, true) {
		b.WriteString("accept ")
		for q, ok := range p.Accept {
			if ok {
				b.WriteString(" " + p.States[q])
			}
		}
		b.WriteByte('\n')
	}
	for _, m := range p.Moves {
		b.WriteString(p.FormatMove(m) + "\n")
	}
	return b.String()
}

// Dot writes the automaton for Graphviz. An edge "a, X / Y Z" reads a and puts Y Z in the place of X.
func (p *PDA) Dot() string {
	var b strings.Builder
	b.WriteString("digraph pda {\n  rankdir=LR;\n  node [shape=circle, fontname=\"monospace\"];\n  edge [fontname=\"monospace\"];\n")
	b.WriteString("  start [shape=point];\n")
	for q, name := range p.States {
		shape := ""
		if p.Accept[q] && p.Mode == FinalState {
			shape = ", shape=doublecircle"
		}
		fmt.Fprintf(&b, "  q%d [label=%s%s];\n", q, strconv.Quote(name), shape)
	}
	fmt.Fprintf(&b, "  start -> q%d [label=%s];\n", p.Start, strconv.Quote(p.Bottom))
	labels := map[[2]int][]string{}
	var order [][2]int
	for _, m := range p.Moves {
		edge := [2]int{m.From, m.To}
		if labels[edge] == nil {
			order = append(order, edge)
		}
		input, push := "ε", "ε"
		if !m.Epsilon() {
			input = m.Input.Name
		}
		if len(m.Push) > 0 {
			push = strings.Join(m.Push, " ")
		}
		labels[edge] = append(labels[edge], fmt.Sprintf("%s, %s / %s", input, m.Top, push))
	}
	for _, edge := range order {
		fmt.Fprintf(&b, "  q%d -> q%d [label=%s];\n", edge[0], edge[1], strconv.Quote(strings.Join(labels[edge], "\n")))
	}
	b.WriteString("}\n")
	return b.String()
}
