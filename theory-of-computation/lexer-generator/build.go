package lexgen

import (
	"fmt"
	"slices"
	"strconv"
	"strings"

	"github.com/ruanpato/computer-science-studies/theory-of-computation/automata"
)

// Other is the symbol that stands for every character no rule names. The scanner reads any character
// outside the alphabet of the lexer as Other, so . and negated classes such as [^\n] match all of
// Unicode while the automata keep a small alphabet. It is the last code point, U+10FFFF, which is not
// a character.
const Other rune = 0x10FFFF

// Lexer is a compiled specification: the automata built from its rules and the table the scanner
// runs on.
type Lexer struct {
	Spec     *Spec
	Alphabet []rune        // the printable ASCII characters, tab, newline, carriage return, the symbols of the rules, and Other
	NFA      *automata.NFA // the union of the ε-NFAs of the rules; an accepting state is tagged with its rule
	DFA      *automata.DFA // the subset construction of NFA
	Min      *automata.DFA // the minimal DFA, whose states the table numbers
	Table    *Table        // the transition table over symbol classes
	Warnings []*SpecError  // rules that never win and definitions never used
	rules    []*automata.NFA
}

// Table is the minimal DFA as the scanner reads it: characters are grouped into classes that every
// state treats alike, so a row has one column per class rather than one per character.
type Table struct {
	Start   int
	Accept  []int   // the rule each state accepts, or -1
	Next    [][]int // Next[state][class] is the next state, or -1 when the scanner is stuck
	ASCII   [128]int
	Ranges  []ClassRange // the characters of the alphabet from U+0080 up, in order
	Other   int          // the class of every character not in the alphabet
	Classes [][]rune     // the characters of each class; Other stands for the rest of Unicode
}

// ClassRange gives the class of the characters from Lo to Hi.
type ClassRange struct {
	Lo, Hi rune
	Class  int
}

// Class returns the class of a character.
func (t *Table) Class(r rune) int {
	if r >= 0 && r < 128 {
		return t.ASCII[r]
	}
	lo, hi := 0, len(t.Ranges)
	for lo < hi {
		mid := (lo + hi) / 2
		switch g := t.Ranges[mid]; {
		case r < g.Lo:
			hi = mid
		case r > g.Hi:
			lo = mid + 1
		default:
			return g.Class
		}
	}
	return t.Other
}

// Compile builds the lexer of a specification: an ε-NFA for each rule by Thompson's construction, their
// union with each accepting state tagged with the number of its rule, the subset construction, and the
// minimal DFA. A DFA state that accepts for several rules takes the smallest tag, the rule written
// first, and minimisation never merges states of different rules.
//
// A rule that matches the empty word is an error, since the scanner would loop on it. A rule that never
// wins, because earlier rules match every word it matches, and a definition never used are warnings.
func Compile(spec *Spec) (*Lexer, error) {
	l := &Lexer{Spec: spec}
	var symbols []rune
	for _, r := range spec.Rules {
		symbols = append(symbols, r.Regex.Symbols()...)
	}
	l.Alphabet = mergeRunes(automata.DefaultAlphabet, []rune{'\r', Other}, symbols)

	var errs SpecErrors
	for i, r := range spec.Rules {
		n := automata.Thompson(r.Regex, l.Alphabet).SetTag(i)
		if n.Accepts("") {
			errs = append(errs, &SpecError{Line: r.Line, Msg: fmt.Sprintf(
				"the rule %s matches the empty word, and a token needs at least one character: use + instead of *, or drop the ?", r.Name)})
		}
		l.rules = append(l.rules, n)
	}
	if len(errs) > 0 {
		return nil, errs
	}
	l.NFA = automata.Union(l.rules...)
	l.DFA = automata.Determinize(l.NFA)
	l.Min = automata.Minimize(l.DFA)
	l.Table = buildTable(l.Min, l.Alphabet)
	l.Warnings = l.warnings()
	return l, nil
}

// MustCompile parses and compiles a specification and panics on an error, for specifications written in
// code.
func MustCompile(text string) *Lexer {
	spec, err := ParseSpec(text)
	if err != nil {
		panic(err)
	}
	l, err := Compile(spec)
	if err != nil {
		panic(err)
	}
	return l
}

func mergeRunes(sets ...[]rune) []rune {
	var out []rune
	for _, s := range sets {
		out = append(out, s...)
	}
	slices.Sort(out)
	return slices.Compact(out)
}

// buildTable groups the characters of the alphabet by their column in the minimal DFA: two characters
// with the same target from every state fall in the same class. Classes are numbered in the order of
// their first character.
func buildTable(m *automata.DFA, alphabet []rune) *Table {
	t := &Table{Start: m.Start, Accept: make([]int, m.NumStates())}
	for q := range t.Accept {
		t.Accept[q] = -1
		if m.Accept[q] {
			t.Accept[q] = m.Tags[q]
		}
	}
	index := map[string]int{}
	var columns [][]int
	classOf := map[rune]int{}
	for _, sym := range alphabet {
		col := make([]int, m.NumStates())
		var key strings.Builder
		for q := range col {
			col[q] = -1
			if to, ok := m.Delta[q][sym]; ok {
				col[q] = to
			}
			key.WriteString(strconv.Itoa(col[q]))
			key.WriteByte(',')
		}
		c, ok := index[key.String()]
		if !ok {
			c = len(columns)
			index[key.String()] = c
			columns = append(columns, col)
			t.Classes = append(t.Classes, nil)
		}
		classOf[sym] = c
		t.Classes[c] = append(t.Classes[c], sym)
	}
	t.Other = classOf[Other]
	for r := range t.ASCII {
		c, ok := classOf[rune(r)]
		if !ok {
			c = t.Other
		}
		t.ASCII[r] = c
	}
	for _, sym := range alphabet {
		if sym < 128 || sym == Other {
			continue
		}
		c := classOf[sym]
		if n := len(t.Ranges); n > 0 && t.Ranges[n-1].Hi == sym-1 && t.Ranges[n-1].Class == c {
			t.Ranges[n-1].Hi = sym
		} else {
			t.Ranges = append(t.Ranges, ClassRange{Lo: sym, Hi: sym, Class: c})
		}
	}
	t.Next = make([][]int, m.NumStates())
	for q := range t.Next {
		t.Next[q] = make([]int, len(columns))
		for c, col := range columns {
			t.Next[q][c] = col[q]
		}
	}
	return t
}

// warnings lists the rules that no word reaches, because rules written before them match every word
// they match, and the definitions no line uses.
func (l *Lexer) warnings() []*SpecError {
	var out []*SpecError
	wins := make([]bool, len(l.Spec.Rules))
	for _, rule := range l.Table.Accept {
		if rule >= 0 {
			wins[rule] = true
		}
	}
	for i, r := range l.Spec.Rules {
		if wins[i] {
			continue
		}
		msg := fmt.Sprintf("the rule %s never wins: the rules before it match every word it matches", r.Name)
		if j, ok := l.coveredBy(i); ok {
			msg = fmt.Sprintf("the rule %s never wins: %s, on line %d, matches every word it matches; put %s first",
				r.Name, l.Spec.Rules[j].Name, l.Spec.Rules[j].Line, r.Name)
		}
		out = append(out, &SpecError{Line: r.Line, Msg: msg})
	}
	for _, d := range l.Spec.Defs {
		if !d.Used {
			out = append(out, &SpecError{Line: d.Line, Msg: fmt.Sprintf("the definition %s is never used", d.Name)})
		}
	}
	slices.SortStableFunc(out, func(a, b *SpecError) int { return a.Line - b.Line })
	return out
}

// coveredBy returns the first rule before rule i whose language contains the language of rule i.
func (l *Lexer) coveredBy(i int) (int, bool) {
	di := automata.Determinize(l.rules[i])
	for j := range i {
		dj := automata.Determinize(l.rules[j])
		if !hasAccepting(automata.Minimize(automata.Difference(di, dj))) {
			return j, true
		}
	}
	return 0, false
}

func hasAccepting(d *automata.DFA) bool { return slices.Contains(d.Accept, true) }

// Stats counts the states of each automaton and the cells of the tables.
type Stats struct {
	Rules     int // the rules of the specification
	NFAStates int // the union of Thompson's ε-NFAs
	DFAStates int // the subset construction
	MinStates int // the minimal DFA
	Symbols   int // the alphabet, with Other
	Classes   int // the symbol classes of the table
}

// Stats returns the sizes of the automata and tables of the lexer.
func (l *Lexer) Stats() Stats {
	return Stats{
		Rules:     len(l.Spec.Rules),
		NFAStates: l.NFA.NumStates(),
		DFAStates: l.DFA.NumStates(),
		MinStates: l.Min.NumStates(),
		Symbols:   len(l.Alphabet),
		Classes:   len(l.Table.Classes),
	}
}
