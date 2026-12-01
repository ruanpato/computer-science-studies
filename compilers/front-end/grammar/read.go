package grammar

import (
	"fmt"
	"strconv"
	"strings"
	"unicode"
	"unicode/utf8"
)

type tokKind int

const (
	tName tokKind = iota
	tLiteral
	tArrow
	tBar
	tLabel
	tDirective
	tEpsilon
	tNewline
	tEOF
)

type tok struct {
	kind         tokKind
	text         string // a name, the text of a literal, a label or a directive without its sign
	line, column int
}

type lexer struct {
	file         string
	src          string
	i            int
	line, column int
}

func (l *lexer) fail(line, column int, format string, a ...any) *Issue {
	return &Issue{File: l.file, Line: line, Column: column, Message: fmt.Sprintf(format, a...)}
}

func (l *lexer) advance(n int) {
	for _, r := range l.src[l.i : l.i+n] {
		if r == '\n' {
			l.line++
			l.column = 1
		} else {
			l.column++
		}
	}
	l.i += n
}

func (l *lexer) next() (tok, *Issue) {
	for l.i < len(l.src) {
		r, w := utf8.DecodeRuneInString(l.src[l.i:])
		if r == '#' {
			end := strings.IndexByte(l.src[l.i:], '\n')
			if end < 0 {
				end = len(l.src) - l.i
			}
			l.advance(end)
			continue
		}
		if r == '\n' {
			t := tok{kind: tNewline, line: l.line, column: l.column}
			l.advance(w)
			return t, nil
		}
		if unicode.IsSpace(r) {
			l.advance(w)
			continue
		}
		break
	}
	line, column := l.line, l.column
	if l.i >= len(l.src) {
		return tok{kind: tEOF, line: line, column: column}, nil
	}
	if l.src[l.i] == '"' {
		j := l.i + 1
		for j < len(l.src) && l.src[j] != '"' && l.src[j] != '\n' {
			if l.src[j] == '\\' {
				j++
			}
			j++
		}
		if j >= len(l.src) || l.src[j] != '"' {
			return tok{}, l.fail(line, column, "this literal has no closing quote")
		}
		text, err := strconv.Unquote(l.src[l.i : j+1])
		if err != nil {
			return tok{}, l.fail(line, column, "this literal has an escape Go does not know: %s", l.src[l.i:j+1])
		}
		if text == "" {
			return tok{}, l.fail(line, column, `a literal cannot be empty; write ε for the empty alternative`)
		}
		l.advance(j + 1 - l.i)
		return tok{kind: tLiteral, text: text, line: line, column: column}, nil
	}
	j := l.i
	for j < len(l.src) {
		r, w := utf8.DecodeRuneInString(l.src[j:])
		if unicode.IsSpace(r) || r == '"' || r == '#' {
			break
		}
		j += w
	}
	word := l.src[l.i:j]
	l.advance(j - l.i)
	t := tok{text: word, line: line, column: column}
	switch {
	case word == "->" || word == "→" || word == "::=":
		t.kind = tArrow
	case word == "|":
		t.kind = tBar
	case word == "ε" || word == "%empty":
		t.kind = tEpsilon
	case strings.HasPrefix(word, "@"):
		t.kind, t.text = tLabel, word[1:]
		if !isIdentifier(t.text) {
			return tok{}, l.fail(line, column, "a label is @ followed by a name of letters, digits and _, such as @Add")
		}
	case strings.HasPrefix(word, "%"):
		t.kind, t.text = tDirective, word[1:]
	default:
		t.kind = tName
	}
	return t, nil
}

func isIdentifier(s string) bool {
	if s == "" {
		return false
	}
	for i, r := range s {
		if !(r == '_' || unicode.IsLetter(r) || (i > 0 && unicode.IsDigit(r))) {
			return false
		}
	}
	return true
}

type rawSymbol struct {
	text         string
	literal      bool
	line, column int
}

type rawAlt struct {
	symbols      []rawSymbol
	label        string
	line, column int
}

type rawRule struct {
	left         string
	line, column int
	alts         []rawAlt
}

type reader struct {
	lx     *lexer
	peeked *tok
}

func (r *reader) next() (tok, *Issue) {
	if r.peeked != nil {
		t := *r.peeked
		r.peeked = nil
		return t, nil
	}
	return r.lx.next()
}

func (r *reader) peek() (tok, *Issue) {
	if r.peeked == nil {
		t, err := r.lx.next()
		if err != nil {
			return t, err
		}
		r.peeked = &t
	}
	return *r.peeked, nil
}

// Parse reads a grammar from the text of a file; name is the name of the file, for messages. The error,
// when there is one, is an *Issue with the line and column of the problem.
func Parse(name, src string) (*Grammar, error) {
	g, err := parse(name, src)
	if err != nil {
		return nil, err
	}
	return g, nil
}

func parse(name, src string) (*Grammar, *Issue) {
	r := &reader{lx: &lexer{file: name, src: src, line: 1, column: 1}}
	var rules []rawRule
	var start, lexerName string
	var startTok tok
	var lists []tok
	for {
		t, err := r.next()
		if err != nil {
			return nil, err
		}
		switch t.kind {
		case tNewline:
			continue
		case tEOF:
			return build(name, rules, start, startTok, lexerName, lists)
		case tDirective:
			var args []tok
			for {
				a, err := r.next()
				if err != nil {
					return nil, err
				}
				if a.kind == tNewline || a.kind == tEOF {
					break
				}
				if a.kind != tName {
					return nil, r.lx.fail(a.line, a.column, "%%%s takes names of symbols only", t.text)
				}
				args = append(args, a)
			}
			switch t.text {
			case "start", "lexer":
				if len(args) != 1 {
					return nil, r.lx.fail(t.line, t.column, "%%%s takes one name", t.text)
				}
				if t.text == "start" {
					start, startTok = args[0].text, args[0]
				} else {
					lexerName = args[0].text
				}
			case "list":
				if len(args) == 0 {
					return nil, r.lx.fail(t.line, t.column, "%%list takes the names of one or more non-terminals")
				}
				lists = append(lists, args...)
			default:
				return nil, r.lx.fail(t.line, t.column, "unknown directive %%%s; the directives are %%start, %%lexer and %%list", t.text)
			}
		case tName:
			arrow, err := r.next()
			if err != nil {
				return nil, err
			}
			if arrow.kind != tArrow {
				return nil, r.lx.fail(arrow.line, arrow.column, "expected -> after %s, as in %s -> ...", t.text, t.text)
			}
			rule := rawRule{left: t.text, line: t.line, column: t.column}
			for {
				alt, end, err := r.alternative()
				if err != nil {
					return nil, err
				}
				rule.alts = append(rule.alts, alt)
				if end.kind == tBar {
					continue
				}
				if end.kind == tEOF {
					break
				}
				// A newline: the rule goes on if the next line that is not blank starts with |.
				for {
					p, err := r.peek()
					if err != nil {
						return nil, err
					}
					if p.kind != tNewline {
						break
					}
					r.next()
				}
				if p, _ := r.peek(); p.kind == tBar {
					r.next()
					continue
				}
				break
			}
			rules = append(rules, rule)
		default:
			return nil, r.lx.fail(t.line, t.column, `expected a rule, such as expr -> expr "+" term, or a directive`)
		}
	}
}

// alternative reads the symbols of one alternative, up to a |, a newline or the end; it returns the
// token that ended it.
func (r *reader) alternative() (rawAlt, tok, *Issue) {
	var alt rawAlt
	epsilon := false
	first := true
	for {
		t, err := r.next()
		if err != nil {
			return alt, t, err
		}
		if first {
			alt.line, alt.column = t.line, t.column
			first = false
		}
		switch t.kind {
		case tBar, tNewline, tEOF:
			if len(alt.symbols) == 0 && !epsilon {
				return alt, t, r.lx.fail(alt.line, alt.column, "an empty alternative; write ε (or %%empty) to mean the empty string")
			}
			return alt, t, nil
		case tName, tLiteral:
			if alt.label != "" {
				return alt, t, r.lx.fail(t.line, t.column, "the label @%s must come after the last symbol", alt.label)
			}
			if epsilon {
				return alt, t, r.lx.fail(t.line, t.column, "ε stands alone in its alternative")
			}
			if t.kind == tName && t.text == "$" {
				return alt, t, r.lx.fail(t.line, t.column, "$ is the end of the input, which the grammar adds by itself")
			}
			alt.symbols = append(alt.symbols, rawSymbol{text: t.text, literal: t.kind == tLiteral, line: t.line, column: t.column})
		case tEpsilon:
			if len(alt.symbols) > 0 || epsilon {
				return alt, t, r.lx.fail(t.line, t.column, "ε stands alone in its alternative")
			}
			epsilon = true
		case tLabel:
			if alt.label != "" {
				return alt, t, r.lx.fail(t.line, t.column, "an alternative has one label at most")
			}
			alt.label = t.text
		case tArrow:
			return alt, t, r.lx.fail(t.line, t.column, "an arrow in the middle of an alternative; does the line before miss a |, or is a rule missing its newline?")
		case tDirective:
			return alt, t, r.lx.fail(t.line, t.column, "a directive starts its own line")
		}
	}
}

func build(file string, rules []rawRule, start string, startTok tok, lexerName string, lists []tok) (*Grammar, *Issue) {
	fail := func(line, column int, format string, a ...any) *Issue {
		return &Issue{File: file, Line: line, Column: column, Message: fmt.Sprintf(format, a...)}
	}
	if len(rules) == 0 {
		return nil, fail(0, 0, "the grammar has no rules")
	}
	// The non-terminals, in the order of their first rule.
	ntOrder := []string{}
	ntLine := map[string]int{}
	merged := map[string]*rawRule{}
	for i := range rules {
		rule := rules[i]
		if m, ok := merged[rule.left]; ok {
			m.alts = append(m.alts, rule.alts...)
			continue
		}
		ntOrder = append(ntOrder, rule.left)
		ntLine[rule.left] = rule.line
		copied := rule
		merged[rule.left] = &copied
	}
	if start == "" {
		start = ntOrder[0]
	} else if _, ok := merged[start]; !ok {
		return nil, fail(startTok.line, startTok.column, "%%start names %s, which has no rule", start)
	}
	// The terminals, in the order they first appear.
	type key struct {
		text    string
		literal bool
	}
	g := &Grammar{File: file, Lexer: lexerName, Lists: map[Symbol]bool{}}
	termIndex := map[key]int{}
	for _, name := range ntOrder {
		for _, alt := range merged[name].alts {
			for _, s := range alt.symbols {
				if _, isNT := merged[s.text]; isNT && !s.literal {
					continue
				}
				k := key{s.text, s.literal}
				if _, ok := termIndex[k]; !ok {
					termIndex[k] = len(g.Symbols)
					g.Symbols = append(g.Symbols, SymbolInfo{Name: s.text, Terminal: true, Literal: s.literal, Line: s.line})
				}
			}
		}
	}
	g.End = Symbol(len(g.Symbols))
	g.Symbols = append(g.Symbols, SymbolInfo{Name: "$", Terminal: true})
	g.numTerminals = len(g.Symbols)
	augmented := start + "'"
	for {
		if _, clash := merged[augmented]; !clash {
			if _, clash := termIndex[key{augmented, false}]; !clash {
				break
			}
		}
		augmented += "'"
	}
	g.Start = Symbol(len(g.Symbols))
	g.Symbols = append(g.Symbols, SymbolInfo{Name: augmented})
	ntIndex := map[string]Symbol{}
	for _, name := range ntOrder {
		ntIndex[name] = Symbol(len(g.Symbols))
		g.Symbols = append(g.Symbols, SymbolInfo{Name: name, Line: ntLine[name]})
	}
	symbolOf := func(s rawSymbol) Symbol {
		if nt, ok := ntIndex[s.text]; ok && !s.literal {
			return nt
		}
		return Symbol(termIndex[key{s.text, s.literal}])
	}
	g.byLeft = make([][]int, len(g.Symbols))
	add := func(p Production) {
		p.Index = len(g.Productions)
		g.Productions = append(g.Productions, p)
		g.byLeft[p.Left] = append(g.byLeft[p.Left], p.Index)
	}
	add(Production{Left: g.Start, Right: []Symbol{ntIndex[start]}})
	seen := map[string]int{}
	for _, name := range ntOrder {
		for _, alt := range merged[name].alts {
			p := Production{Left: ntIndex[name], Label: alt.label, Line: alt.line}
			for _, s := range alt.symbols {
				p.Right = append(p.Right, symbolOf(s))
			}
			text := fmt.Sprint(p.Left, p.Right)
			if line, dup := seen[text]; dup {
				return nil, fail(alt.line, alt.column, "this alternative repeats the one on line %d", line)
			}
			seen[text] = alt.line
			add(p)
		}
	}
	for _, l := range lists {
		nt, ok := ntIndex[l.text]
		if !ok {
			return nil, fail(l.line, l.column, "%%list names %s, which has no rule", l.text)
		}
		g.Lists[nt] = true
	}
	g.computeSets()
	if issue := g.checkProductive(file); issue != nil {
		return nil, issue
	}
	g.checkReachable(file)
	return g, nil
}

// checkProductive finds the non-terminals that derive no string of terminals: no parse tree can use them.
func (g *Grammar) checkProductive(file string) *Issue {
	productive := make([]bool, len(g.Symbols))
	for s := range g.numTerminals {
		productive[s] = true
	}
	for changed := true; changed; {
		changed = false
		for _, p := range g.Productions {
			if productive[p.Left] {
				continue
			}
			all := true
			for _, s := range p.Right {
				all = all && productive[s]
			}
			if all {
				productive[p.Left] = true
				changed = true
			}
		}
	}
	for _, nt := range g.Nonterminals()[1:] {
		if !productive[nt] {
			return &Issue{File: file, Line: g.Symbols[nt].Line, Column: 1,
				Message: fmt.Sprintf("%s derives no string of terminals: every alternative of it reaches it again or another such symbol", g.Name(nt))}
		}
	}
	return nil
}

// checkReachable warns about the non-terminals that no derivation from the start symbol reaches.
func (g *Grammar) checkReachable(file string) {
	reached := make([]bool, len(g.Symbols))
	stack := []Symbol{g.Start}
	reached[g.Start] = true
	for len(stack) > 0 {
		s := stack[len(stack)-1]
		stack = stack[:len(stack)-1]
		for _, p := range g.byLeft[s] {
			for _, x := range g.Productions[p].Right {
				if !reached[x] {
					reached[x] = true
					if !g.IsTerminal(x) {
						stack = append(stack, x)
					}
				}
			}
		}
	}
	for _, nt := range g.Nonterminals() {
		if !reached[nt] {
			g.Warnings = append(g.Warnings, &Issue{File: file, Line: g.Symbols[nt].Line, Column: 1,
				Message: fmt.Sprintf("%s is never reached from the start symbol", g.Name(nt))})
		}
	}
}
