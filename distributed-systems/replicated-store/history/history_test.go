package history_test

import (
	"math/rand/v2"
	"strings"
	"testing"

	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/simnet"
	"github.com/ruanpato/computer-science-studies/distributed-systems/replicated-store/history"
)

func parse(t *testing.T, text string) []history.Op {
	t.Helper()
	var ops []history.Op
	for _, word := range strings.Fields(text) {
		o, err := history.Parse(word)
		if err != nil {
			t.Fatal(err)
		}
		ops = append(ops, o)
	}
	return ops
}

// Small histories whose answer can be seen by hand.
func TestByHand(t *testing.T) {
	for _, c := range []struct {
		why, ops               string
		stale, invented, right int // right is 1 for a history that is linearizable
	}{
		{"nothing happened", "", 0, 0, 1},
		{"a read before any write finds nothing", "bob:x?@1-2 alice:x=a@3-4", 0, 0, 1},
		{"a read after a write finds it", "alice:x=a@1-2 bob:x?a@3-4", 0, 0, 1},
		{"a read that finds nothing after a write", "alice:x=a@1-2 bob:x?@3-4", 1, 0, 0},
		{"the keys have nothing to do with each other", "alice:x=a@1-2 bob:y?@3-4", 0, 0, 1},
		{"a read of the value before the last", "alice:x=a@1-2 alice:x=b@3-4 bob:x?a@5-6", 1, 0, 0},
		{"a read during the second write may have either", "alice:x=a@1-2 alice:x=b@3-9 bob:x?a@5-6 carol:x?b@5-6", 0, 0, 1},
		{"in the same tick, nobody knows which was first", "alice:x=a@1-2 bob:x?@2-3", 0, 0, 1},
		{"first the new value and then the old one", "alice:x=a@1-2 alice:x=b@3-20 bob:x?b@5-6 carol:x?a@8-9", 0, 0, 0},
		{"the same with a write that never had an answer", "alice:x=a@1-2 alice:x=b@3 bob:x?b@5-6 carol:x?a@8-9", 0, 0, 0},
		{"a write without an answer that nobody saw", "alice:x=a@1-2 alice:x=b@3 carol:x?a@8-9", 0, 0, 1},
		{"a write without an answer that came late", "alice:x=a@1 bob:x=b@3-4 carol:x?b@5-6 carol:x?a@8-9", 0, 0, 1},
		{"and went away again", "alice:x=a@1 bob:x=b@3-4 carol:x?a@5-6 carol:x?b@8-9", 0, 0, 0},
		{"two writes at once, in an order that all see", "alice:x=a@1-9 bob:x=b@1-9 carol:x?a@10-11 carol:x?a@12-13", 0, 0, 1},
		{"two writes at once, which come and go", "alice:x=a@1-9 bob:x=b@1-9 carol:x?a@10-11 carol:x?b@12-13", 0, 0, 0},
		{"a value that nobody wrote", "bob:x?ghost@1-2", 0, 1, 0},
		{"a value from the future", "bob:x?a@1-2 alice:x=a@3-4", 0, 1, 0},
		{"the same value twice gets the benefit of the doubt", "alice:x=a@1-2 alice:x=b@3-4 alice:x=a@5-6 bob:x?a@7-8", 0, 0, 1},
		{"a read without an answer says nothing", "alice:x=a@1-2 bob:x?@3", 0, 0, 1},
	} {
		ops := parse(t, c.ops)
		r := history.Check(ops)
		if len(r.Stale) != c.stale || len(r.Invented) != c.invented || len(r.Lost) != 0 {
			t.Errorf("%s: %d stale, %d invented, %d lost", c.why, len(r.Stale), len(r.Invented), len(r.Lost))
		}
		if _, ok := history.Linearizable(ops); ok != (c.right == 1) {
			t.Errorf("%s: linearizable is %v", c.why, ok)
		}
	}
}

// The final read decides whether a write is lost, and a write that failed did nothing.
func TestFinalAndFailed(t *testing.T) {
	ops := parse(t, "alice:x=a@1-2 alice:x=b@3-4 auditor:x?a@50-60")
	ops[2].Final = true
	r := history.Check(ops)
	if len(r.Lost) != 1 || len(r.Stale) != 0 || r.Lost[0].Missed.Value != "b" || r.Reads != 0 || r.Writes != 2 {
		t.Errorf("%+v", r)
	}
	ops[1].Outcome = history.Failed
	if r := history.Check(ops); len(r.Lost) != 0 || r.Writes != 1 || r.AllWrites != 2 {
		t.Errorf("%+v", r)
	}
	if _, ok := history.Linearizable(ops); !ok {
		t.Error("the write did nothing")
	}
	ops[2].Value = "b"
	if r := history.Check(ops); len(r.Invented) != 1 {
		t.Errorf("%+v", r)
	}
}

// brute tries every order of every set of the writes without an answer.
func brute(ops []history.Op) bool {
	var place func(left []history.Op, value string) bool
	place = func(left []history.Op, value string) bool {
		over := true
		for _, o := range left {
			over = over && o.Outcome == history.Unknown
		}
		if over {
			return true
		}
		for i, o := range left {
			first := true
			for _, p := range left {
				first = first && p.End >= o.Start
			}
			if !first || !o.Write && o.Value != value {
				continue
			}
			rest := append(append([]history.Op{}, left[:i]...), left[i+1:]...)
			next := value
			if o.Write {
				next = o.Value
			}
			if place(rest, next) {
				return true
			}
		}
		return false
	}
	var some []history.Op
	for _, o := range ops {
		if o.Write || o.Outcome == history.OK {
			some = append(some, o)
		}
	}
	return place(some, "")
}

// On random histories, the search agrees with one that tries everything. A read that Check calls wrong is never in a
// linearizable history. The order that comes out is one, and the core of a bad history is bad and no larger than it must be.
func TestAgainstAllOrders(t *testing.T) {
	good, bad, onlySearch := 0, 0, 0
	for seed := range uint64(30000) {
		r := rand.New(rand.NewPCG(seed, 1))
		var ops []history.Op
		values := []string{""}
		for i := range 1 + r.IntN(7) {
			start := simnet.Time(r.IntN(25))
			o := history.Op{Client: "c", Key: "x", Start: start, End: start + simnet.Time(r.IntN(12)), Outcome: history.OK}
			if r.IntN(2) == 0 {
				o.Write, o.Value = true, string(rune('a'+i))
				if r.IntN(8) == 0 {
					o.Value = "a"
				}
				values = append(values, o.Value)
				if r.IntN(4) == 0 {
					o.Outcome, o.End = history.Unknown, history.Forever
				}
			}
			ops = append(ops, o)
		}
		for i := range ops {
			if !ops[i].Write {
				ops[i].Value = values[r.IntN(len(values))]
			}
		}
		want := brute(ops)
		order, ok := history.Linearizable(ops)
		if ok != want {
			t.Fatalf("seed %d: linearizable is %v for %v", seed, ok, ops)
		}
		c := history.Check(ops)
		wrong := len(c.Stale)+len(c.Lost)+len(c.Invented) > 0
		if ok {
			good++
			if wrong {
				t.Fatalf("seed %d: %v is linearizable, and Check found %+v", seed, ops, c)
			}
			value := ""
			for i, o := range order {
				if o.Write {
					value = o.Value
				} else if o.Value != value {
					t.Fatalf("seed %d: in the order %v, read %d is wrong", seed, order, i)
				}
				for _, later := range order[i+1:] {
					if later.End < o.Start {
						t.Fatalf("seed %d: the order %v turns time round", seed, order)
					}
				}
			}
			continue
		}
		bad++
		if !wrong {
			onlySearch++
		}
		core := history.Core(ops)
		if brute(core) {
			t.Fatalf("seed %d: the core %v of %v is linearizable", seed, core, ops)
		}
		for i, o := range core {
			read := false
			for _, p := range core {
				read = read || !p.Write && p.Value == o.Value
			}
			rest := append(append([]history.Op{}, core[:i]...), core[i+1:]...)
			if !(o.Write && read) && !brute(rest) {
				t.Fatalf("seed %d: %v is not needed in %v", seed, o, core)
			}
		}
	}
	if good < 5000 || bad < 5000 || onlySearch < 500 {
		t.Errorf("%d good, %d bad, %d of these only for the search", good, bad, onlySearch)
	}
}

// Text that is no operation is an error that says what one looks like.
func TestParse(t *testing.T) {
	for _, text := range []string{"", "x", "alice:x=a", "alice:=a@3-4", ":x=a@3-4", "alice:x@3-4", "alice:x=@3-4", "alice:x=a@-4", "alice:x=a@3-b", "alice:x=a@9-4"} {
		if o, err := history.Parse(text); err == nil {
			t.Errorf("%q is %v", text, o)
		}
	}
	if ops := parse(t, "alice:x=a@3 bob:x?@4-5"); ops[0].String() != "alice wrote x=a (from 3, no answer)" || ops[1].String() != "bob read x: nothing (4 to 5)" {
		t.Error(ops)
	}
}
