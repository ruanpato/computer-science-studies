package automata

import (
	"errors"
	"reflect"
	"slices"
	"strings"
	"testing"
)

func mustParse(t *testing.T, text string) (*NFA, Kind) {
	t.Helper()
	n, kind, err := Parse(text)
	if err != nil {
		t.Fatalf("Parse: %v", err)
	}
	return n, kind
}

func mustDFA(t *testing.T, text string) *DFA {
	t.Helper()
	n, _ := mustParse(t, text)
	d, err := n.ToDFA()
	if err != nil {
		t.Fatalf("ToDFA: %v", err)
	}
	return d
}

func fromRegex(t *testing.T, expr string) *NFA {
	t.Helper()
	re, err := ParseRegex(expr)
	if err != nil {
		t.Fatalf("ParseRegex(%q): %v", expr, err)
	}
	return Thompson(re, nil)
}

// sameTable reports whether two DFAs have the same start, accepting states, tags and moves, whatever
// their state names.
func sameTable(a, b *DFA) bool {
	return a.Start == b.Start && slices.Equal(a.Accept, b.Accept) && slices.Equal(a.Tags, b.Tags) &&
		slices.Equal(a.Alphabet, b.Alphabet) && reflect.DeepEqual(a.Delta, b.Delta)
}

const coffee = `
# quarters and half coins, one real exactly
kind     dfa
alphabet q h
start    broke
accept   espresso
broke    q -> c25
broke    h -> c50
c25      q -> c50
c25      h -> c75
c50      q -> c75
c50      h -> espresso
c75      q -> espresso
`

const zorg = `
kind enfa
alphabet + - 0 1 .
states begin sign int point frac
start begin
accept int frac
begin ε -> sign
begin + -> sign
begin - -> sign
sign 0 -> int
sign 1 -> int
int 0 -> int
int 1 -> int
int . -> point
point 0 -> frac
point 1 -> frac
frac 0 -> frac
frac 1 -> frac
`

func TestParseReadsEveryLine(t *testing.T) {
	n, kind := mustParse(t, coffee)
	if kind != KindDFA {
		t.Errorf("kind = %v, want dfa", kind)
	}
	if got := strings.Join(n.Names, " "); got != "broke espresso c25 c50 c75" {
		t.Errorf("states in order of appearance = %q", got)
	}
	if string(n.Alphabet) != "hq" {
		t.Errorf("alphabet = %q, want sorted hq", string(n.Alphabet))
	}
	if n.Names[n.Start] != "broke" || !n.Accept[1] || n.Accept[0] {
		t.Errorf("start or accepting states are wrong: %+v", n)
	}
}

func TestParseStatesLineFixesTheOrder(t *testing.T) {
	n, kind := mustParse(t, zorg)
	if kind != KindENFA || n.Kind() != KindENFA {
		t.Errorf("kind = %v and %v, want enfa", kind, n.Kind())
	}
	if got := strings.Join(n.Names, " "); got != "begin sign int point frac" {
		t.Errorf("states = %q", got)
	}
}

func TestParseSymbolsWithEscapes(t *testing.T) {
	n, _ := mustParse(t, "start a\na \\s -> b\na \\# -> b\na \\ε -> b\na \\\\ -> b\na eps -> b\n")
	if want := []rune{' ', '#', '\\', 'ε'}; !slices.Equal(n.Alphabet, want) {
		t.Errorf("alphabet = %q, want %q", n.Alphabet, want)
	}
	if !slices.Equal(n.Delta[0][Epsilon], []int{1}) {
		t.Errorf("eps is not an ε-move")
	}
	again, _ := mustParse(t, n.Format())
	if !reflect.DeepEqual(again, n) {
		t.Errorf("Format and Parse do not round-trip:\n%s", n.Format())
	}
}

func TestParseErrorsSayWhereAndWhat(t *testing.T) {
	cases := []struct{ text, want string }{
		{"a x -> b\n", "line 1: no start state"},
		{"start a\nkind dfa\na x -> b c\n", "the file says dfa, but the automaton is an nfa"},
		{"start a\nkind nfa\na ε -> b\n", "declare it enfa"},
		{"start a\nalphabet x\na y -> b\n", "line 3: symbol y is not in the alphabet"},
		{"start a\na xy -> b\n", `line 2: "xy" is not a symbol`},
		{"start a\nfinal a\n", `line 2: "final" is not a keyword`},
		{"start a\na x ->\n", "line 2: the move has no target state"},
		{"start a\nstart b\n", "line 2: there is already a start state"},
		{"start a\ntag a 1\n", "has a tag but does not accept"},
		{"start a\naccept a\ntag a -1\n", "line 3: the tag \"-1\" is not a number"},
		{"start a\nstates a\n", "line 2: the states line must come before"},
		{"kind zfa\nstart a\n", `line 1: unknown kind "zfa"`},
	}
	for _, c := range cases {
		_, _, err := Parse(c.text)
		var pe *ParseError
		if !errors.As(err, &pe) || !strings.Contains(err.Error(), c.want) {
			t.Errorf("Parse(%q) error = %v, want one with %q", c.text, err, c.want)
		}
	}
}

func TestKindIsTheMostSpecificModel(t *testing.T) {
	cases := map[string]Kind{
		"start a\na x -> b\n":         KindDFA,
		"start a\na x -> a b\n":       KindNFA,
		"start a\na ε -> b\n":         KindENFA,
		"start a\naccept a\n":         KindDFA,
		"kind enfa\nstart a\n":        KindENFA, // a file may declare a wider kind
		"kind nfa\na x -> b\nstart a": KindNFA,
	}
	for text, want := range cases {
		if _, kind := mustParse(t, text); kind != want {
			t.Errorf("Parse(%q) kind = %v, want %v", text, kind, want)
		}
	}
}

func TestDFAAcceptsAndTraces(t *testing.T) {
	d := mustDFA(t, coffee)
	for word, want := range map[string]bool{"qqqq": true, "hh": true, "qhq": true, "hqq": true, "qhh": false, "": false, "hhq": false, "x": false} {
		if got := d.Accepts(word); got != want {
			t.Errorf("Accepts(%q) = %v, want %v", word, got, want)
		}
	}
	steps := d.Trace("hhq")
	if len(steps) != 4 || d.Names[steps[2].States[0]] != "espresso" || steps[3].States != nil {
		t.Errorf("Trace(hhq) = %+v, want start, c50, espresso, then no state", steps)
	}
}

func TestEpsilonNFAAcceptsAndTraces(t *testing.T) {
	n, _ := mustParse(t, zorg)
	for word, want := range map[string]bool{"-101.01": true, "11": true, "+0": true, "1.": false, ".1": false, "--1": false, "": false} {
		if got := n.Accepts(word); got != want {
			t.Errorf("Accepts(%q) = %v, want %v", word, got, want)
		}
	}
	steps := n.Trace("1.")
	if got := n.SetName(steps[0].States); got != "{begin,sign}" {
		t.Errorf("the run starts in %s, want the ε-closure {begin,sign}", got)
	}
}

func TestEpsilonClosureFollowsChains(t *testing.T) {
	n := NewNFA(nil)
	for range 5 {
		n.AddState("", false)
	}
	n.AddTransition(0, Epsilon, 1)
	n.AddTransition(1, Epsilon, 2)
	n.AddTransition(2, Epsilon, 0)
	n.AddTransition(3, Epsilon, 4)
	if got := n.EpsilonClosure([]int{0}); !slices.Equal(got, []int{0, 1, 2}) {
		t.Errorf("closure of {0} = %v, want [0 1 2]", got)
	}
	if got := n.EpsilonClosure([]int{3, 1}); !slices.Equal(got, []int{0, 1, 2, 3, 4}) {
		t.Errorf("closure of {3,1} = %v", got)
	}
}

func TestSubsetConstructionOfTheTextbookExpression(t *testing.T) {
	// (a|b)*abb: Thompson's construction gives 14 states here, and the subset construction 5 DFA
	// states, as in the classic worked example.
	n := fromRegex(t, "(a|b)*abb")
	d, steps := DeterminizeTrace(n)
	if d.NumStates() != 5 {
		t.Errorf("DFA has %d states, want 5", d.NumStates())
	}
	if len(steps) != 10 {
		t.Errorf("trace has %d steps, want 10 (5 states × 2 symbols)", len(steps))
	}
	news := 0
	for _, s := range steps {
		if s.New {
			news++
		}
	}
	if news != 4 {
		t.Errorf("%d steps found a new state, want 4 (the start is not found by a step)", news)
	}
}

func TestSubsetConstructionNamesStatesBySets(t *testing.T) {
	n, _ := mustParse(t, zorg)
	d := Determinize(n)
	if d.Names[d.Start] != "{begin,sign}" {
		t.Errorf("start = %s", d.Names[d.Start])
	}
	if d.NumStates() != 5 {
		t.Errorf("DFA of zorg has %d states, want 5: {begin,sign} {sign} {int} {point} {frac}", d.NumStates())
	}
}

func TestMinimizeMergesEquivalentStates(t *testing.T) {
	turnstile := mustDFA(t, `
start locked
accept open tipped
locked c -> open
locked p -> locked
open c -> tipped
open p -> relocked
tipped c -> open
tipped p -> locked
relocked c -> tipped
relocked p -> relocked
`)
	m, ref := MinimizeTrace(turnstile)
	if m.NumStates() != 2 || len(ref.Rounds) != 1 {
		t.Fatalf("minimal turnstile has %d states after %d rounds, want 2 after 1", m.NumStates(), len(ref.Rounds))
	}
	if got := strings.Join(m.Names, " "); got != "{locked,relocked} {open,tipped}" {
		t.Errorf("names = %q", got)
	}
}

func TestMinimizeDropsUnreachableAndDeadStates(t *testing.T) {
	d := mustDFA(t, "start a\naccept b\na x -> b\nb x -> trap\ntrap x -> trap\nlost x -> b\n")
	m := Minimize(d)
	if m.NumStates() != 2 {
		t.Errorf("minimal DFA has %d states, want 2 (a and b): %v", m.NumStates(), m.Names)
	}
	c := MinimizeComplete(d)
	if c.NumStates() != 3 || !c.IsComplete() {
		t.Errorf("minimal complete DFA has %d states, want 3 with the dead state", c.NumStates())
	}
}

func TestMinimizeOfTheEmptyLanguage(t *testing.T) {
	m := Minimize(mustDFA(t, "start a\na x -> b\n"))
	if m.NumStates() != 1 || m.Accept[0] || len(m.Delta[0]) != 0 {
		t.Errorf("minimal DFA of the empty language = %+v, want one rejecting state with no moves", m)
	}
}

func TestMinimizeKeepsTagsApart(t *testing.T) {
	// if and identifiers: both accept "if", but tag 0 must win and tag 1 must stay apart.
	keyword := Thompson(MustParseRegex("if"), nil).SetTag(0)
	ident := Thompson(MustParseRegex("[a-z]+"), nil).SetTag(1)
	m := Minimize(Determinize(Union(keyword, ident)))
	tagOf := func(w string) int {
		q, ok := m.Run(w)
		if !ok || !m.Accept[q] {
			return NoTag
		}
		return m.Tags[q]
	}
	for word, want := range map[string]int{"if": 0, "i": 1, "iff": 1, "x": 1, "": NoTag} {
		if got := tagOf(word); got != want {
			t.Errorf("tag of %q = %d, want %d", word, got, want)
		}
	}
}

func TestClosureOperations(t *testing.T) {
	a, b := fromRegex(t, "ab"), fromRegex(t, "c*")
	cases := []struct {
		name string
		n    *NFA
		yes  []string
		no   []string
	}{
		{"union", Union(a, b), []string{"ab", "", "ccc"}, []string{"abc", "a"}},
		{"concat", Concat(a, b), []string{"ab", "abcc"}, []string{"", "cab", "a"}},
		{"star", Star(a), []string{"", "ab", "abab"}, []string{"a", "aba", "ba"}},
	}
	for _, c := range cases {
		for _, w := range c.yes {
			if !c.n.Accepts(w) {
				t.Errorf("%s rejects %q", c.name, w)
			}
		}
		for _, w := range c.no {
			if c.n.Accepts(w) {
				t.Errorf("%s accepts %q", c.name, w)
			}
		}
	}
}

func TestProductOperations(t *testing.T) {
	evenA := mustDFA(t, "start e\naccept e\ne a -> o\ne b -> e\no a -> e\no b -> o\n")
	endsB := Determinize(fromRegex(t, "(a|b)*b"))
	both := Intersect(evenA, endsB)
	notEven := Complement(evenA, nil)
	diff := Difference(evenA, endsB)
	for _, w := range []string{"", "a", "b", "ab", "aab", "aba", "bb", "abab"} {
		even := strings.Count(w, "a")%2 == 0
		ends := strings.HasSuffix(w, "b")
		if both.Accepts(w) != (even && ends) {
			t.Errorf("intersection on %q", w)
		}
		if notEven.Accepts(w) != !even {
			t.Errorf("complement on %q", w)
		}
		if diff.Accepts(w) != (even && !ends) {
			t.Errorf("difference on %q", w)
		}
	}
}

func TestComplementOverAWiderAlphabet(t *testing.T) {
	d := Determinize(fromRegex(t, "a*"))
	c := Complement(d, []rune("ab"))
	if !c.Accepts("b") || !c.Accepts("ab") || c.Accepts("aa") {
		t.Errorf("complement of a* over {a,b} is wrong")
	}
}

func TestEquivalentGivesAShortestWitness(t *testing.T) {
	cases := []struct {
		a, b string
		same bool
		word string
	}{
		{"(a|b)*", "(a*b*)*", true, ""},
		{"a*b*", "(ab)*", false, "a"},
		{"(a|b)*abb", "(a|b)*bb", false, "bb"},
		{"a+", "aa*", true, ""},
		{"a?", "ε|a", true, ""},
		{"∅", "a", false, "a"},
	}
	for _, c := range cases {
		same, word := Equivalent(Determinize(fromRegex(t, c.a)), Determinize(fromRegex(t, c.b)))
		if same != c.same || word != c.word {
			t.Errorf("Equivalent(%s, %s) = %v, %q; want %v, %q", c.a, c.b, same, word, c.same, c.word)
		}
	}
}

func TestRegexParsesPrecedence(t *testing.T) {
	cases := map[string]string{
		"ab|c":       "ab|c",
		"a(b|c)":     "a(b|c)",
		"(ab)*":      "(ab)*",
		"ab*":        "ab*",
		"((a))":      "a",
		"a**":        "a**",
		"":           "ε",
		"a|":         "a|ε",
		"()":         "ε",
		"[cba]":      "[a-c]",
		"[a-cx]":     "[a-cx]",
		"[^ab]":      "[^ab]",
		`\(\)\|`:     `\(\)\|`,
		`\n\t`:       `\n\t`,
		"[-a]":       `[\-a]`,
		"a.b":        "a.b",
		"ε|∅":        "ε|∅",
		`[\]a]`:      `[\]a]`,
		"x+y?":       "x+y?",
		"(a|b)(c|d)": "(a|b)(c|d)",
	}
	for src, want := range cases {
		re, err := ParseRegex(src)
		if err != nil {
			t.Errorf("ParseRegex(%q): %v", src, err)
			continue
		}
		if got := re.String(); got != want {
			t.Errorf("ParseRegex(%q).String() = %q, want %q", src, got, want)
		}
	}
}

func TestRegexErrorsSayWhereAndWhat(t *testing.T) {
	cases := map[string]string{
		"(ab":   "column 1: this ( is never closed",
		"ab)":   "column 3: unexpected ')'",
		"*a":    `column 1: '*' has nothing to repeat`,
		"a|+":   `column 3: '+' has nothing to repeat`,
		"[ab":   "column 1: this [ is never closed",
		"[]":    "column 2: empty class",
		"[z-a]": "column 5: range z-a is backwards",
		`a\`:    "column 2: a backslash ends the expression",
		`\d`:    `column 1: unknown escape \d`,
		"]":     "column 1: unexpected ]",
	}
	for src, want := range cases {
		_, err := ParseRegex(src)
		var se *SyntaxError
		if !errors.As(err, &se) || err.Error() != want && !strings.HasPrefix(err.Error(), want) {
			t.Errorf("ParseRegex(%q) error = %v, want %q", src, err, want)
		}
	}
}

func TestThompsonBuildsOneFragmentPerOperator(t *testing.T) {
	cases := map[string]int{"a": 2, "ab": 4, "a|b": 6, "a*": 4, "(a|b)*abb": 14, "ε": 2, "∅": 2}
	for expr, states := range cases {
		n := fromRegex(t, expr)
		if n.NumStates() != states {
			t.Errorf("Thompson(%s) has %d states, want %d", expr, n.NumStates(), states)
		}
		accepting := 0
		for _, a := range n.Accept {
			if a {
				accepting++
			}
		}
		if accepting != 1 {
			t.Errorf("Thompson(%s) has %d accepting states, want 1", expr, accepting)
		}
	}
}

func TestThompsonAlphabet(t *testing.T) {
	n := Thompson(MustParseRegex("[^a]"), []rune("abc"))
	if !n.Accepts("b") || !n.Accepts("c") || n.Accepts("a") || n.Accepts("d") {
		t.Errorf("[^a] over {a,b,c} is wrong")
	}
	dot := Thompson(MustParseRegex("."), nil)
	if !dot.Accepts("~") || !dot.Accepts("\n") || dot.Accepts("é") {
		t.Errorf(". without an alphabet should mean the printable ASCII, tab and newline")
	}
	if got := Thompson(MustParseRegex("ab"), []rune("xyz")).Alphabet; string(got) != "abxyz" {
		t.Errorf("alphabet = %q, want the given one joined with the symbols", string(got))
	}
}

func TestToRegexOfSmallAutomata(t *testing.T) {
	cases := map[string]string{
		"(a|b)*":  "[ab]*",
		"ab":      "ab",
		"aa*":     "a+",
		"a|ε":     "a?",
		"∅":       "∅",
		"":        "ε",
		"(ab)*":   "(ab)*",
		"a(b|c)d": "a[bc]d",
	}
	for expr, want := range cases {
		got := ToRegex(Minimize(Determinize(fromRegex(t, expr)))).String()
		if got != want {
			t.Errorf("ToRegex of %s = %s, want %s", expr, got, want)
		}
	}
}

func TestFormatRoundTrip(t *testing.T) {
	for _, text := range []string{coffee, zorg} {
		n, _ := mustParse(t, text)
		again, kind := mustParse(t, n.Format())
		if !reflect.DeepEqual(again, n) || kind != n.Kind() {
			t.Errorf("Format and Parse do not round-trip:\n%s", n.Format())
		}
	}
}

func TestFormatWritesTags(t *testing.T) {
	n := fromRegex(t, "x").SetTag(7)
	if !strings.Contains(n.Format(), "tag      q1 7\n") {
		t.Errorf("Format does not write the tag:\n%s", n.Format())
	}
}

func TestDotDrawsEveryStateAndEdge(t *testing.T) {
	d := mustDFA(t, coffee)
	dot := d.Dot("coffee")
	for _, want := range []string{`digraph "coffee" {`, `s1 [label="espresso", shape=doublecircle];`, `__start -> s0;`, `s0 -> s2 [label="q"];`} {
		if !strings.Contains(dot, want) {
			t.Errorf("Dot lacks %q:\n%s", want, dot)
		}
	}
	n := Thompson(MustParseRegex("a|b"), nil)
	if !strings.Contains(n.Dot("ab"), `[label="ε"]`) {
		t.Errorf("Dot does not label ε-moves")
	}
	merged := Determinize(fromRegex(t, "[ab]"))
	if !strings.Contains(merged.Dot("x"), `[label="a,b"]`) {
		t.Errorf("Dot does not join symbols with the same target:\n%s", merged.Dot("x"))
	}
}

func TestToDFARefusesAnNFA(t *testing.T) {
	n, _ := mustParse(t, "start a\na x -> a b\n")
	if _, err := n.ToDFA(); err == nil || !strings.Contains(err.Error(), "determinise it first") {
		t.Errorf("ToDFA of an nfa: error = %v", err)
	}
}

func TestCompleteAddsOneDeadState(t *testing.T) {
	d := mustDFA(t, "start a\nalphabet x y\naccept b\na x -> b\n")
	c := d.Complete()
	if c.NumStates() != 3 || !c.IsComplete() || c.Names[2] != "dead" {
		t.Errorf("Complete: %d states, names %v", c.NumStates(), c.Names)
	}
	if d.IsComplete() || d.NumStates() != 2 {
		t.Errorf("Complete changed its receiver")
	}
	named := mustDFA(t, "start dead\na x -> b\ndead y -> a\n")
	if got := named.Complete().Names; got[len(got)-1] != "dead1" {
		t.Errorf("the dead state takes a name already in use: %v", got)
	}
}
