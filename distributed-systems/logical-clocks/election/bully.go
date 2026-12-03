package election

import "github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/simnet"

// bully is a process of the Bully election. Who misses the leader asks all the processes above itself. When none answers,
// it leads, and tells all those below. When one answers, that one takes over, and asks those above itself.
type bully struct {
	*member
	running bool
	started simnet.Time
	wait    *simnet.Timer
}

// Call starts an election.
func (b *bully) Call() {
	b.doubt()
	b.running, b.started = true, b.Now()
	b.wait.Stop()
	if int(b.ID()) == b.size()-1 {
		b.win() // there is nobody to ask
		return
	}
	for id := b.ID() + 1; int(id) < b.size(); id++ {
		b.Send(id, kindElection, nil)
	}
	b.wait = b.After(b.c.roundTrip(), b.win)
}

func (b *bully) win() {
	b.settle(b.ID())
	for id := range b.ID() {
		b.Send(id, kindCoordinator, nil)
	}
}

// settle ends the election of this process.
func (b *bully) settle(leader simnet.ID) {
	b.running = false
	b.wait.Stop()
	b.follow(leader)
}

// Receive takes a message.
func (b *bully) Receive(m simnet.Message) {
	switch m.Kind {
	case kindElection: // from below
		b.Send(m.From, kindAnswer, nil)
		if b.leader == b.ID() {
			b.Send(m.From, kindCoordinator, nil) // it has asked all those above itself already
		} else if !b.running {
			b.Call()
		}
	case kindAnswer:
		if b.running {
			// The highest process that is up has the question one message after the start at the latest. It waits for
			// a round trip, and its word takes one more message. If nothing has come by then, it is gone. An answer to an
			// earlier election only makes this one longer.
			b.wait.Stop()
			b.wait = b.After(b.started+2*b.c.Limit+b.c.roundTrip()+1-b.Now(), b.Call)
		}
	case kindCoordinator: // from above
		b.settle(m.From)
	case KindHeartbeat:
		if b.better(m.From) {
			b.settle(m.From)
		} else {
			b.heartbeat(m.From)
		}
	}
}
