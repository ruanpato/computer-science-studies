package automata

import (
	"fmt"
	"slices"
	"strings"
)

// Op is the operator at the root of a [Regex].
type Op int

const (
	OpEmpty    Op = iota // ∅, the empty language
	OpEpsilon            // ε, the empty word
	OpSymbol             // one symbol, Sym
	OpClass              // one symbol of Set, or of the alphabet outside Set when Negated
	OpAny                // . , any symbol of the alphabet
	OpConcat             // Subs one after the other
	OpUnion              // any of Subs
	OpStar               // zero or more of Subs[0]
	OpPlus               // one or more of Subs[0]
	OpOptional           // zero or one of Subs[0]
)

// Regex is the syntax tree of a regular expression.
type Regex struct {
	Op      Op
	Sym     rune     // for OpSymbol
	Set     []rune   // for OpClass, sorted and without duplicates
	Negated bool     // for OpClass
	Subs    []*Regex // the operands of OpConcat, OpUnion, OpStar, OpPlus and OpOptional
}

// SyntaxError is an error in a regular expression, at a position counted in runes from 1.
type SyntaxError struct {
	Pos int
	Msg string
}

func (e *SyntaxError) Error() string { return fmt.Sprintf("column %d: %s", e.Pos, e.Msg) }

// ParseRegex reads a regular expression. The syntax, from the loosest operator to the tightest:
//
//	r|s        union
//	rs         concatenation
//	r* r+ r?   zero or more, one or more, zero or one
//	(r)        grouping; () is the empty word
//	[abc] [a-z] [^ab]   one symbol of a class, or of the alphabet outside it
//	.          any symbol of the alphabet
//	ε ∅        the empty word and the empty language
//	\n \t      newline and tab; a backslash before any other punctuation makes it a plain symbol
//
// Any other rune is a symbol. The empty expression is the empty word.
func ParseRegex(src string) (*Regex, error) {
	p := &regexParser{src: []rune(src)}
	re, err := p.union()
	if err != nil {
		return nil, err
	}
	if p.pos < len(p.src) {
		return nil, p.errorf("unexpected %q: a ) has no matching (", p.src[p.pos])
	}
	return re, nil
}

// MustParseRegex is [ParseRegex] that panics on an error, for expressions written in code.
func MustParseRegex(src string) *Regex {
	re, err := ParseRegex(src)
	if err != nil {
		panic(err)
	}
	return re
}

type regexParser struct {
	src []rune
	pos int
}

func (p *regexParser) errorf(format string, args ...any) error {
	return &SyntaxError{Pos: p.pos + 1, Msg: fmt.Sprintf(format, args...)}
}

func (p *regexParser) peek() (rune, bool) {
	if p.pos < len(p.src) {
		return p.src[p.pos], true
	}
	return 0, false
}

func (p *regexParser) union() (*Regex, error) {
	var subs []*Regex
	for {
		re, err := p.concat()
		if err != nil {
			return nil, err
		}
		subs = append(subs, re)
		if r, ok := p.peek(); !ok || r != '|' {
			break
		}
		p.pos++
	}
	if len(subs) == 1 {
		return subs[0], nil
	}
	return &Regex{Op: OpUnion, Subs: subs}, nil
}

func (p *regexParser) concat() (*Regex, error) {
	var subs []*Regex
	for {
		r, ok := p.peek()
		if !ok || r == '|' || r == ')' {
			break
		}
		re, err := p.repeat()
		if err != nil {
			return nil, err
		}
		subs = append(subs, re)
	}
	switch len(subs) {
	case 0:
		return &Regex{Op: OpEpsilon}, nil
	case 1:
		return subs[0], nil
	}
	return &Regex{Op: OpConcat, Subs: subs}, nil
}

func (p *regexParser) repeat() (*Regex, error) {
	re, err := p.atom()
	if err != nil {
		return nil, err
	}
	for {
		r, ok := p.peek()
		if !ok {
			return re, nil
		}
		switch r {
		case '*':
			re = &Regex{Op: OpStar, Subs: []*Regex{re}}
		case '+':
			re = &Regex{Op: OpPlus, Subs: []*Regex{re}}
		case '?':
			re = &Regex{Op: OpOptional, Subs: []*Regex{re}}
		default:
			return re, nil
		}
		p.pos++
	}
}

func (p *regexParser) atom() (*Regex, error) {
	r, _ := p.peek()
	switch r {
	case '(':
		open := p.pos
		p.pos++
		re, err := p.union()
		if err != nil {
			return nil, err
		}
		if c, ok := p.peek(); !ok || c != ')' {
			p.pos = open
			return nil, p.errorf("this ( is never closed")
		}
		p.pos++
		return re, nil
	case '[':
		return p.class()
	case '.':
		p.pos++
		return &Regex{Op: OpAny}, nil
	case 'ε':
		p.pos++
		return &Regex{Op: OpEpsilon}, nil
	case '∅':
		p.pos++
		return &Regex{Op: OpEmpty}, nil
	case '*', '+', '?':
		return nil, p.errorf("%q has nothing to repeat: escape it as \\%c to match it", r, r)
	case ']':
		return nil, p.errorf("unexpected ]: escape it as \\] to match it")
	case '\\':
		sym, err := p.escape()
		if err != nil {
			return nil, err
		}
		return &Regex{Op: OpSymbol, Sym: sym}, nil
	}
	p.pos++
	return &Regex{Op: OpSymbol, Sym: r}, nil
}

// escape reads a backslash and the rune after it.
func (p *regexParser) escape() (rune, error) {
	p.pos++
	r, ok := p.peek()
	if !ok {
		p.pos--
		return 0, p.errorf("a backslash ends the expression: write \\\\ for a backslash")
	}
	p.pos++
	switch {
	case r == 'n':
		return '\n', nil
	case r == 't':
		return '\t', nil
	case r < 0x80 && (r >= 'a' && r <= 'z' || r >= 'A' && r <= 'Z' || r >= '0' && r <= '9'):
		p.pos -= 2
		return 0, p.errorf("unknown escape \\%c: only \\n, \\t and a backslash before punctuation are known", r)
	}
	return r, nil
}

func (p *regexParser) class() (*Regex, error) {
	open := p.pos
	p.pos++
	re := &Regex{Op: OpClass}
	if r, ok := p.peek(); ok && r == '^' {
		re.Negated = true
		p.pos++
	}
	first := true
	for {
		r, ok := p.peek()
		if !ok {
			p.pos = open
			return nil, p.errorf("this [ is never closed")
		}
		if r == ']' && !first {
			p.pos++
			break
		}
		if r == ']' {
			return nil, p.errorf("empty class []: write ∅ for the empty language")
		}
		first = false
		lo, err := p.classSymbol()
		if err != nil {
			return nil, err
		}
		hi := lo
		if r, ok := p.peek(); ok && r == '-' && p.pos+1 < len(p.src) && p.src[p.pos+1] != ']' {
			p.pos++
			if hi, err = p.classSymbol(); err != nil {
				return nil, err
			}
			if hi < lo {
				return nil, p.errorf("range %c-%c is backwards", lo, hi)
			}
		}
		for c := lo; c <= hi; c++ {
			re.Set = append(re.Set, c)
		}
	}
	slices.Sort(re.Set)
	re.Set = slices.Compact(re.Set)
	return re, nil
}

func (p *regexParser) classSymbol() (rune, error) {
	r, _ := p.peek()
	if r == '\\' {
		return p.escape()
	}
	p.pos++
	return r, nil
}

// Symbols returns the symbols written in the expression, sorted.
func (re *Regex) Symbols() []rune {
	var out []rune
	var walk func(*Regex)
	walk = func(r *Regex) {
		switch r.Op {
		case OpSymbol:
			out = append(out, r.Sym)
		case OpClass:
			out = append(out, r.Set...)
		}
		for _, s := range r.Subs {
			walk(s)
		}
	}
	walk(re)
	return normalizeAlphabet(out)
}

// usesAlphabet reports whether the expression has . or a negated class, whose meaning depends on the
// alphabet.
func (re *Regex) usesAlphabet() bool {
	if re.Op == OpAny || re.Op == OpClass && re.Negated {
		return true
	}
	return slices.ContainsFunc(re.Subs, (*Regex).usesAlphabet)
}

// String writes the expression back in the syntax of [ParseRegex], with only the parentheses it needs.
func (re *Regex) String() string {
	var b strings.Builder
	re.write(&b)
	return b.String()
}

func (re *Regex) precedence() int {
	switch re.Op {
	case OpUnion:
		return 0
	case OpConcat:
		return 1
	case OpStar, OpPlus, OpOptional:
		return 2
	}
	return 3
}

func (re *Regex) write(b *strings.Builder) {
	sub := func(s *Regex, min int) {
		if s.precedence() < min {
			b.WriteByte('(')
			s.write(b)
			b.WriteByte(')')
		} else {
			s.write(b)
		}
	}
	switch re.Op {
	case OpEmpty:
		b.WriteString("∅")
	case OpEpsilon:
		b.WriteString("ε")
	case OpSymbol:
		b.WriteString(escapeSymbol(re.Sym, false))
	case OpAny:
		b.WriteByte('.')
	case OpClass:
		b.WriteByte('[')
		if re.Negated {
			b.WriteByte('^')
		}
		for i := 0; i < len(re.Set); {
			j := i
			for j+1 < len(re.Set) && re.Set[j+1] == re.Set[j]+1 {
				j++
			}
			b.WriteString(escapeSymbol(re.Set[i], true))
			if j-i >= 2 {
				b.WriteByte('-')
				b.WriteString(escapeSymbol(re.Set[j], true))
				i = j + 1
			} else {
				i++
			}
		}
		b.WriteByte(']')
	case OpUnion:
		for i, s := range re.Subs {
			if i > 0 {
				b.WriteByte('|')
			}
			sub(s, 1)
		}
	case OpConcat:
		for _, s := range re.Subs {
			sub(s, 2)
		}
	case OpStar, OpPlus, OpOptional:
		sub(re.Subs[0], 2)
		b.WriteByte("*+?"[re.Op-OpStar])
	}
}

func escapeSymbol(r rune, inClass bool) string {
	switch r {
	case '\n':
		return `\n`
	case '\t':
		return `\t`
	case '\\', 'ε', '∅':
		return `\` + string(r)
	}
	special := "|*+?()[].]"
	if inClass {
		special = "]^-["
	}
	if strings.ContainsRune(special, r) {
		return `\` + string(r)
	}
	return string(r)
}
