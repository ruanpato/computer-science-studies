// Package broker is an MQTT 3.1.1 broker with QoS 0 and 1, retained messages, wills and persistent sessions,
// all in memory.
//
// Each connection has two goroutines. The reader takes packets and acts on them: it routes a message to the
// sessions that subscribed, or changes the subscriptions. The writer sends what its session has to send, and
// sends again what was not acknowledged in time. Between them there is the session, with the queues: routing
// puts a message in a queue and never waits for a client, so a slow subscriber delays nobody else.
package broker

import (
	"cmp"
	"errors"
	"fmt"
	"net"
	"slices"
	"sync"
	"sync/atomic"
	"time"

	"github.com/ruanpato/computer-science-studies/distributed-systems/pubsub-broker/packet"
	"github.com/ruanpato/computer-science-studies/distributed-systems/pubsub-broker/topic"
)

// Options are the limits and the timers of a broker. A zero value stands for the default.
type Options struct {
	// Retry is the time after which a QoS 1 message without a PUBACK is sent again. A negative value sends
	// it again only when the client comes back, which is all that the specification asks for. Default: 5 s.
	Retry time.Duration
	// Window is how many QoS 1 messages may wait for a PUBACK of one client at a time. Default: 20.
	Window int
	// Queue is how many messages may wait to be sent to one client. With the queue full, new messages for
	// that client are dropped and counted. Default: 10000.
	Queue int
	// MaxPacket is the longest body of a packet that the broker takes. Default: 1 MiB.
	MaxPacket int
	// Patience limits three waits: for the CONNECT of a new connection, for the rest of a packet that has
	// started, and for a client that does not take what the broker sends. Default: 10 s.
	Patience time.Duration
	// Stats is the interval between two publications of the counters under $SYS/broker. 0 turns them off.
	Stats time.Duration
	// Log gets what happens to clients, one line at a time.
	Log func(line string)
	// Trace gets each packet, in the order of its connection. in is true for the packets that arrive.
	Trace func(client string, in bool, p packet.Packet)
}

func (o Options) withDefaults() Options {
	o.Retry = cmp.Or(o.Retry, 5*time.Second)
	o.Window = cmp.Or(o.Window, 20)
	o.Queue = cmp.Or(o.Queue, 10000)
	o.MaxPacket = cmp.Or(o.MaxPacket, 1<<20)
	o.Patience = cmp.Or(o.Patience, 10*time.Second)
	if o.Log == nil {
		o.Log = func(string) {}
	}
	if o.Trace == nil {
		o.Trace = func(string, bool, packet.Packet) {}
	}
	return o
}

// Counters tell what a broker did since it started.
type Counters struct {
	Clients  int64 // connected now
	Sessions int64 // connected or kept for a client that is away
	Filters  int64 // subscriptions
	Retained int64 // retained messages
	Received int64 // PUBLISH packets that arrived
	Sent     int64 // PUBLISH packets that were sent
	Resent   int64 // and how many of them had been sent before
	Dropped  int64 // messages that found the queue of a client full
}

// message is one publication on its way to its subscribers. It is never changed after it is routed.
type message struct {
	topic   string
	payload []byte
	qos     byte
	retain  bool
}

// Broker routes messages between its clients.
type Broker struct {
	opts  Options
	start time.Time

	// mu protects the fields below. Routing a message only reads them, so messages of several publishers go
	// through at the same time; whatever changes them, retained messages included, has them alone.
	mu       sync.RWMutex
	closed   bool
	sessions map[string]*session
	conns    map[*conn]struct{}
	tree     topic.Tree[*session, byte] // the value is the granted QoS
	retained map[string]*message
	lastID   int

	received, sent, resent, dropped atomic.Int64

	wg   sync.WaitGroup
	done chan struct{}
}

// New makes a broker. It does nothing until Serve.
func New(opts Options) *Broker {
	b := &Broker{
		opts:     opts.withDefaults(),
		start:    time.Now(),
		sessions: map[string]*session{},
		conns:    map[*conn]struct{}{},
		retained: map[string]*message{},
		done:     make(chan struct{}),
	}
	if b.opts.Stats > 0 {
		b.wg.Go(b.publishStats)
	}
	return b
}

// ErrClosed is what Serve returns after Close.
var ErrClosed = errors.New("the broker is closed")

// Serve takes connections from l until Close, and then closes l.
func (b *Broker) Serve(l net.Listener) error {
	stop := make(chan struct{})
	defer close(stop)
	go func() {
		select {
		case <-b.done:
		case <-stop:
		}
		l.Close()
	}()
	for {
		nc, err := l.Accept()
		if err != nil {
			select {
			case <-b.done:
				return ErrClosed
			default:
			}
			var temporary interface{ Temporary() bool }
			if errors.As(err, &temporary) && temporary.Temporary() {
				b.opts.Log(fmt.Sprintf("a connection was lost before it started: %v", err))
				time.Sleep(10 * time.Millisecond) // out of file descriptors: some will be given back
				continue
			}
			return err
		}
		b.mu.Lock()
		if b.closed {
			b.mu.Unlock()
			nc.Close()
			return ErrClosed
		}
		c := newConn(b, nc)
		b.conns[c] = struct{}{}
		b.wg.Go(c.serve)
		b.mu.Unlock()
	}
}

// Close closes every connection and waits for their goroutines. No will reaches anybody, because every
// connection is closed before the first will is published.
func (b *Broker) Close() {
	b.mu.Lock()
	if !b.closed {
		b.closed = true
		close(b.done)
		for c := range b.conns {
			c.close(ErrClosed)
		}
	}
	b.mu.Unlock()
	b.wg.Wait()
}

// Counters gives the counters of now.
func (b *Broker) Counters() Counters {
	b.mu.RLock()
	defer b.mu.RUnlock()
	c := Counters{
		Sessions: int64(len(b.sessions)),
		Filters:  int64(b.tree.Len()),
		Retained: int64(len(b.retained)),
		Received: b.received.Load(),
		Sent:     b.sent.Load(),
		Resent:   b.resent.Load(),
		Dropped:  b.dropped.Load(),
	}
	for _, s := range b.sessions {
		if s.online() {
			c.Clients++
		}
	}
	return c
}

// route gives a message to every session with a filter that matches its topic, and keeps it when it is
// retained.
func (b *Broker) route(m *message) {
	if !m.retain {
		b.mu.RLock()
		b.deliver(m)
		b.mu.RUnlock()
		return
	}
	b.mu.Lock()
	b.keep(m)
	b.deliver(m)
	b.mu.Unlock()
}

// keep changes the retained message of a topic. An empty one only removes the old one [MQTT-3.3.1-10]. The
// caller has mu.
func (b *Broker) keep(m *message) {
	if len(m.payload) == 0 {
		delete(b.retained, m.topic)
	} else {
		b.retained[m.topic] = m
	}
}

// deliver puts a message in the queue of each subscriber. A client with several filters that match gets one
// copy, with the highest QoS among them [MQTT-3.3.5-1]. The caller has mu, at least to read.
func (b *Broker) deliver(m *message) {
	var first *session
	var firstQoS byte
	var others map[*session]byte // most messages have one subscriber or none, and need no map
	b.tree.Visit(m.topic, func(s *session, qos byte) {
		switch {
		case first == nil || first == s:
			first, firstQoS = s, max(firstQoS, qos)
		default:
			if others == nil {
				others = map[*session]byte{}
			}
			others[s] = max(others[s], qos)
		}
	})
	if first != nil {
		first.add(m, min(m.qos, firstQoS), false)
	}
	for s, qos := range others {
		s.add(m, min(m.qos, qos), false)
	}
}

// attach gives a connection its session, the one that was kept or a new one, and tells whether one was kept.
// A connection that the same client still had is closed [MQTT-3.1.4-2].
func (b *Broker) attach(c *conn, p *packet.Connect) (present bool, err error) {
	b.mu.Lock()
	defer b.mu.Unlock()
	if b.closed {
		return false, ErrClosed
	}
	c.id = p.ClientID
	if c.id == "" {
		for c.id == "" || b.sessions[c.id] != nil {
			b.lastID++
			c.id = fmt.Sprintf("anonymous-%d", b.lastID)
		}
	}
	c.will = p.Will
	s := b.sessions[c.id]
	if s != nil {
		if old := s.current(); old != nil {
			old.close(errTakenOver)
			b.detach(old)
			s = b.sessions[c.id] // nil when the old connection had a clean session
		}
	}
	if s != nil && (p.Clean || s.clean) {
		b.forget(s)
		s = nil
	}
	present = s != nil
	if s == nil {
		s = &session{b: b, id: c.id, filters: map[string]byte{}}
		b.sessions[c.id] = s
	}
	s.clean = p.Clean
	s.attach(c)
	c.session = s
	return present, nil
}

// detach takes a connection away from its session, forgets the session when it was a clean one, and
// publishes the will when there is one left. The second call for the same connection does nothing. The
// caller has mu.
func (b *Broker) detach(c *conn) {
	s := c.session
	if s == nil || !s.detach(c) {
		return
	}
	if s.clean {
		b.forget(s)
	}
	if w := c.will; w != nil {
		c.will = nil
		m := &message{topic: w.Topic, payload: w.Payload, qos: min(w.QoS, 1), retain: w.Retain}
		if m.retain {
			b.keep(m)
		}
		b.deliver(m)
	}
}

// forget removes a session and its subscriptions. The caller has mu.
func (b *Broker) forget(s *session) {
	for f := range s.filters {
		b.tree.Delete(f, s)
	}
	delete(b.sessions, s.id)
}

// subscribe adds the filters of a packet, and puts the answer and then the retained messages that match in
// the queue of the client. The broker is locked all the time, so that a message that is routed meanwhile
// comes after the retained one.
func (b *Broker) subscribe(c *conn, p *packet.Subscribe) {
	b.mu.Lock()
	defer b.mu.Unlock()
	s := c.session
	if s.current() != c {
		return // another connection has taken the session over
	}
	answer := &packet.Suback{ID: p.ID}
	for _, t := range p.Topics {
		granted := min(t.QoS, 1)
		answer.Codes = append(answer.Codes, granted)
		s.filters[t.Filter] = granted
		b.tree.Set(t.Filter, s, granted)
	}
	c.reply(answer)
	for _, t := range p.Topics {
		var found []*message
		for name, m := range b.retained {
			if topic.Match(t.Filter, name) {
				found = append(found, m)
			}
		}
		slices.SortFunc(found, func(a, b *message) int { return cmp.Compare(a.topic, b.topic) })
		for _, m := range found {
			s.add(m, min(m.qos, t.QoS), true)
		}
	}
}

func (b *Broker) unsubscribe(c *conn, p *packet.Unsubscribe) {
	b.mu.Lock()
	defer b.mu.Unlock()
	if c.session.current() != c {
		return
	}
	for _, f := range p.Filters {
		delete(c.session.filters, f)
		b.tree.Delete(f, c.session)
	}
	c.reply(&packet.Unsuback{ID: p.ID})
}

// publishStats publishes the counters as retained messages, under names that other brokers also use.
func (b *Broker) publishStats() {
	ticker := time.NewTicker(b.opts.Stats)
	defer ticker.Stop()
	for {
		c := b.Counters()
		for _, v := range []struct {
			name  string
			value int64
		}{
			{"clients/connected", c.Clients},
			{"messages/stored", c.Retained},
			{"publish/messages/received", c.Received},
			{"publish/messages/sent", c.Sent},
			{"publish/messages/resent", c.Resent},
			{"publish/messages/dropped", c.Dropped},
			{"subscriptions/count", c.Filters},
			{"uptime", int64(time.Since(b.start).Seconds())},
		} {
			b.route(&message{topic: "$SYS/broker/" + v.name, payload: fmt.Append(nil, v.value), retain: true})
		}
		select {
		case <-ticker.C:
		case <-b.done:
			return
		}
	}
}

// Idle tells whether a client is connected and has acknowledged everything that was for it.
func (b *Broker) Idle(client string) bool {
	b.mu.RLock()
	defer b.mu.RUnlock()
	s := b.sessions[client]
	if s == nil {
		return false
	}
	s.mu.Lock()
	defer s.mu.Unlock()
	return s.conn != nil && s.queue[0].len() == 0 && s.queue[1].len() == 0 && len(s.flying) == 0
}
