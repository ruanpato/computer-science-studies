package exercises

import (
	"fmt"
	"slices"
	"strings"
	"testing"

	"github.com/ruanpato/computer-science-studies/theory-of-computation/automata"
)

// words calls f with every word over the alphabet of up to max symbols, the shortest first.
func words(alphabet string, max int, f func(string)) {
	level := []string{""}
	for n := 0; ; n++ {
		for _, w := range level {
			f(w)
		}
		if n == max {
			return
		}
		next := make([]string, 0, len(level)*len(alphabet))
		for _, w := range level {
			for _, symbol := range alphabet {
				next = append(next, w+string(symbol))
			}
		}
		level = next
	}
}

// check compares what accepts says with the definition of a language, on every word of up to max symbols.
func check(t *testing.T, alphabet string, max int, accepts, definition func(string) bool) {
	t.Helper()
	in, out := 0, 0
	words(alphabet, max, func(w string) {
		want := definition(w)
		if want {
			in++
		} else {
			out++
		}
		if accepts(w) != want {
			t.Fatalf("%q: accepted is %v, and the definition says %v", w, !want, want)
		}
	})
	if in == 0 || out == 0 {
		t.Fatalf("%d words accepted and %d rejected: the comparison says nothing", in, out)
	}
}

// balance is how many o there are for each i at the end of a word, and the least and the most on the way.
func balance(w string) (end, least, most int) {
	for _, r := range w {
		if r == 'o' {
			end++
		} else {
			end--
		}
		least, most = min(least, end), max(most, end)
	}
	return end, least, most
}

// value is the remainder of a number in binary, the empty word being 0.
func value(bits string, m int) int {
	n := 0
	for _, b := range bits {
		n = (2*n + int(b-'0')) % m
	}
	return n
}

func reversed(w string) string {
	r := []rune(w)
	slices.Reverse(r)
	return string(r)
}

func isTicket(w string) bool { return w != "" && w == strings.Repeat("hd", len(w)/2) }

// Each automaton of the solutions accepts exactly the words of its exercise, which a few lines of Go define without
// automata.
func TestTheRegularLanguages(t *testing.T) {
	for _, c := range []struct {
		file, alphabet string
		max            int
		definition     func(string) bool
	}{
		{"lake-gate.fa", "oi", 14, func(w string) bool {
			end, least, most := balance(w)
			return end == 0 && least == 0 && most <= 2
		}},
		{"alarm.fa", "ar", 14, func(w string) bool { return strings.Contains(w, "aa") || strings.Contains(w, "rr") }},
		{"coffee-and-milk.fa", "cm", 14, func(w string) bool {
			return !strings.HasPrefix(w, "m") && !strings.Contains(w, "mm")
		}},
		{"knock-to-knock.fa", "kp", 14, func(w string) bool { return strings.HasPrefix(w, "k") && strings.HasSuffix(w, "k") }},
		{"long-pause.fa", "kp", 14, func(w string) bool { return strings.Contains(w, "pp") }},
		{"no-long-pause.fa", "kp", 14, func(w string) bool { return !strings.Contains(w, "pp") }},
		{"secret-knock.fa", "kp", 14, func(w string) bool {
			return strings.HasPrefix(w, "k") && strings.HasSuffix(w, "k") && !strings.Contains(w, "pp")
		}},
		{"multiples-of-3.fa", "01", 14, func(w string) bool { return value(w, 3) == 0 }},
		{"multiples-of-5.fa", "01", 14, func(w string) bool { return value(w, 5) == 0 }},
		{"multiples-of-5-backwards.fa", "01", 14, func(w string) bool { return value(reversed(w), 5) == 0 }},
		{"ticket.fa", "hd", 14, isTicket},
		{"stained-ticket.fa", "hd", 13, func(w string) bool {
			// Put a symbol in each place: some result has to be a ticket.
			for i := range len(w) + 1 {
				if isTicket(w[:i]+"h"+w[i:]) || isTicket(w[:i]+"d"+w[i:]) {
					return true
				}
			}
			return false
		}},
	} {
		t.Run(c.file, func(t *testing.T) {
			check(t, c.alphabet, c.max, automaton(t, "regular/"+c.file).Accepts, c.definition)
		})
	}
}

func complete(d *automata.DFA) int { return automata.MinimizeComplete(d).NumStates() }

func equal(t *testing.T, a, b *automata.DFA) {
	t.Helper()
	if same, word := automata.Equivalent(a, b); !same {
		t.Errorf("%q tells the two automata apart", word)
	}
}

func regex(expression string) *automata.DFA {
	return automata.Determinize(automata.Thompson(automata.MustParseRegex(expression), nil))
}

// R1. The words in the table of the solution tell the four states of the complete automaton apart, and a gate for k
// capybaras needs k + 2 states.
func TestR1EveryStateOfTheGateIsNeeded(t *testing.T) {
	gate := dfa(t, "regular/lake-gate.fa")
	if n := complete(gate); n != 4 {
		t.Errorf("%d states", n)
	}
	prefixes := []string{"", "o", "oo", "ooo"}
	for _, c := range []struct {
		i, j int
		word string
	}{{0, 1, ""}, {0, 2, ""}, {0, 3, ""}, {1, 2, "i"}, {1, 3, "i"}, {2, 3, "ii"}} {
		if gate.Accepts(prefixes[c.i]+c.word) == gate.Accepts(prefixes[c.j]+c.word) {
			t.Errorf("%q does not tell %q and %q apart", c.word, prefixes[c.i], prefixes[c.j])
		}
	}
	for k := range 12 {
		d := automata.NewDFA([]rune("oi"))
		for n := range k + 1 {
			d.AddState(fmt.Sprint(n), n == 0)
		}
		for n := range k {
			d.SetTransition(n, 'o', n+1)
			d.SetTransition(n+1, 'i', n)
		}
		if got := complete(d); got != k+2 {
			t.Errorf("a gate for %d: %d states", k, got)
		}
	}
}

// R2. The sizes in the solution: 5 states by the subset construction and 4 in the minimal automaton.
func TestR2TheSizesOfTheAlarm(t *testing.T) {
	d := dfa(t, "regular/alarm.fa")
	if d.NumStates() != 5 || complete(d) != 4 {
		t.Errorf("%d and %d states", d.NumStates(), complete(d))
	}
}

// R3. The expressions of the solution have the same words: the one of the orders, the one of the equations and the
// steps on the way.
func TestR3TheExpressionsOfTheOrders(t *testing.T) {
	d := dfa(t, "regular/coffee-and-milk.fa")
	for _, expression := range []string{"(c|cm)*", "(c+m)*c*", "(c+m)*(ε|c+)", "(cm?)*"} {
		equal(t, d, regex(expression))
	}
	enfa := automata.Thompson(automata.MustParseRegex("(c|cm)*"), nil)
	if enfa.NumStates() != 10 || automata.Determinize(enfa).NumStates() != 3 || automata.Minimize(d).NumStates() != 2 {
		t.Error("the sizes are not 10, 3 and 2")
	}
}

// R4. The product has 8 pairs out of 12 and the minimal automaton 2 states, and exchanging the accepting states of
// the NFA is no complement.
func TestR4TheProductAndTheComplement(t *testing.T) {
	first, pause := dfa(t, "regular/knock-to-knock.fa"), automaton(t, "regular/long-pause.fa")
	second := automata.Complement(automata.Determinize(pause), nil)
	equal(t, second, dfa(t, "regular/no-long-pause.fa"))
	product := automata.Intersect(first, dfa(t, "regular/no-long-pause.fa"))
	if product.NumStates() != 8 || automata.Minimize(product).NumStates() != 2 {
		t.Errorf("%d and %d states", product.NumStates(), automata.Minimize(product).NumStates())
	}
	equal(t, product, dfa(t, "regular/secret-knock.fa"))
	equal(t, product, regex("k(p?k)*"))

	exchanged := pause.Clone()
	for q := range exchanged.Accept {
		exchanged.Accept[q] = !exchanged.Accept[q]
	}
	if !pause.Accepts("pp") || !exchanged.Accepts("pp") {
		t.Error("the NFA and the one with the accepting states exchanged should both accept pp")
	}
	words("kp", 8, func(w string) {
		if !exchanged.Accepts(w) {
			t.Errorf("the NFA with the accepting states exchanged rejects %q", w)
		}
	})
}

// R5. The files are the general construction, the automaton of the multiples of 3 is its own reverse, and the
// shortest difference for 5 is the one of the solution. For odd m, the multiples of m read backwards are the
// multiples of m when m is 1 or 3, and for no other m up to 41.
func TestR5TheMultiplesReadBackwards(t *testing.T) {
	three, five := dfa(t, "regular/multiples-of-3.fa"), dfa(t, "regular/multiples-of-5.fa")
	equal(t, three, Multiples(3))
	equal(t, five, Multiples(5))
	equal(t, dfa(t, "regular/multiples-of-5-backwards.fa"), automata.Determinize(Reverse(five)))
	for q := range 3 {
		for _, symbol := range "01" {
			if to := three.Delta[q][symbol]; three.Delta[to][symbol] != q {
				t.Errorf("on %c, r%d goes to r%d and r%d does not come back", symbol, q, to, to)
			}
		}
	}
	for m := 1; m <= 41; m += 2 {
		d := Multiples(m)
		same, word := automata.Equivalent(d, automata.Determinize(Reverse(d)))
		if same != (m == 1 || m == 3) {
			t.Errorf("m = %d: the same words is %v (%s)", m, same, word)
		}
		if m > 3 {
			// The words of the proof: a 1 in place 1, and m - 2 of them in places where a 1 is worth 1.
			order := 1
			for n := 2 % m; n != 1; n = 2 * n % m {
				order++
			}
			bits := []byte(strings.Repeat("0", order*(m-2)+2))
			bits[1] = '1'
			for i := range m - 2 {
				bits[order*(i+1)] = '1'
			}
			w := string(bits) // place 0 first
			if value(reversed(w), m) != 0 || value(w, m) == 0 {
				t.Errorf("m = %d: the word of the proof does not do", m)
			}
		}
	}
}

// R6. The file has the words that the general construction gives, for the ticket; for the other automata of the
// exercises, the construction gives each word without one of its symbols.
func TestR6AStainOnAnyTicket(t *testing.T) {
	equal(t, dfa(t, "regular/stained-ticket.fa"), automata.Determinize(Stain(dfa(t, "regular/ticket.fa"))))
	equal(t, dfa(t, "regular/stained-ticket.fa"), regex("(hd)*(h|d)(hd)*"))
	for _, file := range []string{"lake-gate.fa", "alarm.fa", "coffee-and-milk.fa", "secret-knock.fa", "multiples-of-5.fa"} {
		d := dfa(t, "regular/"+file)
		stained := Stain(d)
		check(t, string(d.Alphabet), 10, stained.Accepts, func(w string) bool {
			for i := range len(w) + 1 {
				for _, symbol := range d.Alphabet {
					if d.Accepts(w[:i] + string(symbol) + w[i:]) {
						return true
					}
				}
			}
			return false
		})
	}
}

// R7. For small p, every way to cut o^p i^p as the pumping lemma allows gives a word with a wrong balance when the
// middle part is repeated; and no two of the prefixes o^n can share a state.
func TestR7EveryCutOfTheGateWithoutALimit(t *testing.T) {
	returns := func(w string) bool {
		end, least, _ := balance(w)
		return end == 0 && least == 0
	}
	cuts := 0
	for p := 1; p <= 12; p++ {
		w := strings.Repeat("o", p) + strings.Repeat("i", p)
		if !returns(w) {
			t.Fatalf("%s is not in the language", w)
		}
		for end := 1; end <= p; end++ {
			for begin := range end {
				cuts++
				if pumped := w[:begin] + strings.Repeat(w[begin:end], 2) + w[end:]; returns(pumped) {
					t.Errorf("p = %d: %s stays in the language", p, pumped)
				}
			}
		}
	}
	if cuts != 364 {
		t.Errorf("%d cuts", cuts)
	}
	for m := range 12 {
		for n := range m {
			tail := strings.Repeat("i", n)
			if !returns(strings.Repeat("o", n)+tail) || returns(strings.Repeat("o", m)+tail) {
				t.Errorf("%s does not tell %d and %d apart", tail, n, m)
			}
		}
	}
}

// R8. For small p, every cut of o^p i^(p + p!) leaves the language of the different counts when the middle part, of
// k symbols, is repeated 1 + p!/k times.
func TestR8EveryCutOfTheDifferentCounts(t *testing.T) {
	factorial := 1
	for p := 1; p <= 6; p++ {
		factorial *= p
		w := strings.Repeat("o", p) + strings.Repeat("i", p+factorial)
		for end := 1; end <= p; end++ {
			for begin := range end {
				k := end - begin
				pumped := w[:begin] + strings.Repeat(w[begin:end], 1+factorial/k) + w[end:]
				if n, _, _ := balance(pumped); n != 0 || factorial%k != 0 {
					t.Errorf("p = %d, k = %d: %d o more than i", p, k, n)
				}
			}
		}
	}
	// What is left of the complement after the intersection with o*i* is o^n i^n.
	ordered := regex("o*i*")
	check(t, "oi", 12, func(w string) bool {
		n, _, _ := balance(w)
		return n == 0 && ordered.Accepts(w)
	}, func(w string) bool { return w == strings.Repeat("o", len(w)/2)+strings.Repeat("i", len(w)/2) })
}
