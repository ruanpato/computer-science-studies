package exercises

import (
	"math/big"
	"slices"
	"strings"
	"testing"

	cfg "github.com/ruanpato/computer-science-studies/theory-of-computation/context-free-grammars"
)

// counts returns how many times each letter is in a word, and whether the letters come in the order of the alphabet.
func counts(w, alphabet string) (n []int, ordered bool) {
	sorted := ""
	for _, letter := range alphabet {
		c := strings.Count(w, string(letter))
		n = append(n, c)
		sorted += strings.Repeat(string(letter), c)
	}
	return n, sorted == w
}

func isBill(w string) bool {
	n, ordered := counts(w, "cbm")
	return ordered && n[2] == n[0]+2*n[1]
}

func isCombo(w string) bool {
	n, ordered := counts(w, "cbm")
	return ordered && n[2] == n[0]*n[1]
}

func isDraw(w string) bool { return 2*strings.Count(w, "a") == len(w) }

func isUnfair(w string) bool {
	n, _ := counts(w, "abc")
	return n[0] != n[1] || n[1] != n[2]
}

func stays(w string) bool {
	_, least, _ := balance(w)
	return least == 0
}

// generates returns whether a word is in the language of a grammar, from the list of its words of up to max letters.
func generates(g *cfg.Grammar, max int) func(string) bool {
	in := map[string]bool{}
	for _, w := range cfg.Language(g, max) {
		text := ""
		for _, s := range w {
			text += s.Name
		}
		in[text] = true
	}
	return func(w string) bool { return in[w] }
}

func runs(t *testing.T, p *cfg.PDA) func(string) bool {
	return func(w string) bool {
		word, err := p.Tokenize(w)
		if err != nil {
			t.Fatal(err)
		}
		r := p.Run(word, p.Mode, cfg.DefaultLimit)
		if r.Verdict == cfg.Undecided {
			t.Fatalf("%q: no verdict", w)
		}
		return r.Verdict == cfg.Accepted
	}
}

// Each grammar and each automaton of the solutions has exactly the words of its exercise, which a few lines of Go
// define by counting.
func TestTheContextFreeLanguages(t *testing.T) {
	for _, c := range []struct {
		file, alphabet string
		max            int
		definition     func(string) bool
	}{
		{"bill.grammar", "cbm", 9, isBill},
		{"bill.pda", "cbm", 9, isBill},
		{"lawn.grammar", "oi", 12, stays},
		{"lawn-one-tree.grammar", "oi", 12, stays},
		{"draw.grammar", "ac", 12, isDraw},
		{"draw.pda", "ac", 12, isDraw},
		{"unfair.pda", "abc", 8, isUnfair},
	} {
		t.Run(c.file, func(t *testing.T) {
			var accepts func(string) bool
			if strings.HasSuffix(c.file, ".pda") {
				accepts = runs(t, stack(t, "context-free/"+c.file))
			} else {
				accepts = generates(grammar(t, "context-free/"+c.file), c.max)
			}
			check(t, c.alphabet, c.max, accepts, c.definition)
		})
	}
}

// C2. The word o^n i has n trees in the first grammar; every word of up to 12 letters has one in the second.
func TestC2TheTreesOfTheLawn(t *testing.T) {
	many, one := grammar(t, "context-free/lawn.grammar"), grammar(t, "context-free/lawn-one-tree.grammar")
	for n := 1; n <= 10; n++ {
		word, err := many.Tokenize(strings.Repeat("o", n) + "i")
		if err != nil {
			t.Fatal(err)
		}
		if got := cfg.NewChart(many, word).Count(); got.Cmp(big.NewInt(int64(n))) != 0 {
			t.Errorf("o^%d i has %s trees", n, got)
		}
	}
	if chart, _ := cfg.Ambiguity(one, 12); chart != nil {
		t.Errorf("%s has more than one tree", cfg.FormatWord(chart.Word()))
	}
}

// C3. The normal form has the same songs, the empty one included, and a derivation of n terminals in it has 2n - 1
// steps. The song is a regular language, and the expression of the solution has it.
func TestC3TheNormalFormOfTheSong(t *testing.T) {
	song := grammar(t, "context-free/song.grammar")
	normal, steps := cfg.ToCNF(song)
	if err := cfg.CheckCNF(normal); err != nil {
		t.Fatal(err)
	}
	if len(normal.Productions) != 20 || len(steps) != 6 {
		t.Errorf("%d productions after %d stages", len(normal.Productions), len(steps))
	}
	if d := cfg.Compare(song, normal, 8); d != nil {
		t.Errorf("%s is in one of them only", cfg.FormatWord(d.Word))
	}
	cyk, err := cfg.NewCYK(normal)
	if err != nil {
		t.Fatal(err)
	}
	letters := map[string]string{"la": "a", "li": "i", "fiu": "f"}
	expression := regex("(a*i?f)*a*i?")
	in := map[string]bool{}
	for _, w := range cfg.Language(song, 8) {
		text := ""
		for _, s := range w {
			text += letters[s.Name]
		}
		in[text] = true
		if len(w) == 0 {
			continue
		}
		if forms := cyk.Run(w).Tree().Leftmost(); len(forms)-1 != 2*len(w)-1 {
			t.Errorf("%s takes %d steps", cfg.FormatWord(w), len(forms)-1)
		}
	}
	check(t, "aif", 8, func(w string) bool { return in[w] }, expression.Accepts)
}

// C4. A cell of the table has the start symbol of the bills exactly when its part of the word is a bill, and the
// word of the solution has no longer bill inside it than the one the solution names.
func TestC4TheTableOfTheBill(t *testing.T) {
	normal, _ := cfg.ToCNF(grammar(t, "context-free/bill.grammar"))
	cyk, err := cfg.NewCYK(normal)
	if err != nil {
		t.Fatal(err)
	}
	const text = "ccbmmm"
	word, err := normal.Tokenize(text)
	if err != nil {
		t.Fatal(err)
	}
	table := cyk.Run(word)
	longest := ""
	for length := 1; length <= len(text); length++ {
		for i := 0; i+length <= len(text); i++ {
			part := text[i : i+length]
			has := slices.Contains(table.Cell(i, length), normal.Start)
			if has != isBill(part) {
				t.Errorf("%s: the cell has the start symbol is %v", part, has)
			}
			if has {
				longest = part
			}
		}
	}
	if longest != "cbmmm" || table.Accepted() {
		t.Errorf("the longest bill is %q", longest)
	}
}

// C5. The automaton of the draw never has a choice, and its grammar gives each word one tree.
func TestC5TheAutomatonOfTheDrawIsDeterministic(t *testing.T) {
	if a, b, choice := stack(t, "context-free/draw.pda").Choice(); choice {
		t.Errorf("both %v and %v can be taken", a, b)
	}
	if chart, _ := cfg.Ambiguity(grammar(t, "context-free/draw.grammar"), 12); chart != nil {
		t.Errorf("%s has more than one tree", cfg.FormatWord(chart.Word()))
	}
	short, err := cfg.Parse("short", `M -> "a" M "c" M | "c" M "a" M | ε`)
	if err != nil {
		t.Fatal(err)
	}
	check(t, "ac", 10, generates(short, 10), isDraw)
	if chart, _ := cfg.Ambiguity(short, 4); chart == nil || cfg.FormatWord(chart.Word()) != "acac" || chart.Count().Int64() != 2 {
		t.Error("acac should be the first word with two trees")
	}
}

// C6. For small p, every way to cut c^p b^p m^(p²) as the pumping lemma allows gives a word that is no combo when
// the two parts are written twice.
func TestC6EveryCutOfTheCombo(t *testing.T) {
	for p := 1; p <= 5; p++ {
		z := strings.Repeat("c", p) + strings.Repeat("b", p) + strings.Repeat("m", p*p)
		if !isCombo(z) {
			t.Fatalf("%s is no combo", z)
		}
		cuts := 0
		for a := 0; a <= len(z); a++ {
			for d := a + 1; d <= min(a+p, len(z)); d++ {
				for b := a; b <= d; b++ {
					for c := b; c <= d; c++ {
						v, x := z[a:b], z[c:d]
						if v+x == "" {
							continue
						}
						cuts++
						if pumped := z[:a] + v + v + z[b:c] + x + x + z[d:]; isCombo(pumped) {
							t.Errorf("p = %d: %s is a combo", p, pumped)
						}
					}
				}
			}
		}
		if cuts == 0 {
			t.Errorf("p = %d: no cuts", p)
		}
	}
}

// C7. The fair parties in alphabetical order are aⁿbⁿcⁿ, and a party is unfair exactly when it is not fair.
func TestC7TheFairParties(t *testing.T) {
	ordered := regex("a*b*c*")
	check(t, "abc", 9, func(w string) bool { return !isUnfair(w) && ordered.Accepts(w) }, func(w string) bool {
		n := len(w) / 3
		return w == strings.Repeat("a", n)+strings.Repeat("b", n)+strings.Repeat("c", n)
	})
	// Closed under the intersection with a regular language: the product of the automaton of the draw with a finite
	// automaton, as the solution describes it.
	draw, finite := stack(t, "context-free/draw.pda"), regex("a*c*").Complete()
	product := &cfg.PDA{Bottom: draw.Bottom, Mode: cfg.FinalState}
	for _, q := range draw.States {
		for _, r := range finite.Names {
			product.States = append(product.States, q+"/"+r)
			product.Accept = append(product.Accept, false)
		}
	}
	at := func(q, r int) int { return q*finite.NumStates() + r }
	product.Start = at(draw.Start, finite.Start)
	for r := range finite.NumStates() {
		for q, accepts := range draw.Accept {
			product.Accept[at(q, r)] = accepts && finite.Accept[r]
		}
		for _, m := range draw.Moves {
			to := r
			if !m.Epsilon() {
				to, _ = finite.Step(r, []rune(m.Input.Name)[0])
			}
			product.Moves = append(product.Moves, cfg.Move{From: at(m.From, r), Input: m.Input, Top: m.Top, To: at(m.To, to), Push: m.Push})
		}
	}
	check(t, "ac", 10, runs(t, product), func(w string) bool {
		return isDraw(w) && w == strings.Repeat("a", len(w)/2)+strings.Repeat("c", len(w)/2)
	})
}
