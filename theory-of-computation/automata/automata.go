package automata

import (
	"errors"
	"fmt"
	"slices"
	"strconv"
)

// Epsilon is the key of ε-moves in [NFA.Delta]. It is not a valid rune, so it never clashes with a symbol.
const Epsilon rune = -1

// NoTag marks a state without a tag.
const NoTag = -1

// Kind is one of the three models of finite automata.
type Kind int

const (
	// KindDFA is a deterministic automaton: at most one move per state and symbol, and no ε-moves.
	KindDFA Kind = iota
	// KindNFA is a nondeterministic automaton without ε-moves.
	KindNFA
	// KindENFA is a nondeterministic automaton with ε-moves.
	KindENFA
)

// String returns the name of the kind as the text format writes it: dfa, nfa or enfa.
func (k Kind) String() string {
	switch k {
	case KindDFA:
		return "dfa"
	case KindNFA:
		return "nfa"
	case KindENFA:
		return "enfa"
	}
	return "Kind(" + strconv.Itoa(int(k)) + ")"
}

// ParseKind reads the name of a kind: dfa, nfa or enfa.
func ParseKind(s string) (Kind, error) {
	switch s {
	case "dfa":
		return KindDFA, nil
	case "nfa":
		return KindNFA, nil
	case "enfa", "ε-nfa", "epsilon-nfa":
		return KindENFA, nil
	}
	return 0, fmt.Errorf("unknown kind %q: use dfa, nfa or enfa", s)
}

// NFA is a nondeterministic finite automaton with ε-moves. States are the integers 0 to NumStates()-1.
// Build one with [NewNFA], [NFA.AddState] and [NFA.AddTransition]; the fields are exported so that
// other packages can read them.
type NFA struct {
	Alphabet []rune           // the input symbols, sorted and without duplicates
	Names    []string         // the name of each state
	Start    int              // the initial state
	Accept   []bool           // whether each state accepts
	Tags     []int            // the tag of each state, or NoTag
	Delta    []map[rune][]int // Delta[q][a] lists the targets of q on a, sorted; a may be Epsilon
}

// NewNFA returns an NFA with no states over the given alphabet.
func NewNFA(alphabet []rune) *NFA {
	return &NFA{Alphabet: normalizeAlphabet(alphabet)}
}

// NumStates returns the number of states.
func (n *NFA) NumStates() int { return len(n.Names) }

// AddState adds a state and returns its number. An empty name becomes "q" followed by the number.
func (n *NFA) AddState(name string, accept bool) int {
	q := len(n.Names)
	if name == "" {
		name = "q" + strconv.Itoa(q)
	}
	n.Names = append(n.Names, name)
	n.Accept = append(n.Accept, accept)
	n.Tags = append(n.Tags, NoTag)
	n.Delta = append(n.Delta, map[rune][]int{})
	return q
}

// AddTransition adds the move from --sym--> to. sym may be Epsilon; any other symbol joins the alphabet.
func (n *NFA) AddTransition(from int, sym rune, to int) {
	if sym != Epsilon {
		n.Alphabet = addSymbol(n.Alphabet, sym)
	}
	targets := n.Delta[from][sym]
	i, found := slices.BinarySearch(targets, to)
	if !found {
		n.Delta[from][sym] = slices.Insert(targets, i, to)
	}
}

// Kind returns the most specific model the automaton fits: a DFA when every state has at most one
// move per symbol and no ε-moves, an NFA when it has no ε-moves, and an ε-NFA otherwise.
func (n *NFA) Kind() Kind {
	kind := KindDFA
	for _, moves := range n.Delta {
		for sym, targets := range moves {
			if sym == Epsilon && len(targets) > 0 {
				return KindENFA
			}
			if len(targets) > 1 {
				kind = KindNFA
			}
		}
	}
	return kind
}

// Clone returns a deep copy.
func (n *NFA) Clone() *NFA {
	c := &NFA{
		Alphabet: slices.Clone(n.Alphabet),
		Names:    slices.Clone(n.Names),
		Start:    n.Start,
		Accept:   slices.Clone(n.Accept),
		Tags:     slices.Clone(n.Tags),
		Delta:    make([]map[rune][]int, len(n.Delta)),
	}
	for q, moves := range n.Delta {
		c.Delta[q] = make(map[rune][]int, len(moves))
		for sym, targets := range moves {
			c.Delta[q][sym] = slices.Clone(targets)
		}
	}
	return c
}

// SetTag gives every accepting state the tag t and returns n.
func (n *NFA) SetTag(t int) *NFA {
	for q := range n.Accept {
		if n.Accept[q] {
			n.Tags[q] = t
		} else {
			n.Tags[q] = NoTag
		}
	}
	return n
}

// ToDFA returns the automaton as a DFA, or an error when it is not deterministic.
func (n *NFA) ToDFA() (*DFA, error) {
	if k := n.Kind(); k != KindDFA {
		return nil, fmt.Errorf("the automaton is an %s, not a dfa: determinise it first", k)
	}
	d := NewDFA(n.Alphabet)
	for q := range n.Names {
		d.AddState(n.Names[q], n.Accept[q])
		d.Tags[q] = n.Tags[q]
	}
	d.Start = n.Start
	for q, moves := range n.Delta {
		for sym, targets := range moves {
			if len(targets) == 1 {
				d.Delta[q][sym] = targets[0]
			}
		}
	}
	return d, nil
}

// validate checks the invariants that the algorithms rely on.
func (n *NFA) validate() error {
	count := len(n.Names)
	if len(n.Accept) != count || len(n.Tags) != count || len(n.Delta) != count {
		return errors.New("the slices of the automaton have different lengths")
	}
	if count == 0 {
		return errors.New("the automaton has no states")
	}
	if n.Start < 0 || n.Start >= count {
		return fmt.Errorf("the start state %d does not exist", n.Start)
	}
	return nil
}

// DFA is a deterministic finite automaton whose transition function may be partial: a missing move
// leads to an implicit dead state that rejects every word.
type DFA struct {
	Alphabet []rune         // the input symbols, sorted and without duplicates
	Names    []string       // the name of each state
	Start    int            // the initial state
	Accept   []bool         // whether each state accepts
	Tags     []int          // the tag of each state, or NoTag
	Delta    []map[rune]int // Delta[q][a] is the target of q on a, when there is one
}

// NewDFA returns a DFA with no states over the given alphabet.
func NewDFA(alphabet []rune) *DFA {
	return &DFA{Alphabet: normalizeAlphabet(alphabet)}
}

// NumStates returns the number of states.
func (d *DFA) NumStates() int { return len(d.Names) }

// AddState adds a state and returns its number. An empty name becomes "q" followed by the number.
func (d *DFA) AddState(name string, accept bool) int {
	q := len(d.Names)
	if name == "" {
		name = "q" + strconv.Itoa(q)
	}
	d.Names = append(d.Names, name)
	d.Accept = append(d.Accept, accept)
	d.Tags = append(d.Tags, NoTag)
	d.Delta = append(d.Delta, map[rune]int{})
	return q
}

// SetTransition sets the move from --sym--> to; sym joins the alphabet.
func (d *DFA) SetTransition(from int, sym rune, to int) {
	d.Alphabet = addSymbol(d.Alphabet, sym)
	d.Delta[from][sym] = to
}

// Step returns the target of q on sym and whether there is one.
func (d *DFA) Step(q int, sym rune) (int, bool) {
	t, ok := d.Delta[q][sym]
	return t, ok
}

// IsComplete reports whether every state has a move on every symbol of the alphabet.
func (d *DFA) IsComplete() bool {
	for _, moves := range d.Delta {
		for _, sym := range d.Alphabet {
			if _, ok := moves[sym]; !ok {
				return false
			}
		}
	}
	return true
}

// Complete returns a copy whose transition function is total over the alphabet. Missing moves go to a
// new non-accepting state named "dead", which loops on every symbol; a complete DFA is returned as a copy.
func (d *DFA) Complete() *DFA {
	return d.CompleteOver(d.Alphabet)
}

// CompleteOver returns a copy that is complete over the union of its alphabet and the given one.
func (d *DFA) CompleteOver(alphabet []rune) *DFA {
	c := d.Clone()
	c.Alphabet = mergeAlphabets(c.Alphabet, alphabet)
	if c.IsComplete() {
		return c
	}
	dead := c.AddState(c.freshName("dead"), false)
	for q := range c.Delta {
		for _, sym := range c.Alphabet {
			if _, ok := c.Delta[q][sym]; !ok {
				c.Delta[q][sym] = dead
			}
		}
	}
	return c
}

// Clone returns a deep copy.
func (d *DFA) Clone() *DFA {
	c := &DFA{
		Alphabet: slices.Clone(d.Alphabet),
		Names:    slices.Clone(d.Names),
		Start:    d.Start,
		Accept:   slices.Clone(d.Accept),
		Tags:     slices.Clone(d.Tags),
		Delta:    make([]map[rune]int, len(d.Delta)),
	}
	for q, moves := range d.Delta {
		c.Delta[q] = make(map[rune]int, len(moves))
		for sym, t := range moves {
			c.Delta[q][sym] = t
		}
	}
	return c
}

// ToNFA returns the same automaton as an NFA.
func (d *DFA) ToNFA() *NFA {
	n := NewNFA(d.Alphabet)
	for q := range d.Names {
		n.AddState(d.Names[q], d.Accept[q])
		n.Tags[q] = d.Tags[q]
	}
	n.Start = d.Start
	for q, moves := range d.Delta {
		for sym, t := range moves {
			n.Delta[q][sym] = []int{t}
		}
	}
	return n
}

// Rename names the states with prefix followed by their number, for example q0, q1, q2.
func (d *DFA) Rename(prefix string) *DFA {
	for q := range d.Names {
		d.Names[q] = prefix + strconv.Itoa(q)
	}
	return d
}

func (d *DFA) freshName(base string) string {
	name := base
	for i := 1; slices.Contains(d.Names, name); i++ {
		name = base + strconv.Itoa(i)
	}
	return name
}

func normalizeAlphabet(alphabet []rune) []rune {
	out := slices.Clone(alphabet)
	out = slices.DeleteFunc(out, func(r rune) bool { return r == Epsilon })
	slices.Sort(out)
	return slices.Compact(out)
}

func addSymbol(alphabet []rune, sym rune) []rune {
	i, found := slices.BinarySearch(alphabet, sym)
	if found {
		return alphabet
	}
	return slices.Insert(alphabet, i, sym)
}

func mergeAlphabets(a, b []rune) []rune {
	return normalizeAlphabet(append(slices.Clone(a), b...))
}
