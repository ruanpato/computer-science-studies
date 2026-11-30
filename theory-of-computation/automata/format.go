package automata

import (
	"bufio"
	"fmt"
	"slices"
	"strconv"
	"strings"
	"unicode/utf8"
)

// ParseError is an error in the text format, on a line counted from 1.
type ParseError struct {
	Line int
	Msg  string
}

func (e *ParseError) Error() string { return fmt.Sprintf("line %d: %s", e.Line, e.Msg) }

// Parse reads an automaton in the text format:
//
//	# The turnstile of the Parque das Capivaras: c is a coin, p a push.
//	kind      dfa          # optional: dfa, nfa or enfa; the automaton must fit it
//	alphabet  c p          # optional: the symbols, also those no move uses
//	states    locked open  # optional: the order of the states
//	start     locked
//	accept    open
//	tag       open 0       # optional: the tag of an accepting state
//	locked c -> open
//	open   p -> locked
//
// A move line names the source state, one symbol and, after ->, one or more target states. The symbol
// ε (or eps) is an ε-move. A symbol is one character; \s is a space, \t a tab, \n a newline, \# a hash,
// \\ a backslash and \ε the letter ε itself. Names are any run of characters without spaces. A # that
// starts a field begins a comment. States are numbered in the order of the states line, or else in the
// order they first appear.
//
// Parse returns the automaton and the kind the file declares, or the kind of the automaton when the file
// declares none.
func Parse(text string) (*NFA, Kind, error) {
	n := NewNFA(nil)
	index := map[string]int{}
	state := func(name string) int {
		if q, ok := index[name]; ok {
			return q
		}
		q := n.AddState(name, false)
		index[name] = q
		return q
	}
	var alphabet []rune
	hasAlphabet, hasStart, hasKind := false, false, false
	var kind Kind
	type move struct {
		line     int
		from     int
		sym      rune
		targets  []int
		original string
	}
	var moves []move

	scanner := bufio.NewScanner(strings.NewReader(text))
	for line := 1; scanner.Scan(); line++ {
		fields := strings.Fields(scanner.Text())
		if i := slices.IndexFunc(fields, func(f string) bool { return strings.HasPrefix(f, "#") }); i >= 0 {
			fields = fields[:i]
		}
		if len(fields) == 0 {
			continue
		}
		fail := func(format string, args ...any) error {
			return &ParseError{Line: line, Msg: fmt.Sprintf(format, args...)}
		}
		if len(fields) >= 3 && fields[2] == "->" {
			if len(fields) == 3 {
				return nil, 0, fail("the move has no target state after ->")
			}
			sym, err := parseSymbol(fields[1])
			if err != nil {
				return nil, 0, fail("%v", err)
			}
			m := move{line: line, from: state(fields[0]), sym: sym, original: fields[1]}
			for _, name := range fields[3:] {
				m.targets = append(m.targets, state(name))
			}
			moves = append(moves, m)
			continue
		}
		args := fields[1:]
		switch fields[0] {
		case "kind":
			if len(args) != 1 {
				return nil, 0, fail("kind takes one word: dfa, nfa or enfa")
			}
			k, err := ParseKind(args[0])
			if err != nil {
				return nil, 0, fail("%v", err)
			}
			kind, hasKind = k, true
		case "alphabet":
			hasAlphabet = true
			for _, f := range args {
				sym, err := parseSymbol(f)
				if err != nil {
					return nil, 0, fail("%v", err)
				}
				if sym == Epsilon {
					return nil, 0, fail("ε is the empty word, not a symbol: write \\ε for the letter ε")
				}
				alphabet = append(alphabet, sym)
			}
		case "states":
			if n.NumStates() > 0 {
				return nil, 0, fail("the states line must come before any other line that names a state")
			}
			for _, name := range args {
				if _, ok := index[name]; ok {
					return nil, 0, fail("state %s is listed twice", name)
				}
				state(name)
			}
		case "start":
			if len(args) != 1 {
				return nil, 0, fail("start takes one state")
			}
			if hasStart {
				return nil, 0, fail("there is already a start state: an automaton has one")
			}
			n.Start, hasStart = state(args[0]), true
		case "accept":
			for _, name := range args {
				n.Accept[state(name)] = true
			}
		case "tag":
			if len(args) != 2 {
				return nil, 0, fail("tag takes a state and a number, as in: tag q3 0")
			}
			t, err := strconv.Atoi(args[1])
			if err != nil || t < 0 {
				return nil, 0, fail("the tag %q is not a number from 0 up", args[1])
			}
			n.Tags[state(args[0])] = t
		default:
			return nil, 0, fail("%q is not a keyword (kind, alphabet, states, start, accept, tag) nor a move like: q0 a -> q1", fields[0])
		}
	}
	if err := scanner.Err(); err != nil {
		return nil, 0, err
	}
	if !hasStart {
		return nil, 0, &ParseError{Line: 1, Msg: "no start state: add a line like: start q0"}
	}

	n.Alphabet = normalizeAlphabet(alphabet)
	for _, m := range moves {
		if hasAlphabet && m.sym != Epsilon {
			if _, found := slices.BinarySearch(n.Alphabet, m.sym); !found {
				return nil, 0, &ParseError{Line: m.line, Msg: fmt.Sprintf("symbol %s is not in the alphabet", m.original)}
			}
		}
		for _, t := range m.targets {
			n.AddTransition(m.from, m.sym, t)
		}
	}
	for q := range n.Tags {
		if n.Tags[q] != NoTag && !n.Accept[q] {
			return nil, 0, &ParseError{Line: 1, Msg: fmt.Sprintf("state %s has a tag but does not accept", n.Names[q])}
		}
	}
	actual := n.Kind()
	if !hasKind {
		return n, actual, nil
	}
	if actual > kind {
		return nil, 0, &ParseError{Line: 1, Msg: fmt.Sprintf("the file says %s, but the automaton is an %s: %s", kind, actual, kindHint(kind))}
	}
	return n, kind, nil
}

func kindHint(declared Kind) string {
	if declared == KindDFA {
		return "a dfa has at most one move per state and symbol, and no ε-moves"
	}
	return "an nfa has no ε-moves; declare it enfa"
}

func parseSymbol(f string) (rune, error) {
	switch f {
	case "ε", "eps":
		return Epsilon, nil
	case `\s`:
		return ' ', nil
	case `\t`:
		return '\t', nil
	case `\n`:
		return '\n', nil
	case `\\`:
		return '\\', nil
	case `\#`:
		return '#', nil
	case `\ε`:
		return 'ε', nil
	}
	if utf8.RuneCountInString(f) != 1 || f == `\` {
		return 0, fmt.Errorf("%q is not a symbol: a symbol is one character, or one of ε \\s \\t \\n \\# \\\\ \\ε", f)
	}
	r, _ := utf8.DecodeRuneInString(f)
	return r, nil
}

// FormatSymbol writes a symbol as the text format reads it.
func FormatSymbol(r rune) string {
	switch r {
	case Epsilon:
		return "ε"
	case ' ':
		return `\s`
	case '\t':
		return `\t`
	case '\n':
		return `\n`
	case '\\':
		return `\\`
	case '#':
		return `\#`
	case 'ε':
		return `\ε`
	}
	return string(r)
}

// Format writes the automaton in the text format that [Parse] reads, with every line present. The
// kind line gives the most specific kind the automaton fits.
func (n *NFA) Format() string {
	var b strings.Builder
	fmt.Fprintf(&b, "kind     %s\n", n.Kind())
	b.WriteString("alphabet")
	for _, sym := range n.Alphabet {
		b.WriteString(" " + FormatSymbol(sym))
	}
	b.WriteString("\nstates  ")
	for _, name := range n.Names {
		b.WriteString(" " + name)
	}
	fmt.Fprintf(&b, "\nstart    %s\naccept  ", n.Names[n.Start])
	for q, acc := range n.Accept {
		if acc {
			b.WriteString(" " + n.Names[q])
		}
	}
	b.WriteByte('\n')
	for q, t := range n.Tags {
		if t != NoTag {
			fmt.Fprintf(&b, "tag      %s %d\n", n.Names[q], t)
		}
	}
	width := 0
	for _, name := range n.Names {
		width = max(width, utf8.RuneCountInString(name))
	}
	symbols := append([]rune{Epsilon}, n.Alphabet...)
	for q, moves := range n.Delta {
		for _, sym := range symbols {
			targets := moves[sym]
			if len(targets) == 0 {
				continue
			}
			names := make([]string, len(targets))
			for i, t := range targets {
				names[i] = n.Names[t]
			}
			pad := strings.Repeat(" ", width-utf8.RuneCountInString(n.Names[q]))
			fmt.Fprintf(&b, "%s%s %s -> %s\n", n.Names[q], pad, FormatSymbol(sym), strings.Join(names, " "))
		}
	}
	return b.String()
}

// Format writes the automaton in the text format that [Parse] reads.
func (d *DFA) Format() string { return d.ToNFA().Format() }
