package chord

import (
	"errors"
	"fmt"
	"math"
	"math/rand/v2"
	"slices"
)

var animals = []string{"capybara", "otter", "wombat", "quokka", "tapir", "badger", "pangolin", "beaver", "marmot", "dormouse"}

// NodeName gives the name of the i-th node of a simulation.
func NodeName(i int) string { return fmt.Sprintf("%s-%d", animals[i%len(animals)], i/len(animals)) }

// KeyName gives the name of the i-th key of a simulation: what the animals of the burrows keep for each other.
func KeyName(i int) string { return fmt.Sprintf("snack-%d", i) }

// Names gives the first n names of a kind.
func Names(n int, name func(int) string) []string {
	out := make([]string, n)
	for i := range out {
		out[i] = name(i)
	}
	return out
}

// Scenario is a network under change. In each round nodes join, say goodbye and fail, and others look keys up in
// between; only then does every node do its maintenance once.
type Scenario struct {
	Options
	Seed    uint64
	Nodes   int // at the start
	Keys    int
	Rounds  int
	Lookups int // in each round
	// In each round, on average.
	Joins, Leaves, Fails float64
}

// Tally is what happened in some rounds.
type Tally struct {
	Rounds, Nodes        int // Nodes is the number at the end
	Joins, Leaves, Fails int
	Lookups              int
	Right                int // lookups that gave the owner that the list of all the nodes gives
	Found                int // and that brought the value
	Hops, MaxHops        int
	Timeouts             int // of the lookups
	Maintenance          int // questions of the rounds
	NodeRounds           int // maintenance turns of all the nodes
}

// Outcome is the end of a simulation.
type Outcome struct {
	Tallies []Tally
	Settled bool
	Rounds  int      // without change, until nothing moved any more
	Wrong   []string // what Check finds after that
	Lost    int      // keys that no node has any more
	Moved   int      // keys that went from one owner to another
}

// Run plays a scenario and gives a tally of every tenth part. The same scenario gives the same outcome.
func (s Scenario) Run() (Outcome, error) {
	if s.Nodes < 1 || s.Keys < 1 || s.Rounds < 1 || s.Lookups < 0 || s.Joins < 0 || s.Leaves < 0 || s.Fails < 0 {
		return Outcome{}, errors.New("a simulation needs a node, a key and a round at least, and nothing negative")
	}
	w, err := Bootstrap(s.Options, s.Seed, Names(s.Nodes, NodeName))
	if err != nil {
		return Outcome{}, err
	}
	rng := rand.New(rand.NewPCG(s.Seed, 2))
	anybody := func() ID {
		ids := w.IDs()
		return ids[rng.IntN(len(ids))]
	}
	for i := range s.Keys {
		if _, err := w.Put(anybody(), KeyName(i), fmt.Sprint("crumbs of ", KeyName(i))); err != nil {
			return Outcome{}, err
		}
	}
	w.Moved = 0
	newcomers := s.Nodes
	// times turns an average into a number: 1.3 is 1, and 2 in three rounds out of ten.
	times := func(average float64) int {
		n := int(average)
		if rng.Float64() < average-float64(n) {
			n++
		}
		return n
	}
	var out Outcome
	part := max(1, s.Rounds/10)
	var t Tally
	for round := 1; round <= s.Rounds; round++ {
		var events []func() error
		add := func(n int, f func() error) {
			for range n {
				events = append(events, f)
			}
		}
		add(times(s.Joins), func() error {
			for {
				_, err := w.Join(NodeName(newcomers), anybody())
				newcomers++
				if !errors.Is(err, ErrTaken) { // a taken identifier: the next name has another
					t.Joins++
					return err
				}
			}
		})
		add(times(s.Leaves), func() error {
			if w.Len() == 1 {
				return nil
			}
			t.Leaves++
			return w.Leave(anybody())
		})
		add(times(s.Fails), func() error {
			if w.Len() == 1 {
				return nil
			}
			t.Fails++
			return w.Fail(anybody())
		})
		add(s.Lookups, func() error {
			key := KeyName(rng.IntN(s.Keys))
			_, found, route, err := w.Get(anybody(), key)
			if err != nil {
				return err
			}
			t.Lookups++
			if route.Owner == w.Ring().Successor(w.Hash(key)) {
				t.Right++
			}
			if found {
				t.Found++
			}
			t.Hops += route.Hops()
			t.MaxHops = max(t.MaxHops, route.Hops())
			t.Timeouts += route.Timeouts
			return nil
		})
		rng.Shuffle(len(events), func(i, j int) { events[i], events[j] = events[j], events[i] })
		for _, e := range events {
			if err := e(); err != nil {
				return out, err
			}
		}
		before := w.Messages
		w.Round()
		t.Maintenance += w.Messages - before
		t.NodeRounds += w.Len()
		t.Rounds++
		if round%part == 0 || round == s.Rounds {
			t.Nodes = w.Len()
			out.Tallies = append(out.Tallies, t)
			t = Tally{}
		}
	}
	out.Rounds, out.Settled = w.Settle(1000)
	out.Wrong = w.Check()
	out.Moved = w.Moved
	have := map[string]bool{}
	for _, id := range w.IDs() {
		for _, k := range w.Node(id).Keys() {
			have[k] = true
		}
	}
	out.Lost = s.Keys - len(have)
	return out, nil
}

// Load is how the keys are spread over the servers.
type Load struct {
	Servers, Virtual, Keys int
	Each                   []int // keys of each server, the greatest first
}

// Spread gives every server a number of places on the ring, and counts the keys of each. With one place per
// server it is the load of the nodes.
func Spread(s Space, servers, virtual, keys int) (Load, error) {
	if servers < 1 || virtual < 1 || keys < 0 {
		return Load{}, errors.New("it takes a server and a place on the ring at least")
	}
	owner := map[ID]int{}
	var ids []ID
	for i := range servers {
		for v := range virtual {
			name := NodeName(i)
			if v > 0 {
				name = fmt.Sprintf("%s#%d", name, v)
			}
			id := s.Hash(name)
			if other, taken := owner[id]; taken {
				if other == i {
					continue
				}
				return Load{}, fmt.Errorf("%w: %d, by %s and %s; use more bits", ErrTaken, id, NodeName(other), name)
			}
			owner[id] = i
			ids = append(ids, id)
		}
	}
	ring := NewRing(s, ids)
	l := Load{servers, virtual, keys, make([]int, servers)}
	for i := range keys {
		l.Each[owner[ring.Successor(s.Hash(KeyName(i)))]]++
	}
	slices.Sort(l.Each)
	slices.Reverse(l.Each)
	return l, nil
}

// Mean is the number of keys of a server if they were spread evenly.
func (l Load) Mean() float64 { return float64(l.Keys) / float64(l.Servers) }

// Deviation is the standard deviation of the load, as a part of the mean.
func (l Load) Deviation() float64 {
	sum := 0.0
	for _, n := range l.Each {
		d := float64(n) - l.Mean()
		sum += d * d
	}
	return math.Sqrt(sum/float64(l.Servers)) / l.Mean()
}

// HopCount is how many nodes the lookups of a network asked.
type HopCount struct {
	Nodes, Lookups int
	Mean           float64
	High           int // 99 % of the lookups need no more
	Max            int
}

// CountHops looks keys up in a settled network, each from a node chosen by the seed.
func CountHops(opts Options, seed uint64, nodes, lookups int) (HopCount, error) {
	if nodes < 1 || lookups < 1 {
		return HopCount{}, errors.New("it takes a node and a lookup at least")
	}
	w, err := Bootstrap(opts, seed, Names(nodes, NodeName))
	if err != nil {
		return HopCount{}, err
	}
	rng := rand.New(rand.NewPCG(seed, 3))
	ids := w.IDs()
	hops := make([]int, lookups)
	total := 0
	for i := range hops {
		route, err := w.Find(ids[rng.IntN(len(ids))], ID(rng.Uint64N(uint64(w.Size()))))
		if err != nil {
			return HopCount{}, err
		}
		hops[i] = route.Hops()
		total += hops[i]
	}
	slices.Sort(hops)
	return HopCount{nodes, lookups, float64(total) / float64(lookups), hops[(lookups*99-1)/100], hops[lookups-1]}, nil
}
