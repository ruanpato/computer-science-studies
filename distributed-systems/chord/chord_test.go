package chord

import (
	"errors"
	"fmt"
	"math"
	"math/rand/v2"
	"reflect"
	"slices"
	"strings"
	"testing"
)

// The intervals go clockwise, also over 0, and one with equal ends is the whole ring.
func TestIntervals(t *testing.T) {
	s := Space{3}
	members := func(in func(x, a, b ID) bool, a, b ID) string {
		var out strings.Builder
		for x := range s.Size() {
			if in(x, a, b) {
				fmt.Fprint(&out, x)
			}
		}
		return out.String()
	}
	for _, c := range []struct {
		a, b          ID
		within, betwn string
	}{
		{2, 5, "345", "34"}, {6, 1, "017", "07"}, {7, 0, "0", ""}, {0, 7, "1234567", "123456"},
		{4, 4, "01234567", "0123567"}, {0, 0, "01234567", "1234567"}, {3, 4, "4", ""},
	} {
		if got := members(s.Within, c.a, c.b); got != c.within {
			t.Errorf("(%d, %d] has %q, want %q", c.a, c.b, got, c.within)
		}
		if got := members(s.Between, c.a, c.b); got != c.betwn {
			t.Errorf("(%d, %d) has %q, want %q", c.a, c.b, got, c.betwn)
		}
	}
	if s.Add(6, 4) != 2 || s.Distance(6, 2) != 4 || s.Distance(2, 2) != 0 {
		t.Error("the ring does not close")
	}
}

// A name has its place by the first bits of its SHA-1, which the command sha1sum also gives.
func TestHash(t *testing.T) {
	// printf abc | sha1sum: a9993e36...
	for bits, want := range map[uint]ID{4: 0xa, 8: 0xa9, 16: 0xa999, 32: 0xa9993e36} {
		if got := (Space{bits}).Hash("abc"); got != want {
			t.Errorf("%d bits: %x, want %x", bits, got, want)
		}
	}
	for _, bits := range []uint{0, 64, 200} {
		if CheckBits(bits) == nil {
			t.Errorf("a ring of %d bits was accepted", bits)
		}
	}
}

// place makes a settled network with nodes at chosen places.
func place(t *testing.T, opts Options, ids ...ID) *Network {
	t.Helper()
	w, err := NewNetwork(opts, 1)
	if err != nil {
		t.Fatal(err)
	}
	for i, id := range ids {
		if _, err := w.JoinAt(fmt.Sprint("n", id), id, ids[0]); err != nil {
			t.Fatalf("node %d: %v", i, err)
		}
	}
	settle(t, w)
	return w
}

// settle lets a network come to rest and compares it with the list of all its nodes.
func settle(t *testing.T, w *Network) {
	t.Helper()
	if rounds, ok := w.Settle(200); !ok {
		t.Fatalf("still changing after %d rounds", rounds)
	}
	if wrong := w.Check(); len(wrong) > 0 {
		t.Fatalf("%d things are wrong in a settled network, the first: %s", len(wrong), wrong[0])
	}
}

// The network of the article on Chord in IEEE/ACM Transactions on Networking: ten nodes on a ring of 6 bits, the
// finger table of node 8 and the way of a lookup for key 54.
func TestExampleOfTheArticle(t *testing.T) {
	w := place(t, Options{Bits: 6}, 1, 8, 14, 21, 32, 38, 42, 48, 51, 56)
	if got, want := w.Node(8).Fingers(), []ID{14, 14, 14, 21, 32, 42}; !slices.Equal(got, want) {
		t.Errorf("the fingers of node 8 are %v, want %v", got, want)
	}
	route, err := w.Find(8, 54)
	if err != nil || !slices.Equal(route.Path, []ID{8, 42, 51, 56}) || route.Owner != 56 {
		t.Errorf("the lookup of 54 from node 8 went %v (%v), want 8 42 51 56", route.Path, err)
	}
	// Node 26 joins between 21 and 32, as in the article.
	if _, err := w.JoinAt("n26", 26, 8); err != nil {
		t.Fatal(err)
	}
	if got := w.Node(21).Successor(); got != 32 {
		t.Errorf("node 21 knew about 26 before its round: its successor is %d", got)
	}
	settle(t, w)
	if got := w.Node(21).Successor(); got != 26 {
		t.Errorf("the successor of node 21 is %d, want 26", got)
	}
}

// Property: in settled networks of every size from 1 to 40, on small and on large rings, a lookup of any place from
// any node gives the owner that a search of the whole ring gives.
func TestLookupAgainstTheWholeRing(t *testing.T) {
	rng := rand.New(rand.NewPCG(108, 1))
	for size := 1; size <= 40; size++ {
		for _, bits := range []uint{6, 8, 32, 63} {
			w, err := NewNetwork(Options{Bits: bits}, uint64(size))
			if err != nil {
				t.Fatal(err)
			}
			for i := 0; w.Len() < size; i++ {
				ids := w.IDs()
				via := ID(0)
				if len(ids) > 0 {
					via = ids[rng.IntN(len(ids))]
				}
				if _, err := w.Join(NodeName(i), via); err != nil && !errors.Is(err, ErrTaken) {
					t.Fatal(err)
				}
			}
			settle(t, w)
			ring := w.Ring()
			places := []ID{0, w.Size() - 1}
			for _, id := range ring.IDs {
				places = append(places, id, w.Add(id, 1), w.Add(id, w.Size()-1))
			}
			for range 50 {
				places = append(places, ID(rng.Uint64N(uint64(w.Size()))))
			}
			for _, id := range places {
				from := ring.IDs[rng.IntN(len(ring.IDs))]
				route, err := w.Find(from, id)
				if want := ring.Successor(id); err != nil || route.Owner != want || route.Timeouts > 0 {
					t.Fatalf("%d nodes, %d bits: the owner of %d from %d is %d (%v), want %d", size, bits, id, from, route.Owner, err, want)
				}
				if last := route.Path[len(route.Path)-1]; last != route.Owner {
					t.Fatalf("the way %v does not end at the owner %d", route.Path, route.Owner)
				}
				// No step may go past the place.
				for i := 1; i < len(route.Path)-1; i++ {
					if w.Distance(from, route.Path[i]) <= w.Distance(from, route.Path[i-1]) || !w.Between(route.Path[i], from, id) {
						t.Fatalf("the way %v to %d goes back or too far", route.Path, id)
					}
				}
			}
		}
	}
}

// A single node owns everything, is its own successor, and can leave and be replaced.
func TestOneNode(t *testing.T) {
	w := place(t, Options{Bits: 4}, 9)
	for id := range w.Size() {
		if route, err := w.Find(9, id); err != nil || route.Owner != 9 || route.Hops() != 0 {
			t.Errorf("place %d: %+v, %v", id, route, err)
		}
	}
	if _, err := w.Put(9, "cake", "carrot"); err != nil {
		t.Fatal(err)
	}
	if _, err := w.JoinAt("two", 2, 9); err != nil {
		t.Fatal(err)
	}
	settle(t, w)
	if err := w.Leave(9); err != nil {
		t.Fatal(err)
	}
	settle(t, w)
	if v, found, _, _ := w.Get(2, "cake"); !found || v != "carrot" {
		t.Error("the cake did not stay with the node that stayed")
	}
	if err := w.Leave(2); err != nil || w.Len() != 0 {
		t.Errorf("the last node: %v, %d left", err, w.Len())
	}
	if _, err := w.Join("new", 0); err != nil || w.Len() != 1 {
		t.Errorf("after the last one left: %v", err)
	}
}

// Two nodes cannot have one place. The second is refused, also before any round, and the ring stays as it was.
func TestCollision(t *testing.T) {
	w := place(t, Options{Bits: 5}, 3, 17, 30)
	for _, id := range []ID{3, 17, 30} {
		for _, via := range []ID{3, 17, 30} {
			if _, err := w.JoinAt("impostor", id, via); !errors.Is(err, ErrTaken) {
				t.Errorf("a second node %d was accepted: %v", id, err)
			}
		}
	}
	if _, err := w.JoinAt("new", 20, 3); err != nil {
		t.Fatal(err)
	}
	if _, err := w.JoinAt("impostor", 20, 17); !errors.Is(err, ErrTaken) {
		t.Errorf("a second node 20 was accepted before the round: %v", err)
	}
	if _, err := w.JoinAt("far", 32, 3); err == nil {
		t.Error("a node outside the ring was accepted")
	}
	if _, err := w.JoinAt("lost", 5, 4); !errors.Is(err, ErrAbsent) {
		t.Errorf("a node joined through one that is not there: %v", err)
	}
	settle(t, w)
	if w.Len() != 4 {
		t.Errorf("%d nodes, want 4", w.Len())
	}

	// On a ring of 3 bits every place gets taken, and then nobody else can come.
	full := place(t, Options{Bits: 3}, 0, 1, 2, 3, 4, 5, 6, 7)
	for i := range 20 {
		if _, err := full.Join(NodeName(i), 0); !errors.Is(err, ErrTaken) {
			t.Errorf("%s found a place on a full ring: %v", NodeName(i), err)
		}
	}
}

// Two keys with the same place are two keys.
func TestKeysWithTheSamePlace(t *testing.T) {
	w := place(t, Options{Bits: 2}, 1, 3)
	for i := range 20 {
		if _, err := w.Put(1, KeyName(i), fmt.Sprint(i)); err != nil {
			t.Fatal(err)
		}
	}
	for i := range 20 {
		if v, found, _, _ := w.Get(3, KeyName(i)); !found || v != fmt.Sprint(i) {
			t.Errorf("%s is %q, %v", KeyName(i), v, found)
		}
	}
}

// fill stores n keys from random nodes.
func fill(t *testing.T, w *Network, rng *rand.Rand, n int) {
	t.Helper()
	ids := w.IDs()
	for i := range n {
		if _, err := w.Put(ids[rng.IntN(len(ids))], KeyName(i), fmt.Sprint(i)); err != nil {
			t.Fatal(err)
		}
	}
}

// everyKey fails unless each key is where the whole ring says and comes back from a random node.
func everyKey(t *testing.T, w *Network, rng *rand.Rand, n int, when string) {
	t.Helper()
	ring := w.Ring()
	for i := range n {
		from := ring.IDs[rng.IntN(len(ring.IDs))]
		v, found, route, err := w.Get(from, KeyName(i))
		if err != nil || !found || v != fmt.Sprint(i) || route.Owner != ring.Successor(w.Hash(KeyName(i))) {
			t.Fatalf("%s: %s from %d is %q (%v, %v) at %d, want it at %d",
				when, KeyName(i), from, v, found, err, route.Owner, ring.Successor(w.Hash(KeyName(i))))
		}
	}
}

// Nodes that join one after the other, without a round in between, also at neighbouring places: each lookup is right
// at once, because the keys move in the join and the successor knows who came before it. The fingers follow in the rounds.
func TestJoinsWithoutARound(t *testing.T) {
	for seed := range uint64(40) {
		rng := rand.New(rand.NewPCG(108, seed))
		w := place(t, Options{Bits: 8}, ID(rng.IntN(256)))
		fill(t, w, rng, 60)
		for range 2 + rng.IntN(30) {
			ids := w.IDs()
			id := ids[rng.IntN(len(ids))] + ID(rng.IntN(4))
			if rng.IntN(2) == 0 {
				id = ID(rng.IntN(256))
			}
			if _, err := w.JoinAt("n", id%256, ids[rng.IntN(len(ids))]); err != nil && !errors.Is(err, ErrTaken) {
				t.Fatal(err)
			}
			everyKey(t, w, rng, 60, fmt.Sprintf("seed %d, %d nodes", seed, w.Len()))
		}
		settle(t, w)
		everyKey(t, w, rng, 60, "settled")
	}
}

// describe gives the neighbours and the number of keys of every node, for a test that fails.
func describe(w *Network) string {
	var out []string
	for _, id := range w.IDs() {
		n := w.Node(id)
		before := "?"
		if p, ok := n.Predecessor(); ok {
			before = fmt.Sprint(p)
		}
		out = append(out, fmt.Sprintf("%s<-%d->%v (%d keys)", before, id, n.Successors(), len(n.Keys())))
	}
	return strings.Join(out, "  ")
}

// Nodes that join and say goodbye in any order, without a round in between: no key is ever lost, and after the rounds each
// one is at its owner, with its copies.
func TestJoinsAndGoodbyesWithoutARound(t *testing.T) {
	for seed := range uint64(150) {
		rng := rand.New(rand.NewPCG(109, seed))
		w := place(t, Options{Bits: 8, Successors: 1 + rng.IntN(4), Copies: 1}, ID(rng.IntN(256)))
		fill(t, w, rng, 60)
		var history []string
		for range 4 {
			for range rng.IntN(25) {
				ids := w.IDs()
				any := ids[rng.IntN(len(ids))]
				if w.Len() > 1 && rng.IntN(2) == 0 {
					if err := w.Leave(any); err != nil {
						t.Fatal(err)
					}
				} else if _, err := w.JoinAt("n", ID(rng.IntN(256)), any); err != nil && !errors.Is(err, ErrTaken) {
					t.Fatal(err)
				}
				have := 0
				for _, id := range w.IDs() {
					have += len(w.Node(id).Keys())
				}
				history = append(history, describe(w))
				if have != 60 {
					t.Fatalf("seed %d: %d keys of 60 in the network; the last states:\n%s", seed, have, strings.Join(history[max(0, len(history)-6):], "\n"))
				}
			}
			settle(t, w)
			everyKey(t, w, rng, 60, "settled")
		}
	}
}

// With a list of four successors and three copies, two neighbours that fail in the same moment lose no key, and the ring closes
// again.
func TestNeighboursFail(t *testing.T) {
	for seed := range uint64(60) {
		rng := rand.New(rand.NewPCG(110, seed))
		w, err := Bootstrap(Options{Bits: 16}, seed, Names(5+rng.IntN(30), NodeName))
		if err != nil {
			t.Fatal(err)
		}
		fill(t, w, rng, 100)
		for w.Len() > 4 {
			ids := w.IDs()
			first := rng.IntN(len(ids))
			for i := range 2 {
				if err := w.Fail(ids[(first+i)%len(ids)]); err != nil {
					t.Fatal(err)
				}
			}
			// Before any round, a lookup finds its way around them, and the next node has the copy.
			for i := range 100 {
				ids := w.IDs()
				if v, found, _, _ := w.Get(ids[rng.IntN(len(ids))], KeyName(i)); !found || v != fmt.Sprint(i) {
					t.Fatalf("seed %d, %d nodes: %s was lost", seed, w.Len(), KeyName(i))
				}
			}
			settle(t, w)
			everyKey(t, w, rng, 100, "settled")
		}
	}
}

// With two copies of each key, one node may fail at the worst moment: right after a neighbour joined or said goodbye, and
// before any round. Every key is still found at once.
func TestFailureNextToAChange(t *testing.T) {
	for seed := range uint64(300) {
		rng := rand.New(rand.NewPCG(112, seed))
		w, err := Bootstrap(Options{Bits: 16, Copies: 2}, seed, Names(12+rng.IntN(10), NodeName))
		if err != nil {
			t.Fatal(err)
		}
		fill(t, w, rng, 80)
		for range 4 {
			ids := w.IDs()
			changed := ids[rng.IntN(len(ids))]
			if rng.IntN(2) == 0 {
				if err := w.Leave(changed); err != nil {
					t.Fatal(err)
				}
			} else {
				changed = ID(rng.IntN(1 << 16))
				if _, err := w.JoinAt("new", changed, ids[0]); err != nil && !errors.Is(err, ErrTaken) {
					t.Fatal(err)
				}
			}
			// The one that fails is the changed one, if it is there, or one of its two neighbours.
			ring := w.Ring()
			near := []ID{ring.Successor(changed), ring.Previous(ring.Successor(changed)), ring.Next(ring.Successor(changed), 1)[0]}
			gone := near[rng.IntN(len(near))]
			if err := w.Fail(gone); err != nil {
				t.Fatal(err)
			}
			for i := range 80 {
				ids := w.IDs()
				if v, found, _, _ := w.Get(ids[rng.IntN(len(ids))], KeyName(i)); !found || v != fmt.Sprint(i) {
					t.Fatalf("seed %d: %s is lost after a change at %d and the failure of %d: %s", seed, KeyName(i), changed, gone, describe(w))
				}
			}
			settle(t, w)
			everyKey(t, w, rng, 80, "settled")
		}
	}
}

// Somebody joins just before a node that has failed, and before its neighbours noticed. The newcomer is known at once by the
// node after it, and owns its places.
func TestJoinNextToAFailure(t *testing.T) {
	w := place(t, Options{Bits: 8}, 10, 60, 100, 180, 230)
	if err := w.Fail(100); err != nil {
		t.Fatal(err)
	}
	if _, err := w.JoinAt("new", 90, 10); err != nil {
		t.Fatal(err)
	}
	if p, ok := w.Node(180).Predecessor(); !ok || p != 90 {
		t.Errorf("node 180 has the predecessor %d (%v), want 90", p, ok)
	}
	for id, want := range map[ID]ID{61: 90, 90: 90, 91: 180, 100: 180, 180: 180} {
		if route, _ := w.Find(230, id); route.Owner != want {
			t.Errorf("the owner of %d is %d, want %d", id, route.Owner, want)
		}
	}
	settle(t, w)
}

// The neighbours of a node that says goodbye know each other at once.
func TestGoodbyeIntroducesTheNeighbours(t *testing.T) {
	w := place(t, Options{Bits: 8}, 10, 60, 100, 180, 230)
	if err := w.Leave(100); err != nil {
		t.Fatal(err)
	}
	if p, _ := w.Node(180).Predecessor(); p != 60 || w.Node(60).Successor() != 180 || slices.Contains(w.Node(10).Successors(), 100) {
		t.Errorf("after the goodbye of 100: %s", describe(w))
	}
	for _, id := range []ID{10, 60, 180} {
		if err := w.Leave(id); err != nil {
			t.Fatal(err)
		}
		for _, other := range w.IDs() {
			if slices.Contains(w.Node(other).Successors(), id) {
				t.Errorf("node %d still has %d in its list: %s", other, id, describe(w))
			}
		}
	}
	if p, ok := w.Node(230).Predecessor(); ok || w.Node(230).Successor() != 230 {
		t.Errorf("the last node has the predecessor %d, and the successors %v", p, w.Node(230).Successors())
	}
}

// With two copies of each key, all the nodes but one may fail, one in each round, also the one that has just taken the keys of the last.
func TestOneFailureInEachRound(t *testing.T) {
	rng := rand.New(rand.NewPCG(113, 1))
	w, err := Bootstrap(Options{Copies: 2}, 1, Names(30, NodeName))
	if err != nil {
		t.Fatal(err)
	}
	fill(t, w, rng, 100)
	for at := w.IDs()[10]; w.Len() > 1; w.Round() {
		next := w.Ring().Next(at, 1)[0]
		if err := w.Fail(at); err != nil {
			t.Fatal(err)
		}
		at = next
		for i := range 100 {
			if _, found, _, _ := w.Get(next, KeyName(i)); !found {
				t.Fatalf("with %d nodes, %s is lost", w.Len(), KeyName(i))
			}
		}
	}
}

// The second node of a network has all that the first one had, and the first may fail at once.
func TestSecondNode(t *testing.T) {
	w := place(t, Options{Bits: 8}, 100)
	fill(t, w, rand.New(rand.NewPCG(114, 1)), 50)
	if _, err := w.JoinAt("second", 200, 100); err != nil {
		t.Fatal(err)
	}
	if err := w.Fail(100); err != nil {
		t.Fatal(err)
	}
	for i := range 50 {
		if _, found, _, _ := w.Get(200, KeyName(i)); !found {
			t.Errorf("%s is lost", KeyName(i))
		}
	}
	settle(t, w)
}

// A node that loses its whole list of successors finds the ring again by its fingers, without walking all round it.
func TestLostSuccessors(t *testing.T) {
	w, err := Bootstrap(Options{Successors: 2, Copies: 1}, 1, Names(200, NodeName))
	if err != nil {
		t.Fatal(err)
	}
	n := w.Node(w.IDs()[50])
	for _, id := range n.Successors() {
		if err := w.Fail(id); err != nil {
			t.Fatal(err)
		}
	}
	w.Messages = 0
	n.checkNeighbours()
	if want := w.Ring().Next(n.ID, 1)[0]; n.Successor() != want || w.Messages > 20 {
		t.Errorf("the successor is %d after %d questions, want %d after a few", n.Successor(), w.Messages, want)
	}
	settle(t, w)
}

// Without copies, what a node had is gone with it, and nothing else is.
func TestFailureWithoutCopies(t *testing.T) {
	rng := rand.New(rand.NewPCG(111, 1))
	w, err := Bootstrap(Options{Copies: 1}, 1, Names(20, NodeName))
	if err != nil {
		t.Fatal(err)
	}
	fill(t, w, rng, 200)
	victim := w.Node(w.Ring().Successor(w.Hash(KeyName(0))))
	gone := victim.Keys()
	if err := w.Fail(victim.ID); err != nil {
		t.Fatal(err)
	}
	settle(t, w)
	for i := range 200 {
		if _, found, _, _ := w.Get(w.IDs()[0], KeyName(i)); found == slices.Contains(gone, KeyName(i)) {
			t.Errorf("%s: found is %v", KeyName(i), found)
		}
	}
}

// Nodes that join one by one and settle know the same as those of Bootstrap, where the experiments start.
func TestBootstrap(t *testing.T) {
	names := Names(50, NodeName)
	w, err := Bootstrap(Options{}, 1, names)
	if err != nil {
		t.Fatal(err)
	}
	if wrong := w.Check(); len(wrong) > 0 {
		t.Fatalf("%d things are wrong, the first: %s", len(wrong), wrong[0])
	}
	joined, _ := NewNetwork(Options{}, 1)
	for _, name := range names {
		via := ID(0)
		if joined.Len() > 0 {
			via = joined.IDs()[0]
		}
		if _, err := joined.Join(name, via); err != nil {
			t.Fatal(err)
		}
	}
	settle(t, joined)
	for _, id := range w.IDs() {
		a, b := w.Node(id), joined.Node(id)
		if !reflect.DeepEqual(a.Successors(), b.Successors()) || !reflect.DeepEqual(a.Fingers(), b.Fingers()) {
			t.Errorf("node %d differs", id)
		}
	}
	if _, err := Bootstrap(Options{Bits: 2}, 1, names); !errors.Is(err, ErrTaken) {
		t.Errorf("fifty nodes on a ring of four places: %v", err)
	}
	for _, o := range []Options{{Bits: 64}, {Successors: -1}, {Successors: 2, Copies: 4}, {Copies: -1}} {
		if _, err := NewNetwork(o, 1); err == nil {
			t.Errorf("%+v was accepted", o)
		}
	}
}

// A lookup asks about half the logarithm of the number of nodes, and one more to reach the owner: each time the ring
// doubles, half a step more. A walk from successor to successor would ask half the nodes.
func TestHopsGrowLogarithmically(t *testing.T) {
	var last HopCount
	for nodes := 16; nodes <= 4096; nodes *= 4 {
		h, err := CountHops(Options{}, 1, nodes, 20000)
		if err != nil {
			t.Fatal(err)
		}
		log := math.Log2(float64(nodes))
		if want := log/2 + 0.6; math.Abs(h.Mean-want) > 0.25 {
			t.Errorf("%d nodes: %.2f hops on average, want about %.1f", nodes, h.Mean, want)
		}
		if float64(h.Max) > 2*log {
			t.Errorf("%d nodes: a lookup took %d hops, more than twice the logarithm", nodes, h.Max)
		}
		if growth := h.Mean - last.Mean; last.Nodes > 0 && math.Abs(growth-1) > 0.35 {
			t.Errorf("from %d to %d nodes, the average grew by %.2f, want about 1", last.Nodes, nodes, growth)
		}
		last = h
	}
}

// The load is counted as the nodes of a network have it, and virtual nodes even it out: the deviation goes down with the square
// root of their number.
func TestSpread(t *testing.T) {
	const servers, keys = 100, 5000
	l, err := Spread(Space{32}, servers, 1, keys)
	if err != nil {
		t.Fatal(err)
	}
	w, err := Bootstrap(Options{}, 1, Names(servers, NodeName))
	if err != nil {
		t.Fatal(err)
	}
	fill(t, w, rand.New(rand.NewPCG(1, 1)), keys)
	var each []int
	for _, id := range w.IDs() {
		each = append(each, len(w.Node(id).Keys()))
	}
	slices.Sort(each)
	slices.Reverse(each)
	if !slices.Equal(l.Each, each) {
		t.Errorf("the load is %v, and the nodes have %v", l.Each, each)
	}
	total := 0
	for _, virtual := range []int{1, 4, 16, 64} {
		l, err := Spread(Space{48}, 400, virtual, 400000)
		if err != nil {
			t.Fatal(err)
		}
		total = 0
		for _, n := range l.Each {
			total += n
		}
		if want := 1 / math.Sqrt(float64(virtual)); total != 400000 || math.Abs(l.Deviation()-want) > want/5 {
			t.Errorf("%d virtual nodes: deviation %.3f, want about %.3f; %d keys", virtual, l.Deviation(), want, total)
		}
	}
}

// One more node takes keys only from its successor. With hash mod n, nearly all the keys move.
func TestFewKeysMove(t *testing.T) {
	const nodes, keys = 50, 20000
	w, err := Bootstrap(Options{Copies: 1}, 1, Names(nodes, NodeName))
	if err != nil {
		t.Fatal(err)
	}
	fill(t, w, rand.New(rand.NewPCG(1, 1)), keys)
	before := w.Ring()
	n, err := w.Join("latecomer", w.IDs()[0])
	if err != nil {
		t.Fatal(err)
	}
	after, moved, modulo := w.Ring(), 0, 0
	for i := range keys {
		h := w.Hash(KeyName(i))
		if from, to := before.Successor(h), after.Successor(h); from != to {
			moved++
			if to != n.ID || from != after.Next(n.ID, 1)[0] {
				t.Fatalf("%s moved from %d to %d", KeyName(i), from, to)
			}
		}
		if h%nodes != h%(nodes+1) {
			modulo++
		}
	}
	if moved != len(n.Keys()) || w.Moved != moved || moved > keys/10 || modulo < keys*9/10 {
		t.Errorf("%d keys moved, the new node has %d, the counter says %d, and with the remainder it would be %d", moved, len(n.Keys()), w.Moved, modulo)
	}
}

// Under joins, goodbyes and failures most lookups are right, all of them are after the rounds, and the same seed gives the same
// simulation.
func TestSimulation(t *testing.T) {
	s := Scenario{Seed: 7, Nodes: 60, Keys: 500, Rounds: 100, Lookups: 20, Joins: 1.5, Leaves: 0.7, Fails: 0.7}
	out, err := s.Run()
	if err != nil {
		t.Fatal(err)
	}
	var sum Tally
	for _, x := range out.Tallies {
		sum.Lookups, sum.Right, sum.Found = sum.Lookups+x.Lookups, sum.Right+x.Right, sum.Found+x.Found
		sum.Joins, sum.Leaves, sum.Fails = sum.Joins+x.Joins, sum.Leaves+x.Leaves, sum.Fails+x.Fails
		sum.Rounds += x.Rounds
	}
	if len(out.Tallies) != 10 || sum.Rounds != 100 || sum.Lookups != 2000 || sum.Joins < 100 || sum.Leaves < 40 || sum.Fails < 40 {
		t.Errorf("the tally is %+v", sum)
	}
	if sum.Found < sum.Lookups*99/100 || sum.Right < sum.Lookups*97/100 {
		t.Errorf("%d of %d lookups found the key, and %d the owner", sum.Found, sum.Lookups, sum.Right)
	}
	if !out.Settled || len(out.Wrong) > 0 || out.Lost > 0 {
		t.Errorf("settled: %v, wrong: %v, lost: %d", out.Settled, out.Wrong, out.Lost)
	}
	again, err := s.Run()
	if err != nil || !reflect.DeepEqual(out, again) {
		t.Errorf("the second run is another one: %v", err)
	}
	s.Seed++
	if other, _ := s.Run(); reflect.DeepEqual(out, other) {
		t.Error("another seed gives the same run")
	}
}

// Property: whatever happens, as long as fewer nodes go between two rounds than a node has successors, the rounds bring the network to
// what the list of all its nodes says, and no key is lost.
func TestAnyHistorySettles(t *testing.T) {
	for seed := range uint64(60) {
		s := Scenario{Seed: seed, Nodes: 60 + int(seed), Keys: 100, Rounds: 20, Lookups: 3, Joins: float64(seed % 5), Leaves: float64(seed % 3), Fails: 1,
			Options: Options{Bits: 24, Successors: 6, Copies: 4}}
		out, err := s.Run()
		if err != nil {
			t.Fatal(err)
		}
		if !out.Settled || len(out.Wrong) > 0 || out.Lost > 0 {
			t.Errorf("seed %d: settled: %v after %d rounds, %d keys lost, wrong: %.200q", seed, out.Settled, out.Rounds, out.Lost, out.Wrong)
		}
	}
}
