package broker

import (
	"sync"
	"time"

	"github.com/ruanpato/computer-science-studies/distributed-systems/pubsub-broker/packet"
)

// session is what the broker knows about a client. It outlives the connection when the client asked for it,
// and messages with QoS 1 then wait here for the client to come back.
type session struct {
	b       *Broker
	id      string
	clean   bool            // protected by the lock of the broker
	filters map[string]byte // the same

	mu     sync.Mutex
	conn   *conn // nil while the client is away
	order  uint64
	queue  [2]fifo // messages not sent yet, by QoS
	flying []*flight
	lastID uint16
}

// queued is a message that waits to be sent.
type queued struct {
	m      *message
	qos    byte
	retain bool // it was kept, and the client has just subscribed
	order  uint64
}

// flight is a QoS 1 message that was sent and not acknowledged.
type flight struct {
	queued
	id   uint16
	sent time.Time
	now  bool // to be sent again at once: the client has come back
}

// fifo is a queue whose memory is given back as it empties.
type fifo struct {
	items []queued
	head  int
}

func (f *fifo) len() int       { return len(f.items) - f.head }
func (f *fifo) first() *queued { return &f.items[f.head] }
func (f *fifo) push(q queued)  { f.items = append(f.items, q) }

func (f *fifo) pop() queued {
	q := f.items[f.head]
	f.items[f.head] = queued{}
	f.head++
	if f.head == len(f.items) {
		f.items, f.head = f.items[:0], 0
	} else if f.head >= 64 && f.head*2 >= len(f.items) {
		n := copy(f.items, f.items[f.head:])
		clear(f.items[n:])
		f.items, f.head = f.items[:n], 0
	}
	return q
}

func (s *session) current() *conn {
	s.mu.Lock()
	defer s.mu.Unlock()
	return s.conn
}

func (s *session) online() bool { return s.current() != nil }

// attach gives the session to a connection. What was sent to the one before and not acknowledged goes again,
// in the same order and with the same identifiers [MQTT-4.4.0-1].
func (s *session) attach(c *conn) {
	s.mu.Lock()
	defer s.mu.Unlock()
	s.conn = c
	for _, f := range s.flying {
		f.now = true
	}
}

// detach takes the session from a connection and tells whether it had it. Messages with QoS 0 do not wait
// for a client that is away.
func (s *session) detach(c *conn) bool {
	s.mu.Lock()
	defer s.mu.Unlock()
	if s.conn != c {
		return false
	}
	s.conn = nil
	s.queue[0] = fifo{}
	return true
}

// add puts a message in the queue, or drops it when the queue is full.
func (s *session) add(m *message, qos byte, retain bool) {
	s.mu.Lock()
	c := s.conn
	if c == nil && qos == 0 {
		s.mu.Unlock()
		return
	}
	if s.queue[0].len()+s.queue[1].len() >= s.b.opts.Queue {
		s.mu.Unlock()
		s.b.dropped.Add(1)
		return
	}
	s.order++
	s.queue[qos].push(queued{m, qos, retain, s.order})
	s.mu.Unlock()
	if c != nil {
		c.wakeUp()
	}
}

// ack ends the flight of a message and makes room for the next one. An identifier that is not in use comes
// from a message that was sent twice and acknowledged twice, and means nothing.
func (s *session) ack(c *conn, id uint16) {
	s.mu.Lock()
	for i, f := range s.flying {
		if f.id == id {
			copy(s.flying[i:], s.flying[i+1:])
			s.flying[len(s.flying)-1] = nil
			s.flying = s.flying[:len(s.flying)-1]
			break
		}
	}
	s.mu.Unlock()
	c.wakeUp()
}

// next gives the packet that c has to send now, or else how long to wait before something has to be sent
// again; 0 stands for no limit. ok is false when the connection has ended or another one has the session.
//
// What has to go again comes first. After it, messages go in the order in which they were routed, but a
// QoS 0 message may overtake one that waits for room in the window.
func (s *session) next(c *conn) (p *packet.Publish, wait time.Duration, ok bool) {
	s.mu.Lock()
	defer s.mu.Unlock()
	if s.conn != c || c.closed() {
		return nil, 0, false // what comes between the end of a connection and detach waits for the next one
	}
	now, retry := time.Now(), s.b.opts.Retry
	for _, f := range s.flying {
		left := retry - now.Sub(f.sent)
		if f.now || retry > 0 && left <= 0 {
			f.now, f.sent = false, now
			s.b.resent.Add(1)
			p := f.packet()
			p.ID, p.Dup = f.id, true
			return p, 0, true
		}
		if retry > 0 && (wait == 0 || left < wait) {
			wait = left
		}
	}
	zero, one := &s.queue[0], &s.queue[1]
	room := one.len() > 0 && len(s.flying) < s.b.opts.Window
	switch {
	case zero.len() > 0 && !(room && one.first().order < zero.first().order):
		q := zero.pop()
		return q.packet(), 0, true
	case room:
		f := &flight{queued: one.pop(), id: s.freeID(), sent: now}
		s.flying = append(s.flying, f)
		p := f.packet()
		p.ID = f.id
		return p, 0, true
	}
	return nil, wait, true
}

func (q queued) packet() *packet.Publish {
	return &packet.Publish{Topic: q.m.topic, Payload: q.m.payload, QoS: q.qos, Retain: q.retain}
}

// freeID gives an identifier that no message in flight has. The window is far smaller than the 65535
// identifiers, so there is always one.
func (s *session) freeID() uint16 {
	for {
		s.lastID++
		used := s.lastID == 0
		for _, f := range s.flying {
			used = used || f.id == s.lastID
		}
		if !used {
			return s.lastID
		}
	}
}
