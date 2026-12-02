package cfg_test

import (
	"fmt"
	"math/rand/v2"
	"slices"
	"testing"

	cfg "github.com/ruanpato/computer-science-studies/theory-of-computation/context-free-grammars"
)

var (
	a = cfg.Symbol{Kind: cfg.Literal, Name: "a"}
	b = cfg.Symbol{Kind: cfg.Literal, Name: "b"}
)

// randomGrammar draws a grammar over a and b with up to four non-terminals, and up to three alternatives of
// up to three symbols each. Useless symbols, ε, unit cycles, every kind of left recursion and the empty
// language all come up.
func randomGrammar(r *rand.Rand) *cfg.Grammar {
	n := 1 + r.IntN(4)
	nt := func(i int) cfg.Symbol { return cfg.Symbol{Kind: cfg.Nonterminal, Name: string(rune('S' + i))} }
	g := &cfg.Grammar{Start: nt(0)}
	for i := range n {
		for range 1 + r.IntN(3) {
			p := cfg.Production{Left: nt(i)}
			for range r.IntN(4) {
				switch r.IntN(4) {
				case 0:
					p.Right = append(p.Right, a)
				case 1:
					p.Right = append(p.Right, b)
				default:
					p.Right = append(p.Right, nt(r.IntN(n)))
				}
			}
			if !slices.ContainsFunc(g.Productions, func(q cfg.Production) bool { return q.String() == p.String() }) {
				g.Productions = append(g.Productions, p)
			}
		}
	}
	return g
}

func eachGrammar(t *testing.T, count int, check func(g *cfg.Grammar)) {
	for seed := range uint64(count) {
		g := randomGrammar(rand.New(rand.NewPCG(seed, 95)))
		check(g)
		if t.Failed() {
			t.Fatalf("seed %d:\n%s", seed, g.Format())
		}
	}
}

// allWords lists the words over a and b up to a length, shortest first.
func allWords(maxLen int) [][]cfg.Symbol {
	out := [][]cfg.Symbol{{}}
	for i := 0; i < len(out); i++ {
		if len(out[i]) < maxLen {
			out = append(out, append(slices.Clone(out[i]), a), append(slices.Clone(out[i]), b))
		}
	}
	return out
}

func leftmostNonterminal(form []cfg.Symbol) int {
	return slices.IndexFunc(form, func(s cfg.Symbol) bool { return !s.Terminal() })
}

// bruteForce lists the words of a grammar up to a length by rewriting the leftmost non-terminal in every
// possible way. It drops the sentential forms that already have too many terminals, and those longer than
// maxForm, so it can miss words that need long forms on the way. complete is true when it dropped none of
// the second kind: then the list is exact.
func bruteForce(g *cfg.Grammar, maxLen, maxForm int) (found map[string]bool, complete bool) {
	found, complete = map[string]bool{}, true
	queue := [][]cfg.Symbol{{g.Start}}
	seen := map[string]bool{g.Start.String(): true}
	for i := 0; i < len(queue); i++ {
		form := queue[i]
		at := leftmostNonterminal(form)
		if at < 0 {
			found[cfg.FormatWord(form)] = true
			continue
		}
		for _, alt := range g.Alternatives(form[at]) {
			next := slices.Concat(form[:at], alt, form[at+1:])
			terminals := 0
			for _, s := range next {
				if s.Terminal() {
					terminals++
				}
			}
			switch key := cfg.FormatSymbols(next); {
			case terminals > maxLen || seen[key]:
			case len(next) > maxForm:
				complete = false
			default:
				seen[key] = true
				queue = append(queue, next)
			}
		}
	}
	return found, complete
}

// A grammar, its Chomsky normal form and every stage in between generate the same words, the empty one
// included.
func TestCNFKeepsTheLanguage(t *testing.T) {
	eachGrammar(t, 600, func(g *cfg.Grammar) {
		cnf, steps := cfg.ToCNF(g)
		if err := cfg.CheckCNF(cnf); err != nil {
			t.Errorf("not in normal form: %v\n%s", err, cnf.Format())
		}
		sameWords(t, g, append(steps, cfg.Step{Name: "the end", Grammar: cnf}))
	})
}

// Removing left recursion removes all of it, and keeps the words at every stage.
func TestLeftRecursionRemovalKeepsTheLanguage(t *testing.T) {
	recursive := 0
	eachGrammar(t, 600, func(g *cfg.Grammar) {
		out, steps := cfg.RemoveLeftRecursion(g)
		if len(steps) > 0 {
			recursive++
		}
		if left := cfg.LeftRecursions(out); len(left) > 0 {
			t.Errorf("still left-recursive, %v:\n%s", left, out.Format())
		}
		sameWords(t, g, append(steps, cfg.Step{Name: "the end", Grammar: out}))
	})
	if recursive < 200 {
		t.Errorf("only %d of the random grammars were left-recursive", recursive)
	}
}

func sameWords(t *testing.T, g *cfg.Grammar, steps []cfg.Step) {
	t.Helper()
	for _, s := range steps {
		if d := cfg.Compare(g, s.Grammar, 5); d != nil {
			t.Errorf("after %s, %s is in one language only:\n%s", s.Name, cfg.FormatWord(d.Word), s.Grammar.Format())
		}
	}
}

// CYK accepts exactly the words that brute-force derivation finds. Where the brute force had to cut long
// sentential forms, what it found must still be accepted, and the chart and the list of words, which work
// on the grammar as written, must agree with CYK on every word.
func TestCYKAgreesWithBruteForce(t *testing.T) {
	const maxLen = 4
	all := allWords(maxLen)
	exact := 0
	eachGrammar(t, 400, func(g *cfg.Grammar) {
		derived, complete := bruteForce(g, maxLen, 7)
		if complete {
			exact++
		}
		listed := map[string]bool{}
		for _, w := range cfg.Language(g, maxLen) {
			listed[cfg.FormatWord(w)] = true
		}
		cnf, _ := cfg.ToCNF(g)
		cyk, err := cfg.NewCYK(cnf)
		if err != nil {
			t.Fatal(err)
		}
		for _, w := range all {
			name := cfg.FormatWord(w)
			table := cyk.Run(w)
			accepted := table.Accepted()
			if derived[name] && !accepted || complete && accepted != derived[name] {
				t.Errorf("%s: CYK says %v, brute force %v", name, accepted, derived[name])
			}
			if accepted != listed[name] {
				t.Errorf("%s: CYK says %v, the list of words %v", name, accepted, listed[name])
			}
			if accepted != cfg.NewChart(g, w).Accepted() {
				t.Errorf("%s: CYK says %v, the chart does not", name, accepted)
			}
			if accepted {
				checkTree(t, cnf, table.Tree(), name)
			}
		}
	})
	if exact < 150 {
		t.Errorf("the brute force was exact on %d grammars only", exact)
	}
}

func checkTree(t *testing.T, g *cfg.Grammar, tree *cfg.Tree, word string) {
	t.Helper()
	if err := tree.Check(g); err != nil {
		t.Errorf("%s: %v", word, err)
	}
	if got := cfg.FormatWord(tree.Word()); got != word {
		t.Errorf("the tree of %s reads %s", word, got)
	}
	forms := tree.Leftmost()
	if got := cfg.FormatWord(forms[len(forms)-1]); got != word {
		t.Errorf("the derivation of %s ends in %s", word, got)
	}
}

// The trees of a chart use the productions as written and read the word; there are two exactly when the
// count says more than one, and then they differ.
func TestChartTrees(t *testing.T) {
	ambiguous, unique := 0, 0
	eachGrammar(t, 300, func(g *cfg.Grammar) {
		for _, w := range cfg.Language(g, 4) {
			name := cfg.FormatWord(w)
			c := cfg.NewChart(g, w)
			trees, n := c.Trees(), c.Count()
			for _, tree := range trees {
				checkTree(t, g, tree, name)
			}
			switch many := n == nil || n.Int64() > 1; {
			case many && (len(trees) != 2 || trees[0].Draw() == trees[1].Draw()):
				t.Errorf("%s: %v trees, but no two different ones", name, n)
			case !many && (len(trees) != 1 || n.Int64() != 1):
				t.Errorf("%s: %v trees counted and %d built", name, n, len(trees))
			case many:
				ambiguous++
			default:
				unique++
			}
		}
	})
	if ambiguous < 100 || unique < 100 {
		t.Errorf("%d ambiguous words and %d others", ambiguous, unique)
	}
}

// The number of trees is the number of leftmost derivations, counted one by one in the grammars without ε
// and unit productions, where each step adds a symbol or a terminal.
func TestCountMatchesDerivations(t *testing.T) {
	checked := 0
	eachGrammar(t, 1500, func(g *cfg.Grammar) {
		if slices.ContainsFunc(g.Productions, func(p cfg.Production) bool {
			return len(p.Right) == 0 || len(p.Right) == 1 && !p.Right[0].Terminal()
		}) {
			return
		}
		counts := map[string]int64{}
		var derive func(form []cfg.Symbol)
		derive = func(form []cfg.Symbol) {
			if len(form) > 5 {
				return
			}
			at := leftmostNonterminal(form)
			if at < 0 {
				counts[cfg.FormatWord(form)]++
				return
			}
			for _, alt := range g.Alternatives(form[at]) {
				derive(slices.Concat(form[:at], alt, form[at+1:]))
			}
		}
		derive([]cfg.Symbol{g.Start})
		for _, w := range cfg.Language(g, 5) {
			checked++
			if n := cfg.NewChart(g, w).Count(); n == nil || n.Int64() != counts[cfg.FormatWord(w)] {
				t.Errorf("%s: %v trees, %d leftmost derivations", cfg.FormatWord(w), n, counts[cfg.FormatWord(w)])
			}
		}
	})
	if checked < 100 {
		t.Errorf("only %d words checked", checked)
	}
}

// A grammar turned into an automaton accepts the same words, and so does the grammar that comes back from
// the automaton.
func TestGrammarAndAutomaton(t *testing.T) {
	all := allWords(4)
	eachGrammar(t, 120, func(g *cfg.Grammar) {
		p := cfg.FromGrammar(g)
		in := map[string]bool{}
		for _, w := range cfg.Language(g, 4) {
			in[cfg.FormatWord(w)] = true
		}
		for _, w := range all {
			name := cfg.FormatWord(w)
			if r, _ := p.Decide(w, p.Mode, 500); in[name] != (r.Verdict == cfg.Accepted) {
				t.Errorf("%s: the automaton says %s", name, r.Verdict)
			}
		}
		if d := cfg.Compare(g, p.ToGrammar(), 5); d != nil {
			t.Errorf("%s changed on the way back", cfg.FormatWord(d.Word))
		}
	})
}

func randomPDA(r *rand.Rand) *cfg.PDA {
	stack := []string{"Z", "X"}
	p := &cfg.PDA{Bottom: "Z", Mode: cfg.Mode(r.IntN(2))}
	for i := range 1 + r.IntN(3) {
		p.States = append(p.States, fmt.Sprintf("q%d", i))
		p.Accept = append(p.Accept, r.IntN(2) == 0)
	}
	for range 2 + r.IntN(6) {
		m := cfg.Move{From: r.IntN(len(p.States)), Top: stack[r.IntN(2)], To: r.IntN(len(p.States))}
		switch r.IntN(5) {
		case 0, 1:
			m.Input = a
		case 2, 3:
			m.Input = b
		}
		for range r.IntN(3) {
			m.Push = append(m.Push, stack[r.IntN(2)])
		}
		p.Moves = append(p.Moves, m)
	}
	return p
}

// Random automata, in both modes, agree with the grammar of the triple construction, and turning one way of
// accepting into the other keeps the words. The runs in which the search gives up are counted: they must stay few.
func TestAutomatonConversions(t *testing.T) {
	all := allWords(5)
	runs, accepted, undecided := 0, 0, 0
	for seed := range uint64(200) {
		p := randomPDA(rand.New(rand.NewPCG(seed, 96)))
		g := p.ToGrammar()
		in := map[string]bool{}
		for _, w := range cfg.Language(g, 5) {
			in[cfg.FormatWord(w)] = true
		}
		other := p.ToFinalState()
		if p.Mode == cfg.FinalState {
			other = p.ToEmptyStack()
		}
		for _, w := range all {
			name := cfg.FormatWord(w)
			want := cfg.Rejected
			if in[name] {
				want = cfg.Accepted
				accepted++
			}
			for _, q := range []*cfg.PDA{p, other} {
				runs++
				r := q.Run(w, q.Mode, 1000)
				if r.Verdict == cfg.Undecided {
					undecided++
				} else if r.Verdict != want {
					t.Fatalf("seed %d, %s: the automaton says %s, its grammar %s\n%s\n%s", seed, name, r.Verdict, want, q.Format(), g.Format())
				}
			}
		}
	}
	if accepted < 500 || undecided > runs/10 {
		t.Errorf("%d words accepted, and %d of %d runs undecided", accepted, undecided, runs)
	}
}
