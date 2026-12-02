package cfg_test

import (
	"strings"
	"testing"

	cfg "github.com/ruanpato/computer-science-studies/theory-of-computation/context-free-grammars"
)

func parsePDA(t *testing.T, text string) *cfg.PDA {
	t.Helper()
	p, err := cfg.ParsePDA(text)
	if err != nil {
		t.Fatal(err)
	}
	return p
}

func run(t *testing.T, p *cfg.PDA, text string) cfg.Run {
	t.Helper()
	w, err := p.Tokenize(text)
	if err != nil {
		t.Fatal(err)
	}
	return p.Run(w, p.Mode, cfg.DefaultLimit)
}

// The sample automata accept and reject the words they should.
func TestSampleAutomata(t *testing.T) {
	for _, c := range []struct {
		file             string
		accepts, rejects []string
	}{
		{"balanced.pda", []string{"", "()", "(()())()"}, []string{"(", ")", ")(", "(()"}},
		{"palindromes.pda", []string{"", "a", "arara", "raar"}, []string{"ar", "araa", "rrra"}},
		{"arithmetic.pda", []string{"x", "x+x*x", "(x+x)*x", "((x))+(x*(x+x))"}, []string{"", "x+", "(x", "x)", "()", "xx", "(x+x))"}},
	} {
		p := parsePDA(t, sample(t, c.file))
		for _, w := range c.accepts {
			if r := run(t, p, w); r.Verdict != cfg.Accepted {
				t.Errorf("%s: %q %s", c.file, w, r.Verdict)
			}
		}
		for _, w := range c.rejects {
			if r := run(t, p, w); r.Verdict != cfg.Rejected {
				t.Errorf("%s: %q %s", c.file, w, r.Verdict)
			}
		}
		if again := parsePDA(t, p.Format()); again.Format() != p.Format() {
			t.Errorf("%s changed:\n%s", c.file, again.Format())
		}
	}
}

// Each sample automaton accepts the language of the sample grammar of the same name.
func TestAutomataMatchGrammars(t *testing.T) {
	for _, name := range []string{"balanced", "palindromes", "arithmetic"} {
		g := parse(t, sample(t, name+".grammar"))
		p := parsePDA(t, sample(t, name+".pda"))
		if d := cfg.Compare(g, p.ToGrammar(), 7); d != nil {
			t.Errorf("%s: %s is in one language only", name, cfg.FormatWord(d.Word))
		}
	}
}

// The path of an accepted word starts with the bottom symbol alone and ends with an empty stack.
func TestRunPath(t *testing.T) {
	r := run(t, parsePDA(t, sample(t, "balanced.pda")), "(())")
	var stacks []string
	for _, c := range r.Path {
		stacks = append(stacks, cfg.FormatStack(c.Stack))
	}
	if got := strings.Join(stacks, ", "); got != "Z, O Z, O O Z, O Z, Z, ε" {
		t.Error(got)
	}
}

// One automaton, two ways of accepting: a^i b^j with i ≥ j by final state, and with i = j by empty stack.
func TestModes(t *testing.T) {
	p := parsePDA(t, `
states  up down
start   up
bottom  Z
accept  up down
up   a Z -> up A Z
up   a A -> up A A
up   b A -> down ε
down b A -> down ε
down ε Z -> down ε`)
	for text, want := range map[string][2]cfg.Verdict{
		"aabb": {cfg.Accepted, cfg.Accepted},
		"aab":  {cfg.Accepted, cfg.Rejected},
		"abb":  {cfg.Rejected, cfg.Rejected},
		"":     {cfg.Accepted, cfg.Rejected},
	} {
		w, err := p.Tokenize(text)
		if err != nil {
			t.Fatal(err)
		}
		for mode, verdict := range want {
			if r := p.Run(w, cfg.Mode(mode), cfg.DefaultLimit); r.Verdict != verdict {
				t.Errorf("%q by %s: %s", text, cfg.Mode(mode), r.Verdict)
			}
		}
	}
}

// Left recursion makes the automaton of a grammar grow its stack for ever on a rejected word: the search
// gives up, and the grammar of the automaton settles it. Without left recursion the search ends.
func TestLeftRecursionAndTheStack(t *testing.T) {
	g := parse(t, sample(t, "arithmetic.grammar"))
	p := cfg.FromGrammar(g)
	bad := word(t, g, "x+")
	if r := p.Run(bad, p.Mode, 5000); r.Verdict != cfg.Undecided {
		t.Errorf("left-recursive: %s", r.Verdict)
	}
	if r, byGrammar := p.Decide(bad, p.Mode, 5000); r.Verdict != cfg.Rejected || !byGrammar {
		t.Errorf("decided %s, by the grammar: %v", r.Verdict, byGrammar)
	}
	if r := p.Run(word(t, g, "x+x*x"), p.Mode, cfg.DefaultLimit); r.Verdict != cfg.Accepted {
		t.Errorf("x+x*x: %s", r.Verdict)
	}
	ll, _ := cfg.RemoveLeftRecursion(g)
	q := cfg.FromGrammar(ll)
	if r := q.Run(bad, q.Mode, 5000); r.Verdict != cfg.Rejected {
		t.Errorf("without left recursion: %s", r.Verdict)
	}
}

// The expressions need no guess; a palindrome has no mark in its middle, so its automaton guesses.
func TestDeterminism(t *testing.T) {
	if _, _, choice := parsePDA(t, sample(t, "arithmetic.pda")).Choice(); choice {
		t.Error("arithmetic.pda has a choice")
	}
	if _, _, choice := parsePDA(t, sample(t, "palindromes.pda")).Choice(); !choice {
		t.Error("palindromes.pda has no choice")
	}
}

// Each mistake in the text of an automaton is reported at its line, with what to write instead.
func TestPDAErrors(t *testing.T) {
	for text, want := range map[string]string{
		"start q\nbottom Z\nq a Z q":                 `line 3: "q" is not a keyword`,
		"start q\nbottom Z\nq a -> q":                "line 3: a move is: state input top -> state push",
		"start q\nbottom Z\nq a ε -> q A":            "line 3: ε is no symbol of the stack",
		"start q\nbottom Z\nq \"a Z -> q A":          "line 3: this literal has no closing quote",
		"bottom Z":                                   "no start state: add a line like: start q",
		"start q":                                    "nothing on the stack at the start",
		"start q\nstart r\nbottom Z":                 "line 2: an automaton has one start state",
		"start q\nbottom Z\nmode luck":               `line 3: "luck" is not a way of accepting`,
		"mode final-state\nstart q\nbottom Z\n":      "no accepting state",
		"mode empty-stack final-state\nstart q\nb Z": "line 1: mode takes one word",
	} {
		if _, err := cfg.ParsePDA(text); err == nil || !strings.Contains(err.Error(), want) {
			t.Errorf("%q: %v", text, err)
		}
	}
}

// Literals with blanks and quotes go through the text of an automaton and back to a grammar.
func TestPDALiterals(t *testing.T) {
	g := parse(t, `S -> "# a" S "\"" | ε`)
	p := parsePDA(t, cfg.FromGrammar(g).Format())
	if r := run(t, p, `# a# a""`); r.Verdict != cfg.Accepted {
		t.Error(r.Verdict)
	}
	if d := cfg.Compare(g, parse(t, p.ToGrammar().Format()), 6); d != nil {
		t.Errorf("the language changed at %s", cfg.FormatWord(d.Word))
	}
}

// An edge of the drawing lists the moves between its two states.
func TestPDADot(t *testing.T) {
	dot := parsePDA(t, sample(t, "balanced.pda")).Dot()
	if !strings.Contains(dot, `q0 -> q0 [label="(, Z / O Z\n(, O / O O\n), O / ε\nε, Z / ε"];`) {
		t.Error(dot)
	}
}
