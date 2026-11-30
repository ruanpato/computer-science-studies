package lexgen

import (
	"fmt"
	"math/rand/v2"
	"regexp"
	"strings"
	"testing"
	"unicode/utf8"

	"github.com/ruanpato/computer-science-studies/theory-of-computation/automata"
)

// The property tests draw random specifications and inputs from fixed seeds, so a failure repeats on
// every run; each failure prints the seed, the specification and the input.

const rounds = 400

// goSyntax writes an expression of the automata package in the syntax of Go's regexp package. The
// lexer reads every character outside its alphabet as Other, which . and negated classes match, so in
// Go they match every character.
func goSyntax(re *automata.Regex) string {
	lit := func(r rune) string { return fmt.Sprintf(`\x{%x}`, r) }
	switch re.Op {
	case automata.OpEmpty:
		return `[^\x00-\x{10FFFF}]`
	case automata.OpEpsilon:
		return `(?:)`
	case automata.OpSymbol:
		return lit(re.Sym)
	case automata.OpAny:
		return `(?s:.)`
	case automata.OpClass:
		var b strings.Builder
		b.WriteByte('[')
		if re.Negated {
			b.WriteByte('^')
		}
		for _, r := range re.Set {
			b.WriteString(lit(r))
		}
		b.WriteByte(']')
		return b.String()
	case automata.OpConcat, automata.OpUnion:
		parts := make([]string, len(re.Subs))
		for i, s := range re.Subs {
			parts[i] = goSyntax(s)
		}
		sep := ""
		if re.Op == automata.OpUnion {
			sep = "|"
		}
		return "(?:" + strings.Join(parts, sep) + ")"
	}
	return "(?:" + goSyntax(re.Subs[0]) + ")" + string("*+?"[re.Op-automata.OpStar])
}

// reference is a tokenizer built on Go's regexp package, independent of the automata: at each position
// it tries every rule, anchored and leftmost-longest, and keeps the longest match, the first rule on a
// tie. Where nothing matches it records an error and skips one character.
type reference struct {
	rules []*regexp.Regexp
	skip  []bool
	names []string
}

func newReference(spec *Spec) *reference {
	ref := &reference{}
	for _, r := range spec.Rules {
		re := regexp.MustCompile(`\A(?:` + goSyntax(r.Regex) + `)`)
		re.Longest()
		ref.rules = append(ref.rules, re)
		ref.skip = append(ref.skip, r.Skip)
		ref.names = append(ref.names, r.Name)
	}
	return ref
}

// tokenize returns the tokens as NAME:text@line:column and the positions of the errors.
func (ref *reference) tokenize(src string) (string, []string) {
	var tokens, errs []string
	line, col := 1, 1
	move := func(text string) {
		for _, r := range text {
			if r == '\n' {
				line, col = line+1, 1
			} else {
				col++
			}
		}
	}
	for i := 0; i < len(src); {
		best, length := -1, 0
		for k, re := range ref.rules {
			if m := re.FindStringIndex(src[i:]); m != nil && m[1] > length {
				best, length = k, m[1]
			}
		}
		if best < 0 {
			_, w := utf8.DecodeRuneInString(src[i:])
			errs = append(errs, fmt.Sprintf("%d:%d", line, col))
			move(src[i : i+w])
			i += w
			continue
		}
		text := src[i : i+length]
		if !ref.skip[best] {
			tokens = append(tokens, fmt.Sprintf("%s:%s@%d:%d", ref.names[best], text, line, col))
		}
		move(text)
		i += length
	}
	tokens = append(tokens, fmt.Sprintf("EOF:@%d:%d", line, col))
	return strings.Join(tokens, " "), errs
}

// randomRegex draws an expression over a, b and c, with classes, . and the operators, up to a depth.
func randomRegex(r *rand.Rand, depth int) string {
	if depth == 0 || r.IntN(4) == 0 {
		switch r.IntN(10) {
		case 0:
			return "."
		case 1:
			return "[ab]"
		case 2:
			return "[^a]"
		case 3:
			return `\n`
		}
		return string(rune('a' + r.IntN(3)))
	}
	switch r.IntN(5) {
	case 0:
		return "(" + randomRegex(r, depth-1) + "|" + randomRegex(r, depth-1) + ")"
	case 1:
		return "(" + randomRegex(r, depth-1) + ")" + string("*+?"[r.IntN(3)])
	}
	return randomRegex(r, depth-1) + randomRegex(r, depth-1)
}

// randomSpec draws two to five rules, some of them skip rules.
func randomSpec(r *rand.Rand) string {
	var b strings.Builder
	for i := range 2 + r.IntN(4) {
		keyword := "token"
		if r.IntN(4) == 0 {
			keyword = "skip"
		}
		fmt.Fprintf(&b, "%s R%d %s\n", keyword, i, randomRegex(r, 3))
	}
	return b.String()
}

// randomInput draws a word over the symbols of the rules, a character no rule names, a newline and a
// letter outside ASCII.
func randomInput(r *rand.Rand) string {
	symbols := []rune("aaabbbcccx\né")
	var b strings.Builder
	for range r.IntN(16) {
		b.WriteRune(symbols[r.IntN(len(symbols))])
	}
	return b.String()
}

func TestPropertyTokensAgreeWithGoRegexp(t *testing.T) {
	compiled := 0
	for seed := range uint64(rounds) {
		r := rand.New(rand.NewPCG(seed, 61))
		text := randomSpec(r)
		spec, err := ParseSpec(text)
		if err != nil {
			t.Fatalf("seed %d: %v\n%s", seed, err, text)
		}
		ref := newReference(spec)
		l, err := Compile(spec)
		emptyRule := false
		for _, re := range ref.rules {
			if re.MatchString("") {
				emptyRule = true
			}
		}
		if emptyRule != (err != nil) {
			t.Fatalf("seed %d: a rule matches the empty word: %v; Compile says %v\n%s", seed, emptyRule, err, text)
		}
		if err != nil {
			continue
		}
		compiled++
		for range 20 {
			input := randomInput(r)
			tokens, errs := l.Tokenize(input)
			wantTokens, wantErrs := ref.tokenize(input)
			var gotErrs []string
			for _, e := range errs {
				gotErrs = append(gotErrs, e.Pos.String())
			}
			if summary(tokens) != wantTokens || strings.Join(gotErrs, " ") != strings.Join(wantErrs, " ") {
				t.Fatalf("seed %d, input %q\n%s\ngot  %s errors %v\nwant %s errors %v",
					seed, input, text, summary(tokens), gotErrs, wantTokens, wantErrs)
			}
		}
	}
	if compiled < rounds/3 {
		t.Errorf("only %d of %d random specifications compiled; the test checks too little", compiled, rounds)
	}
}

func TestPropertyTokensAndErrorsCoverTheInput(t *testing.T) {
	for seed := range uint64(rounds) {
		r := rand.New(rand.NewPCG(seed, 62))
		text := randomSpec(r)
		spec, _ := ParseSpec(text)
		l, err := Compile(spec)
		if err != nil {
			continue
		}
		input := randomInput(r)
		s := l.Scanner(input)
		s.KeepSkipped = true
		var rebuilt strings.Builder
		for {
			tok, err := s.Next()
			if err != nil {
				first, _ := utf8.DecodeRuneInString(err.(*Error).Text)
				rebuilt.WriteRune(first)
				continue
			}
			if tok.Rule == EOF {
				break
			}
			if tok.Text == "" {
				t.Fatalf("seed %d: an empty token\n%s", seed, text)
			}
			rebuilt.WriteString(tok.Text)
		}
		if rebuilt.String() != input {
			t.Fatalf("seed %d: the tokens and errors give %q, not the input %q\n%s", seed, rebuilt.String(), input, text)
		}
	}
}

func TestPropertyTheTableIsMinimal(t *testing.T) {
	for seed := range uint64(rounds) {
		r := rand.New(rand.NewPCG(seed, 63))
		spec, _ := ParseSpec(randomSpec(r))
		l, err := Compile(spec)
		if err != nil {
			continue
		}
		// Minimising the minimal DFA again changes nothing, and its states are as many as the rows.
		again := automata.Minimize(l.Min)
		if again.NumStates() != l.Min.NumStates() || len(l.Table.Next) != l.Min.NumStates() {
			t.Fatalf("seed %d: %d states, %d after minimising again", seed, l.Min.NumStates(), again.NumStates())
		}
		// Two characters share a class exactly when every state treats them alike.
		for _, a := range l.Alphabet {
			for _, b := range l.Alphabet {
				same := true
				for q := range l.Min.Delta {
					ta, oka := l.Min.Delta[q][a]
					tb, okb := l.Min.Delta[q][b]
					if oka != okb || ta != tb {
						same = false
					}
				}
				if same != (l.Table.Class(a) == l.Table.Class(b)) {
					t.Fatalf("seed %d: %q and %q", seed, a, b)
				}
			}
		}
	}
}
