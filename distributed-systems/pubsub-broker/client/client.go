// Package client is an MQTT 3.1.1 client with QoS 0 and 1.
//
// A Client is one connection. What has to survive it, the messages that the broker has not acknowledged, is in
// a State that the next connection can take over.
package client

import (
	"bufio"
	"context"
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

// Message is one that arrived from the broker.
type Message struct {
	Topic   string
	Payload []byte
	QoS     byte
	Retain  bool // it was kept by the broker, and may be old
	Dup     bool // it may have arrived before
}

// Options tell how to connect. The zero value is a client without a name and without a session.
type Options struct {
	ID string
	// Keep asks the broker to keep the session, with its subscriptions and the QoS 1 messages that come
	// while the client is away. It needs an ID.
	Keep      bool
	KeepAlive time.Duration // in whole seconds, at most 65535; 0 turns it off
	Will      *packet.Will
	// Retry is the time after which a QoS 1 message without a PUBACK is sent again. 0 waits for the next
	// connection.
	Retry time.Duration
	// State has the messages without a PUBACK, to be sent again by this connection. nil starts an empty one.
	State *State
	// OnMessage gets each message. A QoS 1 message is acknowledged when it returns, so one that was being
	// handled when the program stopped comes again. It runs in the goroutine that reads from the broker, so
	// it must not wait for an answer of the broker.
	OnMessage func(Message)
	// OnDown is called by Stay when there is no connection, with the reason and the time until the next try.
	OnDown func(why error, wait time.Duration)
	// Dial opens the connection instead of TCP to the address.
	Dial func(ctx context.Context) (net.Conn, error)
}

// timeout limits the wait for the answer to CONNECT and for a write.
const timeout = 10 * time.Second

// maxPacket is the longest body that the client takes.
const maxPacket = 16 << 20

// State is what a client remembers between two connections: its messages with QoS 1 that the broker has not
// acknowledged, and the identifiers in use.
type State struct {
	mu      sync.Mutex
	lastID  uint16
	waiting map[uint16]chan packet.Packet // for the answers to SUBSCRIBE and UNSUBSCRIBE
	flying  []*Delivery                   // in the order in which they were sent
}

// Pending gives the number of messages without a PUBACK.
func (s *State) Pending() int {
	s.mu.Lock()
	defer s.mu.Unlock()
	return len(s.flying)
}

// freeID gives an identifier that nothing uses. The caller has mu.
func (s *State) freeID() (uint16, error) {
	for range 1 << 16 {
		s.lastID++
		used := s.lastID == 0 || s.waiting[s.lastID] != nil ||
			slices.ContainsFunc(s.flying, func(d *Delivery) bool { return d.packet.ID == s.lastID })
		if !used {
			return s.lastID, nil
		}
	}
	return 0, errors.New("the 65535 packet identifiers are in use")
}

// Delivery is a message with QoS 1 on its way to the broker.
type Delivery struct {
	packet *packet.Publish
	sent   time.Time
	done   chan struct{}
}

// Done is closed when the broker acknowledges the message, on this connection or on a later one.
func (d *Delivery) Done() <-chan struct{} { return d.done }

// Client is a connection to a broker. Its methods may be used by several goroutines.
type Client struct {
	// SessionPresent tells whether the broker had kept the session.
	SessionPresent bool

	opts  Options
	nc    net.Conn
	r     *bufio.Reader
	state *State

	write sync.Mutex    // held while a packet goes out
	sent  chan struct{} // a QoS 1 message was sent, and its timer has to start

	leaving atomic.Bool // Disconnect was called, so the end of the connection is no surprise

	once sync.Once
	err  error
	done chan struct{}
	wg   sync.WaitGroup
}

// ErrDisconnected is the end of a connection that the client closed itself.
var ErrDisconnected = errors.New("the client disconnected")

// Connect connects to the broker at addr, and sends again what the state still has.
func Connect(ctx context.Context, addr string, opts Options) (*Client, error) {
	dial := opts.Dial
	if dial == nil {
		dial = func(ctx context.Context) (net.Conn, error) {
			return (&net.Dialer{Timeout: timeout}).DialContext(ctx, "tcp", addr)
		}
	}
	nc, err := dial(ctx)
	if err != nil {
		return nil, fmt.Errorf("no broker at %s: %w", addr, err)
	}
	c := &Client{opts: opts, nc: nc, r: bufio.NewReader(nc), state: opts.State,
		sent: make(chan struct{}, 1), done: make(chan struct{})}
	if c.state == nil {
		c.state = &State{}
	}
	stop := context.AfterFunc(ctx, func() { nc.Close() }) // a handshake does not outlive its context
	err = c.handshake()
	if !stop() && err == nil {
		err = ctx.Err()
	}
	if err != nil {
		nc.Close()
		if ctx.Err() != nil {
			err = ctx.Err()
		}
		return nil, fmt.Errorf("the broker at %s did not accept the connection: %w", addr, err)
	}
	c.wg.Go(func() { c.close(c.read()) })
	if opts.KeepAlive > 0 {
		c.wg.Go(c.ping)
	}
	c.resume()
	if opts.Retry > 0 {
		c.wg.Go(c.retry)
	}
	return c, nil
}

func (c *Client) handshake() error {
	connect := &packet.Connect{ClientID: c.opts.ID, Clean: !c.opts.Keep,
		KeepAlive: uint16(c.opts.KeepAlive / time.Second), Will: c.opts.Will}
	if c.opts.Will != nil {
		if err := topic.CheckName(c.opts.Will.Topic); err != nil {
			return err
		}
	}
	if err := c.send(connect); err != nil {
		return err
	}
	c.nc.SetReadDeadline(time.Now().Add(timeout))
	p, err := packet.Read(c.r, maxPacket)
	if err != nil {
		return err
	}
	answer, ok := p.(*packet.Connack)
	if !ok {
		return fmt.Errorf("the first packet is %v instead of CONNACK", p.Type())
	}
	if answer.Code != packet.Accepted {
		return errors.New(answer.Code.String())
	}
	c.SessionPresent = answer.SessionPresent
	return nil
}

// Done is closed when the connection ends.
func (c *Client) Done() <-chan struct{} { return c.done }

// Err tells why the connection ended, after Done.
func (c *Client) Err() error {
	select {
	case <-c.done:
		return c.err
	default:
		return nil
	}
}

// close ends the connection. The first reason is the one that counts.
func (c *Client) close(why error) {
	c.once.Do(func() {
		if c.leaving.Load() {
			why = ErrDisconnected // the broker may close the connection before this end does
		}
		c.err = why
		close(c.done)
		c.nc.Close()
	})
}

// Disconnect says goodbye and closes the connection. The broker does not publish the will. It must not be
// called from OnMessage.
func (c *Client) Disconnect() {
	c.leaving.Store(true)
	c.send(&packet.Disconnect{})
	c.close(ErrDisconnected)
	c.wg.Wait()
}

// Abort closes the connection without a word, as a device that lost its battery does.
func (c *Client) Abort() {
	c.close(ErrDisconnected)
	c.wg.Wait()
}

func (c *Client) send(p packet.Packet) error {
	data, err := packet.Append(nil, p)
	if err != nil {
		return err
	}
	c.write.Lock()
	defer c.write.Unlock()
	c.nc.SetWriteDeadline(time.Now().Add(timeout))
	if _, err := c.nc.Write(data); err != nil {
		c.close(err)
		return err
	}
	return nil
}

// Send publishes a message without waiting for anything. With QoS 0 the Delivery is nil. With QoS 1 it tells
// when the broker answers; when the connection breaks, the message stays in the State, and the error that
// comes with a Delivery only says that it was not sent now.
func (c *Client) Send(name string, payload []byte, qos byte, retain bool) (*Delivery, error) {
	if err := topic.CheckName(name); err != nil {
		return nil, err
	}
	p := &packet.Publish{Topic: name, Payload: payload, QoS: qos, Retain: retain}
	if qos == 0 {
		return nil, c.send(p)
	}
	if qos != 1 {
		return nil, fmt.Errorf("QoS %d is not supported: use 0 or 1", qos)
	}
	d := &Delivery{packet: p, sent: time.Now(), done: make(chan struct{})}
	c.state.mu.Lock()
	id, err := c.state.freeID()
	if err != nil {
		c.state.mu.Unlock()
		return nil, err
	}
	p.ID = id
	c.state.flying = append(c.state.flying, d)
	first := *p
	c.state.mu.Unlock()
	err = c.send(&first)
	select {
	case c.sent <- struct{}{}:
	default:
	}
	return d, err
}

// Publish publishes a message and, with QoS 1, waits until the broker has it.
func (c *Client) Publish(ctx context.Context, name string, payload []byte, qos byte, retain bool) error {
	d, err := c.Send(name, payload, qos, retain)
	if err != nil || d == nil {
		return err
	}
	select {
	case <-d.done:
		return nil
	case <-c.done:
		return fmt.Errorf("the connection ended before the broker acknowledged: %w", c.err)
	case <-ctx.Done():
		return ctx.Err()
	}
}

// resume sends again what an earlier connection left without a PUBACK, in the order of the first time.
func (c *Client) resume() {
	for _, p := range c.late(func(*Delivery) bool { return true }) {
		c.send(p)
	}
}

// late marks the deliveries that due chooses as sent now, and gives their packets with DUP.
func (c *Client) late(due func(d *Delivery) bool) []*packet.Publish {
	c.state.mu.Lock()
	defer c.state.mu.Unlock()
	var out []*packet.Publish
	for _, d := range c.state.flying {
		if due(d) {
			d.sent = time.Now()
			p := *d.packet
			p.Dup = true
			out = append(out, &p)
		}
	}
	return out
}

// retry sends again each message that waited too long for its PUBACK.
func (c *Client) retry() {
	for {
		for _, p := range c.late(func(d *Delivery) bool { return time.Since(d.sent) >= c.opts.Retry }) {
			c.send(p)
		}
		c.state.mu.Lock()
		var next <-chan time.Time
		if len(c.state.flying) > 0 {
			oldest := slices.MinFunc(c.state.flying, func(a, b *Delivery) int { return a.sent.Compare(b.sent) })
			next = time.After(time.Until(oldest.sent.Add(c.opts.Retry)))
		}
		c.state.mu.Unlock()
		select {
		case <-next:
		case <-c.sent:
		case <-c.done:
			return
		}
	}
}

// ping asks the broker for a sign of life, and gives one, every KeepAlive.
func (c *Client) ping() {
	ticker := time.NewTicker(c.opts.KeepAlive)
	defer ticker.Stop()
	for {
		select {
		case <-ticker.C:
			c.send(&packet.Pingreq{})
		case <-c.done:
			return
		}
	}
}

// Subscribe asks for the messages of some filters with a QoS of at most 0 or 1 each, and waits for the
// answer. It gives the QoS granted to each.
func (c *Client) Subscribe(ctx context.Context, topics ...packet.Subscription) ([]byte, error) {
	for _, t := range topics {
		if err := topic.CheckFilter(t.Filter); err != nil {
			return nil, err
		}
	}
	answer, err := c.ask(ctx, func(id uint16) packet.Packet { return &packet.Subscribe{ID: id, Topics: topics} })
	if err != nil {
		return nil, err
	}
	suback, ok := answer.(*packet.Suback)
	if !ok || len(suback.Codes) != len(topics) {
		return nil, fmt.Errorf("the broker answered %v to %d filters", answer, len(topics))
	}
	return suback.Codes, nil
}

// Unsubscribe takes filters back and waits for the answer.
func (c *Client) Unsubscribe(ctx context.Context, filters ...string) error {
	_, err := c.ask(ctx, func(id uint16) packet.Packet { return &packet.Unsubscribe{ID: id, Filters: filters} })
	return err
}

// ask sends a packet with a new identifier and waits for the packet that answers it.
func (c *Client) ask(ctx context.Context, build func(id uint16) packet.Packet) (packet.Packet, error) {
	answer := make(chan packet.Packet, 1)
	s := c.state
	s.mu.Lock()
	id, err := s.freeID()
	if err != nil {
		s.mu.Unlock()
		return nil, err
	}
	if s.waiting == nil {
		s.waiting = map[uint16]chan packet.Packet{}
	}
	s.waiting[id] = answer
	s.mu.Unlock()
	defer func() {
		s.mu.Lock()
		delete(s.waiting, id)
		s.mu.Unlock()
	}()
	if err := c.send(build(id)); err != nil {
		return nil, err
	}
	select {
	case p := <-answer:
		return p, nil
	case <-c.done:
		return nil, fmt.Errorf("the connection ended before the broker answered: %w", c.err)
	case <-ctx.Done():
		return nil, ctx.Err()
	}
}

func (c *Client) read() error {
	for {
		// The client asks for a sign of life every KeepAlive, and the broker answers.
		var limit time.Time
		if c.opts.KeepAlive > 0 {
			limit = time.Now().Add(c.opts.KeepAlive * 2)
		}
		c.nc.SetReadDeadline(limit)
		p, err := packet.Read(c.r, maxPacket)
		if err != nil {
			return err
		}
		switch p := p.(type) {
		case *packet.Publish:
			if c.opts.OnMessage != nil {
				c.opts.OnMessage(Message{p.Topic, p.Payload, p.QoS, p.Retain, p.Dup})
			}
			if p.QoS == 1 {
				if err := c.send(&packet.Puback{ID: p.ID}); err != nil {
					return err
				}
			}
		case *packet.Puback:
			c.acknowledged(p.ID)
		case *packet.Suback:
			c.answered(p.ID, p)
		case *packet.Unsuback:
			c.answered(p.ID, p)
		case *packet.Pingresp:
		default:
			return fmt.Errorf("%v is a packet that a broker does not send here", p.Type())
		}
	}
}

func (c *Client) acknowledged(id uint16) {
	s := c.state
	s.mu.Lock()
	defer s.mu.Unlock()
	i := slices.IndexFunc(s.flying, func(d *Delivery) bool { return d.packet.ID == id })
	if i >= 0 {
		close(s.flying[i].done)
		s.flying = slices.Delete(s.flying, i, i+1)
	}
}

func (c *Client) answered(id uint16, p packet.Packet) {
	c.state.mu.Lock()
	defer c.state.mu.Unlock()
	if answer := c.state.waiting[id]; answer != nil {
		answer <- p
		delete(c.state.waiting, id)
	}
}

// Stay connects and calls up with each connection, and connects again when it ends, waiting longer after each
// attempt that fails. It returns when ctx ends or when up returns an error other than that of the
// connection. up must return when the connection is done.
func Stay(ctx context.Context, addr string, opts Options, up func(ctx context.Context, c *Client) error) error {
	if opts.State == nil {
		opts.State = &State{}
	}
	const shortest, longest = 100 * time.Millisecond, 5 * time.Second
	for wait := shortest; ; {
		c, err := Connect(ctx, addr, opts)
		if err == nil {
			wait = shortest
			err = up(ctx, c)
			lost := c.Err() != nil
			c.Disconnect()
			if ctx.Err() != nil {
				return nil
			}
			if !lost {
				return err
			}
			err = c.Err()
		}
		if ctx.Err() != nil {
			return nil
		}
		if opts.OnDown != nil {
			opts.OnDown(err, wait)
		}
		select {
		case <-time.After(wait):
		case <-ctx.Done():
			return nil
		}
		wait = min(wait*2, longest)
	}
}
