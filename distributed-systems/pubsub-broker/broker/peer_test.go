package broker

import (
	"bufio"
	"net"
	"slices"
	"sync"
	"testing"
	"testing/synctest"
	"time"

	"github.com/ruanpato/computer-science-studies/distributed-systems/pubsub-broker/packet"
)

// The tests of this package run in a bubble of testing/synctest, with connections in memory. Its clock only
// moves when every goroutine waits for it, so a retransmission after five seconds takes no time, comes at the
// exact instant and never depends on the load of the machine.

// bubble runs f with a broker inside a bubble.
func bubble(t *testing.T, opts Options, f func(t *testing.T, b *testBroker)) {
	synctest.Test(t, func(t *testing.T) {
		b := &testBroker{t: t, Broker: New(opts), conns: make(chan net.Conn), start: time.Now()}
		go b.Serve(b)
		defer b.Broker.Close()
		f(t, b)
	})
}

// testBroker is a broker and its own listener.
type testBroker struct {
	*Broker
	t     *testing.T
	conns chan net.Conn
	once  sync.Once
	stop  sync.Once
	start time.Time
}

func (b *testBroker) Accept() (net.Conn, error) {
	select {
	case c := <-b.conns:
		return c, nil
	case <-b.Broker.done:
		return nil, net.ErrClosed
	}
}

func (b *testBroker) Close() error   { return nil }
func (b *testBroker) Addr() net.Addr { return &net.UnixAddr{Name: "memory", Net: "unix"} }

// elapsed is the time since the broker started.
func (b *testBroker) elapsed() time.Duration { return time.Since(b.start) }

// peer is the other end of a connection: it sends what the test tells it to, right or wrong, and keeps what
// arrives. Nothing is acknowledged by itself.
type peer struct {
	t      *testing.T
	b      *testBroker
	nc     net.Conn
	mu     sync.Mutex
	got    []arrival
	closed bool
}

type arrival struct {
	at time.Duration
	p  packet.Packet
}

// dial opens a connection that takes all that comes.
func (b *testBroker) dial() *peer {
	p := b.stalled()
	go p.read()
	return p
}

// stalled opens a connection that takes nothing.
func (b *testBroker) stalled() *peer {
	here, there := net.Pipe()
	b.conns <- there
	return &peer{t: b.t, b: b, nc: here}
}

func (p *peer) read() {
	r := bufio.NewReader(p.nc)
	for {
		got, err := packet.Read(r, packet.MaxRemaining)
		p.mu.Lock()
		if err != nil {
			p.closed = true
			p.mu.Unlock()
			return
		}
		p.got = append(p.got, arrival{p.b.elapsed(), got})
		p.mu.Unlock()
	}
}

// connect opens a connection and goes through the handshake.
func (b *testBroker) connect(id string, change ...func(*packet.Connect)) *peer {
	b.t.Helper()
	c := &packet.Connect{ClientID: id, Clean: true}
	for _, f := range change {
		f(c)
	}
	p := b.dial()
	p.send(c)
	if got := p.take(); len(got) != 1 || got[0] != "CONNACK accepted session-present=0" && got[0] != "CONNACK accepted session-present=1" {
		// What waited in the session comes right after the CONNACK, and the tests that want it use dial.
		b.t.Fatalf("%s got %q instead of a CONNACK", id, got)
	}
	return p
}

func keep(c *packet.Connect) { c.Clean = false }

func will(c *packet.Connect) {
	c.Will = &packet.Will{Topic: "status/" + c.ClientID, Payload: []byte("gone"), QoS: 1, Retain: true}
}

func (p *peer) send(packets ...packet.Packet) {
	p.t.Helper()
	for _, q := range packets {
		data, err := packet.Append(nil, q)
		if err != nil {
			p.t.Fatal(err)
		}
		if _, err := p.nc.Write(data); err != nil {
			p.t.Fatalf("%v: %v", q, err)
		}
	}
}

// raw sends bytes. The broker may close the connection in the middle of them.
func (p *peer) raw(s string) { p.nc.Write([]byte(s)) }

func (p *peer) subscribe(id uint16, qos byte, filters ...string) {
	s := &packet.Subscribe{ID: id}
	for _, f := range filters {
		s.Topics = append(s.Topics, packet.Subscription{Filter: f, QoS: qos})
	}
	p.send(s)
}

func (p *peer) publish(qos byte, id uint16, name, payload string) {
	p.send(&packet.Publish{Topic: name, Payload: []byte(payload), QoS: qos, ID: id})
}

func (p *peer) retain(name, payload string) {
	p.send(&packet.Publish{Topic: name, Payload: []byte(payload), Retain: true})
}

// arrivals waits until nothing moves any more and gives what came since the last time.
func (p *peer) arrivals() []arrival {
	synctest.Wait()
	p.mu.Lock()
	defer p.mu.Unlock()
	got := p.got
	p.got = nil
	return got
}

// take gives the arrivals as text, with the payload of each message.
func (p *peer) take() []string {
	var out []string
	for _, a := range p.arrivals() {
		s := a.p.String()
		if m, ok := a.p.(*packet.Publish); ok {
			s += " " + string(m.Payload)
		}
		out = append(out, s)
	}
	return out
}

// wants fails unless exactly these packets came since the last time.
func (p *peer) wants(want ...string) {
	p.t.Helper()
	if got := p.take(); !slices.Equal(got, want) {
		p.t.Errorf("got  %q\nwant %q", got, want)
	}
}

// gone tells whether the broker closed the connection.
func (p *peer) gone() bool {
	synctest.Wait()
	p.mu.Lock()
	defer p.mu.Unlock()
	return p.closed
}
