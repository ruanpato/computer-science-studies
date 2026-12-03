package election_test

import (
	"fmt"
	"math/rand/v2"
	"testing"

	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/election"
	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/internal/scenario"
	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/simnet"
)

func network(o simnet.Options, c election.Config, n int) *simnet.Network {
	w := simnet.New(o)
	for i := range n {
		w.Add(fmt.Sprintf("p%d", i+1), election.Boot(c))
	}
	return w
}

// bound is how long after the last crash or restart the processes may take to agree.
func bound(c election.Config, n int) simnet.Time {
	if c.Algorithm == election.Ring {
		// An election of the ring starts again after 3n round trips, and its messages may have to skip everybody.
		return c.Heartbeat + simnet.Time(8*n+4)*(2*c.Limit+1)
	}
	return c.Heartbeat + 8*(c.Limit+1)
}

// storm plays random crashes and restarts until the moment 2000, and then waits for as long as the bound says.
func storm(seed uint64, algorithm election.Algorithm) (*simnet.Network, election.Config, election.Verdict) {
	r := rand.New(rand.NewPCG(seed, 5))
	longest := simnet.Time(1 + r.IntN(40))
	c := election.Config{Algorithm: algorithm, Limit: longest, Heartbeat: simnet.Time(1 + r.IntN(100))}
	n := 1 + r.IntN(8)
	w := network(simnet.Options{Seed: seed, MinDelay: 1, MaxDelay: longest}, c, n)
	// Sometimes the crashes are close together, so that they hit an election, and sometimes everybody goes.
	scenario.Trouble(w, r.IntN, r.IntN(30), simnet.Time(1+r.IntN(2000)))
	if r.IntN(10) == 0 {
		for id := range simnet.ID(n) {
			w.At(1000, func() { w.Crash(id) })
		}
	}
	w.Run(2000)
	w.Run(2000 + bound(c, n))
	return w, c, election.Judge(w, longest)
}

// After any pattern of crashes and restarts, also during an election, all the processes that are up follow the highest of
// them. With a limit that is right, no Bully process ever takes the lead while one above it is up.
func TestTheHighestLeads(t *testing.T) {
	for _, algorithm := range []election.Algorithm{election.Bully, election.Ring} {
		for seed := range uint64(3000) {
			w, c, v := storm(seed, algorithm)
			if !v.Agreed {
				t.Fatalf("%s, seed %d, %+v: the leader should be %d, and they believe %v", algorithm, seed, c, v.Leader, v.Beliefs)
			}
			if v.Settled > v.Disturbed+bound(c, w.Len()) {
				t.Fatalf("%s, seed %d, %+v: the last crash or restart was at %d, and they settled at %d", algorithm, seed, c, v.Disturbed, v.Settled)
			}
			if algorithm == election.Bully && len(v.Usurpers) > 0 {
				t.Fatalf("seed %d, %+v: %+v", seed, c, v.Usurpers)
			}
		}
	}
}

// Nothing happens any more once they agree: no election, for as long as nobody crashes.
func TestQuiet(t *testing.T) {
	for seed := range uint64(300) {
		for _, algorithm := range []election.Algorithm{election.Bully, election.Ring} {
			w, _, v := storm(seed, algorithm)
			w.Run(w.Now() + 5000)
			if later := election.Judge(w, 40); later.Elections != v.Elections || later.Settled != v.Settled {
				t.Fatalf("%s, seed %d: %d elections and then %d", algorithm, seed, v.Elections, later.Elections)
			}
		}
	}
}

// When the limit is shorter than the messages take, a process takes the silence of a slow one for its end, and leads
// beside it.
func TestALimitThatIsWrong(t *testing.T) {
	usurpers, double := 0, simnet.Time(0)
	for seed := range uint64(100) {
		c := election.Config{Algorithm: election.Bully, Limit: 5, Heartbeat: 50}
		w := network(simnet.Options{Seed: seed, MinDelay: 5, MaxDelay: 40}, c, 5)
		w.Run(1000)
		v := election.Judge(w, 40)
		usurpers += len(v.Usurpers)
		double += v.Double
	}
	if usurpers == 0 || double == 0 {
		t.Errorf("%d usurpers, and more than one leader for %d ticks", usurpers, double)
	}
}

// A network that is split has a leader on each side, for as long as it is split, and one again after that.
func TestASplit(t *testing.T) {
	for _, algorithm := range []election.Algorithm{election.Bully, election.Ring} {
		c := election.Config{Algorithm: algorithm, Limit: 20, Heartbeat: 50}
		w := network(simnet.Options{Seed: 1, MinDelay: 5, MaxDelay: 20}, c, 5)
		w.At(1000, func() { w.Split([]simnet.ID{0, 1, 2}, []simnet.ID{3, 4}) })
		w.At(5000, w.Heal)
		w.Run(4999)
		if v := election.Judge(w, 20); v.Agreed || fmt.Sprint(v.Beliefs) != "[2 2 2 4 4]" || v.Double < 3000 {
			t.Errorf("%s, during the split: %v, two leaders for %d ticks", algorithm, v.Beliefs, v.Double)
		}
		w.Run(7000)
		if v := election.Judge(w, 20); !v.Agreed {
			t.Errorf("%s, after the split: %v", algorithm, v.Beliefs)
		}
	}
}

// Count gives the number of messages when the highest of n processes is down and the one with the given number notices.
// They follow from the algorithm, whatever the delays are.
func TestMessages(t *testing.T) {
	for n := 3; n <= 12; n++ {
		for seed := range uint64(5) {
			o := simnet.Options{Seed: seed, MinDelay: 1, MaxDelay: 20}
			if seed == 0 {
				o.MinDelay = 20 // every message takes as long as it may, and nobody gives up too early
			}
			// The lowest asks the n-1 above it, each of them asks those above itself, and all but the last one, which is
			// down, answer. Then the winner tells the n-2 below it.
			v := election.Count(o, election.Bully, n, 0)
			if got, want := election.Total(v), n*(n-1)/2+(n-1)*(n-2)/2+n-2; got != want {
				t.Errorf("bully, %d processes, the lowest: %v, %d messages, want %d", n, v.Messages, got, want)
			}
			// The one that wins asks only the one that is down.
			v = election.Count(o, election.Bully, n, simnet.ID(n-2))
			if got, want := election.Total(v), 1+n-2; got != want {
				t.Errorf("bully, %d processes, the winner: %v, %d messages, want %d", n, v.Messages, got, want)
			}
			// The numbers grow along the ring: n-2 steps to the winner, n-1 round the n-1 that are up and n-1 for the
			// result. Twice a message goes to the one that is down. Each of the others is acknowledged.
			v = election.Count(o, election.Ring, n, 0)
			if got, want := election.Total(v), 2*((n-2)+(n-1)+(n-1))+2; got != want {
				t.Errorf("ring, %d processes, the lowest: %v, %d messages, want %d", n, v.Messages, got, want)
			}
			v = election.Count(o, election.Ring, n, simnet.ID(n-2))
			if got, want := election.Total(v), 2*((n-1)+(n-1))+2; got != want {
				t.Errorf("ring, %d processes, the winner: %v, %d messages, want %d", n, v.Messages, got, want)
			}
		}
	}
}

// A sign of life of the old leader that was slow does not take anybody away from the new one.
func TestALateHeartbeat(t *testing.T) {
	for _, algorithm := range []election.Algorithm{election.Bully, election.Ring} {
		o := simnet.Options{Route: func(m simnet.Message, _ simnet.Time) (simnet.Time, bool) {
			if m.Kind == election.KindHeartbeat {
				return 20, true
			}
			return 1, true
		}}
		w := network(o, election.Config{Algorithm: algorithm, Limit: 20, Heartbeat: 50}, 3)
		w.At(0, func() { w.Crash(2) })
		restarted := false
		for at := simnet.Time(400); at < 500; at++ {
			w.At(at, func() {
				// One tick after p2 has said that it is there.
				if last := w.Log[len(w.Log)-1]; !restarted && last.Kind == simnet.Send && last.Message.Kind == election.KindHeartbeat && last.Time == at-1 {
					restarted = true
					w.Restart(2)
				}
			})
		}
		w.Run(1000)
		var followed []simnet.ID
		for _, e := range w.Log {
			if belief, ok := e.Data.(election.Belief); ok && e.Node == 0 && e.Time > 400 {
				followed = append(followed, belief.Leader)
			}
		}
		if !restarted || fmt.Sprint(followed) != "[2]" {
			t.Errorf("%s: after the return of p3, p1 followed %v", algorithm, followed)
		}
	}
}
