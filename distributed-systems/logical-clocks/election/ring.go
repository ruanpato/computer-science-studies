package election

import (
	"fmt"

	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/simnet"
)

// token goes round the ring with the number of a process that wants to lead, or that does.
type token struct {
	id     simnet.ID
	lap    uint64 // a random number, the same for all the way of the token
	number int    // for the acknowledgement; each sender counts its own
}

func (t token) String() string { return fmt.Sprintf("for p%d", t.id+1) }

// ring is a process of the election on a ring, after Chang and Roberts. Each process passes tokens to the next one. A
// process that gets the number of a lower one puts its own in its place, so that only the highest number comes all the
// way round, and its owner leads. An acknowledgement for each token finds out who is down, and the token skips it.
//
// Each process acts on a token once. Otherwise one whose owner is down would go round for ever, and one that was only
// slow to be acknowledged would go on twice, and twice again at each step.
type ring struct {
	*member
	taking  bool            // this process has passed on a number at least as high as its own
	seen    map[uint64]bool // the tokens that it has had
	sent    int
	waiting map[int]*simnet.Timer
	again   *simnet.Timer
}

// Call starts an election.
func (r *ring) Call() {
	r.doubt()
	r.taking = true
	r.again.Stop()
	// Up to n steps to the highest process, n round the ring and n for the result, each with a silent process to skip.
	// A token that goes down with its holder is gone, and this is when a new one starts.
	r.again = r.After(3*simnet.Time(r.size())*r.c.roundTrip(), r.Call)
	r.start(kindElection)
}

// start sends a token of this process round the ring.
func (r *ring) start(kind string) { r.pass(kind, token{id: r.ID(), lap: r.Rand().Uint64()}, 1) }

// pass gives a token to the process that is so many places further, and to the next one if it does not acknowledge it.
func (r *ring) pass(kind string, t token, places int) {
	to := (int(r.ID()) + places) % r.size()
	if to == int(r.ID()) {
		if kind == kindElection && t.id == r.ID() {
			r.win() // nobody else is there
		}
		return
	}
	r.sent++
	t.number = r.sent
	r.Send(simnet.ID(to), kind, t)
	r.waiting[t.number] = r.After(r.c.roundTrip(), func() {
		delete(r.waiting, t.number)
		r.pass(kind, t, places+1)
	})
}

func (r *ring) win() {
	r.settle(r.ID())
	r.start(kindCoordinator)
}

func (r *ring) settle(leader simnet.ID) {
	r.taking = false
	r.again.Stop()
	r.follow(leader)
}

// Receive takes a message.
func (r *ring) Receive(m simnet.Message) {
	switch m.Kind {
	case kindElection, kindCoordinator:
		t := m.Body.(token)
		r.Send(m.From, KindAck, t.number)
		if r.seen[t.lap] {
			return
		}
		r.seen[t.lap] = true
		switch {
		case t.id == r.ID():
			if m.Kind == kindElection {
				r.win()
			}
		case t.id < r.ID():
			// Whoever it is, this process is above it.
			if r.leader == r.ID() {
				r.start(kindCoordinator)
			} else if !r.taking {
				r.Call()
			}
		default:
			if m.Kind == kindElection {
				r.taking = true
			} else {
				r.settle(t.id)
			}
			r.pass(m.Kind, t, 1)
		}
	case KindAck:
		r.waiting[m.Body.(int)].Stop()
		delete(r.waiting, m.Body.(int))
	case KindHeartbeat:
		if r.better(m.From) {
			r.settle(m.From)
		} else {
			r.heartbeat(m.From)
		}
	}
}
