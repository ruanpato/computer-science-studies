package broker

import (
	"bufio"
	"errors"
	"fmt"
	"io"
	"net"
	"os"
	"strings"
	"sync"
	"time"

	"github.com/ruanpato/computer-science-studies/distributed-systems/pubsub-broker/packet"
	"github.com/ruanpato/computer-science-studies/distributed-systems/pubsub-broker/topic"
)

var (
	errTakenOver  = errors.New("the same client connected again")
	errDisconnect = errors.New("it said goodbye")
)

// maxReplies is how many answers may wait to be sent. With more than that, the broker stops reading from the
// client until it takes some.
const maxReplies = 64

// conn is the connection of one client.
type conn struct {
	b       *Broker
	nc      net.Conn
	r       *bufio.Reader
	id      string
	session *session
	will    *packet.Will // protected by the lock of the broker once the client is attached

	mu      sync.Mutex
	replies []packet.Packet
	why     error // why the connection was closed

	wake chan struct{} // there may be something to send
	room chan struct{} // the replies were taken
	done chan struct{}
}

func newConn(b *Broker, nc net.Conn) *conn {
	return &conn{
		b: b, nc: nc, r: bufio.NewReader(nc),
		wake: make(chan struct{}, 1), room: make(chan struct{}, 1), done: make(chan struct{}),
	}
}

// close ends the connection. The first reason is the one that counts.
func (c *conn) close(why error) {
	c.mu.Lock()
	defer c.mu.Unlock()
	if c.why == nil {
		c.why = why
		close(c.done)
		c.nc.Close()
	}
}

func (c *conn) closed() bool {
	select {
	case <-c.done:
		return true
	default:
		return false
	}
}

func (c *conn) wakeUp() {
	select {
	case c.wake <- struct{}{}:
	default:
	}
}

// reply puts an answer in front of every message.
func (c *conn) reply(p packet.Packet) {
	c.mu.Lock()
	c.replies = append(c.replies, p)
	c.mu.Unlock()
	c.wakeUp()
}

func (c *conn) takeReplies() []packet.Packet {
	c.mu.Lock()
	replies := c.replies
	c.replies = nil
	c.mu.Unlock()
	if len(replies) > 0 {
		select {
		case c.room <- struct{}{}:
		default:
		}
	}
	return replies
}

// waitForRoom waits while too many answers were not sent.
func (c *conn) waitForRoom() {
	for {
		c.mu.Lock()
		n := len(c.replies)
		c.mu.Unlock()
		if n < maxReplies {
			return
		}
		select {
		case <-c.room:
		case <-c.done:
			return
		}
	}
}

// serve runs the connection from the first packet to the end.
func (c *conn) serve() {
	b := c.b
	defer func() {
		b.mu.Lock()
		b.detach(c)
		delete(b.conns, c)
		b.mu.Unlock()
	}()
	connect, err := c.handshake()
	if err != nil {
		c.close(err)
		if !errors.Is(err, io.EOF) && !errors.Is(err, ErrClosed) {
			b.opts.Log(fmt.Sprintf("a connection from %v was refused: %v", c.nc.RemoteAddr(), explain(err)))
		}
		return
	}
	b.wg.Go(c.write)
	c.close(c.read(time.Duration(connect.KeepAlive) * time.Second * 3 / 2))
	b.opts.Log(fmt.Sprintf("%s left: %v", c.id, explain(c.why)))
}

// handshake takes the CONNECT and answers it.
func (c *conn) handshake() (*packet.Connect, error) {
	c.nc.SetReadDeadline(time.Now().Add(c.b.opts.Patience))
	first, err := packet.Read(c.r, c.b.opts.MaxPacket)
	if refused, ok := errors.AsType[*packet.Refused](err); ok {
		c.send(&packet.Connack{Code: refused.Code})
		return nil, err
	}
	if err != nil {
		return nil, err
	}
	p, ok := first.(*packet.Connect)
	if !ok {
		return nil, fmt.Errorf("the first packet is %v instead of CONNECT [MQTT-3.1.0-1]", first.Type())
	}
	if p.Will != nil {
		if err := topic.CheckName(p.Will.Topic); err != nil {
			return nil, fmt.Errorf("the will: %w", err)
		}
	}
	c.b.opts.Trace(p.ClientID, true, p)
	present, err := c.b.attach(c, p)
	if err != nil {
		return nil, err
	}
	c.b.opts.Log(fmt.Sprintf("%s connected from %v", c.id, c.nc.RemoteAddr()))
	// The writer has not started, so this is the first packet of the broker [MQTT-3.2.0-1].
	return p, c.send(&packet.Connack{SessionPresent: present})
}

// send writes one packet at once; the writer has its own buffer.
func (c *conn) send(p packet.Packet) error {
	data, err := packet.Append(nil, p)
	if err != nil {
		return err
	}
	c.b.opts.Trace(c.id, false, p)
	c.nc.SetWriteDeadline(time.Now().Add(c.b.opts.Patience))
	_, err = c.nc.Write(data)
	return err
}

// read acts on the packets of the client until it leaves or breaks a rule. silence is how long it may say
// nothing; 0 stands for ever.
func (c *conn) read(silence time.Duration) error {
	for {
		c.waitForRoom()
		var limit time.Time
		if silence > 0 {
			limit = time.Now().Add(silence)
		}
		c.nc.SetReadDeadline(limit)
		if _, err := c.r.Peek(1); err != nil {
			return silent(err, silence)
		}
		// The packet has started, and the rest of it has to come soon.
		rest := time.Now().Add(c.b.opts.Patience)
		if limit.IsZero() || rest.Before(limit) {
			limit = rest
		}
		c.nc.SetReadDeadline(limit)
		p, err := packet.Read(c.r, c.b.opts.MaxPacket)
		if err != nil {
			if errors.Is(err, os.ErrDeadlineExceeded) {
				return errors.New("a packet started and the rest of it did not come in time")
			}
			return err
		}
		c.b.opts.Trace(c.id, true, p)
		if err := c.act(p); err != nil {
			return err
		}
	}
}

func silent(err error, limit time.Duration) error {
	if errors.Is(err, os.ErrDeadlineExceeded) {
		return fmt.Errorf("it said nothing for %v [MQTT-3.1.2-24]", limit)
	}
	return err
}

func (c *conn) act(p packet.Packet) error {
	switch p := p.(type) {
	case *packet.Publish:
		if err := topic.CheckName(p.Topic); err != nil {
			return err
		}
		c.b.received.Add(1)
		if !strings.HasPrefix(p.Topic, "$SYS/") { // only the broker writes there
			c.b.route(&message{topic: p.Topic, payload: p.Payload, qos: p.QoS, retain: p.Retain})
		}
		if p.QoS == 1 {
			c.reply(&packet.Puback{ID: p.ID}) // the message is in the queues: the broker answers for it
		}
	case *packet.Puback:
		c.session.ack(c, p.ID)
	case *packet.Subscribe:
		for _, t := range p.Topics {
			if err := topic.CheckFilter(t.Filter); err != nil {
				return err
			}
		}
		c.b.subscribe(c, p)
	case *packet.Unsubscribe:
		for _, f := range p.Filters {
			if err := topic.CheckFilter(f); err != nil {
				return err
			}
		}
		c.b.unsubscribe(c, p)
	case *packet.Pingreq:
		c.reply(&packet.Pingresp{})
	case *packet.Disconnect:
		c.b.mu.Lock()
		c.will = nil // [MQTT-3.14.4-3]
		c.b.mu.Unlock()
		return errDisconnect
	case *packet.Connect:
		return errors.New("a second CONNECT [MQTT-3.1.0-2]")
	default:
		return fmt.Errorf("%v is a packet that only a broker sends", p.Type())
	}
	return nil
}

// write sends the answers and the messages of the session until the connection ends.
func (c *conn) write() {
	w := bufio.NewWriter(c.nc)
	var buffer []byte
	send := func(p packet.Packet) error {
		var err error
		if buffer, err = packet.Append(buffer[:0], p); err != nil {
			return err
		}
		c.b.opts.Trace(c.id, false, p)
		c.nc.SetWriteDeadline(time.Now().Add(c.b.opts.Patience))
		_, err = w.Write(buffer)
		return err
	}
	for {
		for _, p := range c.takeReplies() {
			if err := send(p); err != nil {
				c.close(slow(err))
				return
			}
		}
		p, wait, ok := c.session.next(c)
		if !ok {
			return
		}
		if p != nil {
			if err := send(p); err != nil {
				c.close(slow(err))
				return
			}
			c.b.sent.Add(1)
			continue
		}
		c.nc.SetWriteDeadline(time.Now().Add(c.b.opts.Patience))
		if err := w.Flush(); err != nil {
			c.close(slow(err))
			return
		}
		var again <-chan time.Time
		if wait > 0 {
			again = time.After(wait)
		}
		select {
		case <-c.wake:
		case <-again:
		case <-c.done:
			return
		}
	}
}

func slow(err error) error {
	if errors.Is(err, os.ErrDeadlineExceeded) {
		return errors.New("it does not take what the broker sends")
	}
	return err
}

// explain turns an error of the network into a sentence.
func explain(err error) string {
	switch {
	case errors.Is(err, io.ErrUnexpectedEOF):
		return "the connection broke in the middle of a packet"
	case errors.Is(err, io.EOF), errors.Is(err, net.ErrClosed), errors.Is(err, io.ErrClosedPipe):
		return "the connection broke"
	case errors.Is(err, os.ErrDeadlineExceeded):
		return "it did not say CONNECT in time"
	}
	return err.Error()
}
