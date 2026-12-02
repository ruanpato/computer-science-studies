package turing_test

import (
	"fmt"
	"io/fs"
	"path"
	"slices"
	"strings"
	"testing"

	turing "github.com/ruanpato/computer-science-studies/theory-of-computation/turing-machines"
	"github.com/ruanpato/computer-science-studies/theory-of-computation/turing-machines/examples"
)

func parse(t testing.TB, text string) *turing.Machine {
	t.Helper()
	m, err := turing.Parse(text)
	if err != nil {
		t.Fatal(err)
	}
	return m
}

func sample(t testing.TB, name string) *turing.Machine {
	t.Helper()
	data, err := examples.Files.ReadFile(name)
	if err != nil {
		t.Fatal(err)
	}
	return parse(t, string(data))
}

func run(t testing.TB, m *turing.Machine, text string) turing.Result {
	t.Helper()
	word, err := m.Word(text)
	if err != nil {
		t.Fatal(err)
	}
	return m.Run(word, turing.DefaultLimit, nil)
}

// Every sum of two numbers up to 12 in unary has the right number of ones on the tape, and words that are
// not a sum are rejected.
func TestUnaryAddition(t *testing.T) {
	m := sample(t, "unary-addition.tm")
	for a := range 13 {
		for b := range 13 {
			r := run(t, m, strings.Repeat("1", a)+"+"+strings.Repeat("1", b))
			if r.Verdict != turing.Accepted || r.Output(m) != strings.Repeat("1", a+b) {
				t.Errorf("%d+%d: %s with %q on the tape", a, b, r.Verdict, r.Output(m))
			}
		}
	}
	for _, text := range []string{"", "111", "1+1+1", "++"} {
		if r := run(t, m, text); r.Verdict != turing.Rejected {
			t.Errorf("%q: %s", text, r.Verdict)
		}
	}
}

// words lists every word over an alphabet up to a length, shortest first.
func words(alphabet string, maxLen int) []string {
	out := []string{""}
	for i := 0; i < len(out); i++ {
		if len(out[i]) < maxLen {
			for _, a := range alphabet {
				out = append(out, out[i]+string(a))
			}
		}
	}
	return out
}

// Both machines that copy leave w#w on the first tape, for every word of up to 6 letters. With one tape the
// steps grow with the square of the length; with two, they are three times the length and 3 more.
func TestCopy(t *testing.T) {
	one, two := sample(t, "copy.tm"), sample(t, "copy-two-tapes.tm")
	for _, w := range words("ab", 6) {
		n := len(w)
		for _, c := range []struct {
			m     *turing.Machine
			steps int
		}{{one, 2*n*n + 5*n + 3}, {two, 3*n + 3}} {
			r := run(t, c.m, w)
			if r.Verdict != turing.Accepted || r.Output(c.m) != w+"#"+w {
				t.Errorf("%q with %d tapes: %s with %q on the tape", w, c.m.Tapes, r.Verdict, r.Output(c.m))
			}
			if r.Steps != c.steps {
				t.Errorf("%q with %d tapes: %d steps, want %d", w, c.m.Tapes, r.Steps, c.steps)
			}
		}
	}
}

// Of all the words over a, b and c up to length 9, the machine accepts exactly the four that are some a, as
// many b and as many c, and it always halts.
func TestAnBnCn(t *testing.T) {
	m := sample(t, "anbncn.tm")
	for _, w := range words("abc", 9) {
		n := len(w) / 3
		want := turing.Rejected
		if w == strings.Repeat("a", n)+strings.Repeat("b", n)+strings.Repeat("c", n) {
			want = turing.Accepted
		}
		if r := run(t, m, w); r.Verdict != want {
			t.Errorf("%q: %s", w, r.Verdict)
		}
	}
}

// The armadillo halts exactly where there is coffee. Elsewhere it goes on without repeating a configuration,
// and the run ends at its limit with no verdict.
func TestNoVerdict(t *testing.T) {
	m := sample(t, "coffee.tm")
	if r := run(t, m, "...c."); r.Verdict != turing.Accepted || r.Steps != 4 {
		t.Errorf("%s after %d steps", r.Verdict, r.Steps)
	}
	if r := m.Run([]rune("..."), 500, nil); r.Verdict != turing.Unsettled || r.Steps != 500 {
		t.Errorf("%s after %d steps", r.Verdict, r.Steps)
	}
}

// The capybara comes back to the same configuration every two steps, which settles that it never halts.
func TestLoop(t *testing.T) {
	m := sample(t, "pacing.tm")
	r := run(t, m, "...")
	if r.Verdict != turing.Loops || r.Loop != [2]int{2, 4} {
		t.Errorf("%s, %v", r.Verdict, r.Loop)
	}
	if r := run(t, m, ""); r.Verdict != turing.Accepted {
		t.Errorf("the empty word: %s", r.Verdict)
	}
}

// The limit counts steps: a run that halts at the last one allowed has a verdict, and one step less has not.
func TestLimit(t *testing.T) {
	m := sample(t, "busy-beaver-4.tm")
	if r := m.Run(nil, 107, nil); r.Verdict != turing.Accepted {
		t.Errorf("limit 107: %s", r.Verdict)
	}
	if r := m.Run(nil, 106, nil); r.Verdict != turing.Unsettled || r.Steps != 106 {
		t.Errorf("limit 106: %s after %d steps", r.Verdict, r.Steps)
	}
}

// The busy beavers with four and five states halt after the known numbers of steps and ones.
func TestBusyBeavers(t *testing.T) {
	for _, c := range []struct {
		name        string
		steps, ones int
	}{{"busy-beaver-4.tm", 107, 13}, {"busy-beaver-5.tm", 47_176_870, 4098}} {
		m := sample(t, c.name)
		r := m.Run(nil, 50_000_000, nil)
		if ones := strings.Count(r.Output(m), "1"); r.Verdict != turing.Accepted || r.Steps != c.steps || ones != c.ones {
			t.Errorf("%s: %s after %d steps with %d ones", c.name, r.Verdict, r.Steps, ones)
		}
	}
}

// Every configuration of a trace is the one before after one step, from the word to the verdict.
func TestTrace(t *testing.T) {
	m := sample(t, "unary-addition.tm")
	var lines []string
	m.Run([]rune("1+1"), 100, func(c turing.Config) {
		lines = append(lines, fmt.Sprintf("%d %s %s", c.Step, m.States[c.State], turing.FormatTape(c.Tapes[0], m.Blank, -1, 3)))
	})
	want := []string{
		"0 first  _[1]+ 1 _",
		"1 first  _ 1[+]1 _",
		"2 second  _ 1 1[1]_",
		"3 second  _ 1 1 1[_]",
		"4 shoo  _ 1 1[1]_",
		"5 home  _ 1[1]_ _",
		"6 home  _[1]1 _ _",
		"7 home [_]1 1 _ _",
		"8 done  _[1]1 _ _",
	}
	if !slices.Equal(lines, want) {
		t.Errorf("got\n%s", strings.Join(lines, "\n"))
	}
}

// sampleFiles lists every sample machine.
func sampleFiles(t testing.TB) []string {
	t.Helper()
	var out []string
	err := fs.WalkDir(examples.Files, ".", func(name string, _ fs.DirEntry, err error) error {
		if path.Ext(name) == ".tm" {
			out = append(out, name)
		}
		return err
	})
	if err != nil {
		t.Fatal(err)
	}
	return out
}

// A machine written out and read again is the same machine.
func TestFormatRoundTrip(t *testing.T) {
	for _, name := range sampleFiles(t) {
		m := sample(t, name)
		if again := parse(t, m.Format()); again.Format() != m.Format() {
			t.Errorf("%s changed:\n%s\n%s", name, m.Format(), again.Format())
		}
	}
}

// The star, the hash and the blank can be symbols of a machine.
func TestSpecialSymbols(t *testing.T) {
	m := parse(t, "alphabet \\* \\#\nblank .\nstart q\naccept yes\nq \\* -> q \\# R # a star becomes a hash\nq * -> yes * S")
	r := run(t, m, "**#")
	if r.Verdict != turing.Accepted || r.Output(m) != "###" {
		t.Errorf("%s with %q", r.Verdict, r.Output(m))
	}
	if again := parse(t, m.Format()); again.Format() != m.Format() {
		t.Errorf("changed:\n%s", again.Format())
	}
}

// Each mistake in the text of a machine is reported at its line, with what to write instead.
func TestParseErrors(t *testing.T) {
	const ok = "alphabet a\nstart q\naccept y\n"
	for text, want := range map[string]string{
		ok + "q a -> q R":                      "line 4: a rule is: state read -> state write move",
		ok + "q a -> q a U":                    `line 4: "U" is not a move: write L, R or S`,
		ok + "q ab -> q a R":                   `line 4: "ab" is not a symbol`,
		ok + "q a -> q a R\nq a -> q a L":      "line 5: line 4 already says what to do there",
		ok + "y a -> q a R":                    "line 4: the machine stops in state y, which can have no rule",
		ok + "reject y":                        "state y both accepts and rejects",
		ok + "start r":                         "line 4: a machine has one start state",
		ok + "go home":                         `line 4: "go" is not a keyword`,
		ok + "tapes 0":                         "line 4: tapes takes a number from 1 to 9",
		ok + "tapes 2\nq a -> q a R":           "line 5: with 2 tapes, a rule is: state, 2 symbols read",
		ok + "blank a":                         "a is the blank, and cannot be in the alphabet of the words",
		ok + "blank *":                         `"*" cannot be the blank`,
		"alphabet a\naccept y":                 "no start state: add a line like: start q0",
		"start q\naccept y":                    "no alphabet",
		"alphabet a\nstart q":                  "no accepting state",
		"alphabet *\nstart q\naccept y":        `line 1: "*" is not a symbol of a word`,
		ok + "q a -> q a R\ntapes 2\nq -> a b": "line 5: the tapes line comes once, before the rules",
	} {
		if _, err := turing.Parse(text); err == nil || !strings.Contains(err.Error(), want) {
			t.Errorf("%q: %v", text, err)
		}
	}
	m := parse(t, ok)
	if _, err := m.Word("ax"); err == nil || !strings.Contains(err.Error(), "'x' is not in the alphabet of the machine: a") {
		t.Error(err)
	}
}

// A drawing has an edge for each pair of states, with a line per rule.
func TestDot(t *testing.T) {
	dot := sample(t, "unary-addition.tm").Dot()
	if !strings.Contains(dot, `q1 -> q2 [label="_ → _ L"];`) || !strings.Contains(dot, `q4 [label="done", shape=doublecircle];`) {
		t.Error(dot)
	}
}

// The code of a small machine, by hand: in state 1 with a, which is symbol 2, go to state 2, write a and stay.
func TestEncode(t *testing.T) {
	m := parse(t, "alphabet a\nstart q\naccept y\nq a -> y a S")
	code, e, err := turing.Encode(m)
	if err != nil {
		t.Fatal(err)
	}
	if want := "0" + "1" + "00" + "1" + "00" + "1" + "00" + "1" + "000" + "111"; code != want {
		t.Errorf("%s, want %s", code, want)
	}
	if got := e.Word([]rune("aa")); got != "00100" {
		t.Error(got)
	}
	if _, _, err := turing.Encode(sample(t, "copy-two-tapes.tm")); err == nil || !strings.Contains(err.Error(), "this one has 2") {
		t.Error(err)
	}
	if _, _, err := turing.Encode(parse(t, "alphabet a\nstart y\naccept y")); err == nil || !strings.Contains(err.Error(), "start state y halts at once") {
		t.Error(err)
	}
}
