package automata

import (
	"math/rand/v2"
	"reflect"
	"regexp"
	"strings"
	"testing"
)

// The property tests draw random automata and expressions from fixed seeds, so a failure repeats on
// every run. Each test says which seed and input broke the property.

const rounds = 300

// randomNFA draws an ε-NFA with up to 7 states over the alphabet.
func randomNFA(r *rand.Rand, alphabet []rune) *NFA {
	n := NewNFA(alphabet)
	states := 1 + r.IntN(7)
	for range states {
		n.AddState("", r.IntN(3) == 0)
	}
	n.Start = r.IntN(states)
	for q := range states {
		for _, sym := range append([]rune{Epsilon}, alphabet...) {
			chance := 3
			if sym == Epsilon {
				chance = 6
			}
			for t := range states {
				if r.IntN(states*chance) < 2 {
					n.AddTransition(q, sym, t)
				}
			}
		}
	}
	return n
}

// words returns every word over the alphabet up to the given length.
func words(alphabet []rune, length int) []string {
	out := []string{""}
	level := []string{""}
	for range length {
		var next []string
		for _, w := range level {
			for _, a := range alphabet {
				next = append(next, w+string(a))
			}
		}
		out = append(out, next...)
		level = next
	}
	return out
}

func TestPropertyDeterminizeAndMinimizeKeepTheLanguage(t *testing.T) {
	alphabet := []rune("ab")
	all := words(alphabet, 7)
	for seed := range uint64(rounds) {
		r := rand.New(rand.NewPCG(seed, 1))
		n := randomNFA(r, alphabet)
		d := Determinize(n)
		m := Minimize(d)
		mc := MinimizeComplete(d)
		for _, w := range all {
			want := n.Accepts(w)
			if d.Accepts(w) != want || m.Accepts(w) != want || mc.Accepts(w) != want {
				t.Fatalf("seed %d, word %q: nfa %v, dfa %v, min %v, min complete %v\n%s", seed, w, want,
					d.Accepts(w), m.Accepts(w), mc.Accepts(w), n.Format())
			}
		}
		if m.NumStates() > d.NumStates()+1 {
			t.Fatalf("seed %d: minimal DFA has %d states, more than the DFA's %d", seed, m.NumStates(), d.NumStates())
		}
	}
}

func TestPropertyMinimalDFAIsCanonical(t *testing.T) {
	// Two automata for one language minimise to the same transition table: the minimal DFA of n and
	// that of the union of n with itself, reached by a different construction, must match.
	alphabet := []rune("abc")
	for seed := range uint64(rounds) {
		r := rand.New(rand.NewPCG(seed, 2))
		n := randomNFA(r, alphabet)
		a := Minimize(Determinize(n))
		b := Minimize(Determinize(Union(n, Thompson(ToRegex(a), alphabet))))
		if !sameTable(a, b) {
			t.Fatalf("seed %d: two minimal DFAs for one language differ\n%s\n%s", seed, a.Format(), b.Format())
		}
		if again := Minimize(a); !sameTable(a, again) {
			t.Fatalf("seed %d: Minimize is not idempotent", seed)
		}
	}
}

func TestPropertyMinimalDFAHasNoEquivalentStates(t *testing.T) {
	alphabet := []rune("ab")
	for seed := range uint64(rounds) {
		r := rand.New(rand.NewPCG(seed, 3))
		m := MinimizeComplete(Determinize(randomNFA(r, alphabet)))
		for p := range m.NumStates() {
			for q := p + 1; q < m.NumStates(); q++ {
				a, b := m.Clone(), m.Clone()
				a.Start, b.Start = p, q
				if same, _ := Equivalent(a, b); same {
					t.Fatalf("seed %d: states %d and %d of the minimal DFA are equivalent\n%s", seed, p, q, m.Format())
				}
			}
		}
	}
}

func TestPropertyClosureOperations(t *testing.T) {
	alphabet := []rune("ab")
	all := words(alphabet, 6)
	for seed := range uint64(rounds / 3) {
		r := rand.New(rand.NewPCG(seed, 4))
		a, b := randomNFA(r, alphabet), randomNFA(r, alphabet)
		da, db := Determinize(a), Determinize(b)
		union, concat, star := Union(a, b), Concat(a, b), Star(a)
		inter, diff, comp := Intersect(da, db), Difference(da, db), Complement(da, nil)
		for _, w := range all {
			inA, inB := a.Accepts(w), b.Accepts(w)
			check := func(name string, got, want bool) {
				if got != want {
					t.Fatalf("seed %d, word %q: %s = %v, want %v", seed, w, name, got, want)
				}
			}
			check("union", union.Accepts(w), inA || inB)
			check("intersection", inter.Accepts(w), inA && inB)
			check("difference", diff.Accepts(w), inA && !inB)
			check("complement", comp.Accepts(w), !inA)
			check("concatenation", concat.Accepts(w), splits(w, 2, func(i int, part string) bool {
				return []*NFA{a, b}[i].Accepts(part)
			}))
			check("star", star.Accepts(w), starAccepts(a, w))
		}
	}
}

// splits reports whether w splits into k parts with ok(i, part) true for each part.
func splits(w string, k int, ok func(i int, part string) bool) bool {
	if k == 1 {
		return ok(0, w)
	}
	for cut := 0; cut <= len(w); cut++ {
		if ok(0, w[:cut]) && splits(w[cut:], k-1, func(i int, p string) bool { return ok(i+1, p) }) {
			return true
		}
	}
	return false
}

// starAccepts decides w ∈ L(a)* by dynamic programming over the prefixes of w.
func starAccepts(a *NFA, w string) bool {
	reach := make([]bool, len(w)+1)
	reach[0] = true
	for end := 1; end <= len(w); end++ {
		for start := range end {
			if reach[start] && a.Accepts(w[start:end]) {
				reach[end] = true
				break
			}
		}
	}
	return reach[len(w)]
}

// randomRegex draws an expression over the alphabet with the given depth.
func randomRegex(r *rand.Rand, alphabet []rune, depth int) *Regex {
	if depth == 0 || r.IntN(4) == 0 {
		switch r.IntN(8) {
		case 0:
			return &Regex{Op: OpAny}
		case 1:
			set := []rune{alphabet[r.IntN(len(alphabet))], alphabet[r.IntN(len(alphabet))]}
			return &Regex{Op: OpClass, Set: normalizeAlphabet(set), Negated: r.IntN(2) == 0}
		case 2:
			return &Regex{Op: OpEpsilon}
		}
		return &Regex{Op: OpSymbol, Sym: alphabet[r.IntN(len(alphabet))]}
	}
	switch r.IntN(6) {
	case 0, 1:
		return &Regex{Op: OpConcat, Subs: []*Regex{randomRegex(r, alphabet, depth-1), randomRegex(r, alphabet, depth-1)}}
	case 2:
		return &Regex{Op: OpUnion, Subs: []*Regex{randomRegex(r, alphabet, depth-1), randomRegex(r, alphabet, depth-1)}}
	case 3:
		return &Regex{Op: OpStar, Subs: []*Regex{randomRegex(r, alphabet, depth-1)}}
	case 4:
		return &Regex{Op: OpPlus, Subs: []*Regex{randomRegex(r, alphabet, depth-1)}}
	}
	return &Regex{Op: OpOptional, Subs: []*Regex{randomRegex(r, alphabet, depth-1)}}
}

// goSyntax writes the expression for Go's regexp package, the reference engine.
func goSyntax(re *Regex) string {
	group := func(s string) string { return "(?:" + s + ")" }
	switch re.Op {
	case OpEmpty:
		return `[^\x00-\x{10FFFF}]`
	case OpEpsilon:
		return "(?:)"
	case OpSymbol:
		return regexp.QuoteMeta(string(re.Sym))
	case OpAny:
		return "."
	case OpClass:
		var b strings.Builder
		b.WriteByte('[')
		if re.Negated {
			b.WriteByte('^')
		}
		for _, c := range re.Set {
			b.WriteString(regexp.QuoteMeta(string(c)))
		}
		b.WriteByte(']')
		return b.String()
	case OpUnion, OpConcat:
		parts := make([]string, len(re.Subs))
		for i, s := range re.Subs {
			parts[i] = group(goSyntax(s))
		}
		sep := ""
		if re.Op == OpUnion {
			sep = "|"
		}
		return group(strings.Join(parts, sep))
	}
	return group(goSyntax(re.Subs[0])) + string("*+?"[re.Op-OpStar])
}

func TestPropertyThompsonAgreesWithGoRegexp(t *testing.T) {
	alphabet := []rune("abc")
	all := words(alphabet, 5)
	for seed := range uint64(rounds) {
		r := rand.New(rand.NewPCG(seed, 5))
		re := randomRegex(r, alphabet, 4)
		reference := regexp.MustCompile(`^(?:` + goSyntax(re) + `)$`)
		n := Thompson(re, alphabet)
		m := Minimize(Determinize(n))
		for _, w := range all {
			want := reference.MatchString(w)
			if n.Accepts(w) != want || m.Accepts(w) != want {
				t.Fatalf("seed %d, %s on %q: Go regexp says %v, the ε-NFA %v, the minimal DFA %v",
					seed, re, w, want, n.Accepts(w), m.Accepts(w))
			}
		}
		for range 50 {
			w := randomWord(r, alphabet, 12)
			if m.Accepts(w) != reference.MatchString(w) {
				t.Fatalf("seed %d, %s on %q differs from Go regexp", seed, re, w)
			}
		}
	}
}

func randomWord(r *rand.Rand, alphabet []rune, maxLen int) string {
	out := make([]rune, r.IntN(maxLen+1))
	for i := range out {
		out[i] = alphabet[r.IntN(len(alphabet))]
	}
	return string(out)
}

func TestPropertyRegexStringParsesBack(t *testing.T) {
	alphabet := []rune("ab|*(")
	for seed := range uint64(rounds) {
		r := rand.New(rand.NewPCG(seed, 6))
		re := randomRegex(r, alphabet, 4)
		again, err := ParseRegex(re.String())
		if err != nil {
			t.Fatalf("seed %d: %s does not parse back: %v", seed, re, err)
		}
		a, b := Determinize(Thompson(re, alphabet)), Determinize(Thompson(again, alphabet))
		if same, w := Equivalent(a, b); !same {
			t.Fatalf("seed %d: %s and its printed form differ on %q", seed, re, w)
		}
	}
}

func TestPropertyStateEliminationKeepsTheLanguage(t *testing.T) {
	alphabet := []rune("ab")
	for seed := range uint64(rounds) {
		r := rand.New(rand.NewPCG(seed, 7))
		m := Minimize(Determinize(randomNFA(r, alphabet)))
		re := ToRegex(m)
		back := Minimize(Determinize(Thompson(re, alphabet)))
		if !sameTable(m, back) {
			t.Fatalf("seed %d: the expression %s does not give back the automaton\n%s", seed, re, m.Format())
		}
	}
}

func TestPropertyEquivalentWitnessIsShortest(t *testing.T) {
	alphabet := []rune("ab")
	for seed := range uint64(rounds) {
		r := rand.New(rand.NewPCG(seed, 8))
		a, b := Determinize(randomNFA(r, alphabet)), Determinize(randomNFA(r, alphabet))
		same, w := Equivalent(a, b)
		if same {
			for _, x := range words(alphabet, 7) {
				if a.Accepts(x) != b.Accepts(x) {
					t.Fatalf("seed %d: called equivalent, but they differ on %q", seed, x)
				}
			}
			continue
		}
		if a.Accepts(w) == b.Accepts(w) {
			t.Fatalf("seed %d: the witness %q does not tell them apart", seed, w)
		}
		if w == "" {
			continue
		}
		for _, x := range words(alphabet, len(w)-1) {
			if a.Accepts(x) != b.Accepts(x) {
				t.Fatalf("seed %d: %q is shorter than the witness %q and also tells them apart", seed, x, w)
			}
		}
	}
}

func TestPropertyFormatRoundTrip(t *testing.T) {
	alphabet := []rune("a#\\ ε")
	for seed := range uint64(rounds) {
		r := rand.New(rand.NewPCG(seed, 9))
		n := randomNFA(r, alphabet)
		again, _, err := Parse(n.Format())
		if err != nil {
			t.Fatalf("seed %d: %v\n%s", seed, err, n.Format())
		}
		if !reflect.DeepEqual(n, again) {
			t.Fatalf("seed %d: the automaton changed on the way\n%s", seed, n.Format())
		}
	}
}

func TestPropertyTagsFollowPriority(t *testing.T) {
	// The smallest tag among the expressions that match the whole word must be the tag of the state the
	// minimal DFA ends in: this is how a lexer picks the rule of a token.
	alphabet := []rune("ab")
	all := words(alphabet, 5)
	for seed := range uint64(rounds / 3) {
		r := rand.New(rand.NewPCG(seed, 10))
		var parts []*NFA
		var refs []*regexp.Regexp
		for tag := range 1 + r.IntN(4) {
			re := randomRegex(r, alphabet, 3)
			parts = append(parts, Thompson(re, alphabet).SetTag(tag))
			refs = append(refs, regexp.MustCompile(`^(?:`+goSyntax(re)+`)$`))
		}
		m := Minimize(Determinize(Union(parts...)))
		for _, w := range all {
			want := NoTag
			for tag, ref := range refs {
				if ref.MatchString(w) {
					want = tag
					break
				}
			}
			got := NoTag
			if q, ok := m.Run(w); ok && m.Accept[q] {
				got = m.Tags[q]
			}
			if got != want {
				t.Fatalf("seed %d, word %q: tag %d, want %d", seed, w, got, want)
			}
		}
	}
}
