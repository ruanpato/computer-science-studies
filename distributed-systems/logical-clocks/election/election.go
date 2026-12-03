// Package election has two ways in which processes that only talk by messages choose a leader: the Bully election and an
// election on a ring. In both the live process with the highest number should win. Both run on the network of simnet, and
// Judge reads the log of a run and tells whether they did.
//
// The processes tell that another one is down from its silence, which is only right when a message never takes longer
// than Config.Limit. The network does not know about this limit, so that a run may break it.
package election

import (
	"cmp"

	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/simnet"
)

// Nobody is the leader that a process has when it knows of none.
const Nobody simnet.ID = -1

// Algorithm is one of the two elections.
type Algorithm string

// The elections.
const (
	Bully Algorithm = "bully"
	Ring  Algorithm = "ring"
)

// Config is what all the processes know before they start.
type Config struct {
	Algorithm Algorithm
	// Members is how many processes elect, the first ones of the network. 0 means all.
	Members int
	// Limit is the longest time that the processes believe a message may take.
	Limit simnet.Time
	// Heartbeat is the time between two signs of life of the leader. With 0 there are none, and nobody notices that the
	// leader is gone; Call starts an election then.
	Heartbeat simnet.Time
}

// silence is how long a follower waits for a sign of life before it gives the leader up. The next one leaves after the
// interval and takes the limit at most, and the last one took a tick at least, so it is there one tick before.
func (c Config) silence() simnet.Time { return c.Heartbeat + c.Limit }

// roundTrip is how long a process waits for an answer. It is one tick more than two messages may take, because the
// answer may come in the last tick.
func (c Config) roundTrip() simnet.Time { return 2*c.Limit + 1 }

// Belief is what a process writes into the log when its leader changes, with Nobody when it starts an election.
type Belief struct{ Leader simnet.ID }

// The kinds of messages.
const (
	kindElection    = "ELECTION"
	kindAnswer      = "ANSWER"
	kindCoordinator = "COORDINATOR"
	KindAck         = "ACK"
	KindHeartbeat   = "HEARTBEAT"
)

// Member is the part of a process that takes part in an election.
type Member interface {
	simnet.Process
	Call()             // starts an election
	Leader() simnet.ID // the leader that it knows, or Nobody
}

// New makes the part of a process that elects, for a process that does more than that. The process starts it with Call,
// and passes on to it the messages that are Mine. changed, if it is there, is called whenever the leader is another one.
// There is no disk: after a crash, a new member knows only its number and those of the others. They are the first
// processes of the network, as many as Config.Members says.
func New(n *simnet.Node, c Config, changed func(leader simnet.ID)) Member {
	m := &member{Node: n, c: c, leader: Nobody, changed: changed}
	if c.Algorithm == Ring {
		r := &ring{member: m, waiting: map[int]*simnet.Timer{}, seen: map[uint64]bool{}}
		m.call = r.Call
		return r
	}
	b := &bully{member: m}
	m.call = b.Call
	return b
}

// Mine says whether a message belongs to an election.
func Mine(m simnet.Message) bool {
	switch m.Kind {
	case kindElection, kindAnswer, kindCoordinator, KindAck, KindHeartbeat:
		return true
	}
	return false
}

// Boot gives the function that makes a process that only elects, for simnet.Network.Add.
func Boot(c Config) func(*simnet.Node) simnet.Process {
	return func(n *simnet.Node) simnet.Process {
		m := New(n, c, nil)
		m.Call()
		return m
	}
}

// member is what both elections share: the leader, its signs of life, and their absence.
type member struct {
	*simnet.Node
	c       Config
	leader  simnet.ID
	call    func()        // starts an election
	watch   *simnet.Timer // runs out when the leader is silent for too long
	beat    *simnet.Timer
	changed func(simnet.ID)
}

// Leader gives the leader that the process knows.
func (m *member) Leader() simnet.ID { return m.leader }

// size is how many processes elect.
func (m *member) size() int { return cmp.Or(m.c.Members, m.Len()) }

func (m *member) set(leader simnet.ID, what string) {
	m.leader = leader
	m.Do(what, Belief{leader})
	if m.changed != nil {
		m.changed(leader)
	}
}

// follow changes the leader.
func (m *member) follow(leader simnet.ID) {
	if leader != m.leader {
		m.beat.Stop()
		if leader == m.ID() {
			m.set(leader, "leads")
			if m.c.Heartbeat > 0 {
				m.beat = m.After(m.c.Heartbeat, m.pulse)
			}
		} else {
			m.set(leader, "follows "+m.NameOf(leader))
		}
	}
	m.hear()
}

// doubt leaves the process without a leader, at the start of an election.
func (m *member) doubt() {
	m.watch.Stop()
	m.beat.Stop()
	m.set(Nobody, "calls an election")
}

// hear starts the wait for the next sign of life of the leader again.
func (m *member) hear() {
	m.watch.Stop()
	if m.leader == Nobody || m.leader == m.ID() || m.c.Heartbeat == 0 {
		return
	}
	m.watch = m.After(m.c.silence(), func() { m.call() })
}

// pulse tells everybody that the leader is there, from time to time.
func (m *member) pulse() {
	for id := range simnet.ID(m.size()) {
		if id != m.ID() {
			m.Send(id, KindHeartbeat, nil)
		}
	}
	m.beat = m.After(m.c.Heartbeat, m.pulse)
}

// better says whether a sign of life comes from a process to follow: one above this process and above its leader. A
// process below this one that thinks it leads will learn better from the heartbeat of the right leader.
func (m *member) better(from simnet.ID) bool { return from > m.ID() && from > m.leader }

// heartbeat takes a sign of life of the leader.
func (m *member) heartbeat(from simnet.ID) {
	if from == m.leader {
		m.hear()
	}
}
