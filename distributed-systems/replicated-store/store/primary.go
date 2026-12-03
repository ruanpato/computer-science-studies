package store

import (
	"slices"

	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/election"
	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/simnet"
)

// server is a replica of a store with a primary. It is the primary while it believes that it leads.
type server struct {
	*replica
	c        Config
	member   election.Member
	leader   simnet.ID
	requests map[simnet.ID]request // the last write of each client
	waiting  []*pending
	pushes   map[target]*simnet.Timer
}

// request is what the replica did with the last write that a client sent to it. It is on the disk, so that a message that
// comes twice does not write twice, not even after a crash.
type request struct {
	number  int
	refused bool
	key     string
	version Version
}

// pending is a write that waits for the backups.
type pending struct {
	client simnet.ID
	request
	have []simnet.ID // the backups that have it, or something newer
}

// target is a value on its way to another replica.
type target struct {
	to  simnet.ID
	key string
}

// lead is called when there is another leader. What each replica has goes to the new primary, and from there to the others.
func (s *server) lead(leader simnet.ID) {
	s.leader = leader
	if leader == election.Nobody {
		return
	}
	for _, key := range s.keys() {
		if leader == s.ID() {
			s.spread(key, s.ID())
		} else {
			s.push(target{leader, key})
		}
	}
}

func (s *server) keys() []string {
	var keys []string
	for key := range s.items {
		keys = append(keys, key)
	}
	slices.Sort(keys)
	return keys
}

// spread passes the value of a key on to all the replicas but one, which has it already.
func (s *server) spread(key string, but simnet.ID) {
	for id := range simnet.ID(s.c.Replicas) {
		if id != s.ID() && id != but {
			s.push(target{id, key})
		}
	}
}

// push sends the newest value to another replica, again and again until it has it.
func (s *server) push(t target) {
	s.pushes[t].Stop()
	s.Send(t.to, kindPut, put{0, t.key, s.items[t.key]})
	s.pushes[t] = s.After(s.c.Retry, func() { s.push(t) })
}

// Receive takes a message.
func (s *server) Receive(m simnet.Message) {
	if election.Mine(m) {
		s.member.Receive(m)
		return
	}
	switch b := m.Body.(type) {
	case put:
		newer := s.items[b.key].Version.Less(b.item.Version)
		s.replica.Receive(m)
		if newer && s.leader == s.ID() {
			s.spread(b.key, m.From)
		}
	case stored:
		t := target{m.From, b.key}
		if !b.version.Less(s.items[b.key].Version) {
			s.pushes[t].Stop()
			delete(s.pushes, t)
		}
		s.confirm(m.From, b)
	case write:
		s.write(m.From, b)
	case get:
		if m.Kind == kindRead && s.leader != s.ID() {
			s.Send(m.From, kindElsewhere, elsewhere{b.request, s.leader})
			return
		}
		s.replica.Receive(m)
	default:
		s.replica.Receive(m)
	}
}

// write does what a client asks, once.
func (s *server) write(client simnet.ID, w write) {
	last := s.requests[client]
	if w.request < last.number {
		return // the client has gone on since
	}
	resend := w.request == last.number
	if !resend {
		last = request{number: w.request, key: w.key, refused: s.leader != s.ID()}
		if !last.refused {
			last.version = Version{s.items[w.key].Version.Number + 1, s.ID()}
			s.keep(w.key, Item{w.value, last.version})
			s.spread(w.key, s.ID())
		}
		s.requests[client] = last
	}
	if last.refused {
		s.Send(client, kindElsewhere, elsewhere{w.request, s.leader})
		return
	}
	if !s.c.Sync || s.c.Replicas == 1 {
		s.Send(client, kindDone, done{w.request})
		return
	}
	if !slices.ContainsFunc(s.waiting, func(p *pending) bool { return p.client == client && p.number == w.request }) {
		// It is new, or the replica has crashed since, or the answer got lost. In the last two cases the backups have to say
		// again that they have it.
		s.waiting = append(s.waiting, &pending{client: client, request: last})
		if resend {
			s.spread(w.key, s.ID())
		}
	}
}

// confirm takes the word of a backup, and answers the clients for whose writes it was the last one.
func (s *server) confirm(from simnet.ID, b stored) {
	s.waiting = slices.DeleteFunc(s.waiting, func(p *pending) bool {
		if p.key != b.key || b.version.Less(p.version) || slices.Contains(p.have, from) {
			return false
		}
		p.have = append(p.have, from)
		if len(p.have) < s.c.Replicas-1 {
			return false
		}
		s.Send(p.client, kindDone, done{p.number})
		return true
	})
}
