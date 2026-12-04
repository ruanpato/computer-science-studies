package exercises

import (
	"fmt"
	"math"
	"os"
	"slices"
	"strings"
	"testing"

	"github.com/ruanpato/computer-science-studies/theory-of-computation/automata"
	turing "github.com/ruanpato/computer-science-studies/theory-of-computation/turing-machines"
)

func start(t *testing.T, m *turing.Machine, w string, limit int) turing.Result {
	t.Helper()
	word, err := m.Word(w)
	if err != nil {
		t.Fatal(err)
	}
	return m.Run(word, limit, nil)
}

// T1. The machine stops on every word and accepts the combos: on every word of up to 9 letters, and on all that have
// up to 5 coffees, 5 biscuits and 26 coins.
func TestT1TheMachineOfTheCombo(t *testing.T) {
	m := machine(t, "computability/combo.tm")
	accepts := func(w string) bool {
		r := start(t, m, w, turing.DefaultLimit)
		if r.Verdict != turing.Accepted && r.Verdict != turing.Rejected {
			t.Fatalf("%q: %v", w, r.Verdict)
		}
		return r.Verdict == turing.Accepted
	}
	check(t, "cbm", 9, accepts, isCombo)
	for i := range 6 {
		for j := range 6 {
			for k := range 27 {
				w := strings.Repeat("c", i) + strings.Repeat("b", j) + strings.Repeat("m", k)
				if accepts(w) != (k == i*j) {
					t.Errorf("%d coffees, %d biscuits and %d coins", i, j, k)
				}
			}
		}
	}
}

// next is what the owner of the jar does to n beans.
func next(n int) int {
	if n%2 == 0 {
		return n / 2
	}
	return (3*n + 1) / 2
}

// T2. At the beginning of each round, the beans on the tape are the numbers of the rule, down to 1; without beans a
// configuration comes back. And the rule gets to 1 from each number up to 100,000.
func TestT2TheBeansInTheJar(t *testing.T) {
	m := machine(t, "computability/beans.tm")
	for n := 1; n <= 60; n++ {
		want := []int{n}
		for want[len(want)-1] != 1 {
			want = append(want, next(want[len(want)-1]))
		}
		var got []int
		word, _ := m.Word(strings.Repeat("1", n))
		home := true // the run begins as a round does
		r := m.Run(word, 10*turing.DefaultLimit, func(c turing.Config) {
			state := m.States[c.State]
			if state == "pair" && home {
				beans := 0
				for _, cell := range c.Tapes[0].Cells {
					if cell == '1' {
						beans++
					}
				}
				got = append(got, beans)
			}
			home = state == "home"
		})
		if r.Verdict != turing.Accepted || !slices.Equal(got, want) {
			t.Errorf("%d beans: %v, with %v instead of %v", n, r.Verdict, got, want)
		}
	}
	if r := start(t, m, "", 100); r.Verdict != turing.Loops {
		t.Errorf("no beans: %v", r.Verdict)
	}
	for first := 2; first <= 100_000; first++ {
		// Below the first number, the rule was followed already.
		for n, steps := next(first), 0; n >= first; n, steps = next(n), steps+1 {
			if steps > 10_000 {
				t.Fatalf("%d: no end in sight", first)
			}
		}
	}
}

// T3. In the order of the solution, stage t gives t steps to each of the first t words. The sloth wakes up in stage
// 8, and before that no word was run for more steps than the number of the stage.
func TestT3TheStagesOfTheSloth(t *testing.T) {
	m := machine(t, "computability/sloth.tm")
	for _, c := range []struct {
		word    string
		verdict turing.Verdict
		steps   int
	}{
		{"", turing.Unsettled, 100_000}, {"z", turing.Unsettled, 100_000}, {"zz", turing.Unsettled, 100_000},
		{"zzz", turing.Accepted, 8}, {"zzzz", turing.Rejected, 3}, {"zzzzz", turing.Rejected, 3}, {"zzzzzz", turing.Rejected, 3},
	} {
		if r := start(t, m, c.word, 100_000); r.Verdict != c.verdict || r.Steps != c.steps {
			t.Errorf("%q: %v after %d steps", c.word, r.Verdict, r.Steps)
		}
	}
	total := 0
	for stage := 1; ; stage++ {
		for i := range stage {
			r := start(t, m, strings.Repeat("z", i), stage)
			total += r.Steps
			if r.Verdict == turing.Accepted {
				if stage != 8 || i != 3 || total != 152 {
					t.Errorf("stage %d, word %d, after %d steps in all", stage, i, total)
				}
				return
			}
		}
	}
}

// T4. The decider of the solution, on the ticket and on the scanners of the text.
func TestT4TheScannersAndTheStains(t *testing.T) {
	ticket := dfa(t, "regular/ticket.fa")
	stained := automata.Determinize(Stain(ticket))
	for _, c := range []struct {
		scanner string
		reads   bool
		word    string
	}{{"(h|d)((h|d)(h|d))*", true, ""}, {"h(h|d)*", false, "d"}} {
		if ok, word := Contained(stained, regex(c.scanner)); ok != c.reads || word != c.word {
			t.Errorf("%s: %v, with %q", c.scanner, ok, word)
		}
	}
	// The same answer as looking at the words one by one.
	check(t, "hd", 11, stained.Accepts, automaton(t, "regular/stained-ticket.fa").Accepts)
}

// T5. The file is the construction applied to the machine of the combo. The new machine accepts the same words, and
// writes ~ exactly when the old one accepts.
func TestT5TheReductionToTheSpill(t *testing.T) {
	combo, file := machine(t, "computability/combo.tm"), machine(t, "computability/combo-spill.tm")
	if want := Spill(combo, '~').Format(); file.Format() != want {
		t.Errorf("combo-spill.tm should be\n%s", want)
	}
	check(t, "cbm", 7, func(w string) bool {
		word, _ := file.Word(w)
		wrote := false
		r := file.Run(word, turing.DefaultLimit, func(c turing.Config) {
			wrote = wrote || slices.Contains(c.Tapes[0].Cells, '~')
		})
		if wrote != (r.Verdict == turing.Accepted) {
			t.Errorf("%q: %v, and a ~ is %v", w, r.Verdict, wrote)
		}
		return wrote
	}, func(w string) bool { return start(t, combo, w, turing.DefaultLimit).Verdict == turing.Accepted })
}

// leaves is the decider of T6: whether the head ever leaves the cells of the word. After as many steps as there are
// configurations inside them, one has come back.
func leaves(m *turing.Machine, w string) (out bool, bound float64, steps int) {
	n := len([]rune(w))
	if n == 0 {
		return true, 0, 0
	}
	bound = float64(len(m.States)) * float64(n) * math.Pow(float64(len(m.Alphabet())), float64(n))
	word := []rune(w)
	r := m.Run(word, int(bound)+1, func(c turing.Config) {
		if !out {
			steps = c.Step
			out = c.Tapes[0].Head < 0 || c.Tapes[0].Head >= n
		}
	})
	if !out && r.Verdict == turing.Unsettled {
		panic("more steps than configurations, and none came back")
	}
	return out, bound, steps
}

// T6. With the gate open, the watch leaves after 2^(n+2) - 1 steps for n lamps; with the gate closed it never does.
// The number of configurations of the text is the one for the word with three lamps.
func TestT6TheNightWatch(t *testing.T) {
	m := machine(t, "computability/night-watch.tm")
	for n := 1; n <= 4; n++ {
		lamps := strings.Repeat("0", n)
		if out, _, steps := leaves(m, "("+lamps+")"); !out || steps != 1<<(n+2)-1 {
			t.Errorf("%d lamps: leaves is %v, after %d steps", n, out, steps)
		}
		if out, _, _ := leaves(m, "|"+lamps+")"); out {
			t.Errorf("%d lamps: left by a closed gate", n)
		}
	}
	if _, bound, _ := leaves(m, "|000)"); bound != 116_640 {
		t.Errorf("%v configurations", bound)
	}
	// The sloth and the machine of the combo leave, or not, as the text says.
	sloth, combo := machine(t, "computability/sloth.tm"), machine(t, "computability/combo.tm")
	for _, c := range []struct {
		m    *turing.Machine
		word string
		out  bool
	}{{sloth, "zzz", true}, {sloth, "zzzz", false}, {combo, "cbm", true}, {combo, "mm", false}} {
		if out, _, _ := leaves(c.m, c.word); out != c.out {
			t.Errorf("%s: leaves is %v", c.word, out)
		}
	}
}

// T7. The two files are the construction of the solution for the armadillo of the simulator, with a corridor that has
// coffee and one that has none. The first has the language of the combos, and the second does not accept a word in
// 10,000 steps.
func TestT7TheMachineThatWaitsForAnother(t *testing.T) {
	armadillo, combo := machine(t, "../turing-machines/examples/coffee.tm"), machine(t, "computability/combo.tm")
	for _, c := range []struct{ file, corridor string }{
		{"computability/after-coffee.tm", ".c"}, {"computability/after-no-coffee.tm", ".."},
	} {
		built := Before(armadillo, []rune(c.corridor), combo)
		text := fmt.Sprintf("# Exercise T7: this machine runs the armadillo of turing-machines/examples/coffee.tm on %s, on the second\n"+
			"# tape, and if the armadillo accepts, it runs combo.tm on its own word. Written by go test . -update.\n%s", c.corridor, built.Format())
		if *update {
			if err := os.WriteFile(c.file, []byte(text), 0o644); err != nil {
				t.Fatal(err)
			}
		}
		if got := strings.Join(read(t, c.file), "\n"); got != text {
			t.Errorf("%s should be as follows; go test . -update writes it\n%s", c.file, text)
		}
	}
	yes, no := machine(t, "computability/after-coffee.tm"), machine(t, "computability/after-no-coffee.tm")
	check(t, "cbm", 6, func(w string) bool { return start(t, yes, w, turing.DefaultLimit).Verdict == turing.Accepted }, isCombo)
	words("cbm", 5, func(w string) {
		if r := start(t, no, w, 10_000); r.Verdict != turing.Unsettled {
			t.Errorf("%q: %v", w, r.Verdict)
		}
	})
}
