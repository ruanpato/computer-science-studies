// Package sim plays a store with clients that read and write, while replicas crash and the network loses messages and
// splits, and checks what the clients saw.
package sim

import (
	"cmp"
	"fmt"
	"math/rand/v2"

	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/election"
	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/simnet"
	"github.com/ruanpato/computer-science-studies/distributed-systems/replicated-store/history"
	"github.com/ruanpato/computer-science-studies/distributed-systems/replicated-store/store"
)

// Names has the clients.
var Names = []string{"alice", "bob", "carol", "dave", "erin", "frank", "grace", "heidi"}

// Auditor is the name of the client that reads every key at the end, from all the replicas.
const Auditor = "auditor"

// Setup describes a run.
type Setup struct {
	Store              store.Config // New sets Retry, Patience and Election, from the longest delay
	Clients            []string
	Seed               uint64
	MinDelay, MaxDelay simnet.Time
	Loss               float64

	// For the random runs:
	Keys            int
	Pause           simnet.Time // the longest time that a client rests between two operations
	Crashes, Splits int         // each lasts from 100 to 600 ticks
	End             simnet.Time // of the operations and of the trouble
}

// Default gives a store of three replicas, its clients and the trouble that the program uses when nobody says otherwise.
func Default(c store.Config) Setup {
	c.Replicas = cmp.Or(c.Replicas, 3)
	return Setup{Store: c, Clients: Names[:4], Seed: 1, MinDelay: 5, MaxDelay: 20, Keys: 2, Pause: 100, Crashes: 4, Splits: 3, End: 3000}
}

// patience is how long a client waits for the end of an operation.
func (s Setup) patience() simnet.Time { return 15 * s.MaxDelay }

// New makes the network: the replicas r1, r2 and so on, the clients, and the auditor. idle is called whenever a client
// has nothing to do.
func New(s Setup, idle func(*simnet.Node, store.Client)) (*simnet.Network, []store.Client) {
	c := s.Store
	c.Retry, c.Patience = 2*s.MaxDelay+5, s.patience()
	c.Election = election.Config{Algorithm: election.Bully, Members: c.Replicas, Limit: s.MaxDelay, Heartbeat: 5 * s.MaxDelay}
	w := simnet.New(simnet.Options{Seed: s.Seed, MinDelay: s.MinDelay, MaxDelay: s.MaxDelay, Loss: s.Loss})
	for i := range c.Replicas {
		w.Add(fmt.Sprintf("r%d", i+1), store.Replica(c))
	}
	clients := make([]store.Client, len(s.Clients)+1)
	for i, name := range s.Clients {
		made := store.Make(c, idle)
		w.Add(name, func(n *simnet.Node) simnet.Process {
			p := made(n)
			clients[i] = p.(store.Client)
			return p
		})
	}
	made := store.Make(store.Config{Replicas: c.Replicas, R: c.Replicas, Retry: c.Retry}, nil)
	w.Add(Auditor, func(n *simnet.Node) simnet.Process {
		p := made(n)
		clients[len(s.Clients)] = p.(store.Client)
		return p
	})
	return w, clients
}

// Result is a run and what the check found.
type Result struct {
	Network *simnet.Network
	Ops     []history.Op
	Report  history.Report
	Linear  bool
}

// Settle ends a run. The network becomes whole, all the replicas start again and the clients come to the end of their
// operations. Then the auditor reads the keys from all the replicas.
func Settle(w *simnet.Network, clients []store.Client, s Setup, keys []string) Result {
	// A client that lost its patience may have a replica that still tries, and the replicas may have to elect a primary.
	w.Heal()
	for id := range simnet.ID(s.Store.Replicas) {
		w.Restart(id)
	}
	w.Run(w.Now() + 5*s.patience())
	auditor := clients[len(clients)-1]
	for _, key := range keys {
		auditor.Do(store.Task{Key: key, Final: true})
	}
	answered := func() int {
		n := 0
		for _, o := range history.Read(w) {
			if o.Final && o.Outcome == history.OK {
				n++
			}
		}
		return n
	}
	for answered() < len(keys) {
		w.Run(w.Now() + 100)
	}
	r := Result{Network: w, Ops: history.Read(w)}
	r.Report = history.Check(r.Ops)
	_, r.Linear = history.Linearizable(r.Ops)
	return r
}

// Play makes a run in which the clients read and write at random and things go wrong at random, all from the seed.
func Play(s Setup) Result {
	written := map[simnet.ID]int{}
	keys := make([]string, s.Keys)
	for i := range keys {
		keys[i] = string(rune('x' + i))
	}
	w, clients := New(s, func(n *simnet.Node, c store.Client) {
		r := n.Rand()
		n.After(1+simnet.Time(r.Int64N(int64(s.Pause))), func() {
			if n.Now() >= s.End {
				return
			}
			t := store.Task{Key: keys[r.IntN(len(keys))], Write: r.IntN(2) == 0}
			if t.Write {
				written[n.ID()]++
				t.Value = fmt.Sprintf("%c%d", n.Name()[0], written[n.ID()])
			}
			c.Do(t)
		})
	})
	trouble(w, s)
	w.Run(s.End)
	return Settle(w, clients, s, keys)
}

// trouble makes the replicas crash and the network split.
func trouble(w *simnet.Network, s Setup) {
	r := rand.New(rand.NewPCG(s.Seed, 1<<32))
	moment := func() (from, to simnet.Time) {
		from = simnet.Time(r.Int64N(int64(s.End)))
		return from, from + 100 + simnet.Time(r.IntN(501))
	}
	for range s.Crashes {
		id := simnet.ID(r.IntN(s.Store.Replicas))
		from, to := moment()
		w.At(from, func() { w.Crash(id) })
		w.At(to, func() { w.Restart(id) })
	}
	for range s.Splits {
		var groups [2][]simnet.ID
		for id := range simnet.ID(w.Len()) {
			g := r.IntN(2)
			groups[g] = append(groups[g], id)
		}
		from, to := moment()
		w.At(from, func() { w.Split(groups[0], groups[1]) })
		w.At(to, w.Heal)
	}
}
