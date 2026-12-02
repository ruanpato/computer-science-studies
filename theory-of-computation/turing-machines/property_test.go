package turing_test

import (
	"fmt"
	"math/rand/v2"
	"slices"
	"testing"

	turing "github.com/ruanpato/computer-science-studies/theory-of-computation/turing-machines"
	"github.com/ruanpato/computer-science-studies/theory-of-computation/turing-machines/examples"
)

// randomMachine draws a machine over a and b, with one more symbol x, up to four states that go on and two
// that halt. Some states have no rule for some symbols, and some rules have a star.
func randomMachine(r *rand.Rand, tapes int) *turing.Machine {
	n := 1 + r.IntN(4)
	m := &turing.Machine{Tapes: tapes, Blank: '_', Input: []rune("ab")}
	for q := range n + 2 {
		m.States = append(m.States, fmt.Sprintf("q%d", q))
		m.Accept = append(m.Accept, q == n)
		m.Reject = append(m.Reject, q == n+1)
	}
	symbols := []rune("_abx*")
	symbol := func() rune {
		if a := symbols[r.IntN(len(symbols))]; a != '*' {
			return a
		}
		return turing.Any
	}
	for range 3 + r.IntN(4*n) {
		rule := turing.Rule{From: r.IntN(n), To: r.IntN(n)}
		if r.IntN(6) == 0 {
			rule.To = n + r.IntN(2)
		}
		for range tapes {
			rule.Read = append(rule.Read, symbol())
			rule.Write = append(rule.Write, symbol())
			rule.Moves = append(rule.Moves, turing.Move(r.IntN(3)-1))
		}
		if !slices.ContainsFunc(m.Rules, func(o turing.Rule) bool { return o.From == rule.From && slices.Equal(o.Read, rule.Read) }) {
			m.Rules = append(m.Rules, rule)
		}
	}
	return m
}

func randomWord(r *rand.Rand) []rune {
	word := make([]rune, r.IntN(7))
	for i := range word {
		word[i] = []rune("ab")[r.IntN(2)]
	}
	return word
}

// plain is the definition of a run, with nothing done for speed: the tapes are maps from positions to
// symbols. It returns every configuration as text, and whether the machine accepted, when it halted.
func plain(m *turing.Machine, word []rune, limit int) (configs []string, halted, accepted bool) {
	tapes := make([]map[int]rune, m.Tapes)
	heads := make([]int, m.Tapes)
	for i := range tapes {
		tapes[i] = map[int]rune{}
	}
	for i, a := range word {
		tapes[0][i] = a
	}
	state := m.Start
	for step := 0; ; step++ {
		// fmt prints maps in the order of their keys.
		configs = append(configs, fmt.Sprint(state, heads, tapes))
		if m.Halts(state) {
			return configs, true, m.Accept[state]
		}
		var rule *turing.Rule
		for i := range m.Rules {
			r := &m.Rules[i]
			if r.From == state && !slices.ContainsFunc(tapeNumbers(m), func(t int) bool {
				return r.Read[t] != turing.Any && r.Read[t] != at(tapes[t], heads[t], m.Blank)
			}) {
				rule = r
				break
			}
		}
		if rule == nil {
			return configs, true, false
		}
		if step == limit {
			return configs, false, false
		}
		for t := range tapes {
			switch a := rule.Write[t]; a {
			case turing.Any:
			case m.Blank:
				delete(tapes[t], heads[t])
			default:
				tapes[t][heads[t]] = a
			}
			heads[t] += int(rule.Moves[t])
		}
		state = rule.To
	}
}

func tapeNumbers(m *turing.Machine) []int {
	out := make([]int, m.Tapes)
	for i := range out {
		out[i] = i
	}
	return out
}

func at(tape map[int]rune, position int, blank rune) rune {
	if a, ok := tape[position]; ok {
		return a
	}
	return blank
}

// describe writes a configuration of a run as plain does.
func describe(m *turing.Machine, state int, tapes []turing.Tape) string {
	heads := make([]int, len(tapes))
	maps := make([]map[int]rune, len(tapes))
	for i, t := range tapes {
		heads[i] = t.Head
		maps[i] = map[int]rune{}
		for j, a := range t.Cells {
			if a != m.Blank {
				maps[i][t.First+j] = a
			}
		}
	}
	return fmt.Sprint(state, heads, maps)
}

// The simulator goes through the same configurations as the definition, with one, two and three tapes, and
// gives the same verdict. When it says that a machine loops, the two configurations it names are equal, and
// when the definition finds an early repetition, the simulator does not run to its limit.
func TestAgreesWithTheDefinition(t *testing.T) {
	const limit = 120
	seen := map[turing.Verdict]int{}
	for seed := range uint64(2000) {
		r := rand.New(rand.NewPCG(seed, 96))
		m := randomMachine(r, 1+r.IntN(3))
		word := randomWord(r)
		configs, halted, accepted := plain(m, word, limit)
		step := 0
		result := m.Run(word, limit, func(c turing.Config) {
			if got := describe(m, c.State, c.Tapes); c.Step != step || got != configs[step] {
				t.Fatalf("seed %d, step %d: %s, want %s\n%s", seed, step, got, configs[step], m.Format())
			}
			step++
		})
		seen[result.Verdict]++
		want := turing.Unsettled
		switch {
		case halted && accepted:
			want = turing.Accepted
		case halted:
			want = turing.Rejected
		case result.Verdict == turing.Loops:
			if want = turing.Loops; configs[result.Loop[0]] != configs[result.Loop[1]] || result.Loop[0] >= result.Loop[1] {
				t.Fatalf("seed %d: the configurations of steps %v differ\n%s", seed, result.Loop, m.Format())
			}
		default:
			// A repetition among the first configurations is found well before the limit.
			first := map[string]bool{}
			for _, c := range configs[:limit/4] {
				if first[c] {
					t.Fatalf("seed %d: %s comes back, and the run did not notice\n%s", seed, c, m.Format())
				}
				first[c] = true
			}
		}
		if result.Verdict != want || halted && result.Steps != len(configs)-1 {
			t.Fatalf("seed %d: %s after %d steps, want %s after %d\n%s", seed, result.Verdict, result.Steps, want, len(configs)-1, m.Format())
		}
	}
	for v := turing.Accepted; v <= turing.Unsettled; v++ {
		if seen[v] < 50 {
			t.Errorf("only %d runs were %s", seen[v], v)
		}
	}
}

// compareUniversal runs a machine directly and by the universal machine, and fails unless both give the same
// verdict and leave the same configuration. It returns the steps of each.
func compareUniversal(t *testing.T, universal, m *turing.Machine, word []rune, limit int) (int, int) {
	t.Helper()
	direct := m.Run(word, limit, nil)
	if direct.Verdict != turing.Accepted && direct.Verdict != turing.Rejected {
		return 0, 0
	}
	code, e, err := turing.Encode(m)
	if err != nil {
		t.Fatal(err)
	}
	r := universal.Run([]rune(code+e.Word(word)), 1<<40, nil)
	state, tape, err := e.DecodeUniversal(r.Tapes)
	if err != nil {
		t.Fatalf("%s on %s: %v", m.Format(), string(word), err)
	}
	got := fmt.Sprint(r.Verdict, state, written(tape, m.Blank))
	want := fmt.Sprint(direct.Verdict, e.States[direct.State], written(direct.Tapes[0], m.Blank))
	if got != want {
		t.Fatalf("the universal machine ends with %s, and the machine itself with %s, on %q\n%s", got, want, string(word), m.Format())
	}
	return direct.Steps, r.Steps
}

// written is a tape up to where position 0 is: the cells from the first to the last that is not blank or is
// under the head, with the head in brackets.
func written(t turing.Tape, blank rune) string {
	trimmed := t.Trim(blank)
	from, to := min(trimmed.First, t.Head), max(trimmed.First+len(trimmed.Cells)-1, t.Head)
	return turing.FormatTape(t, blank, from, to)
}

// The universal machine does what the sample machines with one tape do, on every word up to a length.
func TestUniversalOnSamples(t *testing.T) {
	universal := parse(t, examples.Universal)
	for _, c := range []struct {
		name, alphabet string
		maxLen         int
	}{{"unary-addition.tm", "1+", 5}, {"copy.tm", "ab", 3}, {"anbncn.tm", "abc", 4}, {"coffee.tm", ".c", 4}, {"busy-beaver-4.tm", "1", 0}} {
		m := sample(t, c.name)
		for _, w := range words(c.alphabet, c.maxLen) {
			compareUniversal(t, universal, m, []rune(w), 200)
		}
	}
	compareUniversal(t, universal, sample(t, "anbncn.tm"), []rune("aaabbbccc"), 1000)
}

// The same for random machines, with stars, missing rules and all three moves.
func TestUniversalOnRandomMachines(t *testing.T) {
	universal := parse(t, examples.Universal)
	halted := 0
	for seed := range uint64(4000) {
		r := rand.New(rand.NewPCG(seed, 97))
		if steps, _ := compareUniversal(t, universal, randomMachine(r, 1), randomWord(r), 60); steps > 2 {
			halted++
		}
	}
	if halted < 200 {
		t.Errorf("only %d machines took more than two steps", halted)
	}
}
