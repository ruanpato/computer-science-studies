package packet

import (
	"errors"
	"fmt"
	"io"
)

// Reader is where Read takes a packet from; a *bufio.Reader is one.
type Reader interface {
	io.Reader
	io.ByteReader
}

// ProtocolError is a packet that the specification does not allow. Whoever receives it closes the
// connection [MQTT-4.8.0-1].
type ProtocolError struct {
	Type   Type
	Reason string
}

func (e *ProtocolError) Error() string { return fmt.Sprintf("%v: %s", e.Type, e.Reason) }

// Refused is a CONNECT that gets an answer with a code before the connection is closed.
type Refused struct {
	Code   Code
	Reason string
}

func (e *Refused) Error() string { return fmt.Sprintf("CONNECT refused, %v: %s", e.Code, e.Reason) }

// ErrTooLarge is a packet longer than the receiver takes.
var ErrTooLarge = errors.New("the packet is too large")

var errQoS2 = errors.New("QoS 2 is not supported")

// Read takes one packet from r. It returns io.EOF when r ends before the packet starts and
// io.ErrUnexpectedEOF when it ends in the middle. A packet whose body has more than limit bytes is refused
// as soon as its length is known, before any memory is set aside for it.
func Read(r Reader, limit int) (Packet, error) {
	first, err := r.ReadByte()
	if err != nil {
		return nil, err
	}
	t, flags := Type(first>>4), first&0x0F
	if t == 0 || t > TypeDisconnect {
		return nil, &ProtocolError{t, "there is no such type of packet"}
	}
	want := byte(0)
	switch t {
	case TypePublish:
		want = flags // checked with the rest of the packet
	case TypePubrel, TypeSubscribe, TypeUnsubscribe:
		want = 0b0010
	}
	if flags != want {
		return nil, &ProtocolError{t, fmt.Sprintf("the flags are %04b instead of %04b [MQTT-2.2.2-2]", flags, want)}
	}
	n, err := readLength(r, t)
	if err != nil {
		return nil, err
	}
	if n > limit {
		return nil, fmt.Errorf("%v: %w: %d bytes, and the limit is %d", t, ErrTooLarge, n, limit)
	}
	body := make([]byte, n)
	if _, err := io.ReadFull(r, body); err != nil {
		return nil, middle(err)
	}
	p, err := decode(t, flags, body)
	if err != nil {
		var refused *Refused
		if errors.As(err, &refused) {
			return nil, err
		}
		return nil, &ProtocolError{t, err.Error()}
	}
	return p, nil
}

// middle turns the end of the stream into an error: it came in the middle of a packet.
func middle(err error) error {
	if err == io.EOF {
		return io.ErrUnexpectedEOF
	}
	return err
}

func readLength(r Reader, t Type) (int, error) {
	n := 0
	for shift := 0; ; shift += 7 {
		b, err := r.ReadByte()
		if err != nil {
			return 0, middle(err)
		}
		n |= int(b&0x7F) << shift
		if b&0x80 == 0 {
			return n, nil
		}
		if shift == 21 {
			return 0, &ProtocolError{t, "the length takes more than four bytes"}
		}
	}
}

// cursor takes fields from a body. After an error it only gives zeros, and the error stays in err.
type cursor struct {
	rest []byte
	err  error
}

func (c *cursor) fail(format string, args ...any) {
	if c.err == nil {
		c.err = fmt.Errorf(format, args...)
	}
}

func (c *cursor) take(n int) []byte {
	if c.err != nil {
		return nil
	}
	if len(c.rest) < n {
		c.fail("the packet ends in the middle of a field")
		return nil
	}
	b := c.rest[:n:n]
	c.rest = c.rest[n:]
	return b
}

func (c *cursor) byte() byte {
	if b := c.take(1); b != nil {
		return b[0]
	}
	return 0
}

func (c *cursor) uint16() uint16 {
	if b := c.take(2); b != nil {
		return uint16(b[0])<<8 | uint16(b[1])
	}
	return 0
}

func (c *cursor) bytes() []byte { return c.take(int(c.uint16())) }

func (c *cursor) text() string {
	s := string(c.bytes())
	if err := checkText(s); err != nil {
		c.fail("%v", err)
	}
	return s
}

func (c *cursor) id() uint16 {
	id := c.uint16()
	if id == 0 {
		c.fail("the packet identifier is 0 [MQTT-2.3.1-1]")
	}
	return id
}

func decode(t Type, flags byte, body []byte) (Packet, error) {
	c := &cursor{rest: body}
	var p Packet
	switch t {
	case TypeConnect:
		connect, err := decodeConnect(c)
		if err != nil {
			return nil, err
		}
		p = connect
	case TypeConnack:
		present, code := c.byte(), Code(c.byte())
		if present > 1 || code > NotAuthorized {
			c.fail("the bytes % x are not an answer to CONNECT", body)
		}
		p = &Connack{present == 1, code}
	case TypePublish:
		publish := &Publish{Dup: flags&8 != 0, QoS: flags >> 1 & 3, Retain: flags&1 != 0}
		switch {
		case publish.QoS == 3:
			c.fail("both bits of the QoS are 1 [MQTT-3.3.1-4]")
		case publish.QoS == 2:
			return nil, errQoS2
		case publish.QoS == 0 && publish.Dup:
			c.fail("DUP with QoS 0 [MQTT-3.3.1-2]")
		}
		publish.Topic = c.text()
		if publish.QoS > 0 {
			publish.ID = c.id()
		}
		publish.Payload = c.take(len(c.rest))
		p = publish
	case TypePuback:
		p = &Puback{c.id()}
	case TypePubrec, TypePubrel, TypePubcomp:
		return nil, errQoS2
	case TypeSubscribe:
		subscribe := &Subscribe{ID: c.id()}
		for c.err == nil && len(c.rest) > 0 {
			s := Subscription{c.text(), c.byte()}
			if s.QoS > 2 {
				c.fail("the byte of the QoS of %q is %d [MQTT-3-8.3-4]", s.Filter, s.QoS)
			}
			subscribe.Topics = append(subscribe.Topics, s)
		}
		if len(subscribe.Topics) == 0 {
			c.fail("no topic filter [MQTT-3.8.3-3]")
		}
		p = subscribe
	case TypeSuback:
		suback := &Suback{ID: c.id()}
		suback.Codes = c.take(len(c.rest))
		for _, code := range suback.Codes {
			if code > 2 && code != Failure {
				c.fail("the code %#x does not exist [MQTT-3.9.3-2]", code)
			}
		}
		p = suback
	case TypeUnsubscribe:
		unsubscribe := &Unsubscribe{ID: c.id()}
		for c.err == nil && len(c.rest) > 0 {
			unsubscribe.Filters = append(unsubscribe.Filters, c.text())
		}
		if len(unsubscribe.Filters) == 0 {
			c.fail("no topic filter [MQTT-3.10.3-2]")
		}
		p = unsubscribe
	case TypeUnsuback:
		p = &Unsuback{c.id()}
	case TypePingreq:
		p = &Pingreq{}
	case TypePingresp:
		p = &Pingresp{}
	case TypeDisconnect:
		p = &Disconnect{}
	}
	if c.err == nil && len(c.rest) > 0 {
		c.fail("%d bytes are left after the last field", len(c.rest))
	}
	return p, c.err
}

func decodeConnect(c *cursor) (*Connect, error) {
	if name := c.text(); c.err == nil && name != "MQTT" {
		c.fail("the protocol is %q instead of MQTT [MQTT-3.1.2-1]", name)
	}
	// A later version may change everything after its number, so this is the last field to look at.
	if level := c.byte(); c.err == nil && level != Protocol {
		return nil, &Refused{BadProtocol, fmt.Sprintf("the client speaks level %d, and this is MQTT 3.1.1, level 4 [MQTT-3.1.2-2]", level)}
	}
	flags := c.byte()
	p := &Connect{Clean: flags&(1<<1) != 0, KeepAlive: c.uint16(), ClientID: c.text()}
	if flags&1 != 0 {
		c.fail("the reserved flag is 1 [MQTT-3.1.2-3]")
	}
	qos, retain := flags>>3&3, flags&(1<<5) != 0
	if flags&(1<<2) != 0 {
		if qos == 3 {
			c.fail("the QoS of the will is 3 [MQTT-3.1.2-14]")
		}
		p.Will = &Will{Topic: c.text(), Payload: c.bytes(), QoS: qos, Retain: retain}
	} else if qos != 0 || retain {
		c.fail("the flags of a will without a will [MQTT-3.1.2-13]")
	}
	if flags&(1<<7) != 0 {
		user := c.text()
		p.User = &user
	}
	if flags&(1<<6) != 0 {
		if p.User == nil {
			c.fail("a password without a user name [MQTT-3.1.2-22]")
		}
		p.Password = c.bytes()
	}
	if c.err == nil && len(c.rest) > 0 {
		c.fail("%d bytes are left after the last field", len(c.rest))
	}
	if c.err == nil && p.ClientID == "" && !p.Clean {
		return nil, &Refused{IdentifierRejected, "an empty client identifier needs a clean session [MQTT-3.1.3-8]"}
	}
	return p, c.err
}
