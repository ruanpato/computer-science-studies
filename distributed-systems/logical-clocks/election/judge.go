package election

import (
	"slices"

	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/simnet"
)

// Usurper is a process that took the lead although one above it was up.
type Usurper struct {
	Time       simnet.Time
	Who, Above simnet.ID
}

// Verdict is what a run looks like from outside.
type Verdict struct {
	// Leader is the process that should lead at the end, the highest one that is up, or Nobody.
	Leader simnet.ID
	// Beliefs has the leader that each process knows at the end, Nobody for one that is down.
	Beliefs []simnet.ID
	// Agreed says whether all the processes that are up follow Leader, and it knows that it leads.
	Agreed bool
	// Disturbed is the time of the last crash, restart or change of the network, and Settled of the last change of a
	// belief.
	Disturbed, Settled simnet.Time
	// Double is for how long more than one process thought that it led, in all.
	Double simnet.Time
	// Usurpers has those that took the lead while one above them was up, and had been for longer than a question to it
	// and its answer may take.
	Usurpers []Usurper
	// Elections counts how many times a process started one, and Messages how many of each kind were sent.
	Elections int
	Messages  map[string]int
}

// Judge reads the log of a run in which each message takes the given time at most, or is believed to, when that is more.
// It uses nothing of the elections but what the processes wrote into the log about their leader.
func Judge(w *simnet.Network, longest simnet.Time) Verdict {
	v := Verdict{Leader: Nobody, Beliefs: make([]simnet.ID, w.Len()), Messages: map[string]int{}, Agreed: true}
	up := make([]simnet.Time, w.Len()) // since when, or -1
	for i := range v.Beliefs {
		v.Beliefs[i] = Nobody
	}
	var before simnet.Time
	for _, e := range append(slices.Clip(w.Log), simnet.Event{Time: w.Now(), Kind: simnet.Drop}) {
		leaders := 0
		for id, leader := range v.Beliefs {
			if leader == simnet.ID(id) {
				leaders++
			}
		}
		if leaders > 1 {
			v.Double += e.Time - before
		}
		before = e.Time

		switch e.Kind {
		case simnet.Crash:
			up[e.Node], v.Beliefs[e.Node], v.Disturbed = -1, Nobody, e.Time
		case simnet.Restart:
			up[e.Node], v.Disturbed = e.Time, e.Time
		case simnet.Split, simnet.Heal:
			v.Disturbed = e.Time
		case simnet.Send:
			v.Messages[e.Message.Kind]++
		case simnet.Local:
			belief, ok := e.Data.(Belief)
			if !ok {
				continue
			}
			v.Beliefs[e.Node], v.Settled = belief.Leader, e.Time
			if belief.Leader == Nobody {
				v.Elections++
			}
			if belief.Leader != e.Node {
				continue
			}
			for above := w.Len() - 1; above > int(e.Node); above-- {
				if up[above] >= 0 && e.Time-up[above] > 2*longest {
					v.Usurpers = append(v.Usurpers, Usurper{e.Time, e.Node, simnet.ID(above)})
					break
				}
			}
		}
	}
	for id := range simnet.ID(w.Len()) {
		if w.Up(id) {
			v.Leader = id
		}
	}
	for id, belief := range v.Beliefs {
		if w.Up(simnet.ID(id)) && belief != v.Leader {
			v.Agreed = false
		}
	}
	return v
}
