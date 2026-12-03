package clock_test

import (
	"math/rand/v2"
	"slices"
	"testing"

	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/clock"
	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/internal/scenario"
	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/simnet"
)

// random gives the history of a run with 1 to 6 processes, in which messages overtake each other and get lost, and
// processes crash and start again.
func random(seed uint64, forgetful bool) *clock.History {
	r := rand.New(rand.NewPCG(seed, 99))
	n := 1 + r.IntN(6)
	clocks := clock.New(n)
	clocks.Forgetful = forgetful
	w := simnet.New(simnet.Options{Seed: seed, MinDelay: 1, MaxDelay: simnet.Time(1 + r.IntN(60)), Loss: r.Float64() / 4, Stamp: clocks.Stamp})
	for _, name := range scenario.Names[:n] {
		w.Add(name, scenario.Chatter(10))
	}
	scenario.Trouble(w, r.IntN, r.IntN(8), 300)
	w.Run(300)
	return clock.Read(w.Names(), w.Log)
}

// closure works out the happened-before relation again, in the slow and obvious way: a table of the direct causes, and
// then each way through each event.
func closure(h *clock.History) [][]bool {
	n := len(h.Events)
	before := make([][]bool, n)
	for i := range before {
		before[i] = make([]bool, n)
	}
	for a, x := range h.Events {
		for b, y := range h.Events {
			sameProcess := x.Node == y.Node && a < b
			message := x.Kind == simnet.Send && y.Kind == simnet.Receive && x.Message.Number == y.Message.Number
			before[a][b] = sameProcess || message
		}
	}
	for k := range n {
		for a := range n {
			for b := 0; before[a][k] && b < n; b++ {
				before[a][b] = before[a][b] || before[k][b]
			}
		}
	}
	return before
}

// For each pair of events of random runs: if a causal path leads from a to b, the Lamport value of a is the smaller one;
// and the vector of a is before that of b exactly when there is such a path.
func TestClocksAndCausality(t *testing.T) {
	ordered, concurrent, misleading := 0, 0, 0
	for seed := range uint64(150) {
		h := random(seed, false)
		before := closure(h)
		for a, x := range h.Events {
			for b, y := range h.Events {
				relation := clock.Concurrent
				switch {
				case a == b:
					relation = clock.Same
				case before[a][b]:
					relation = clock.Before
					ordered++
					if x.Stamp().Lamport >= y.Stamp().Lamport {
						t.Fatalf("seed %d: %s is before %s, and the Lamport values are %v and %v", seed, x.Label, y.Label, x.Stamp(), y.Stamp())
					}
				case before[b][a]:
					relation = clock.After
				default:
					concurrent++
					if x.Stamp().Lamport < y.Stamp().Lamport {
						misleading++
					}
				}
				if got := x.Stamp().Vector.Compare(y.Stamp().Vector); got != relation {
					t.Fatalf("seed %d: the vectors %v of %s and %v of %s say %v; it is %v", seed, x.Stamp().Vector, x.Label, y.Stamp().Vector, y.Label, got, relation)
				}
				if got := h.Relation(a, b); got != relation {
					t.Fatalf("seed %d: the history says %v of %s and %s; it is %v", seed, got, x.Label, y.Label, relation)
				}
				path := h.Path(a, b)
				if (path != nil) != (relation == clock.Before || relation == clock.Same) {
					t.Fatalf("seed %d: the path from %s to %s is %v, and it is %v", seed, x.Label, y.Label, path, relation)
				}
				for i, e := range path {
					if i == 0 && e != a || i == len(path)-1 && e != b || i > 0 && h.Events[e].Previous != path[i-1] && h.Events[e].Cause != path[i-1] {
						t.Fatalf("seed %d: %v is not a path from %d to %d", seed, path, a, b)
					}
				}
			}
		}
		if r := h.Check(); len(r.WrongLamport)+len(r.WrongVector) > 0 || r.Ordered+r.Concurrent != r.Pairs {
			t.Fatalf("seed %d: %+v", seed, r)
		}
	}
	// The runs have both kinds of pairs, and the converse of the clock condition does not hold.
	if ordered < 10000 || concurrent < 10000 || misleading < 10000 {
		t.Errorf("%d ordered pairs, %d concurrent ones, %d of them with Lamport values that look ordered", ordered, concurrent, misleading)
	}
}

// The total order has each event once, never an event before one of its causes, and no two events in the same place.
func TestTotalOrder(t *testing.T) {
	for seed := range uint64(150) {
		h := random(seed, false)
		order := h.Total()
		place := make([]int, len(order))
		for i, e := range order {
			place[e] = i
			if i > 0 {
				x, y := h.Events[order[i-1]], h.Events[e]
				if x.Stamp().Lamport == y.Stamp().Lamport && x.Node >= y.Node {
					t.Fatalf("seed %d: %s and %s have the same place", seed, x.Label, y.Label)
				}
			}
		}
		for a := range order {
			for b := range order {
				if h.Relation(a, b) == clock.Before && place[a] >= place[b] {
					t.Fatalf("seed %d: %s comes after %s", seed, h.Events[a].Label, h.Events[b].Label)
				}
			}
		}
		slices.Sort(order)
		for i, e := range order {
			if i != e {
				t.Fatalf("seed %d: event %d is missing", seed, i)
			}
		}
	}
}

// Clocks that start from zero after a crash break both properties, and Check notices it.
func TestAClockThatForgets(t *testing.T) {
	lamport, vector := 0, 0
	for seed := range uint64(150) {
		r := random(seed, true).Check()
		lamport += len(r.WrongLamport)
		vector += len(r.WrongVector)
	}
	if lamport == 0 || vector == 0 {
		t.Errorf("%d wrong pairs of Lamport values and %d of vectors", lamport, vector)
	}
}

// A small run worked out by hand: the otter writes to the wombat, who writes to the tapir, who did something before.
func TestByHand(t *testing.T) {
	w := simnet.New(simnet.Options{Stamp: clock.New(3).Stamp, Route: func(m simnet.Message, _ simnet.Time) (simnet.Time, bool) {
		return simnet.Time(2 + m.Number), true
	}})
	for _, name := range []string{"otter", "wombat", "tapir"} {
		w.Add(name, scenario.Still)
	}
	otter, wombat, tapir := w.Node(0), w.Node(1), w.Node(2)
	w.At(1, func() { otter.Do("naps", nil) })
	w.At(2, func() { otter.Send(1, "soup", nil) }) // it arrives at 5
	w.At(3, func() { tapir.Do("hums", nil) })
	w.At(4, func() { wombat.Do("hums", nil) })
	w.At(6, func() { wombat.Send(2, "thanks", nil) }) // it arrives at 10
	w.At(8, func() { otter.Do("hums", nil) })
	w.Run(20)
	h := clock.Read(w.Names(), w.Log)
	want := map[string]clock.Stamp{
		"o1": {1, clock.Vector{1, 0, 0}}, "o2": {2, clock.Vector{2, 0, 0}}, "o3": {3, clock.Vector{3, 0, 0}},
		"w1": {1, clock.Vector{0, 1, 0}}, "w2": {3, clock.Vector{2, 2, 0}}, "w3": {4, clock.Vector{2, 3, 0}},
		"t1": {1, clock.Vector{0, 0, 1}}, "t2": {5, clock.Vector{2, 3, 2}},
	}
	if len(h.Events) != len(want) {
		t.Fatalf("%d events", len(h.Events))
	}
	for _, e := range h.Events {
		if s := e.Stamp(); s.Lamport != want[e.Label].Lamport || !slices.Equal(s.Vector, want[e.Label].Vector) {
			t.Errorf("%s has %v, want %v", e.Label, s, want[e.Label])
		}
	}
	if got := h.Relation(h.Find("o1"), h.Find("t2")); got != clock.Before {
		t.Errorf("o1 and t2: %v", got)
	}
	if got := h.Relation(h.Find("o3"), h.Find("t2")); got != clock.Concurrent {
		t.Errorf("o3 and t2: %v", got)
	}
	if path := h.Path(h.Find("o1"), h.Find("t2")); len(path) != 5 {
		t.Errorf("the path from o1 to t2 is %v", path)
	}
}

// The short name of a process is the number at its end, or its first letter.
func TestTag(t *testing.T) {
	for name, want := range map[string]string{"otter": "o", "Wombat": "w", "p12": "12", "é": "é", "": "?"} {
		if got := clock.Tag(name); got != want {
			t.Errorf("%q: %q", name, got)
		}
	}
}
